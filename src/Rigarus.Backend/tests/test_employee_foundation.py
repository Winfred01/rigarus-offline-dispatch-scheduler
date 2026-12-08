"""Pure foundation rules + isolated existing-schema21 read-only API checks.

No nullable migration, descriptor, Pipe, Worker or customer database.
"""

from contextlib import closing
from dataclasses import replace
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from rigarus_backend.api import create_app
from rigarus_backend.employee_foundation import (
    SkillPreset,
    SkillTag,
    apply_preset,
    employee_number,
    prepare_skills,
    search_skills,
    skill_name,
)
from rigarus_backend.roster import EmployeeDraft
from rigarus_backend.roster_store import EmployeeStore, read_employee


class FoundationRules(unittest.TestCase):
    def test_number_preserves_leading_zeros_and_internal_spaces(self):
        self.assertEqual(employee_number("  0001  A  "), ("0001  A", "0001  a"))
        self.assertNotEqual(employee_number("0001")[1], employee_number("1")[1])

    def test_number_optional_and_casefold_unicode(self):
        for value in (None, "", "   "):
            self.assertEqual(employee_number(value), (None, None))
        self.assertEqual(employee_number("Straße")[1], employee_number("STRASSE")[1])

    def test_tag_nfc_unicode_spaces_and_casefold(self):
        self.assertEqual(
            skill_name("  Tower\u00a0  Installation  "),
            ("Tower Installation", "tower installation"),
        )
        self.assertEqual(skill_name("Cafe\u0301")[1], skill_name("CAFÉ")[1])
        self.assertEqual(skill_name("Straße")[1], skill_name("STRASSE")[1])

    def test_no_translation_or_nfkc_synonym_merge(self):
        self.assertNotEqual(skill_name("塔工")[1], skill_name("Tower")[1])
        self.assertNotEqual(skill_name("Ａ")[1], skill_name("A")[1])

    def test_invalid_names_numbers_controls_bidi_and_limits(self):
        for name in ("", " ", "x" * 65, "A|B", "A\nB", "A\u202eB"):
            with self.subTest(name=repr(name)), self.assertRaises(ValueError):
                skill_name(name)
        for value in ("x" * 65, "\t", "A\u2066B"):
            with self.subTest(number=repr(value)), self.assertRaises(ValueError):
                employee_number(value)

    def test_existing_normalized_tag_reused(self):
        result = prepare_skills((), (" TOWER ",), (SkillTag(7, "Tower"),))
        self.assertEqual(result["tag_ids"], [7])
        self.assertEqual(result["new_tags"], [])

    def test_new_tag_requires_explicit_selection_and_has_no_qualification(self):
        result = prepare_skills((), ("Driver", "塔工"), ())
        self.assertEqual([t["name"] for t in result["new_tags"]], ["Driver", "塔工"])
        self.assertNotIn("driver_status", result)
        self.assertNotIn("foreman_eligible", result)

    def test_duplicate_normalized_new_names_refused(self):
        with self.assertRaisesRegex(ValueError, "same skill"):
            prepare_skills((), ("Tower", " TOWER "), ())

    def test_unknown_inactive_and_duplicate_ids_refused(self):
        for ids in ((2,), (3,), (1, 1), (True,)):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                prepare_skills(
                    ids, (), (SkillTag(1, "Tower"), SkillTag(2, "Old", False))
                )

    def test_inactive_name_cannot_create_duplicate(self):
        with self.assertRaisesRegex(ValueError, "inactive"):
            prepare_skills((), ("OLD",), (SkillTag(2, "Old", False),))

    def test_catalogue_normalized_collision_refused(self):
        with self.assertRaisesRegex(ValueError, "catalogue"):
            prepare_skills((), (), (SkillTag(1, "Tower"), SkillTag(2, "TOWER")))

    def test_skill_limit(self):
        with self.assertRaises(ValueError):
            prepare_skills((), tuple(f"Skill {i}" for i in range(51)), ())

    def test_preset_copies_union_preserving_manual_selection(self):
        tags = (SkillTag(1, "Tower"), SkillTag(2, "Civil"), SkillTag(3, "Other"))
        preset = SkillPreset(1, "Tower team", 1, (1, 2))
        selected = apply_preset((3, 1), preset, tags)
        self.assertEqual(selected, (3, 1, 2))
        newer = replace(preset, revision=2, tag_ids=(2,))
        self.assertEqual(selected, (3, 1, 2))
        self.assertEqual(apply_preset((), newer, tags), (2,))

    def test_preset_invalid_member_and_revision_refuse(self):
        for preset in (SkillPreset(1, "X", 1, (9,)), SkillPreset(1, "X", 0, (1,))):
            with self.assertRaises(ValueError):
                apply_preset((), preset, (SkillTag(1, "Tower"),))

    def test_search_casefold_and_limit(self):
        self.assertEqual(search_skills("STRASSE", (SkillTag(1, "Straße"),))[0].id, 1)
        self.assertEqual(search_skills("", (SkillTag(1, "Old", False),)), ())
        self.assertEqual(
            len(
                search_skills("", tuple(SkillTag(i + 1, f"Tag{i}") for i in range(110)))
            ),
            100,
        )

    def test_nullable_domain_no_fake_crew(self):
        self.assertIsNone(EmployeeDraft("Synthetic", None, 2).home_crew_id)
        for crew in (0, -1, True):
            with self.assertRaises(ValueError):
                EmployeeDraft("Synthetic", crew, 2)
        employee = read_employee((1, "Synthetic", None, 2, False, True, "Unverified"))
        self.assertIsNone(employee.home_crew_id)

    def test_null_save_refused_before_any_database_connection(self):
        with patch("rigarus_backend.roster_store.connect") as connect:
            with self.assertRaisesRegex(ValueError, "storage upgrade"):
                EmployeeStore(Path("unused-synthetic.db")).save(
                    EmployeeDraft("Synthetic", None, 1)
                )
            connect.assert_not_called()


class FoundationApi(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "synthetic.db"
        self.client = TestClient(create_app(self.path))
        self.client.__enter__()  # Existing schema21 initialization only, before baseline.
        self.addCleanup(self.client.__exit__, None, None, None)
        self.draft = {
            "name": "Synthetic Employee",
            "home_crew_id": None,
            "skill_level": 2,
        }

    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(
                connection.execute("PRAGMA integrity_check").fetchone()[0], "ok"
            )
            self.assertEqual(
                connection.execute("PRAGMA foreign_key_check").fetchall(), []
            )
            return tuple(connection.iterdump())

    def test_zero_crew_preview_is_valid_but_not_a_save(self):
        before = self.snapshot()
        response = self.client.post("/employees/foundation/preview", json=self.draft)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertFalse(response.json()["legacy_save_allowed"])
        self.assertFalse(response.json()["saved"])
        self.assertTrue(response.json()["readonly"])
        self.assertEqual(self.client.get("/crews").json(), [])
        self.assertEqual(before, self.snapshot())

    def test_new_tag_number_preview_uses_real_backend_policy_no_writes(self):
        before = self.snapshot()
        response = self.client.post(
            "/employees/foundation/preview",
            json={
                **self.draft,
                "employee_number": "0007",
                "new_tag_names": [" 塔工 ", "Cafe\u0301"],
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["employee_number"], "0007")
        self.assertEqual(response.json()["skills"]["new_tags"][1]["name"], "Café")
        self.assertFalse(response.json()["legacy_save_allowed"])
        self.assertEqual(before, self.snapshot())

    def test_capabilities_never_report_fake_catalogue_or_permissions(self):
        before = self.snapshot()
        result = self.client.get("/employees/foundation").json()
        self.assertEqual(result["status"], "UpgradeRequired")
        for key in (
            "nullable_home_crew",
            "skill_tags",
            "skill_presets",
            "migration_allowed",
            "preparation_allowed",
            "verified_quiescent",
        ):
            self.assertIs(result[key], False)
        self.assertEqual(result["tags"], [])
        self.assertEqual(result["presets"], [])
        self.assertEqual(before, self.snapshot())

    def test_legacy_save_cannot_ignore_number_or_skills(self):
        before = self.snapshot()
        for changes in (
            {"employee_number": "0007"},
            {"tag_ids": [1]},
            {"new_tag_names": ["Tower"]},
        ):
            response = self.client.post("/employees", json={**self.draft, **changes})
            self.assertEqual(response.status_code, 422)
        self.assertEqual(before, self.snapshot())

    def test_unassigned_save_explicitly_blocked_without_crew_or_history_changes(self):
        before = self.snapshot()
        response = self.client.post("/employees", json=self.draft)
        self.assertEqual(response.status_code, 422)
        self.assertIn("storage upgrade", response.text)
        self.assertEqual(before, self.snapshot())

    def test_existing_scalar_save_edit_search_and_reopen_are_real(self):
        crew = self.client.post(
            "/crews", json={"name": "Synthetic Civil", "type": "Civil"}
        ).json()
        value = {**self.draft, "home_crew_id": crew["id"]}
        preview = self.client.post("/employees/foundation/preview", json=value).json()
        self.assertTrue(preview["legacy_save_allowed"])
        created = self.client.post("/employees", json=value)
        self.assertEqual(created.status_code, 201, created.text)
        row = created.json()
        self.assertEqual(row["driver_status"], "Unverified")
        edited = self.client.put(
            f"/employees/{row['id']}", json={**value, "name": "Synthetic Renamed"}
        )
        self.assertEqual(edited.status_code, 200)
        with closing(sqlite3.connect(self.path)) as reopened:
            self.assertEqual(
                reopened.execute(
                    "SELECT Id, Name, HomeCrewId FROM Employees"
                ).fetchall(),
                [(row["id"], "Synthetic Renamed", crew["id"])],
            )
        self.assertEqual(len(self.client.get("/employees?term=Renamed").json()), 1)

    def test_duplicate_name_is_review_only_not_merged(self):
        crew = self.client.post(
            "/crews", json={"name": "Synthetic Civil", "type": "Civil"}
        ).json()
        value = {**self.draft, "home_crew_id": crew["id"]}
        row = self.client.post("/employees", json=value).json()
        before = self.snapshot()
        result = self.client.post("/employees/foundation/preview", json=value).json()
        self.assertEqual(
            result["possible_duplicates"], [{"id": row["id"], "name": row["name"]}]
        )
        own = self.client.post(
            "/employees/foundation/preview", json={**value, "employee_id": row["id"]}
        ).json()
        self.assertEqual(own["possible_duplicates"], [])
        self.assertEqual(before, self.snapshot())

    def test_invalid_ids_duplicate_names_unknown_fields_rejected(self):
        before = self.snapshot()
        for changes in (
            {"home_crew_id": 0},
            {"home_crew_id": True},
            {"tag_ids": [True]},
            {"tag_ids": [1]},
            {"new_tag_names": ["Tower", "TOWER"]},
            {"sql": "arbitrary"},
        ):
            result = self.client.post(
                "/employees/foundation/preview", json={**self.draft, **changes}
            )
            self.assertEqual(result.status_code, 422, result.text)
        self.assertEqual(before, self.snapshot())

    def test_source_failure_is_not_empty_success(self):
        with patch(
            "rigarus_backend.roster_api.connect",
            side_effect=sqlite3.OperationalError("synthetic read failure"),
        ):
            self.assertEqual(self.client.get("/employees/foundation").status_code, 503)
            self.assertEqual(
                self.client.post(
                    "/employees/foundation/preview", json=self.draft
                ).status_code,
                503,
            )
