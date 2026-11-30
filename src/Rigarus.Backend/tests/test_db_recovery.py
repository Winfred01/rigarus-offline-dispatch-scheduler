"""Real NTFS primitive + isolated SQLite protocol, not native desktop evidence."""

import tempfile
import json
import sqlite3
import threading
import subprocess
import sys
import os
from contextlib import closing
import unittest
from pathlib import Path
from uuid import uuid4

from db_recovery_fixture import lab
from rigarus_backend.db_recovery import Engine, bootstrap, metadata
from rigarus_backend.db_recovery_scope import RecoveryError
from rigarus_backend.db_recovery_scope import Lease
from rigarus_backend.db_recovery_io import Image
from rigarus_backend.db_recovery_log import Journal
from rigarus_backend.safe_backup import Budget
from rigarus_backend.backup_build import build_commit


class DatabaseRecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source, self.target = lab(Path(temp.name) / "lab")
        self.engine = Engine(self.source, enabled=True, commit="a" * 40)
        self.before = metadata(self.target / "data/rigarus.db", Budget())
        self.backup = str(uuid4())

    def plan(self):
        result = self.engine.checkpoint(self.backup)
        self.assertEqual(result["job"]["phase"], "Committed", result)
        return self.engine.prepare(self.backup, self.target.name)["plan"]

    def test_restore_and_two_verified_reopens_preserve_source_lineage(self):
        plan = self.plan()
        request = str(uuid4())
        result = self.engine.restore(request, plan, True)
        self.assertEqual(result["job"]["phase"], "Committed", result)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), plan["source_database"]
        )
        self.assertNotEqual(
            self.before["profile_id"], plan["source_database"]["profile_id"]
        )
        self.assertEqual(self.engine.restore(request, plan, True), result)
        for _ in range(2):
            bootstrap(self.target, enabled=True, commit="a" * 40)
            bootstrap(self.source, enabled=True, commit="a" * 40)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), plan["source_database"]
        )

    def test_default_gate_and_old_package_are_not_restore_authority(self):
        with self.assertRaises(RecoveryError):
            Engine(self.source)
        self.plan()
        (self.source.parent.parent / "eligibilities" / (self.backup + ".json")).unlink()
        with self.assertRaises((RecoveryError, OSError)):
            self.engine.prepare(self.backup, self.target.name)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), self.before
        )

    def test_activation_validation_failure_rolls_back(self):
        plan = self.plan()

        def fault(phase, _journal):
            if phase == "activation-verify":
                raise OSError("synthetic validation fault")

        self.engine.hook = fault
        result = self.engine.restore(str(uuid4()), plan, True)
        self.assertEqual(result["job"]["phase"], "RolledBack", result)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), self.before
        )
        for _ in range(2):
            bootstrap(self.target, enabled=True, commit="a" * 40)
        self.assertTrue(list((self.target / "backups").glob("*.zip")))

    def test_original_wal_commit_is_in_checkpoint_without_source_dml(self):
        with closing(sqlite3.connect(self.source / "data/rigarus.db")) as writer:
            with Lease(self.source):
                writer.execute("PRAGMA journal_mode=WAL")
                writer.execute("PRAGMA wal_autocheckpoint=0")
                writer.execute("UPDATE Projects SET SiteName='Synthetic WAL committed'")
                writer.commit()
                observed = metadata(self.source / "data/rigarus.db", Budget())
            self.assertGreater((self.source / "data/rigarus.db-wal").stat().st_size, 0)
            plan = self.plan()
        self.assertEqual(plan["source_database"], observed)

    def test_restore_rejects_live_profile_lease_without_replacing_target(self):
        plan = self.plan()
        with Lease(self.target):
            result = self.engine.restore(str(uuid4()), plan, True)
        self.assertIn(result["job"]["phase"], ("Rejected", "RecoveryBlocked"))
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), self.before
        )

    def test_cancel_before_activation_rolls_back_without_new_lineage(self):
        plan = self.plan()
        self.engine.cancel = threading.Event()

        def fault(p, _):
            if p == "replacement-prepared":
                self.engine.cancel.set()

        self.engine.hook = fault
        result = self.engine.restore(str(uuid4()), plan, True)
        self.assertEqual(result["job"]["phase"], "RolledBack", result)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), self.before
        )

    def test_interruption_after_activation_reconciles_original_twice(self):
        plan = self.plan()

        class Interrupted(BaseException):
            pass

        def crash(p, _):
            if p == "activated":
                raise Interrupted()

        self.engine.hook = crash
        request = str(uuid4())
        with self.assertRaises(Interrupted):
            self.engine.restore(request, plan, True)
        journal = Journal(self.engine.scope, request)
        self.assertEqual(journal.phase, "ActivationInProgress")
        self.engine.hook = lambda *_: None
        self.assertEqual(self.engine.reconcile(request)["job"]["phase"], "RolledBack")
        for _ in range(2):
            bootstrap(self.target, enabled=True, commit="a" * 40)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), self.before
        )

    def test_second_rollback_failure_blocks_write_startup_and_preserves_copies(self):
        plan = self.plan()

        def fault(p, _):
            if p in ("activation-verify", "rollback-activate"):
                raise OSError("Synthetic failure")

        self.engine.hook = fault
        request = str(uuid4())
        result = self.engine.restore(request, plan, True)
        self.assertEqual(result["job"]["phase"], "RecoveryBlocked", result)
        self.assertTrue(
            (self.engine.scope.lab / "jobs" / request / "rollback.db").exists()
        )
        for _ in range(2):
            with self.assertRaises(RecoveryError):
                bootstrap(self.target, enabled=False, commit="a" * 40)
        self.engine.hook = lambda *_: None
        self.assertEqual(self.engine.reconcile(request)["job"]["phase"], "RolledBack")

    def test_unknown_active_file_and_damaged_journal_fail_closed(self):
        plan = self.plan()

        class Interrupted(BaseException):
            pass

        self.engine.hook = lambda p, _: (
            (_ for _ in ()).throw(Interrupted()) if p == "activated" else None
        )
        request = str(uuid4())
        with self.assertRaises(Interrupted):
            self.engine.restore(request, plan, True)
        # Deliberate task-owned corruption; no overwrite of any source backup.
        db = self.target / "data/rigarus.db"
        with db.open("r+b") as f:
            f.write(b"Synthetic unknown")
        self.engine.hook = lambda *_: None
        self.assertEqual(
            self.engine.reconcile(request)["job"]["phase"], "RecoveryBlocked"
        )
        for _ in range(2):
            with self.assertRaises(RecoveryError):
                bootstrap(self.target, enabled=True, commit="a" * 40)
        event = self.engine.scope.lab / "jobs" / request / "event-0001.json"
        event.write_text('{"request_id":"x","request_id":"y"}', encoding="utf-8")
        with self.assertRaises(RecoveryError):
            self.engine.status(request)

    def test_pending_and_attachment_scope_refuse_without_clearing(self):
        self.plan()
        for relative in ("data/draft-recovery", "attachments"):
            folder = self.target / relative
            folder.mkdir(parents=True)
            file = folder / "synthetic-pending.json"
            file.write_text("Synthetic preserved", encoding="utf-8")
            with self.assertRaises(RecoveryError):
                self.engine.prepare(self.backup, self.target.name)
            self.assertEqual(file.read_text(), "Synthetic preserved")
            # Only this task-created, known synthetic marker.
            file.unlink()

    def test_confirm_and_plan_hash_and_request_reuse_refuse(self):
        plan = self.plan()
        with self.assertRaises(RecoveryError):
            self.engine.restore(str(uuid4()), plan, False)
        changed = json.loads(json.dumps(plan))
        changed["target_database"]["logical_sha256"] = "f" * 64
        with self.assertRaises(RecoveryError):
            self.engine.restore(str(uuid4()), changed, True)
        request = str(uuid4())
        self.engine.checkpoint(request)
        with self.assertRaises(RecoveryError):
            self.engine.restore(request, plan, True)

    def test_exclusive_image_disallows_sqlite_and_is_not_an_unlocked_path_copy(self):
        with Image(self.target / "data/rigarus.db"):
            with self.assertRaises(OSError):
                (self.target / "data/rigarus.db").read_bytes()

    def test_real_owned_worker_exit_and_two_normal_startup_checks(self):
        # Real process interruption, distinct from the BaseException unit probe.
        for phase in ("activation-intent", "activated", "before-commit", "committed"):
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as folder:
                commit = build_commit()
                source, target = lab(Path(folder) / "lab", commit)
                engine = Engine(source, enabled=True)
                original = metadata(target / "data/rigarus.db", Budget())
                backup = str(uuid4())
                request = str(uuid4())
                self.assertEqual(engine.checkpoint(backup)["job"]["phase"], "Committed")
                plan = engine.prepare(backup, target.name)["plan"]
                (source / "database-recovery-fault.json").write_text(
                    json.dumps(
                        dict(
                            format=1,
                            lab_id=engine.scope.lab_id,
                            source_root_id=source.name,
                            request_id=request,
                            phase=phase,
                            mode="crash",
                        )
                    ),
                    encoding="utf-8",
                )
                env = os.environ | {
                    "RIGARUS_DATABASE_RECOVERY_TEST": "1",
                    "RIGARUS_DATABASE_RECOVERY_FAULT_TEST": "1",
                    "RIGARUS_SMOKE_DATA_ROOT": str(source),
                }
                process = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "rigarus_backend.sidecar",
                        "--database-maintenance",
                        "--database",
                        str(source / "data/rigarus.db"),
                    ],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    env=env,
                    creationflags=0x08000000,
                )
                try:
                    payload = dict(
                        action="restore",
                        input=dict(request_id=request, plan=plan, confirmed=True),
                    )
                    process.stdin.write((json.dumps(payload) + "\n").encode())
                    process.stdin.flush()
                    self.assertEqual(process.wait(timeout=45), 86)
                    self.assertEqual(process.stdout.read(), b"")
                finally:
                    process.stdin.close()
                    process.stdout.close()
                    process.stderr.close()
                for _ in range(2):
                    bootstrap(target, enabled=True, commit=commit)
                expected = plan["source_database"] if phase == "committed" else original
                self.assertEqual(
                    metadata(target / "data/rigarus.db", Budget()), expected
                )
                self.assertEqual(
                    engine.status(request)["job"]["phase"],
                    "Committed" if phase == "committed" else "RolledBack",
                )
                self.assertTrue((source / "backups" / (backup + ".zip")).exists())

    def test_normal_maintenance_cli_exits_with_control_pipe_open_and_default_gate_closed(
        self,
    ):
        with tempfile.TemporaryDirectory() as folder:
            source, _ = lab(Path(folder) / "lab", build_commit())
            request = str(uuid4())
            env = os.environ | {
                "RIGARUS_DATABASE_RECOVERY_TEST": "1",
                "RIGARUS_SMOKE_DATA_ROOT": str(source),
            }
            env.pop("RIGARUS_DATABASE_RECOVERY_FAULT_TEST", None)
            args = [
                sys.executable,
                "-m",
                "rigarus_backend.sidecar",
                "--database-maintenance",
                "--database",
                str(source / "data/rigarus.db"),
            ]
            child = subprocess.Popen(
                args,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
                creationflags=0x08000000,
            )
            try:
                child.stdin.write(
                    (
                        json.dumps(
                            dict(action="checkpoint", input=dict(request_id=request))
                        )
                        + "\n"
                    ).encode()
                )
                child.stdin.flush()
                self.assertEqual(child.wait(timeout=45), 0)
                result = json.loads(child.stdout.read())
                self.assertEqual(result["job"]["phase"], "Committed", result)
                self.assertEqual(child.stderr.read(), b"")
            finally:
                child.stdin.close()
                child.stdout.close()
                child.stderr.close()
            env.pop("RIGARUS_DATABASE_RECOVERY_TEST")
            closed = subprocess.run(
                args,
                input=b'{"action":"context","input":{}}\n',
                capture_output=True,
                env=env,
                timeout=15,
                creationflags=0x08000000,
            )
            self.assertEqual(closed.returncode, 2)
            self.assertFalse(json.loads(closed.stdout)["enabled"])
            env["RIGARUS_DATABASE_RECOVERY_TEST"] = "1"
            env["RIGARUS_DATABASE_RECOVERY_FAULT_TEST"] = "1"
            inspected = subprocess.run(
                args,
                input=b'{"action":"context","input":{}}\n',
                capture_output=True,
                env=env,
                timeout=15,
                creationflags=0x08000000,
            )
            self.assertEqual(inspected.returncode, 0, inspected.stdout)
            self.assertTrue(json.loads(inspected.stdout)["enabled"])


def failure_case(phase):
    def test(self):
        plan = self.plan()
        archive = self.source / "backups" / (self.backup + ".zip")
        before_archive = archive.read_bytes()

        def fault(p, journal):
            if p == phase:
                raise OSError("Synthetic failure")

        self.engine.hook = fault
        request = str(uuid4())
        result = self.engine.restore(request, plan, True)
        self.assertEqual(result["job"]["phase"], "RolledBack", result)
        self.assertEqual(
            metadata(self.target / "data/rigarus.db", Budget()), self.before
        )
        self.assertEqual(archive.read_bytes(), before_archive)
        for _ in range(2):
            bootstrap(self.target, enabled=True, commit="a" * 40)

    return test


for _phase in (
    "safety-backup",
    "backup-flush",
    "staging-write",
    "stage-written",
    "target-quiesced",
    "replacement-prepared",
    "activation-intent",
    "activated",
    "activation-verify",
    "before-commit",
):
    setattr(
        DatabaseRecoveryTests,
        "test_failure_" + _phase.replace("-", "_"),
        failure_case(_phase),
    )
