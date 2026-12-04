"""C0 product components on exclusively new synthetic profiles; no migration."""

import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from rigarus_backend import backup_format as bf, schema_registry as registry, storage
from rigarus_backend.compatibility import Scope, cli, create_synthetic_profile
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.db_recovery_io import new_json


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="rigarus-c0-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "new-profile"
        self.identity = create_synthetic_profile(self.root)
        self.env = patch.dict(
            os.environ, RIGARUS_C0_TEST="1", RIGARUS_SMOKE_DATA_ROOT=str(self.root)
        )
        self.env.start()
        self.addCleanup(self.env.stop)
        self.scope = Scope(self.root)
        self.db = self.scope.db
        self.request = str(uuid4())
        self.before = self.digest()

    def digest(self):
        with closing(sqlite3.connect(self.db)) as c:
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            return logical_digest(c)

    def image(self):
        c = sqlite3.connect(":memory:")
        self.addCleanup(c.close)
        with closing(sqlite3.connect(self.db)) as source:
            source.backup(c)
        return c

    def invoke(self, action="status", request=None):
        output = io.StringIO()
        with redirect_stdout(output):
            code = cli(self.db, action, request)
        return code, json.loads(output.getvalue())

    def test_frozen_schema_and_archive_independent_of_live_history(self):
        c = self.image()
        with patch(
            "rigarus_backend.recommendation_adapter.CURRENT_HISTORY", ("future",)
        ):
            self.assertEqual(registry.validate(c)[0], registry.SCHEMA21)
            metadata = bf.database_metadata(
                c, deadline=time.monotonic() + 10, check=lambda: None
            )
            self.assertEqual(
                tuple(metadata.migration_ids), registry.SCHEMA21.migrations
            )
        self.assertEqual(len(registry.SCHEMAS), 1)
        self.assertEqual(registry.backup_schema("rigarus-sqlite-backup-v1").version, 21)

    def test_unknown_formats_not_registered(self):
        for name in (None, "rigarus-sqlite-backup-v2", "", "v1", 21):
            with self.subTest(name=name), self.assertRaises(registry.SchemaError):
                registry.backup_schema(name)

    def test_v1_actual_schema_hash_preserved_without_migration_admission(self):
        c = self.image()
        c.execute("CREATE INDEX LegacyExtraIndex ON Employees(Name)")
        metadata = bf.database_metadata(
            c, deadline=time.monotonic() + 10, check=lambda: None
        )
        self.assertEqual(metadata.schema_sha256, bf.schema_digest(c))
        self.assertNotEqual(metadata.schema_sha256, registry.SCHEMA21.sha256)
        with self.assertRaises(registry.SchemaError):
            registry.validate(c)

    def test_unknown_history_missing_marker_and_objects_rejected(self):
        for sql in (
            "DELETE FROM __EFMigrationsHistory WHERE MigrationId=(SELECT max(MigrationId) FROM __EFMigrationsHistory)",
            "INSERT INTO __EFMigrationsHistory VALUES('ReviewOnlyFuture','review')",
            "CREATE INDEX Unexpected ON Employees(Name)",
            "DROP TRIGGER WeekendConsentRoster",
            "DROP TRIGGER WeekendConsentSavedContext",
        ):
            with self.subTest(sql=sql):
                c = self.image()
                c.execute(sql)
                with self.assertRaises(registry.SchemaError):
                    registry.validate(c)
        self.assertEqual(self.digest(), self.before)

    def test_empty_unknown_and_bad_profile_never_initialized(self):
        with closing(sqlite3.connect(":memory:")) as c:
            with self.assertRaises(registry.SchemaError):
                registry.validate(c)
        c = self.image()
        trigger = c.execute(
            "SELECT sql FROM sqlite_schema WHERE name='DayEditorWorkspace_NoUpdate'"
        ).fetchone()[0]
        c.execute("DROP TRIGGER DayEditorWorkspace_NoUpdate")
        c.execute("UPDATE DayEditorWorkspace SET ProfileId=?", ("x" * 36,))
        c.execute(trigger)
        with self.assertRaises(registry.SchemaError):
            registry.validate(c)

    def test_dependencies_include_external_triggers_pk_fk_indexes_and_sequence(self):
        c = self.image()
        value = registry.dependencies(c)
        self.assertEqual(
            set(value["external_triggers"]),
            {"WeekendConsentRoster", "WeekendConsentSavedContext"},
        )
        names = {r[1] for r in value["objects"]}
        self.assertTrue(
            {
                "IX_Employees_HomeCrewId",
                "IX_DayDraftMembers_Employee",
                "IX_AssignmentStaffingMembers_EmployeeId",
                "DayDraftMembers_NoUpdate",
                "AssignmentStaffingMembers_NoDelete",
            }
            <= names
        )
        self.assertEqual(
            {r[1] for r in value["tables"]["DayDraftMembers"]["columns"] if r[5]},
            {"ChangeId", "EmployeeId"},
        )
        self.assertTrue(value["tables"]["Employees"]["foreign_keys"])
        self.assertFalse(value["migration_allowed"])

    def test_existing_root_cannot_be_registered(self):
        with self.assertRaises(FileExistsError):
            create_synthetic_profile(self.root)
        self.assertEqual(self.digest(), self.before)

    def test_flag_root_profile_and_request_must_match(self):
        with patch.dict(os.environ, RIGARUS_C0_TEST="0"):
            self.assertEqual(self.invoke()[0], 2)
        with patch.dict(os.environ, RIGARUS_SMOKE_DATA_ROOT=str(self.root.parent)):
            self.assertEqual(self.invoke()[0], 2)
        self.assertEqual(self.invoke("capture", "wrong")[0], 2)
        with self.assertRaises(Exception):
            self.scope._connection(None)
        self.assertEqual(self.digest(), self.before)

    def test_external_pending_receipt_journal_and_attachment_never_cleared(self):
        for dirname in ("data/draft-recovery", "db-recovery", "attachments"):
            folder = self.root / dirname
            folder.mkdir(parents=True)
            for name in ("pending.json", "restore-pending.json", "receipt.json"):
                path = folder / name
                path.write_text("unknown", encoding="utf8")
                self.assertEqual(self.invoke()[0], 2)
                with self.assertRaises(Exception):
                    self.scope.capture(self.request)
                with self.assertRaises(Exception):
                    storage.connect(self.db)
                self.assertEqual(path.read_text(), "unknown")
                path.unlink()  # Test-created marker only; product never removes it.
            folder.rmdir()
        self.assertEqual(self.digest(), self.before)

    def test_real_webview_is_unsupported_never_migration_ready(self):
        code, status = self.invoke()
        self.assertEqual(code, 0)
        self.assertEqual(status["state"], "OriginalSchema")
        self.assertEqual(status["webview_state"], "Unsupported")
        self.assertFalse(status["preparation_allowed"])
        self.assertFalse(status["migration_allowed"])

    def test_connection_lifetime_blocks_maintenance_and_other_connectors(self):
        c = storage.connect(self.db)
        try:
            with self.assertRaises(Exception):
                self.scope.status()
            with self.assertRaises(Exception):
                storage.connect(self.db, read_only=True)
        finally:
            c.close()
        self.assertEqual(self.invoke()[0], 0)

    def test_admission_real_child_process_and_release(self):
        ready = self.root / "owned-test-ready"
        script = "from pathlib import Path; import sys; from rigarus_backend.storage import connect; c=connect(Path(sys.argv[1])); Path(sys.argv[2]).write_text('ready'); sys.stdin.readline(); c.close()"
        child = subprocess.Popen(
            [sys.executable, "-u", "-c", script, str(self.db), str(ready)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            end = time.monotonic() + 10
            while (
                not ready.exists() and child.poll() is None and time.monotonic() < end
            ):
                time.sleep(0.01)
            self.assertTrue(ready.exists())
            self.assertEqual(self.invoke()[0], 2)
            _, error = child.communicate("release\n", timeout=10)
            self.assertEqual(child.returncode, 0, error)
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=10)
        self.assertEqual(self.invoke()[0], 0)

    def test_uncoordinated_sqlite_writer_busy_is_bounded_no_attempt(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("BEGIN IMMEDIATE")
            start = time.monotonic()
            self.assertEqual(self.invoke("capture", self.request)[0], 2)
            self.assertLess(time.monotonic() - start, 5)
        self.assertFalse((self.root / "compatibility").exists())
        self.assertEqual(self.digest(), self.before)

    def test_capture_reservation_blocks_supported_and_raw_writer(self):
        def hook(phase):
            if phase == "reserved":
                with self.assertRaises(Exception):
                    storage.connect(self.db)
                with closing(sqlite3.connect(self.db, timeout=0.01)) as other:
                    with self.assertRaises(sqlite3.OperationalError):
                        other.execute("UPDATE DemoProjects SET Note='not saved'")

        self.scope.capture(self.request, hook=hook)
        self.assertEqual(self.digest(), self.before)

    def test_wal_safety_point_and_reopen_source_unchanged(self):
        with closing(sqlite3.connect(self.db)) as writer:
            writer.execute("PRAGMA wal_autocheckpoint=0")
            writer.execute("UPDATE DemoProjects SET Note='SYN committed WAL'")
            writer.commit()
            self.assertGreater(Path(str(self.db) + "-wal").stat().st_size, 0)
            before = self.digest()
            proof = self.scope.capture(self.request)
            self.assertEqual(proof["logical_sha256"], before)
            self.assertEqual(self.digest(), before)
            self.assertEqual(Scope(self.root).verify(self.request), proof)
            self.assertEqual(Scope(self.root).status()["state"], "SafetyPointVerified")
        with closing(storage.connect(self.db)) as c:
            self.assertEqual(
                c.execute("SELECT Note FROM DemoProjects").fetchone()[0],
                "SYN committed WAL",
            )

    def test_same_request_is_verified_idempotent_different_request_refused(self):
        proof = self.scope.capture(self.request)
        self.assertEqual(self.scope.capture(self.request), proof)
        with self.assertRaises(Exception):
            self.scope.capture(str(uuid4()))
        self.assertEqual(self.digest(), self.before)

    def test_cancel_records_original_not_migrated_and_no_snapshot(self):
        with self.assertRaises(Exception):
            self.scope.capture(self.request, cancel=lambda: True)
        self.assertEqual(self.scope.status()["state"], "Cancelled")
        self.assertFalse(list((self.root / "compatibility/safety").iterdir()))
        self.assertEqual(self.digest(), self.before)

    def test_failed_flush_stage_has_no_success_and_source_unchanged(self):
        def fault(phase):
            if phase == "flushed":
                raise OSError("controlled write/flush callback failure")

        with self.assertRaises(OSError):
            self.scope.capture(self.request, hook=fault)
        self.assertEqual(self.scope.status()["state"], "PreparationFailed")
        self.assertEqual(self.digest(), self.before)
        self.assertFalse(list((self.root / "compatibility/safety").iterdir()))

    def test_verified_point_retained_if_terminal_publication_interrupted(self):
        def fault(phase):
            if phase == "verified":
                raise OSError("controlled terminal fault")

        with self.assertRaises(OSError):
            self.scope.capture(self.request, hook=fault)
        self.scope.verify(self.request)
        self.assertEqual(self.scope.status()["state"], "PreparationFailed")
        self.assertEqual(self.digest(), self.before)

    def test_corrupt_snapshot_never_verifies_or_admits_false_success(self):
        self.scope.capture(self.request)
        point = self.root / "compatibility/safety" / (self.request + ".sqlite")
        with point.open("r+b") as f:
            f.write(b"corrupt")
        self.assertEqual(self.invoke("verify", self.request)[0], 2)
        self.assertEqual(self.invoke()[0], 2)
        with self.assertRaises(Exception):
            storage.connect(self.db)
        self.assertEqual(self.digest(), self.before)

    def test_unknown_outcome_and_interrupted_prepare_block_both_reopens(self):
        folder = self.root / "compatibility"
        folder.mkdir()
        new_json(
            folder / "attempt.json",
            dict(
                format="rigarus-c0-synthetic-v1",
                request_id=self.request,
                profile_id=self.identity,
                source_digest=self.before,
            ),
        )
        for _ in range(2):
            self.assertEqual(
                Scope(self.root).status()["state"], "PreparationInterrupted"
            )
            self.assertEqual(self.invoke()[0], 2)
            with self.assertRaises(Exception):
                storage.connect(self.db)
        new_json(
            folder / "result.json",
            dict(
                format="rigarus-c0-synthetic-v1",
                request_id=self.request,
                profile_id=self.identity,
                phase="CommittedPendingVerification",
            ),
        )
        for _ in range(2):
            self.assertEqual(self.invoke()[0], 2)
        self.assertEqual(self.digest(), self.before)

    def test_unknown_partial_file_blocks_not_removed(self):
        self.scope.capture(self.request)
        extra = self.root / "compatibility/unknown.partial"
        extra.write_text("retain")
        self.assertEqual(self.invoke()[0], 2)
        self.assertEqual(extra.read_text(), "retain")

    def test_historical_snapshot_not_current_or_migration_permission(self):
        proof = self.scope.capture(self.request)
        with closing(storage.connect(self.db)) as c, c:
            c.execute("UPDATE DemoProjects SET Note='SYN later business edit'")
        status = self.scope.status()
        self.assertNotEqual(status["logical_sha256"], proof["logical_sha256"])
        self.assertFalse(status["migration_allowed"])
        self.assertEqual(self.scope.verify(self.request), proof)

    def test_capture_preserves_typed_rows_history_and_highwater(self):
        stamp = "2026-12-04T00:00:00Z"
        with closing(storage.connect(self.db)) as c, c:
            c.execute("INSERT INTO Crews VALUES(1,'SYN Crew','Civil',1)")
            c.execute(
                "INSERT INTO Employees VALUES(1,'SYN Person',1,2,1,1,'Unverified')"
            )
            c.execute("UPDATE sqlite_sequence SET seq=1010 WHERE name='Employees'")
            c.execute("INSERT INTO Projects VALUES(1,'SYN-C0','0001','SYN Site')")
            c.execute("INSERT INTO WorkItems VALUES(1,1,'Civil',1,2)")
            c.execute(
                "INSERT INTO DraftAssignments VALUES(1,1,1,'2026-12-01','PM','SYN PM','Draft',1,?,?)",
                (stamp, stamp),
            )
            c.execute(
                "INSERT INTO AssignmentStaffingChanges VALUES(1,1,1,1,1,'2026-12-01','PM',1,?)",
                (stamp,),
            )
            c.execute(
                "INSERT INTO AssignmentStaffingMembers VALUES(1,1,'SYN Person',1)"
            )
            c.execute(
                "INSERT INTO DayDraftAssignments VALUES(1,1,1,'2026-12-02','SYN FullDay','Draft',1,?,?)",
                (stamp, stamp),
            )
            c.execute(
                "INSERT INTO DayDraftChanges VALUES(1,1,1,1,1,'2026-12-02','SYN FullDay','Draft',1,?)",
                (stamp,),
            )
            c.execute("INSERT INTO DayDraftMembers VALUES(1,1,'SYN Person',1)")
        expected = self.digest()
        proof = self.scope.capture(self.request)
        self.assertEqual(proof["logical_sha256"], expected)
        path = self.root / "compatibility/safety" / (self.request + ".sqlite")
        with closing(sqlite3.connect(path)) as c:
            self.assertEqual(logical_digest(c), expected)
            self.assertEqual(
                c.execute(
                    "SELECT seq FROM sqlite_sequence WHERE name='Employees'"
                ).fetchone(),
                (1010,),
            )
            for table in (
                "DayDraftAssignments",
                "DraftAssignments",
                "DayDraftMembers",
                "AssignmentStaffingMembers",
            ):
                self.assertEqual(
                    c.execute("SELECT count(*) FROM " + table).fetchone(), (1,)
                )
        self.assertEqual(self.digest(), expected)
