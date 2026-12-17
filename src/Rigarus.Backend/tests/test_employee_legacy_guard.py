"""Legacy-writer guard experiments on disposable synthetic SQLite only."""

import importlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from rigarus_backend.employee_aggregate_store import save_employee
from rigarus_backend.roster import EmployeeDraft
from rigarus_backend.roster_store import EmployeeStore
from test_employee_schema_candidate import PARENTS, PROFILE, install_candidate, request


def guard_module():
    return importlib.import_module("rigarus_backend.employee_legacy_guard")


class EmployeeLegacyGuardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "data" / "rigarus.db"
        self.path.parent.mkdir()
        with closing(self.connect()) as db:
            db.executescript(PARENTS)
            install_candidate(db)
            db.execute("INSERT INTO Crews (Id, Name) VALUES (1, 'Synthetic Crew')")

    def connect(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA recursive_triggers=OFF")
        return db

    def install_guard(self):
        guard = guard_module()
        with closing(self.connect()) as db:
            for statement in guard.GUARD_DDL:
                db.execute(statement)
        return guard

    def original(self):
        value = request()
        value["payload"]["home_crew_id"] = 1
        return value

    def test_legacy_scalar_bypass_on_unguarded_candidate(self):
        legacy = EmployeeStore(self.path)
        first = legacy.save(EmployeeDraft("Synthetic Legacy", 1, 2))
        legacy.save(EmployeeDraft("Changed Legacy", 1, 2), first.id)
        with closing(self.connect()) as db:
            self.assertEqual(
                db.execute("SELECT Name FROM Employees").fetchone()[0], "Changed Legacy"
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeProfiles").fetchone()[0], 0
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeAudit").fetchone()[0], 0
            )
            with self.assertRaises(ValueError):
                save_employee(db, PROFILE, self.original())

    def test_guard_refuses_legacy_create_and_edit_but_allows_aggregate(self):
        guard = self.install_guard()
        legacy = EmployeeStore(self.path)
        with self.assertRaises(sqlite3.DatabaseError):
            legacy.save(EmployeeDraft("Synthetic Legacy", 1, 2))
        with closing(self.connect()) as db:
            saved = guard.save_guarded(db, PROFILE, self.original())
            with self.assertRaises(sqlite3.DatabaseError):
                db.execute(
                    "UPDATE Employees SET Name='Bypass' WHERE Id=?",
                    (saved["employee_id"],),
                )
        with self.assertRaises(sqlite3.DatabaseError):
            legacy.save(EmployeeDraft("Changed Legacy", 1, 2), saved["employee_id"])
        with closing(self.connect()) as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 1
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeAudit").fetchone()[0], 1
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeSaveReceipts").fetchone()[0], 1
            )

    def test_guard_is_checked_inside_transaction_and_drift_refuses(self):
        guard = self.install_guard()
        original_check = guard._check_guard

        def check(db):
            self.assertTrue(db.in_transaction)
            original_check(db)

        with (
            closing(self.connect()) as db,
            patch.object(guard, "_check_guard", side_effect=check),
        ):
            guard.save_guarded(db, PROFILE, self.original())
        with closing(self.connect()) as db:
            db.execute("DROP TRIGGER EmployeeCandidate_NoUpdate")
            db.execute(
                "CREATE TRIGGER EmployeeCandidate_NoUpdate BEFORE UPDATE ON Employees BEGIN SELECT 1; END"
            )
        with closing(self.connect()) as db, self.assertRaises(ValueError):
            guard.save_guarded(db, PROFILE, self.original())
        with closing(self.connect()) as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeSaveReceipts").fetchone()[0], 1
            )

    def test_missing_guard_refuses_before_any_aggregate_write(self):
        guard = guard_module()
        with closing(self.connect()) as db:
            with self.assertRaises(ValueError):
                guard.save_guarded(db, PROFILE, self.original())
            self.assertFalse(db.in_transaction)
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 0
            )

    def test_failed_save_disables_callback_and_rolls_back(self):
        guard = self.install_guard()
        with closing(self.connect()) as db:
            db.execute(
                "CREATE TRIGGER fail_receipt BEFORE INSERT ON EmployeeSaveReceipts BEGIN SELECT RAISE(ABORT,'synthetic failure'); END"
            )
            with self.assertRaises(sqlite3.DatabaseError):
                guard.save_guarded(db, PROFILE, self.original())
            with self.assertRaises(sqlite3.DatabaseError):
                db.execute(
                    "INSERT INTO Employees (Name,HomeCrewId,SkillLevel,ForemanEligible,Active) VALUES ('Bypass',1,2,0,1)"
                )
            self.assertFalse(db.in_transaction)
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 0
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeAudit").fetchone()[0], 0
            )

    def test_delete_and_replace_remain_forbidden(self):
        guard = self.install_guard()
        with closing(self.connect()) as db:
            saved = guard.save_guarded(db, PROFILE, self.original())
            with self.assertRaises(sqlite3.DatabaseError):
                db.execute("DELETE FROM Employees WHERE Id=?", (saved["employee_id"],))
        with closing(self.connect()) as db:
            # Even a cooperating callback cannot permit replacement of an existing ID.
            db.create_function(guard.FUNCTION, 0, lambda: 1)
            with self.assertRaises(sqlite3.DatabaseError):
                db.execute(
                    "INSERT OR REPLACE INTO Employees SELECT * FROM Employees WHERE Id=?",
                    (saved["employee_id"],),
                )

    def test_existing_function_and_stricter_schema_policy_fail_closed(self):
        guard = self.install_guard()
        with closing(self.connect()) as db:
            db.create_function(guard.FUNCTION, 0, lambda: 1)
            with self.assertRaises(ValueError):
                guard.save_guarded(db, PROFILE, self.original())
        with closing(self.connect()) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            with self.assertRaises(sqlite3.DatabaseError):
                guard.save_guarded(db, PROFILE, self.original())
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 0
            )

    def test_guarded_edit_and_replay_preserve_history(self):
        guard = self.install_guard()
        with closing(self.connect()) as db:
            first = guard.save_guarded(db, PROFILE, self.original())
        edit = self.original()
        edit["request_id"] = "33333333-3333-4333-8333-333333333333"
        edit["payload"].update(
            action="Edit",
            employee_id=first["employee_id"],
            expected_revision=1,
            name="Changed Synthetic",
            tag_ids=[first["snapshot"]["skills"][0]["id"]],
            new_tags=[],
        )
        with closing(self.connect()) as db:
            with self.assertRaises(sqlite3.DatabaseError):
                save_employee(db, PROFILE, edit)
            self.assertEqual(
                db.execute("SELECT Revision FROM EmployeeProfiles").fetchone()[0], 1
            )
        with closing(self.connect()) as db:
            second = guard.save_guarded(db, PROFILE, edit)
            self.assertEqual(second["revision"], 2)
        with closing(self.connect()) as db:
            self.assertEqual(guard.save_guarded(db, PROFILE, edit), second)
        with closing(self.connect()) as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeAudit").fetchone()[0], 2
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeSaveReceipts").fetchone()[0], 2
            )

    def test_identity_cannot_be_replaced_by_update(self):
        legacy = EmployeeStore(self.path)
        first = legacy.save(EmployeeDraft("Synthetic First", 1, 2))
        second = legacy.save(EmployeeDraft("Synthetic Second", 1, 2))
        guard = self.install_guard()
        with closing(self.connect()) as db:
            db.create_function(guard.FUNCTION, 0, lambda: 1)
            for column in ("Id", "rowid", "_rowid_", "oid"):
                db.execute("SAVEPOINT identity_probe")
                try:
                    with (
                        self.subTest(column=column),
                        self.assertRaises(sqlite3.DatabaseError),
                    ):
                        db.execute(
                            f"UPDATE OR REPLACE Employees SET {column}=? WHERE Id=?",
                            (second.id, first.id),
                        )
                finally:
                    db.execute("ROLLBACK TO identity_probe")
                    db.execute("RELEASE identity_probe")
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 2
            )


if __name__ == "__main__":
    unittest.main()
