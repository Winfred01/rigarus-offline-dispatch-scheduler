"""Disposable synthetic tests for the unregistered employee SQL candidate."""

import hashlib
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from rigarus_backend.backup_format import database_metadata
from rigarus_backend.employee_aggregate_store import (
    read_employee,
    resolve_save,
    save_employee,
)
from rigarus_backend.employee_foundation import NORMALIZER
from rigarus_backend.employee_schema_candidate import CANDIDATE_DDL
from rigarus_backend.schema_registry import SchemaError, validate, validate_v1
from rigarus_backend.storage import initialize_database

PROFILE = "11111111-1111-4111-8111-111111111111"
REQUEST = "22222222-2222-4222-8222-222222222222"

# Only the parent tables needed by the candidate. This is not the S3 rebuild.
PARENTS = """
PRAGMA foreign_keys = ON;
CREATE TABLE Crews (Id INTEGER PRIMARY KEY, Name TEXT NOT NULL);
CREATE TABLE Employees (
    Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL CHECK (length(trim(Name)) BETWEEN 1 AND 100),
    HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
    SkillLevel INTEGER NOT NULL CHECK (typeof(SkillLevel) = 'integer' AND SkillLevel BETWEEN 1 AND 3),
    ForemanEligible INTEGER NOT NULL CHECK (ForemanEligible IN (0,1)),
    Active INTEGER NOT NULL CHECK (Active IN (0,1)),
    DriverStatus TEXT NOT NULL DEFAULT 'Unverified' CHECK (DriverStatus = 'Unverified')
);
"""


def request():
    return {
        "version": "employee-save-proposal-v1",
        "operation": "EmployeeSave",
        "profile_id": PROFILE,
        "request_id": REQUEST,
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


def install_candidate(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        for statement in CANDIDATE_DDL:
            db.execute(statement)
        db.commit()
    except BaseException:
        db.rollback()
        raise


class EmployeeSchemaCandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "synthetic.sqlite"
        with closing(self.connect()) as db:
            db.executescript(PARENTS)
            install_candidate(db)

    def connect(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA recursive_triggers = OFF")
        return db

    def test_candidate_statement_fingerprint(self):
        # A review fingerprint, not a registered or approved schema identity.
        raw = json.dumps(
            CANDIDATE_DDL, ensure_ascii=True, separators=(",", ":")
        ).encode("ascii")
        self.assertEqual(len(CANDIDATE_DDL), 30)
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "be8869329584b7dc947f2b9ef1449cef3d5c75d7b0ff7555a813de7b3058f0a3",
        )

    def test_real_adapter_reopen_and_receipt(self):
        with closing(self.connect()) as db:
            saved = save_employee(db, PROFILE, request())
        with closing(self.connect()) as db:
            self.assertEqual(
                read_employee(db, PROFILE, saved["employee_id"])["snapshot"],
                saved["snapshot"],
            )
            self.assertEqual(resolve_save(db, PROFILE, request()), saved)
            self.assertEqual(save_employee(db, PROFILE, request()), saved)
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))

    def test_audits_and_receipts_reject_update_delete_and_replace(self):
        with closing(self.connect()) as db:
            save_employee(db, PROFILE, request())
            preset = db.execute(
                "INSERT INTO SkillPresets (Name, NameKey, Revision, Active, NormalizerVersion) VALUES ('Crew Set','crew set',1,1,?)",
                (NORMALIZER,),
            ).lastrowid
            db.execute(
                "INSERT INTO SkillPresetAudit (PresetId, Revision, RequestId, EventKind, BeforeJson, AfterJson, NormalizerVersion) VALUES (?,1,?,'Created',NULL,'{}',?)",
                (preset, "33333333-3333-4333-8333-333333333333", NORMALIZER),
            )
            for table in (
                "EmployeeAudit",
                "SkillTagAudit",
                "SkillPresetAudit",
                "EmployeeSaveReceipts",
            ):
                for statement in (
                    f"UPDATE {table} SET {'ResultJson' if table == 'EmployeeSaveReceipts' else 'AfterJson'} = '{{}}'",
                    f"DELETE FROM {table}",
                    f"INSERT OR REPLACE INTO {table} SELECT * FROM {table}",
                ):
                    with self.subTest(table=table, statement=statement):
                        with self.assertRaises(sqlite3.IntegrityError):
                            db.execute(statement)
                        self.assertEqual(
                            db.execute(f"SELECT count(*) FROM {table}").fetchone()[0], 1
                        )

    def test_unique_keys_include_inactive_and_foreign_keys_are_restrictive(self):
        with closing(self.connect()) as db:
            save_employee(db, PROFILE, request())
            db.execute("UPDATE SkillTags SET Active = 0")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(
                    "INSERT INTO SkillTags (Name,NameKey,Revision,Active,NormalizerVersion) VALUES ('tower','tower',1,1,?)",
                    (NORMALIZER,),
                )
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM SkillTags")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO EmployeeSkills VALUES (999,999)")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE EmployeeProfiles SET NumberKey = NULL")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM EmployeeProfiles")

    def test_catalogue_rejects_blob_text_and_identity_replacement(self):
        with closing(self.connect()) as db:
            saved = save_employee(db, PROFILE, request())
            tag = saved["snapshot"]["skills"][0]["id"]
            for column in ("Name", "NameKey"):
                with (
                    self.subTest(column=column),
                    self.assertRaises(sqlite3.IntegrityError),
                ):
                    db.execute(
                        f"UPDATE SkillTags SET {column} = ? WHERE Id = ?",
                        (sqlite3.Binary(b"bad"), tag),
                    )
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE SkillTags SET Id = Id + 100 WHERE Id = ?", (tag,))

    def test_audit_request_collision_cannot_replace_another_revision(self):
        with closing(self.connect()) as db:
            saved = save_employee(db, PROFILE, request())
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(
                    "INSERT OR REPLACE INTO EmployeeAudit (EmployeeId,Revision,RequestId,EventKind,BeforeJson,AfterJson,NormalizerVersion) "
                    "VALUES (?,2,?,'Edit','{}','{}',?)",
                    (saved["employee_id"], REQUEST, NORMALIZER),
                )
            self.assertEqual(
                db.execute("SELECT Revision FROM EmployeeAudit").fetchall(), [(1,)]
            )

    def test_preset_membership_is_independent_of_employee_skills(self):
        with closing(self.connect()) as db:
            saved = save_employee(db, PROFILE, request())
            tag = saved["snapshot"]["skills"][0]["id"]
            preset = db.execute(
                "INSERT INTO SkillPresets (Name,NameKey,Revision,Active,NormalizerVersion) VALUES ('Set','set',1,1,?)",
                (NORMALIZER,),
            ).lastrowid
            db.execute("INSERT INTO SkillPresetMembers VALUES (?,?)", (preset, tag))
            db.execute("DELETE FROM SkillPresetMembers WHERE PresetId = ?", (preset,))
            self.assertEqual(
                read_employee(db, PROFILE, saved["employee_id"])["snapshot"],
                saved["snapshot"],
            )

    def test_unregistered_candidate_rejected_by_frozen_registry(self):
        # Start with a new synthetic schema21 database; modify only its in-memory copy.
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "schema21.sqlite"
            initialize_database(path)
            with (
                closing(sqlite3.connect(path)) as original,
                closing(sqlite3.connect(":memory:")) as copy,
            ):
                self.assertEqual(validate(original)[0].version, 21)
                before = database_metadata(original, deadline=None, check=lambda: None)
                self.assertEqual(before.schema_version, 21)
                original.backup(copy)
                copy.execute("PRAGMA foreign_keys = ON")
                install_candidate(copy)
                for check in (validate, validate_v1):
                    with self.assertRaises(SchemaError):
                        check(copy)
                with self.assertRaises(SchemaError):
                    database_metadata(copy, deadline=None, check=lambda: None)
                self.assertEqual(validate(original)[0].version, 21)
                self.assertEqual(
                    database_metadata(original, deadline=None, check=lambda: None),
                    before,
                )

    def test_failed_candidate_ddl_rolls_back(self):
        with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
            db.executescript(PARENTS)
            db.execute("BEGIN IMMEDIATE")
            db.execute(CANDIDATE_DDL[0])
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("CREATE TABLE invalid (")
            db.rollback()
            self.assertIsNone(
                db.execute(
                    "SELECT name FROM sqlite_schema WHERE name = 'EmployeeProfiles'"
                ).fetchone()
            )


if __name__ == "__main__":
    unittest.main()
