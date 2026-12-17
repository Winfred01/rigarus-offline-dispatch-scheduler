"""Isolated candidate-schema tests. Never open an application profile."""

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path

from rigarus_backend.employee_aggregate_store import (
    read_employee,
    resolve_save,
    save_employee,
)

PROFILE = "11111111-1111-4111-8111-111111111111"
FIRST = "22222222-2222-4222-8222-222222222222"
SECOND = "33333333-3333-4333-8333-333333333333"

# Deliberately small test fixture, not a registered migration or schema descriptor.
SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE Crews (Id INTEGER PRIMARY KEY, Name TEXT NOT NULL);
CREATE TABLE Employees (
    Id INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT NOT NULL,
    HomeCrewId INTEGER REFERENCES Crews(Id), SkillLevel INTEGER NOT NULL,
    ForemanEligible INTEGER NOT NULL, Active INTEGER NOT NULL,
    DriverStatus TEXT NOT NULL DEFAULT 'Unverified'
);
CREATE TABLE EmployeeProfiles (
    EmployeeId INTEGER PRIMARY KEY REFERENCES Employees(Id), Number TEXT,
    NumberKey TEXT UNIQUE, Revision INTEGER NOT NULL CHECK(Revision > 0),
    NormalizerVersion TEXT NOT NULL
);
CREATE TABLE SkillTags (
    Id INTEGER PRIMARY KEY AUTOINCREMENT, Name TEXT NOT NULL, NameKey TEXT UNIQUE NOT NULL,
    Revision INTEGER NOT NULL, Active INTEGER NOT NULL, NormalizerVersion TEXT NOT NULL
);
CREATE TABLE EmployeeSkills (
    EmployeeId INTEGER NOT NULL REFERENCES Employees(Id),
    SkillTagId INTEGER NOT NULL REFERENCES SkillTags(Id), PRIMARY KEY(EmployeeId, SkillTagId)
);
CREATE TABLE EmployeeAudit (
    EmployeeId INTEGER NOT NULL REFERENCES Employees(Id), Revision INTEGER NOT NULL,
    RequestId TEXT NOT NULL UNIQUE, EventKind TEXT NOT NULL, BeforeJson TEXT, AfterJson TEXT NOT NULL,
    NormalizerVersion TEXT NOT NULL, PRIMARY KEY(EmployeeId, Revision)
);
CREATE TABLE SkillTagAudit (
    SkillTagId INTEGER NOT NULL REFERENCES SkillTags(Id), Revision INTEGER NOT NULL,
    RequestId TEXT NOT NULL, EventKind TEXT NOT NULL, BeforeJson TEXT, AfterJson TEXT NOT NULL,
    NormalizerVersion TEXT NOT NULL, PRIMARY KEY(SkillTagId, Revision)
);
CREATE TABLE EmployeeSaveReceipts (
    RequestId TEXT PRIMARY KEY, ProfileId TEXT NOT NULL, Operation TEXT NOT NULL,
    DtoVersion TEXT NOT NULL, PayloadJson TEXT NOT NULL, PayloadSha TEXT NOT NULL,
    ResultJson TEXT NOT NULL, Outcome TEXT NOT NULL
);
CREATE TRIGGER receipt_no_update BEFORE UPDATE ON EmployeeSaveReceipts
BEGIN SELECT RAISE(ABORT, 'immutable'); END;
CREATE TRIGGER receipt_no_delete BEFORE DELETE ON EmployeeSaveReceipts
BEGIN SELECT RAISE(ABORT, 'immutable'); END;
CREATE TRIGGER audit_no_update BEFORE UPDATE ON EmployeeAudit
BEGIN SELECT RAISE(ABORT, 'immutable'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON EmployeeAudit
BEGIN SELECT RAISE(ABORT, 'immutable'); END;
CREATE TRIGGER tag_audit_no_update BEFORE UPDATE ON SkillTagAudit
BEGIN SELECT RAISE(ABORT, 'immutable'); END;
CREATE TRIGGER tag_audit_no_delete BEFORE DELETE ON SkillTagAudit
BEGIN SELECT RAISE(ABORT, 'immutable'); END;
"""


def request(request_id=FIRST):
    return {
        "version": "employee-save-proposal-v1",
        "operation": "EmployeeSave",
        "profile_id": PROFILE,
        "request_id": request_id,
        "payload": {
            "action": "Create",
            "name": "Synthetic Person",
            "home_crew_id": None,
            "skill_level": 2,
            "foreman_eligible": False,
            "active": True,
            "employee_number": "0007",
            "tag_ids": [],
            "new_tags": [{"name": "Tower", "confirmed": True}],
        },
    }


class EmployeeAggregateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "synthetic.sqlite"
        with closing(self.connect()) as db:
            db.executescript(SCHEMA)

    def connect(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def counts(self, db):
        tables = (
            "Employees",
            "EmployeeProfiles",
            "SkillTags",
            "EmployeeSkills",
            "EmployeeAudit",
            "SkillTagAudit",
            "EmployeeSaveReceipts",
        )
        return tuple(
            db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in tables
        )

    def test_create_reopen_and_exact_replay(self):
        original = request()
        with closing(self.connect()) as db:
            result = save_employee(db, PROFILE, original)
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 1, 1, 1))
        with closing(self.connect()) as db:
            self.assertEqual(resolve_save(db, PROFILE, original), result)
            current = read_employee(db, PROFILE, result["employee_id"])
            self.assertEqual(current["snapshot"], result["snapshot"])
            self.assertEqual(current["snapshot"]["skills"][0]["name"], "Tower")
            self.assertEqual(save_employee(db, PROFILE, original), result)
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 1, 1, 1))
            self.assertIsNone(
                db.execute("SELECT HomeCrewId FROM Employees").fetchone()[0]
            )
            self.assertEqual(result["snapshot"]["employee_number"], "0007")

    def test_edit_reuses_tag_and_preserves_original_receipt(self):
        original = request()
        with closing(self.connect()) as db:
            first = save_employee(db, PROFILE, original)
            tag_id = first["snapshot"]["skills"][0]["id"]
            edit = request(SECOND)
            edit["payload"].update(
                action="Edit",
                employee_id=first["employee_id"],
                expected_revision=1,
                name="Updated Synthetic",
                tag_ids=[tag_id],
                new_tags=[],
            )
            second = save_employee(db, PROFILE, edit)
            self.assertEqual(second["revision"], 2)
            self.assertEqual(resolve_save(db, PROFILE, original), first)
            self.assertEqual(
                read_employee(db, PROFILE, first["employee_id"])["revision"], 2
            )
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 2, 1, 2))

    def test_conflicting_reuse_and_duplicate_number_do_not_write(self):
        with closing(self.connect()) as db:
            save_employee(db, PROFILE, request())
            changed = request()
            changed["payload"]["name"] = "Changed"
            with self.assertRaises(ValueError):
                save_employee(db, PROFILE, changed)
            duplicate = request(SECOND)
            duplicate["payload"]["employee_number"] = "0007"
            with self.assertRaises(ValueError):
                save_employee(db, PROFILE, duplicate)
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 1, 1, 1))

    def test_stale_edit_and_wrong_profile_refuse(self):
        with closing(self.connect()) as db:
            first = save_employee(db, PROFILE, request())
            stale = request(SECOND)
            stale["payload"].update(
                action="Edit",
                employee_id=first["employee_id"],
                expected_revision=2,
                new_tags=[],
            )
            with self.assertRaises(ValueError):
                save_employee(db, PROFILE, stale)
            with self.assertRaises(ValueError):
                save_employee(db, SECOND, request())
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 1, 1, 1))

    def test_receipt_failure_rolls_back_every_write(self):
        with closing(self.connect()) as db:
            db.execute(
                "CREATE TRIGGER fail_receipt BEFORE INSERT ON EmployeeSaveReceipts "
                "BEGIN SELECT RAISE(ABORT, 'synthetic failure'); END"
            )
            with self.assertRaises(sqlite3.IntegrityError):
                save_employee(db, PROFILE, request())
            self.assertEqual(self.counts(db), (0, 0, 0, 0, 0, 0, 0))
            self.assertFalse(db.in_transaction)

    def test_invalid_inputs_and_unconfirmed_tags_refuse(self):
        with closing(self.connect()) as db:
            for change in (
                {"name": "\ud800"},
                {"tag_ids": [True]},
                {"new_tags": [{"name": "Tower", "confirmed": False}]},
                {"home_crew_id": 999},
                {"extra": "unexpected"},
            ):
                with self.subTest(change=ascii(change)):
                    invalid = deepcopy(request())
                    invalid["payload"].update(change)
                    with self.assertRaises(ValueError):
                        save_employee(db, PROFILE, invalid)
            self.assertEqual(self.counts(db), (0, 0, 0, 0, 0, 0, 0))

    def test_missing_receipt_is_unknown_and_foreign_keys_required(self):
        with closing(self.connect()) as db:
            self.assertIsNone(resolve_save(db, PROFILE, request()))
            db.execute("PRAGMA foreign_keys = OFF")
            with self.assertRaises(ValueError):
                save_employee(db, PROFILE, request())
            self.assertEqual(self.counts(db), (0, 0, 0, 0, 0, 0, 0))

    def test_existing_normalized_tag_is_reused(self):
        with closing(self.connect()) as db:
            first = save_employee(db, PROFILE, request())
            another = request(SECOND)
            another["payload"].update(
                employee_number="0008",
                new_tags=[{"name": " tower ", "confirmed": True}],
            )
            second = save_employee(db, PROFILE, another)
            self.assertEqual(first["snapshot"]["skills"], second["snapshot"]["skills"])
            self.assertEqual(self.counts(db), (2, 2, 1, 2, 2, 1, 2))

    def test_link_unlink_and_remove_skills_preserve_history(self):
        with closing(self.connect()) as db:
            db.execute("INSERT INTO Crews (Id, Name) VALUES (1, 'Synthetic Crew')")
            first = save_employee(db, PROFILE, request())
            edit = request(SECOND)
            edit["payload"].update(
                action="Edit",
                employee_id=first["employee_id"],
                expected_revision=1,
                home_crew_id=1,
                new_tags=[],
            )
            second = save_employee(db, PROFILE, edit)
            self.assertEqual(second["snapshot"]["home_crew_id"], 1)
            unlink = request("44444444-4444-4444-8444-444444444444")
            unlink["payload"].update(
                action="Edit",
                employee_id=first["employee_id"],
                expected_revision=2,
                home_crew_id=None,
                new_tags=[],
            )
            third = save_employee(db, PROFILE, unlink)
            self.assertIsNone(third["snapshot"]["home_crew_id"])
            self.assertEqual(third["snapshot"]["skills"], [])
            self.assertEqual(resolve_save(db, PROFILE, request()), first)
            self.assertEqual(self.counts(db), (1, 1, 1, 0, 3, 1, 3))

    def test_edit_failure_preserves_prior_revision_and_receipt(self):
        with closing(self.connect()) as db:
            first = save_employee(db, PROFILE, request())
            db.execute(
                "CREATE TRIGGER fail_audit BEFORE INSERT ON EmployeeAudit "
                "BEGIN SELECT RAISE(ABORT, 'synthetic failure'); END"
            )
            edit = request(SECOND)
            edit["payload"].update(
                action="Edit",
                employee_id=first["employee_id"],
                expected_revision=1,
                name="Not committed",
                new_tags=[{"name": "New", "confirmed": True}],
            )
            with self.assertRaises(sqlite3.IntegrityError):
                save_employee(db, PROFILE, edit)
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 1, 1, 1))
            self.assertEqual(
                db.execute("SELECT Revision FROM EmployeeProfiles").fetchone()[0], 1
            )
            self.assertEqual(resolve_save(db, PROFILE, request()), first)
            self.assertIsNone(resolve_save(db, PROFILE, edit))

    def test_receipt_requires_matching_audit_and_is_immutable(self):
        with closing(self.connect()) as db:
            save_employee(db, PROFILE, request())
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE EmployeeSaveReceipts SET Outcome = 'Rejected'")
            # Simulate damaged evidence in this disposable fixture only.
            db.execute("DROP TRIGGER audit_no_delete")
            db.execute("DELETE FROM EmployeeAudit")
            with self.assertRaises(ValueError):
                resolve_save(db, PROFILE, request())
            with self.assertRaises(ValueError):
                save_employee(db, PROFILE, request())
            self.assertEqual(self.counts(db), (1, 1, 1, 1, 0, 1, 1))

    def test_schema_without_candidate_tables_never_writes(self):
        with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("CREATE TABLE Employees (Id INTEGER PRIMARY KEY, Name TEXT)")
            with self.assertRaises(sqlite3.OperationalError):
                save_employee(db, PROFILE, request())
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 0
            )
            self.assertFalse(db.in_transaction)

    def test_corrupt_matching_receipt_and_audit_still_refuse(self):
        with closing(self.connect()) as db:
            save_employee(db, PROFILE, request())
            result = json.loads(
                db.execute("SELECT ResultJson FROM EmployeeSaveReceipts").fetchone()[0]
            )
            wrong_name = deepcopy(result)
            wrong_name["snapshot"]["name"] = "Different Synthetic Person"
            result["snapshot"]["skills"][0]["id"] = True

            def encode(value):
                return json.dumps(
                    value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
                )

            db.execute("DROP TRIGGER receipt_no_update")
            db.execute("DROP TRIGGER audit_no_update")
            for damaged in (result, wrong_name):
                db.execute(
                    "UPDATE EmployeeSaveReceipts SET ResultJson = ?", (encode(damaged),)
                )
                db.execute(
                    "UPDATE EmployeeAudit SET AfterJson = ?",
                    (encode(damaged["snapshot"]),),
                )
                with self.assertRaises(ValueError):
                    resolve_save(db, PROFILE, request())
                with self.assertRaises(ValueError):
                    save_employee(db, PROFILE, request())


if __name__ == "__main__":
    unittest.main()
