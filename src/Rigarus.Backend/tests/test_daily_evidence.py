"""Synthetic desktop daily read projection: no permission or capacity invention."""

import sqlite3
import unittest
from contextlib import closing
from unittest.mock import patch
from fastapi.testclient import TestClient
import test_daily_calendars as daily_fixtures
from rigarus_backend.api import create_app
from rigarus_backend.daily_evidence import read_desktop, read_profile
from rigarus_backend.availability_store import AvailabilityStore
from rigarus_backend.availability import AvailabilityDraft


DAY = daily_fixtures.DAY


class EvidenceTests(unittest.TestCase):
    setUp = daily_fixtures.DailyTests.setUp
    employee = daily_fixtures.DailyTests.employee
    legacy = daily_fixtures.DailyTests.legacy
    read = daily_fixtures.DailyTests.read
    save = daily_fixtures.DailyTests.save
    digest = daily_fixtures.DailyTests.digest

    def test_employee_month_is_dense_unknown_readonly_and_week_contract_unchanged(self):
        employee = self.employee()
        client = TestClient(create_app(self.database))
        before = self.digest()
        for start, end, count in (
            ("2028-02-01", "2028-02-29", 29),
            ("2026-12-01", "2026-12-31", 31),
        ):
            response = client.get(
                f"/daily-calendars/desktop-month/Employee/{employee}",
                params=dict(start_date=start, end_date=end),
            )
            self.assertEqual(response.status_code, 200, response.text)
            value = response.json()
            self.assertEqual(len(value["entries"]), count)
            self.assertEqual(value["entries"][0]["local_date"], start)
            self.assertEqual(value["entries"][-1]["local_date"], end)
            self.assertTrue(all(e["state"] == "Unknown" for e in value["entries"]))
            self.assertFalse(value["applyable"] or value["publishable"])
        for start, end in (("2028-02-01", "2028-03-01"), ("2027-02-29", "2027-02-29")):
            self.assertEqual(
                client.get(
                    f"/daily-calendars/desktop-month/Employee/{employee}",
                    params=dict(start_date=start, end_date=end),
                ).status_code,
                422,
            )
        self.assertEqual(
            client.get(
                f"/daily-calendars/desktop/Employee/{employee}",
                params=dict(start_date="2026-12-01", end_date="2026-12-31"),
            ).status_code,
            422,
        )
        self.assertEqual(self.digest(), before)

    def desktop(self, scope="Crew", identity=None, start=DAY, end="2027-01-02"):
        return read_desktop(
            self.database, scope, identity or self.crew["id"], start, end
        )

    def test_all_scopes_empty_week_unknown_identity_and_zero_writes(self):
        employee = self.employee()
        before = self.digest()
        for scope, identity in [
            ("Crew", self.crew["id"]),
            ("Project", self.project["id"]),
            ("Employee", employee),
        ]:
            value = self.desktop(scope, identity)
            self.assertEqual(
                value["database_identity"],
                read_profile(self.database)["database_identity"],
            )
            self.assertTrue(value["readonly"])
            self.assertFalse(value["applyable"] or value["publishable"])
            self.assertEqual([e["state"] for e in value["entries"]], ["Unknown"] * 3)
            self.assertTrue(
                all(
                    e["revision"] is None and e["review_status"] == "Not recorded"
                    for e in value["entries"]
                )
            )
            self.assertNotIn("review_token", str(value))
            self.assertNotIn(str(self.database), str(value))
        self.assertEqual(self.digest(), before)

    def test_two_legacy_positives_do_not_create_daily_evidence(self):
        self.legacy(half="FullDay")
        before = self.digest()
        e = self.desktop()["entries"][0]
        self.assertEqual(
            (e["state"], e["review_status"], e["source"]),
            ("Unknown", "Needs Review", "NoDailyEvidence"),
        )
        for half in ["legacy_am", "legacy_pm"]:
            self.assertEqual(e[half]["state"], "Working")
            self.assertEqual(e[half]["revision"], 1)
        self.assertEqual(self.digest(), before)

    def test_per_date_revisions_current_stale_and_negative_retention(self):
        self.legacy(half="FullDay")
        self.save(reviewed=True, notes="Synthetic reviewed note")
        self.save(state="NotWorking", start="2027-01-01", end="2027-01-01")
        v = self.desktop()
        self.assertEqual(v["revision"], 2)
        self.assertEqual([e["revision"] for e in v["entries"]], [1, 2, None])
        self.assertEqual(v["entries"][0]["review_status"], "Current")
        self.legacy(half="PM", state="NotWorking")
        before = self.digest()
        e = self.desktop()["entries"][0]
        self.assertEqual(
            (e["state"], e["review_status"], e["known_blocked"]),
            ("NotWorking", "Stale", True),
        )
        self.assertEqual(e["recorded_state"], "Working")
        self.assertEqual(e["notes"], "Synthetic reviewed note")
        self.assertEqual(self.digest(), before)

    def test_employee_unavailable_unknown_tombstone_and_raw_halves_survive(self):
        employee = self.employee()
        legacy = AvailabilityStore(self.database)
        legacy.save(employee, AvailabilityDraft(DAY, DAY, "FullDay", "Available"), 0)
        self.save("Unavailable", "Employee", employee, reviewed=True)
        e = self.desktop("Employee", employee)["entries"][0]
        self.assertEqual((e["state"], e["review_status"]), ("Unavailable", "Current"))
        self.assertEqual(e["legacy_am"]["state"], "Available")
        self.save("Unknown", "Employee", employee, reviewed=True)
        before = self.digest()
        e = self.desktop("Employee", employee)["entries"][0]
        self.assertEqual(e["recorded_state"], "Unknown")
        self.assertEqual(e["state"], "Unknown")
        self.assertEqual(e["source"], "DailyEvidence")
        self.assertEqual(e["revision"], 2)
        self.assertEqual(self.digest(), before)

    def test_leap_dates_bounds_missing_and_closed_write_gate(self):
        self.assertEqual(
            len(self.desktop(start="2028-02-27", end="2028-03-04")["entries"]), 7
        )
        client = TestClient(create_app(self.database))
        before = self.digest()
        for scope, identity, start, end in [
            ("WorkItem", 1, DAY, DAY),
            ("Crew", 0, DAY, DAY),
            ("Crew", self.crew["id"], "2027-02-29", DAY),
            ("Crew", self.crew["id"], DAY, "2027-01-07"),
        ]:
            self.assertEqual(
                client.get(
                    f"/daily-calendars/desktop/{scope}/{identity}",
                    params={"start_date": start, "end_date": end},
                ).status_code,
                422,
            )
        self.assertEqual(
            client.get(
                "/daily-calendars/desktop/Crew/99999",
                params={"start_date": DAY, "end_date": DAY},
            ).status_code,
            404,
        )
        self.assertEqual(
            client.put(
                f"/daily-calendars/Crew/{self.crew['id']}",
                json=dict(
                    start_date=DAY,
                    end_date=DAY,
                    state="Working",
                    confirmed_by_operator=True,
                    expected_revision=0,
                    expected_review_token="0" * 64,
                ),
            ).status_code,
            409,
        )
        self.assertEqual(self.digest(), before)

    def test_query_only_pinned_sources_corruption_and_storage_failure(self):
        import rigarus_backend.daily_evidence as module

        real = module.snapshot

        def observed(c, *args):
            self.assertTrue(c.in_transaction)
            self.assertEqual(c.execute("PRAGMA query_only").fetchone()[0], 1)
            return real(c, *args)

        with patch.object(module, "snapshot", side_effect=observed):
            self.desktop()
        client = TestClient(create_app(self.database))
        url = f"/daily-calendars/desktop/Crew/{self.crew['id']}"
        params = dict(start_date=DAY, end_date=DAY)
        with patch.object(
            module, "snapshot", side_effect=sqlite3.OperationalError("synthetic busy")
        ):
            r = client.get(url, params=params)
            self.assertEqual(r.status_code, 503)
            self.assertNotIn("synthetic busy", r.text)
        self.save()
        with closing(sqlite3.connect(self.database)) as c, c:
            c.execute(
                "UPDATE DailyCalendarCells SET LegacyFingerprint=? WHERE LocalDate=?",
                ("0" * 64, DAY),
            )
        self.assertEqual(self.desktop()["entries"][0]["review_status"], "Stale")

    def test_full_response_budget_rejects_without_partial_data(self):
        with patch("rigarus_backend.daily_evidence.LIMIT", 100):
            from rigarus_backend.daily_calendar_store import DailySourceError

            with self.assertRaises(DailySourceError):
                self.desktop()
