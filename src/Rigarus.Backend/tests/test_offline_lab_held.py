"""S2 private adapter tests; source tests do not qualify the packaged runtime."""

import json
import os
import sqlite3
import tempfile
import threading
from types import SimpleNamespace
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from rigarus_backend.compatibility import Scope, create_synthetic_profile
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.maintenance_attestation import Session
from rigarus_backend.offline_lab import LabPipe, lab_inventory, seed_lab, worker_cli
from rigarus_backend.schema_registry import dependencies


class HeldTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rigarus-s2-unit-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "profile"
        create_synthetic_profile(self.root)
        self.env = patch.dict(
            os.environ,
            RIGARUS_C0_TEST="1",
            RIGARUS_C1_TEST="1",
            RIGARUS_S2_TEST="1",
            RIGARUS_SMOKE_DATA_ROOT=str(self.root),
        )
        self.env.start()
        self.addCleanup(self.env.stop)
        self.scope = Scope(self.root)
        self.request = str(uuid4())
        self.before = self.digest()

    def digest(self):
        with closing(sqlite3.connect(self.root / "data/rigarus.db")) as c:
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            return logical_digest(c)

    def tearDown(self):
        self.assertEqual(self.digest(), self.before)

    def test_live_capture_keeps_same_lease_and_reservation(self):
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            self.assertEqual(
                len(dependencies(session.connection)["external_triggers"]), 2
            )
            pair = session._lease.handle, session.connection
            phases = []

            def hook(phase):
                phases.append(phase)
                self.assertEqual(pair, (session._lease.handle, session.connection))
                session._assert_lab_held()
                with closing(sqlite3.connect(self.scope.db, timeout=0.01)) as writer:
                    with self.assertRaises(sqlite3.OperationalError) as error:
                        writer.execute("UPDATE DemoProjects SET Note='forbidden'")
                    self.assertEqual(
                        error.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY
                    )

            with patch.object(
                Scope, "capture", side_effect=AssertionError("public capture")
            ):
                proof = self.scope._capture_held(self.request, session, _hook=hook)
            self.assertEqual(proof["logical_sha256"], self.before)
            self.assertEqual(phases, ["reserved", "flushed", "verified"])
            self.assertEqual(
                (session._reader_opens, session._reader_closes, session._readers),
                (1, 1, 0),
            )
            session._assert_lab_held()
        with self.assertRaisesRegex(sqlite3.Error, "S2_SESSION_NOT_LIVE"):
            session._assert_lab_held()

    def test_serialized_unentered_and_closed_session_rejected(self):
        for value in ({"session": "forged"}, Session(self.root)):
            with self.assertRaises(sqlite3.Error):
                self.scope._capture_held(self.request, value)
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
        with self.assertRaises(sqlite3.Error):
            self.scope._capture_held(self.request, session)
        self.assertFalse((self.root / "compatibility").exists())

    def test_thread_mismatch_rejected_before_sql(self):
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            errors = []

            def other_thread():
                try:
                    session._assert_lab_held()
                except Exception as error:
                    errors.append(str(error))

            worker = threading.Thread(target=other_thread)
            worker.start()
            worker.join(2)
            self.assertEqual(errors, ["S2_OWNER_MISMATCH"])

    def test_commit_rollback_pragma_and_dml_revoke(self):
        for sql in (
            "COMMIT",
            "ROLLBACK",
            "PRAGMA foreign_keys=OFF",
            "UPDATE DemoProjects SET Note='forbidden'",
            "CREATE TABLE forbidden(x)",
        ):
            with self.subTest(sql=sql), Session._fresh_lab(self.root) as session:
                session._seal_lab()
                with self.assertRaises(sqlite3.Error):
                    session.connection.execute(sql)
                with self.assertRaisesRegex(sqlite3.Error, "S2_RESOURCE_LOST"):
                    session._assert_lab_held()

    def test_expiration_and_cancel_do_not_publish_success(self):
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            session.deadline = 0
            with self.assertRaisesRegex(sqlite3.Error, "S2_DEADLINE"):
                self.scope._capture_held(self.request, session)
        self.assertFalse((self.root / "compatibility").exists())
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            with self.assertRaisesRegex(sqlite3.Error, "S2_CANCELLED"):
                self.scope._capture_held(self.request, session, cancel=lambda: True)

    def test_cancellation_mid_capture_retains_original_attempt(self):
        cancelled = []
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            with self.assertRaisesRegex(sqlite3.Error, "S2_CANCELLED"):
                self.scope._capture_held(
                    self.request,
                    session,
                    cancel=lambda: bool(cancelled),
                    _hook=lambda _: cancelled.append(True),
                )
        attempt = json.loads((self.root / "compatibility/attempt.json").read_text())
        self.assertEqual(attempt["request_id"], self.request)
        self.assertFalse((self.root / "compatibility/result.json").exists())

    def test_unknown_file_is_preserved_and_rejected(self):
        path = self.root / "unknown-pending.json"
        path.write_bytes(b"original evidence")
        with self.assertRaisesRegex(sqlite3.Error, "S2_UNKNOWN_ROOT_STATE"):
            lab_inventory(self.root)
        self.assertEqual(path.read_bytes(), b"original evidence")

    def test_wal_seed_proves_committed_data_outside_main_and_backups(self):
        keeper, witness = seed_lab(self.scope.db)
        try:
            self.before = witness["baseline_digest"]
            with Session._fresh_lab(self.root) as session:
                session._seal_lab()
                proof = self.scope._capture_held(self.request, session)
                self.assertEqual(proof["logical_sha256"], self.before)
            with closing(
                sqlite3.connect(
                    self.root / "compatibility/safety" / (self.request + ".sqlite")
                )
            ) as c:
                self.assertEqual(
                    c.execute(
                        "SELECT seq FROM sqlite_sequence WHERE name='Employees'"
                    ).fetchone(),
                    (1010,),
                )
                self.assertEqual(
                    c.execute("SELECT count(*) FROM DayDraftMembers").fetchone(), (1,)
                )
                self.assertEqual(
                    c.execute(
                        "SELECT count(*) FROM AssignmentStaffingMembers"
                    ).fetchone(),
                    (1,),
                )
        finally:
            keeper.close()

    def test_second_capture_cannot_adopt_prior_safety_point(self):
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            self.scope._capture_held(self.request, session)
        with Session._fresh_lab(self.root) as second:
            second._seal_lab()
            with self.assertRaisesRegex(sqlite3.Error, "S2_PRIOR_ATTEMPT"):
                self.scope._capture_held(self.request, second)

    def test_failure_hooks_keep_unsealed_evidence_and_digest(self):
        # Each subcase has its own fresh profile; there is no retry/adoption.
        for fault in ("BackupWrite", "Sync", "Readback", "Verify"):
            root = self.root.parent / fault
            create_synthetic_profile(root)
            with patch.dict(os.environ, RIGARUS_SMOKE_DATA_ROOT=str(root)):
                with Session._fresh_lab(root) as session:
                    session._seal_lab()
                    with self.assertRaises((OSError, sqlite3.Error)):
                        session.scope._capture_held(self.request, session, _fault=fault)
                self.assertTrue(
                    (
                        root / "compatibility/safety" / (self.request + ".sqlite")
                    ).exists()
                )
                self.assertFalse((root / "compatibility/result.json").exists())

    def test_read_only_reopen_cannot_be_promoted_to_held(self):
        session = Session(self.root)
        try:
            session._inspect_lab_enter()
            with self.assertRaisesRegex(sqlite3.Error, "S2_REOPEN_READ_ONLY"):
                session._seal_lab()
            self.assertEqual(session.digest, self.before)
        finally:
            session.__exit__()

    def test_disk_budget_refuses_before_output_without_source_change(self):
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()
            with patch(
                "rigarus_backend.compatibility.shutil.disk_usage",
                return_value=SimpleNamespace(free=0),
            ):
                with self.assertRaisesRegex(sqlite3.Error, "C0_SPACE"):
                    self.scope._capture_held(self.request, session)
        self.assertTrue((self.root / "compatibility/attempt.json").exists())
        self.assertEqual(list((self.root / "compatibility/safety").iterdir()), [])

    def test_new_output_and_ancestors_cannot_be_replaced_during_held_verify(self):
        with Session._fresh_lab(self.root) as session:
            session._seal_lab()

            def phase(name):
                if name == "flushed":
                    path = (
                        self.root / "compatibility/safety" / (self.request + ".sqlite")
                    )
                    with self.assertRaises(OSError):
                        path.rename(path.with_suffix(".unexpected"))
                    with self.assertRaises(OSError):
                        path.parent.rename(path.parent.with_name("unexpected"))
                    with self.assertRaises(OSError):
                        self.scope.db.rename(self.scope.db.with_suffix(".unexpected"))
                    with self.assertRaises(OSError):
                        self.scope.db.parent.rename(self.root / "unexpected-data")

            proof = self.scope._capture_held(self.request, session, _hook=phase)
            self.assertEqual(proof["logical_sha256"], self.before)


class PipeTests(unittest.TestCase):
    def test_disabled_worker_never_reads_a_profile_or_starts_http(self):
        output = bytearray()

        def write(data):
            output.extend(data)
            return len(data)

        with (
            patch.dict(os.environ, {"RIGARUS_S2_TEST": "0"}),
            patch("rigarus_backend.offline_lab.LabOutput._write", side_effect=write),
            patch(
                "rigarus_backend.compatibility.create_synthetic_profile",
                side_effect=AssertionError("must not construct"),
            ),
        ):
            self.assertEqual(worker_cli(), 2)
        value = json.loads(output)
        self.assertEqual(value["state"], "Blocked")
        self.assertFalse(value["lab_evidence_held"])
        self.assertFalse(value["migration_allowed"])

    def pipe(self):
        reader, writer = os.pipe()
        self.addCleanup(os.close, reader)
        self.addCleanup(os.close, writer)
        with patch("sys.stdin", SimpleNamespace(fileno=lambda: reader)):
            pipe = LabPipe(threading.Event())
        return pipe, writer

    def test_pipe_preserves_separate_messages_without_buffered_stdin(self):
        pipe, writer = self.pipe()
        os.write(writer, b"first\nsecond\n")
        self.assertEqual(pipe.line(), b"first\n")
        self.assertEqual(pipe.line(), b"second\n")

    def test_pipe_cancel_has_bounded_exit(self):
        pipe, _ = self.pipe()
        pipe.stop.set()
        with self.assertRaisesRegex(ValueError, "S2_PIPE_STOPPED"):
            pipe.line()

    def test_pipe_limit_and_initial_deadline_rejected(self):
        pipe, _ = self.pipe()
        with self.assertRaisesRegex(sqlite3.Error, "S2_INIT_TIMEOUT"):
            pipe.line(0)
        pipe.buffer = bytearray(b"x" * 16385)
        with self.assertRaisesRegex(sqlite3.Error, "S2_PIPE_LIMIT"):
            pipe.line()


if __name__ == "__main__":
    unittest.main()
