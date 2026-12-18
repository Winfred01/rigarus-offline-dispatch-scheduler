"""Fresh synthetic schemas only. No existing database is upgraded here."""

import importlib
import io
import sqlite3
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from rigarus_backend import backup_format, day_migration, storage
from rigarus_backend import employee_backup_candidate as backup
from rigarus_backend import employee_legacy_guard as guard
from rigarus_backend import employee_receipt_proof as proof
from rigarus_backend.employee_schema_candidate import CANDIDATE_DDL
from rigarus_backend.schema_registry import SchemaError
from test_employee_backup_candidate import BACKUP, FIXTURE
from test_employee_schema_candidate import request


def candidate():
    return importlib.import_module("rigarus_backend.employee_nullable_candidate")


def normalized(sql):
    return " ".join(sql.split())


def replace_table(statements, name, replacement):
    prefix = "CREATE TABLE " + name + " ("
    matches = [i for i, sql in enumerate(statements) if sql.strip().startswith(prefix)]
    if len(matches) != 1:
        raise AssertionError("Unexpected source definition count")
    result = list(statements)
    result[matches[0]] = replacement
    return tuple(result)


class EmployeeNullableCandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "synthetic.sqlite"

    def fresh(self):
        employees, staffing, day = candidate().NULLABLE_TABLES
        # Substitute CREATE statements only while initializing a new test file.
        # No existing schema or database is rebuilt.
        with (
            patch.object(storage, "CREATE_EMPLOYEES", employees),
            patch.object(
                storage,
                "CREATE_ASSIGNMENT_STAFFING",
                replace_table(
                    storage.CREATE_ASSIGNMENT_STAFFING,
                    "AssignmentStaffingMembers",
                    staffing,
                ),
            ),
            patch.object(
                storage,
                "CREATE_DAY_DRAFTS",
                replace_table(storage.CREATE_DAY_DRAFTS, "DayDraftMembers", day),
            ),
        ):
            storage.initialize_database(self.path)
        with closing(self.connect()) as db:
            for sql in (*CANDIDATE_DDL, *guard.GUARD_DDL):
                db.execute(sql)
            db.execute(
                "INSERT INTO __EFMigrationsHistory VALUES (?, 'Synthetic fixture')",
                (FIXTURE.migrations[-1],),
            )
            profile = db.execute(
                "SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1"
            ).fetchone()[0]
        return profile

    def connect(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def test_only_three_nullability_constraints_change(self):
        expected = (
            storage.CREATE_EMPLOYEES,
            next(
                s
                for s in storage.CREATE_ASSIGNMENT_STAFFING
                if s.strip().startswith("CREATE TABLE AssignmentStaffingMembers (")
            ),
            next(
                s
                for s in day_migration.CREATE_DAY_DRAFTS
                if s.strip().startswith("CREATE TABLE DayDraftMembers (")
            ),
        )
        for original, actual in zip(expected, candidate().NULLABLE_TABLES, strict=True):
            source = normalized(original)
            self.assertEqual(source.count("HomeCrewId INTEGER NOT NULL"), 1)
            self.assertEqual(
                normalized(actual),
                source.replace("HomeCrewId INTEGER NOT NULL", "HomeCrewId INTEGER", 1),
            )

    def test_unassigned_create_and_edit_preserve_both_history_snapshots(self):
        # Minimal fresh parents keep this test independent of any upgrade path.
        profile = "11111111-1111-4111-8111-111111111111"
        with closing(self.connect()) as db:
            db.executescript(
                "CREATE TABLE Crews (Id INTEGER PRIMARY KEY, Name TEXT NOT NULL);"
                "CREATE TABLE AssignmentStaffingChanges (Id INTEGER PRIMARY KEY);"
                "CREATE TABLE DayDraftChanges (Id INTEGER PRIMARY KEY);"
            )
            for sql in (*candidate().NULLABLE_TABLES, *CANDIDATE_DDL, *guard.GUARD_DDL):
                db.execute(sql)
            db.execute("INSERT INTO Crews VALUES (1,'Synthetic Crew')")
            db.execute("INSERT INTO AssignmentStaffingChanges VALUES (1),(2)")
            db.execute("INSERT INTO DayDraftChanges VALUES (1),(2)")
        original = request()
        with closing(self.connect()) as db:
            original["profile_id"] = profile
            saved = guard.save_guarded(db, profile, original)
            self.assertIsNone(saved["snapshot"]["home_crew_id"])
        with closing(self.connect()) as db:
            eid = saved["employee_id"]
            for table in ("AssignmentStaffingMembers", "DayDraftMembers"):
                db.execute(
                    f"INSERT INTO {table} VALUES (1,?,'Original',1),(2,?,'Original',NULL)",
                    (eid, eid),
                )
            for sql in (
                *storage.CREATE_ASSIGNMENT_STAFFING,
                *day_migration.CREATE_DAY_DRAFTS,
            ):
                if sql.strip().startswith(
                    (
                        "CREATE TRIGGER AssignmentStaffingMembers_No",
                        "CREATE TRIGGER DayDraftMembers_No",
                    )
                ):
                    db.execute(sql)
        tag_id = saved["snapshot"]["skills"][0]["id"]
        for revision, crew in ((1, 1), (2, None)):
            edit = request()
            edit["profile_id"] = profile
            edit["request_id"] = f"33333333-3333-4333-8333-{revision:012d}"
            edit["payload"].update(
                action="Edit",
                employee_id=eid,
                expected_revision=revision,
                home_crew_id=crew,
                name="Changed Synthetic",
                tag_ids=[tag_id],
                new_tags=[],
            )
            with closing(self.connect()) as db:
                result = guard.save_guarded(db, profile, edit)
                self.assertEqual(result["snapshot"]["home_crew_id"], crew)
        with closing(self.connect()) as db:
            for table in ("AssignmentStaffingMembers", "DayDraftMembers"):
                self.assertEqual(
                    db.execute(
                        f"SELECT EmployeeName,HomeCrewId FROM {table} ORDER BY ChangeId"
                    ).fetchall(),
                    [("Original", 1), ("Original", None)],
                )
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(f"UPDATE {table} SET EmployeeName='Changed'")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_guarded_failure_rolls_back_and_backup_round_trip(self):
        profile = self.fresh()
        with closing(self.connect()) as db:
            db.execute(
                "CREATE TRIGGER fail_receipt BEFORE INSERT ON EmployeeSaveReceipts BEGIN SELECT RAISE(ABORT,'synthetic failure'); END"
            )
            original = request()
            original["profile_id"] = profile
            with self.assertRaises(sqlite3.IntegrityError):
                guard.save_guarded(db, profile, original)
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone(), (0,)
            )
            db.execute("DROP TRIGGER fail_receipt")
        with closing(self.connect()) as db:
            saved = guard.save_guarded(db, profile, original)
            self.assertEqual(
                proof.verify_proof(
                    profile, original, proof.read_proof(db, profile, original)
                ),
                saved,
            )
            with self.assertRaises(SchemaError):
                backup.database_metadata(db, FIXTURE, deadline=None, check=lambda: None)
            test_schema = replace(FIXTURE, sha256=backup_format.schema_digest(db))
            metadata = backup.database_metadata(
                db, test_schema, deadline=None, check=lambda: None
            )
        with self.path.open("rb") as source:
            archive = io.BytesIO()
            manifest = backup.write_unverified_archive(
                source,
                archive,
                schema=test_schema,
                database=metadata,
                backup_id=BACKUP,
                build_commit="a" * 40,
                check=lambda: None,
            )
        archive.seek(0)
        extracted = self.path.with_name("extracted.sqlite")
        with extracted.open("xb+") as output:
            self.assertEqual(
                backup.extract_archive(
                    archive,
                    output,
                    schema=test_schema,
                    expected_id=BACKUP,
                    expected_profile=profile,
                    check=lambda: None,
                ),
                manifest,
            )
        with closing(backup_format.readonly_database(extracted)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            self.assertEqual(
                backup.verify_database(
                    db, manifest, test_schema, deadline=None, check=lambda: None
                ),
                metadata,
            )
            self.assertEqual(
                proof.verify_proof(
                    profile, original, proof.read_proof(db, profile, original)
                ),
                saved,
            )
