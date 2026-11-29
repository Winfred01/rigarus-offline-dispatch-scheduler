import json
import sqlite3
import unittest
from contextlib import closing
from unittest.mock import patch

import test_schedule_workbench as fixtures
from rigarus_backend.schedule_search import search_schedules
from rigarus_backend.day_draft_store import DayDraftStore
from rigarus_backend.day_drafts import DayDraft


class SearchTests(unittest.TestCase):
    setUp = fixtures.WorkbenchTests.setUp
    daily = fixtures.WorkbenchTests.daily
    employee = fixtures.WorkbenchTests.employee
    calendar = fixtures.WorkbenchTests.calendar
    visit = fixtures.WorkbenchTests.visit

    def snapshot(self):
        with closing(sqlite3.connect(self.database)) as c:
            return list(c.iterdump())

    def test_mixed_equal_ids_source_metadata_and_zero_writes(self):
        before = self.snapshot()
        value = search_schedules(self.database)
        self.assertEqual(
            [(r["record_kind"], r["id"], r["slot"]) for r in value["records"]],
            [("FullDayDraft", 1, None), ("LegacyHalfDay", 1, "PM")],
        )
        self.assertEqual(value["records"][0]["notes"], "Synthetic daily note")
        self.assertEqual(value["records"][1]["crew_id"], self.c2.id)
        self.assertFalse(
            value["has_more"] or value["applyable"] or value["publishable"]
        )
        self.assertEqual(value["validation_status"], "Pending")
        self.assertNotIn(str(self.database), json.dumps(value))
        self.assertEqual(self.snapshot(), before)

    def test_unicode_literal_notes_casefold_and_namespaced_queries(self):
        updated = DayDraftStore(self.database).save(
            DayDraft(
                self.work.id,
                self.c1.id,
                "2026-11-23",
                "Synthetic Straße 日历 100% _quote '",
            ),
            self.day["id"],
            self.day["revision"],
        )
        before = self.snapshot()
        for term in ("STRASSE", "日历", "100%", "_quote", "'", "FullDayDraft #1"):
            r = search_schedules(self.database, term)["records"]
            self.assertEqual(len(r), 1, term)
            self.assertEqual(r[0]["revision"], updated["revision"])
        self.assertEqual(
            search_schedules(self.database, "LegacyHalfDay #1")["records"][0]["slot"],
            "PM",
        )
        self.assertEqual(self.snapshot(), before)

    def test_cancelled_retains_history_and_not_in_active_search(self):
        DayDraftStore(self.database).cancel(self.day["id"], self.day["revision"])
        before = self.snapshot()
        self.assertEqual(
            search_schedules(self.database, "FullDayDraft #1")["records"], []
        )
        self.assertEqual(len(search_schedules(self.database)["records"]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_no_matches_limits_and_literal_query_are_not_fake_complete(self):
        self.assertEqual(
            search_schedules(self.database, "not-a-synthetic-match")["records"], []
        )
        with patch("rigarus_backend.schedule_search.MAX_RESULTS", 1):
            value = search_schedules(self.database)
            self.assertEqual(len(value["records"]), 1)
            self.assertTrue(value["has_more"])
        for term in ("x" * 161, "\0", 1):
            with self.assertRaises(ValueError):
                search_schedules(self.database, term)

    def test_api_readonly_bad_query_busy_and_size_failure(self):
        before = self.snapshot()
        self.assertEqual(
            self.client.get("/schedule-search", params={"term": "x" * 161}).status_code,
            422,
        )
        self.assertEqual(self.client.get("/schedule-search").status_code, 200)
        self.assertEqual(self.client.post("/schedule-search").status_code, 405)
        with patch(
            "rigarus_backend.schedule_search.connect",
            side_effect=sqlite3.OperationalError("busy"),
        ):
            self.assertEqual(self.client.get("/schedule-search").status_code, 503)
        with patch("rigarus_backend.schedule_search.LIMIT", 1):
            self.assertEqual(self.client.get("/schedule-search").status_code, 503)
        self.assertEqual(self.snapshot(), before)
        with closing(sqlite3.connect(self.database)) as c:
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_missing_source_and_profile_fail_closed(self):
        with patch(
            "rigarus_backend.schedule_search.UUID",
            side_effect=ValueError("invalid identity"),
        ):
            self.assertEqual(self.client.get("/schedule-search").status_code, 503)
        with patch(
            "rigarus_backend.schedule_search._read_schema",
            side_effect=sqlite3.OperationalError("missing table"),
        ):
            self.assertEqual(self.client.get("/schedule-search").status_code, 503)

    def test_query_echo_order_and_reopen_are_deterministic(self):
        first = search_schedules(self.database, "  Synthetic  ")
        self.assertEqual(first["term"], "Synthetic")
        self.assertEqual(first, search_schedules(self.database, "Synthetic"))


if __name__ == "__main__":
    unittest.main()
