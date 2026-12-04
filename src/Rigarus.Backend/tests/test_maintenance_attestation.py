"""C1 partial protection on fresh owned profiles, never migration qualification."""

import io
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from rigarus_backend import storage
from rigarus_backend.compatibility import Scope, create_synthetic_profile
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.maintenance_attestation import FORMAT, Session, cli, parse


class AttestationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rigarus-c1-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "new-profile"
        self.profile = create_synthetic_profile(self.root)
        self.db = self.root / "data/rigarus.db"
        env = patch.dict(
            os.environ,
            RIGARUS_C0_TEST="1",
            RIGARUS_C1_TEST="1",
            RIGARUS_SMOKE_DATA_ROOT=str(self.root),
        )
        env.start()
        self.addCleanup(env.stop)
        self.before = self.digest()

    def digest(self):
        with closing(sqlite3.connect(self.db)) as c:
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            return logical_digest(c)

    def tearDown(self):
        self.assertEqual(self.digest(), self.before)

    def raw(self, **changes):
        return json.dumps(
            dict(
                format=FORMAT,
                profile_id=self.profile,
                claimed_store_id=str(uuid4()),
                origin="http://tauri.localhost",
                read_status="Observed",
                coverage="KnownKeysOnly",
                unknown_keys=False,
                pending=[],
            )
            | changes
        )

    def test_empty_observation_never_attests_physical_store_or_migration(self):
        with Session(self.root) as session:
            report = session.inspect(self.raw())
            self.assertEqual(report["state"], "Unsupported")
            self.assertEqual(report["profile_id"], self.profile)
            self.assertEqual(report["backend_state"], "Reserved")
            for name in (
                "physical_store_verified",
                "app_instance_verified",
                "usable",
                "preparation_allowed",
                "migration_allowed",
            ):
                self.assertFalse(report[name])

    def test_pending_and_unknown_commit_keep_original_id(self):
        key = str(uuid4())
        with Session(self.root) as session:
            report = session.inspect(
                self.raw(
                    pending=[
                        dict(kind="DayEditor", profile_id=self.profile, request_id=key)
                    ]
                )
            )
            self.assertEqual(report["state"], "Pending/Active")
            self.assertEqual(report["pending"][0]["request_id"], key)
            self.assertFalse(report["migration_allowed"])

    def test_recovery_hint_is_blocking_not_authoritative_completion(self):
        with Session(self.root) as session:
            report = session.inspect(
                self.raw(
                    pending=[
                        dict(
                            kind="DatabaseRecoveryHint",
                            profile_id=None,
                            request_id=str(uuid4()),
                        )
                    ]
                )
            )
            self.assertEqual(report["state"], "Pending/Active")

    def test_foreign_profile_and_foreign_pending_are_mismatch(self):
        with Session(self.root) as session:
            for raw in (
                self.raw(profile_id=str(uuid4())),
                self.raw(
                    pending=[
                        dict(
                            kind="DayEditor",
                            profile_id=str(uuid4()),
                            request_id=str(uuid4()),
                        )
                    ]
                ),
            ):
                self.assertEqual(session.inspect(raw)["state"], "Unknown/Mismatch")

    def test_unreadable_changed_invalid_and_unknown_keys_fail_closed(self):
        with Session(self.root) as session:
            for raw, expected in (
                (self.raw(read_status="Unreadable"), "Unsupported"),
                (self.raw(read_status="Changed"), "Unknown/Mismatch"),
                (self.raw(read_status="Invalid"), "Unknown/Mismatch"),
                (self.raw(unknown_keys=True), "Unsupported"),
            ):
                self.assertEqual(session.inspect(raw)["state"], expected)

    def test_strict_wire_limits_duplicate_fields_and_fake_positive_rejected(self):
        for raw in (
            "{broken",
            " " * 16385,
            self.raw(physical_store_verified=True),
            self.raw(coverage="AllStores"),
            self.raw(profile_id="bad"),
            self.raw(origin="https://uncontrolled.example"),
            self.raw(pending=[{}]),
            self.raw()[:-1] + ',"pending":[]}',
        ):
            with self.subTest(raw=raw[:80]), self.assertRaises(Exception):
                parse(raw)

    def test_supported_connector_cannot_enter_during_reservation(self):
        with Session(self.root) as session:
            session.inspect(self.raw())
            with self.assertRaises(Exception):
                storage.connect(self.db)
        with closing(storage.connect(self.db)):
            pass

    def test_raw_sqlite_writer_is_blocked_without_claiming_old_client_control(self):
        with Session(self.root) as session:
            with closing(sqlite3.connect(self.db, timeout=0.01)) as other:
                with self.assertRaises(sqlite3.OperationalError):
                    other.execute("UPDATE DemoProjects SET Note='not committed'")
            self.assertEqual(
                session.inspect(self.raw())["evidence_scope"], "C0RegisteredBackendOnly"
            )

    def test_existing_supported_connection_blocks_session(self):
        with closing(storage.connect(self.db)):
            with self.assertRaises(Exception):
                with Session(self.root):
                    self.fail("Session entered")

    def test_existing_raw_writer_blocks_session(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("BEGIN IMMEDIATE")
            with self.assertRaises(Exception):
                with Session(self.root):
                    self.fail("Session entered")

    def test_recheck_requires_exact_live_session_and_unchanged_observation(self):
        raw = self.raw()
        with Session(self.root) as session:
            old = session.inspect(raw)
            self.assertEqual(session.recheck(old, raw), old)
            with self.assertRaises(Exception):
                session.recheck(old, self.raw())
            with self.assertRaises(Exception):
                session.recheck(old | dict(migration_allowed=True), raw)

    def test_close_two_reopens_and_session_reuse_revoke_old_report(self):
        raw = self.raw()
        with Session(self.root) as original:
            old = original.inspect(raw)
        with self.assertRaises(Exception):
            original.recheck(old, raw)
        with self.assertRaises(Exception):
            original.__enter__()
        for _ in range(2):
            with Session(self.root) as reopened:
                self.assertNotEqual(reopened.session, old["session_id"])
                with self.assertRaises(Exception):
                    reopened.recheck(old, raw)
                self.assertEqual(reopened.inspect(raw)["state"], "Unsupported")

    def test_session_deadline_and_exception_release_guard(self):
        with Session(self.root) as session:
            session.deadline = 0
            with self.assertRaises(Exception):
                session.inspect(self.raw())
        with closing(storage.connect(self.db)):
            pass

    def test_write_after_release_requires_new_observation_and_new_session(self):
        raw = self.raw()
        with Session(self.root) as old:
            previous = old.inspect(raw)
        storage.DemoStore(self.db).save_note("SYN intentional subsequent edit")
        self.before = (
            self.digest()
        )  # Explicit expected Store write, not inspection DML.
        with self.assertRaises(Exception):
            old.recheck(previous, raw)
        with Session(self.root) as current:
            report = current.inspect(raw)
            self.assertNotEqual(report["session_id"], previous["session_id"])
            self.assertNotEqual(report["logical_sha256"], previous["logical_sha256"])
            self.assertFalse(report["usable"])

    def test_external_pending_and_partial_files_preserved(self):
        folder = self.root / "data/draft-recovery"
        folder.mkdir()
        pending = folder / "unknown.pending"
        pending.write_bytes(b"retain original bytes")
        with self.assertRaises(Exception):
            with Session(self.root):
                self.fail("Session entered")
        self.assertEqual(pending.read_bytes(), b"retain original bytes")

    def test_verified_c0_safety_point_is_independent_not_migration_permission(self):
        scope = Scope(self.root)
        key = str(uuid4())
        proof = scope.capture(key)
        with Session(self.root) as session:
            report = session.inspect(self.raw())
            self.assertEqual(report["logical_sha256"], proof["logical_sha256"])
            self.assertFalse(report["preparation_allowed"])
        self.assertEqual(scope.verify(key), proof)

    def test_cancel_exception_never_erases_original_input(self):
        raw = self.raw(
            pending=[
                dict(kind="DayEditor", profile_id=self.profile, request_id=str(uuid4()))
            ]
        )
        retained = self.root / "synthetic-observation-only.json"
        retained.write_text(raw)
        with self.assertRaises(KeyboardInterrupt):
            with Session(self.root) as session:
                session.inspect(raw)
                raise KeyboardInterrupt()
        self.assertEqual(retained.read_text(), raw)
        with closing(storage.connect(self.db)):
            pass

    def test_test_gate_and_cli_expired_fail_closed(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli(self.db, self.raw()), 2)
        report = json.loads(output.getvalue())
        self.assertEqual(report["report_lifetime"], "Expired")
        self.assertEqual(report["backend_state"], "Released")
        with patch.dict(os.environ, RIGARUS_C1_TEST="0"):
            with self.assertRaises(Exception):
                Session(self.root)

    def test_deep_json_cli_returns_bounded_unknown_without_traceback(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli(self.db, "[" * 2000 + "]" * 2000), 2)
        self.assertEqual(json.loads(output.getvalue())["state"], "Unknown/Mismatch")

    def test_unmarked_ordinary_profile_remains_unmarked_and_writable(self):
        other = self.root.parent / "ordinary/data/rigarus.db"
        storage.initialize_database(other)
        with closing(storage.connect(other)) as c, c:
            self.assertEqual(type(c), sqlite3.Connection)
            c.execute("UPDATE DemoProjects SET Note='SYN normal save'")
        with closing(storage.connect(other)) as c:
            self.assertEqual(
                c.execute("SELECT Note FROM DemoProjects").fetchone()[0],
                "SYN normal save",
            )
        self.assertFalse((other.parent.parent / "compatibility").exists())
