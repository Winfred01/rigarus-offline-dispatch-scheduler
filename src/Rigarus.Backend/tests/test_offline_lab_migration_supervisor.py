"""Pure supervisor faults: all Native, process, clock and lab filesystem are fake."""

import ast
import copy
import io
import json
from pathlib import Path
import sqlite3
import subprocess
import unittest
from unittest.mock import Mock, patch

with (
    patch.object(sqlite3, "connect", side_effect=AssertionError("NO_SQLITE")),
    patch.object(subprocess, "Popen", side_effect=AssertionError("NO_PROCESS")),
):
    import offline_lab_migration_launcher as launcher


class FakeClock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now


class FakeHandle:
    def __init__(self):
        self.closed = False
        self.failure = None
        self.close_calls = 0

    def __int__(self):
        return 101

    def Close(self):
        self.close_calls += 1
        if self.failure:
            raise self.failure
        self.closed = True


class FakeStream:
    def __init__(self):
        self.closed = False
        self.failure = None

    def close(self):
        if self.failure:
            raise self.failure
        self.closed = True


class FakeThread:
    def __init__(self):
        self.alive = False
        self.joins = []

    def join(self, timeout):
        self.joins.append(timeout)

    def is_alive(self):
        return self.alive


class FakeProcess:
    def __init__(self):
        self.pid = 71
        self._handle = FakeHandle()
        self.alive = True
        self.returncode = None
        self.code = 0
        self.stdin, self.stdout, self.stderr = [FakeStream() for _ in range(3)]
        self.calls, self.waits = [], []
        self.kill_calls = 0
        self.effects = []
        self.wait_failure = self.kill_failure = None
        self.on_communicate = None
        self.out = json.dumps(
            dict(
                outcome="DescriptorObservedThenRolledBack",
                request_id="request-1",
                source_digest="same",
                final_digest="same",
                commit_count=0,
                migration_allowed=False,
                preparation_allowed=False,
                verified_quiescent=False,
            )
        ).encode()
        self.err = b""

    def communicate(self, input=None, timeout=None):
        self.calls.append((input, timeout))
        if not hasattr(self, "stdout_thread"):
            self.stdout_thread, self.stderr_thread = FakeThread(), FakeThread()
        if self.on_communicate:
            self.on_communicate()
        if self.effects:
            effect = self.effects.pop(0)
            if effect:
                raise effect
        if input is not None:
            self.alive = False
            self.returncode = self.code
        assert not self.alive, "FAKE_DRAIN_ONLY_AFTER_EXIT"
        return self.out, self.err

    def kill(self):
        self.kill_calls += 1
        if self.kill_failure:
            raise self.kill_failure
        self.alive = False
        self.returncode = 1

    def wait(self, timeout):
        self.waits.append(timeout)
        if self.wait_failure:
            raise self.wait_failure
        if self.alive:
            raise subprocess.TimeoutExpired("owned", timeout)
        return self.returncode


class FakeNative:
    def __init__(self, process):
        self.process = process
        self.generation = 100
        self.pid = process.pid
        self.image_sha = "b" * 64
        self.failure = None

    def state(self, handle):
        if self.failure:
            raise self.failure
        assert handle == 101 and not self.process._handle.closed
        return dict(
            pid=self.pid,
            created=self.generation,
            alive=self.process.alive,
            exit_code=self.process.returncode,
        )

    def info(self, handle):
        return self.state(handle) | dict(image_sha=self.image_sha)


class FakeFile(io.BytesIO):
    def __init__(self, fs, name):
        super().__init__()
        self.fs, self.name = fs, name

    def fileno(self):
        return 9

    def close(self):
        if not self.closed:
            self.fs.files[self.name] = self.getvalue()
        super().close()


class FakePath:
    def __init__(self, fs, name="evidence"):
        self.fs, self.name = fs, name

    def __truediv__(self, name):
        return FakePath(self.fs, self.name + "/" + name)

    def __str__(self):
        return self.name

    def mkdir(self, parents=False, exist_ok=False):
        if self.name in self.fs.directories and not exist_ok:
            raise FileExistsError("FAKE_DIRECTORY_EXISTS")
        self.fs.directories.add(self.name)

    def open(self, mode):
        assert mode == "xb"
        if self.name in self.fs.files:
            raise FileExistsError("FAKE_FILE_EXISTS")
        return FakeFile(self.fs, self.name)


class FakeFS:
    def __init__(self):
        self.files, self.directories = {}, set()
        self.seals = []

    def seal(self, path, value):
        if path.name in self.files:
            raise FileExistsError("FAKE_SEALED_EXISTS")
        self.files[path.name] = json.dumps(value).encode()
        self.seals.append((path.name, copy.deepcopy(value)))


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.process = FakeProcess()
        self.native = FakeNative(self.process)
        self.clock = FakeClock()
        self.factory = Mock(return_value=self.process)
        self.native_factory = Mock(return_value=self.native)
        self.request = dict(request_id="request-1", operation="ConstructDescriptor")
        self.make_request = Mock(return_value=self.request)
        self.patches = [
            patch.object(sqlite3, "connect", side_effect=AssertionError("NO_SQLITE")),
            patch.object(launcher.subprocess, "Popen", self.factory),
            patch.object(launcher, "Native", self.native_factory),
            patch.object(launcher, "created", return_value=100),
            patch.object(launcher, "sha", return_value="b" * 64),
            patch.object(launcher, "monotonic", self.clock),
            patch.object(launcher, "UNRESOLVED_WORKERS", []),
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

    def run_owned(self):
        return launcher._supervise({}, self.make_request)

    def fresh_process(self):
        self.process = FakeProcess()
        self.native = FakeNative(self.process)
        self.factory.reset_mock()
        self.factory.return_value = self.process
        self.native_factory.return_value = self.native

    def assert_one_input(self):
        self.assertEqual(self.factory.call_count, 1)
        inputs = [v for v, _ in self.process.calls if v is not None]
        self.assertLessEqual(len(inputs), 1)
        if inputs:
            self.assertEqual(json.loads(inputs[0]), self.request)

    def test_normal_exit_wait_readers_streams_and_handle(self):
        run = self.run_owned()
        self.assertIsNone(run.error)
        self.assertTrue(run.data["popen_attempted"])
        self.assertTrue(run.data["popen_created"])
        self.assertTrue(run.data["request_sent"])
        self.assertTrue(run.data["communicate_completed"])
        self.assertTrue(run.data["wait_completed"])
        self.assertTrue(run.data["observed_process_exit"])
        self.assertEqual(run.data["exit_code"], 0)
        self.assertEqual(run.data["cleanup_state"], "Complete")
        self.assertEqual(run.data["residual_owned_process_state"], "ExitedObserved")
        self.assertEqual(run.data["owned_handle_close_status"], "ClosedObserved")
        self.assertTrue(
            all(
                x == "ClosedObserved"
                for x in run.data["owned_stream_close_status"].values()
            )
        )
        self.assertEqual(self.process.kill_calls, 0)
        self.assert_one_input()

    def test_popen_failure_never_constructs_request(self):
        primary = OSError("original spawn failure")
        self.factory.side_effect = primary
        run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertFalse(run.data["popen_created"])
        self.assertEqual(run.data["first_failure_stage"], "Popen")
        self.assertEqual(run.data["cleanup_state"], "NoReturnedProcess")
        self.assertEqual(run.data["residual_owned_process_state"], "NotObserved")
        self.make_request.assert_not_called()

    def test_early_creation_query_failure_stops_owned_worker(self):
        primary = OSError("original creation query")
        with patch.object(launcher, "created", side_effect=primary):
            run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertEqual(run.data["first_failure_stage"], "ChildIdentity")
        self.assertFalse(run.data["request_constructed"])
        self.assertFalse(run.data["request_sent"])
        self.assertTrue(run.data["controlled_stop_attempted"])
        self.assertEqual(run.data["cleanup_state"], "Complete")
        self.assertEqual(self.process.calls[0][0], None)
        self.assert_one_input()

    def test_request_factory_failure_has_cleanup(self):
        primary = ValueError("original factory")
        self.make_request.side_effect = primary
        run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertEqual(run.data["first_failure_stage"], "RequestConstruction")
        self.assertEqual(run.data["cleanup_state"], "Complete")
        self.assertFalse(run.data["communicate_started"])
        self.assert_one_input()

    def test_wrong_image_refuses_input_but_cleans_exact_owned_process(self):
        self.native.image_sha = "x" * 64
        run = self.run_owned()
        self.assertIsInstance(run.error, AssertionError)
        self.assertFalse(run.data["request_sent"])
        self.assertTrue(run.data["observed_process_exit"])
        self.make_request.assert_not_called()

    def test_stdin_write_failure_keeps_delivery_unknown_and_never_resends(self):
        primary = BrokenPipeError("original input")
        self.process.effects = [primary]
        run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertIsNone(run.data["request_sent"])
        self.assertEqual(run.data["request_delivery"], "Unknown")
        self.assertEqual(run.data["cleanup_state"], "Complete")
        self.assert_one_input()

    def test_general_communicate_error_keeps_original_request(self):
        primary = RuntimeError("original transport")
        self.process.effects = [primary]
        run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertIs(run.data["original_request"], self.request)
        self.assertFalse(run.data["communicate_completed"])
        self.assertEqual(self.make_request.call_count, 1)
        self.assert_one_input()

    def test_timeout_partial_bytes_and_one_drain_without_input(self):
        primary = subprocess.TimeoutExpired(
            "owned", 40, output=b"partial", stderr=b"err"
        )
        self.process.effects = [primary, RuntimeError("drain failed")]
        run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertTrue(run.data["timeout_observed"])
        self.assertEqual(run.stdout, b"partial")
        self.assertEqual(run.data["stdout_collection"], "Partial")
        self.assert_one_input()

    def test_nonzero_exit_keeps_strict_assertion_and_exit_evidence(self):
        self.process.code = 2
        run = self.run_owned()
        self.assertIsInstance(run.error, AssertionError)
        self.assertEqual(run.data["exit_code"], 2)
        self.assertTrue(run.data["observed_process_exit"])
        self.assertEqual(self.process.kill_calls, 0)

    def test_exited_invalid_json_has_cleanup(self):
        self.process.out = b"{invalid"
        run = self.run_owned()
        self.assertIsInstance(run.error, json.JSONDecodeError)
        self.assertEqual(run.data["first_failure_stage"], "StrictResult")
        self.assertEqual(run.data["cleanup_state"], "Complete")

    def test_output_size_budget_not_relaxed(self):
        for name in ("out", "err"):
            with self.subTest(name=name):
                self.fresh_process()
                setattr(self.process, name, b"x" * 65537)
                self.assertIsInstance(self.run_owned().error, AssertionError)

    def test_secondary_cleanup_failures_never_replace_primary(self):
        primary = RuntimeError("primary transport")
        secondary = OSError("secondary stop")
        self.process.effects = [primary]
        self.process.kill_failure = secondary
        self.process.wait_failure = TimeoutError("secondary wait")
        run = self.run_owned()
        self.assertIs(run.error, primary)
        stages = [v["stage"] for v in run.data["secondary_failures"]]
        self.assertIn("ControlledStop", stages)
        self.assertIn("WaitExit", stages)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")
        self.assertFalse(self.process._handle.closed)
        self.assertIn(self.process, launcher.UNRESOLVED_WORKERS)

    def test_wait_failure_cannot_claim_exit(self):
        self.process.wait_failure = TimeoutError("wait unknown")
        run = self.run_owned()
        self.assertFalse(run.data["wait_completed"])
        self.assertFalse(run.data["observed_process_exit"])
        self.assertEqual(run.data["residual_owned_process_state"], "Unknown")
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")
        self.assertFalse(self.process._handle.closed)

    def test_stream_close_failure_not_cleanup_pass(self):
        self.process.stdout.failure = OSError("close")
        run = self.run_owned()
        self.assertIsInstance(run.error, OSError)
        self.assertEqual(run.data["owned_stream_close_status"]["stdout"], "Unknown")
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_handle_close_failure_separate_from_observed_exit(self):
        self.process._handle.failure = OSError("handle close")
        run = self.run_owned()
        self.assertTrue(run.data["observed_process_exit"])
        self.assertEqual(run.data["owned_handle_close_status"], "Unknown")
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_generation_change_refuses_control_and_cleanup_success(self):
        def changed():
            self.native.generation = 200
            raise RuntimeError("transport primary")

        self.process.on_communicate = changed
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertFalse(run.data["observed_process_exit"])
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")
        self.assert_one_input()

    def test_unknown_pid_never_terminated(self):
        self.native.pid = 999
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertFalse(run.data["communicate_started"])
        self.assertEqual(run.data["residual_owned_process_state"], "Unknown")

    def test_replaced_handle_never_terminated_or_closed(self):
        original = self.process._handle

        def replaced():
            self.process._handle = FakeHandle()
            raise RuntimeError("primary")

        self.process.on_communicate = replaced
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertFalse(original.closed)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_lost_identity_observer_does_not_guess_cleanup(self):
        self.native.failure = OSError("native query")
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertFalse(run.data["observed_process_exit"])
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_reader_join_failure_does_not_close_under_reader(self):
        def reader_alive():
            self.process.stdout_thread.alive = True

        self.process.on_communicate = reader_alive
        run = self.run_owned()
        self.assertEqual(run.data["launcher_reader_threads"]["stdout"], "Unknown")
        self.assertFalse(self.process.stdout.closed)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_single_shared_cleanup_deadline(self):
        self.process.effects = [subprocess.TimeoutExpired("owned", 40)]
        original_kill = self.process.kill

        def slow_kill():
            original_kill()
            self.clock.now += 7

        self.process.kill = slow_kill
        run = self.run_owned()
        self.assertIsInstance(run.error, subprocess.TimeoutExpired)
        self.assertEqual(self.process.calls[0][1], 40)
        self.assertEqual(self.process.waits, [1])
        self.assertEqual(self.process.calls[1], (None, 1))
        self.assertTrue(all(v <= 1 for v in self.process.stdout_thread.joins))

    def test_expired_cleanup_does_not_get_another_eight_seconds(self):
        self.process.effects = [OSError("transport")]

        def slow_kill():
            self.clock.now += 8

        self.process.kill = slow_kill
        run = self.run_owned()
        self.assertEqual(self.process.waits, [])
        self.assertEqual(len(self.process.calls), 1)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_worker_internals_and_wal_remain_unknown_after_clean_exit(self):
        run = self.run_owned()
        self.assertIn("WorkerInternalThreadJoin", run.data["unknown_observations"])
        self.assertIn("WorkerInternalCloseHandle", run.data["unknown_observations"])
        self.assertIn("SQLiteWALSHM", run.data["unknown_observations"])
        self.assertIn("LauncherOwnProcessExit", run.data["unknown_observations"])

    def test_every_original_result_assertion_remains_strict(self):
        for key, value in (
            ("request_id", "replacement"),
            ("outcome", "Other"),
            ("final_digest", "different"),
            ("commit_count", 1),
            ("migration_allowed", True),
            ("preparation_allowed", True),
            ("verified_quiescent", True),
        ):
            with self.subTest(key=key):
                self.fresh_process()
                data = json.loads(self.process.out)
                data[key] = value
                self.process.out = json.dumps(data).encode()
                run = self.run_owned()
                self.assertIsInstance(run.error, AssertionError)
                self.assertIsNone(run.data["request_sent"])
                self.assert_one_input()

    def test_falsey_integer_authority_flags_are_not_false(self):
        data = json.loads(self.process.out)
        data["migration_allowed"] = 0
        self.process.out = json.dumps(data).encode()
        self.assertIsInstance(self.run_owned().error, AssertionError)

    def test_unexpected_live_after_transport_cannot_pass(self):
        original = self.process.communicate

        def faulty(*args, **kwargs):
            result = original(*args, **kwargs)
            self.process.alive = True
            return result

        self.process.communicate = faulty
        run = self.run_owned()
        self.assertIsInstance(run.error, AssertionError)
        self.assertTrue(run.data["forced"])

    def test_process_exit_query_must_match_wait_code(self):
        self.process.wait = Mock(return_value=123)
        run = self.run_owned()
        self.assertFalse(run.data["observed_process_exit"])
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_evidence_saved_when_popen_failed_without_faking_exit(self):
        fs = FakeFS()
        self.factory.side_effect = OSError("spawn")
        run = self.run_owned()
        with (
            patch.object(launcher, "EVIDENCE", FakePath(fs)),
            patch.object(launcher, "sealed_json", fs.seal),
        ):
            with self.assertRaises(OSError):
                launcher._save_run("lab", "request-1", run)
        saved = fs.seals[0][1]
        self.assertFalse(saved["observed_process_exit"])
        self.assertFalse(saved["popen_created"])
        self.assertEqual(saved["request_id"], "request-1")

    def test_evidence_failure_cannot_replace_original_transport_error(self):
        primary = RuntimeError("original")
        self.process.effects = [primary]
        run = self.run_owned()
        fs = FakeFS()
        with (
            patch.object(launcher, "EVIDENCE", FakePath(fs)),
            patch.object(
                launcher, "sealed_json", side_effect=OSError("secondary seal")
            ),
            patch.object(launcher.os, "fsync", side_effect=OSError("secondary sync")),
        ):
            with self.assertRaises(RuntimeError) as caught:
                launcher._save_run("lab", "request-1", run)
        self.assertIs(caught.exception, primary)
        self.assertIn(
            "SaveObservation", [v["stage"] for v in run.data["secondary_failures"]]
        )

    def test_clean_run_with_failed_evidence_cannot_pass(self):
        run = self.run_owned()
        with (
            patch.object(launcher, "sealed_json", side_effect=OSError("seal")),
            patch.object(launcher, "EVIDENCE", FakePath(FakeFS())),
            patch.object(launcher.os, "fsync"),
        ):
            with self.assertRaises(OSError):
                launcher._save_run("lab", "request-1", run)

    def fake_rehearse(self, fs, *, fail_after=False):
        self.request.update(
            format=launcher.FORMAT,
            lab_id="lab",
            constructor_id="constructor",
            container_id=[1, 2],
            parent_pid=55,
            parent_created=100,
            build_commit="a" * 40,
            exe_sha256="b" * 64,
        )

        def verified_after_guard(*args):
            self.assertIn("evidence/single-rehearsal.json", fs.files)
            if fail_after and self.factory.called:
                raise ValueError("post-package mismatch")

        with (
            patch.object(launcher, "EVIDENCE", FakePath(fs)),
            patch.object(launcher, "sealed_json", fs.seal),
            patch.object(
                launcher.r0, "verify", side_effect=verified_after_guard
            ) as verify,
            patch.object(launcher, "physical", return_value=[1, 2]),
            patch.object(launcher.os, "getpid", return_value=55),
            patch.object(launcher.os, "fsync"),
            patch.object(launcher, "commit", return_value="a" * 40),
            patch.object(
                launcher, "uuid4", side_effect=["lab", "request-1", "constructor"]
            ) as uuids,
            patch("builtins.print"),
        ):
            launcher.rehearse()
            return verify, uuids

    def test_rehearse_keeps_guard_then_verify_and_original_request_once(self):
        fs = FakeFS()
        verify, uuids = self.fake_rehearse(fs)
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(uuids.call_count, 3)
        self.assertEqual(fs.seals[0][0], "evidence/single-rehearsal.json")
        observed = fs.seals[-1][1]
        self.assertEqual(observed["original_request"], self.request)
        self.assert_one_input()

    def test_existing_guard_refuses_before_verify_or_popen(self):
        fs = FakeFS()
        fs.files["evidence/single-rehearsal.json"] = b"original"
        with self.assertRaises(FileExistsError):
            self.fake_rehearse(fs)
        self.factory.assert_not_called()
        self.assertEqual(fs.files["evidence/single-rehearsal.json"], b"original")

    def test_package_refusal_after_guard_never_dispatches(self):
        fs = FakeFS()
        with (
            patch.object(launcher, "EVIDENCE", FakePath(fs)),
            patch.object(launcher, "sealed_json", fs.seal),
            patch.object(launcher, "commit", return_value="a" * 40),
            patch.object(launcher, "uuid4", side_effect=["lab", "request-1"]),
            patch.object(launcher.r0, "verify", side_effect=ValueError("stamp")),
        ):
            with self.assertRaises(ValueError):
                launcher.rehearse()
        self.assertIn("evidence/single-rehearsal.json", fs.files)
        self.factory.assert_not_called()

    def test_ast_has_one_worker_popen_and_no_sqlite_or_worker_execution(self):
        tree = ast.parse(
            Path(launcher.__file__).read_text(encoding="utf-8", errors="strict")
        )
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        self.assertEqual(
            sum(
                isinstance(n.func, ast.Attribute) and n.func.attr == "Popen"
                for n in calls
            ),
            1,
        )
        self.assertFalse(
            any(
                isinstance(n.func, ast.Attribute)
                and n.func.attr in ("connect", "construct", "cli", "runtime")
                for n in calls
            )
        )

    def test_observation_errors_do_not_publish_exception_text_or_handles(self):
        self.process.effects = [OSError("private path and handle 12345")]
        run = self.run_owned()
        raw = json.dumps(run.data)
        self.assertNotIn("private path", raw)
        self.assertNotIn("12345", raw)

    def test_native_setup_failure_does_not_attempt_popen(self):
        self.native_factory.side_effect = OSError("native setup")
        run = self.run_owned()
        self.factory.assert_not_called()
        self.assertFalse(run.data["popen_attempted"])
        self.assertEqual(run.data["cleanup_state"], "NotCreated")

    def test_cross_query_generation_mismatch_never_stops_unknown_target(self):
        with patch.object(launcher, "created", return_value=200):
            run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")
        self.assertFalse(run.data["communicate_started"])

    def test_native_snapshots_contradict_never_stops_unknown_target(self):
        self.native.info = Mock(
            return_value=dict(pid=999, created=100, alive=True, image_sha="b" * 64)
        )
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_closed_original_handle_is_not_reopened_by_pid(self):
        self.process._handle.closed = True
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertFalse(run.data["observed_process_exit"])
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_missing_handle_never_guesses_pid_control(self):
        del self.process._handle
        run = self.run_owned()
        self.assertEqual(self.process.kill_calls, 0)
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_non_integer_native_identity_fails_closed(self):
        for key, value in (
            ("generation", None),
            ("generation", True),
            ("pid", True),
            ("pid", 0),
        ):
            with self.subTest(key=key):
                self.fresh_process()
                setattr(self.native, key, value)
                run = self.run_owned()
                self.assertFalse(run.data["request_sent"])
                self.assertFalse(run.data["observed_process_exit"])
                self.assertEqual(self.process.kill_calls, 0)

    def test_keyboard_interrupt_still_has_cleanup_and_original_error(self):
        primary = KeyboardInterrupt()
        self.process.effects = [primary]
        run = self.run_owned()
        self.assertIs(run.error, primary)
        self.assertEqual(run.data["cleanup_state"], "Complete")
        self.assert_one_input()

    def test_drain_is_explicitly_not_a_second_request(self):
        self.process.effects = [OSError("input")]
        run = self.run_owned()
        self.assertTrue(run.data["drain_started"])
        self.assertTrue(run.data["drain_completed"])
        self.assertIsNone(run.data["request_sent"])
        self.assert_one_input()

    def test_wait_boolean_cannot_be_an_exit_code(self):
        self.process.code = 1
        self.process.wait = Mock(return_value=True)
        run = self.run_owned()
        self.assertFalse(run.data["observed_process_exit"])
        self.assertEqual(run.data["cleanup_state"], "INCONCLUSIVE")

    def test_original_exception_retains_available_observation_if_seal_fails(self):
        primary = RuntimeError("original")
        self.factory.side_effect = primary
        run = self.run_owned()
        with patch.object(launcher, "sealed_json", side_effect=OSError("cannot seal")):
            with self.assertRaises(RuntimeError) as caught:
                launcher._save_run("lab", "request-1", run)
        self.assertIs(caught.exception, primary)
        self.assertIs(primary.supervisor_observation, run.data)
        self.assertEqual(run.data["first_failure_stage"], "Popen")

    def test_incomplete_observation_without_exception_cannot_report_success(self):
        run = launcher._Run()
        fs = FakeFS()
        with (
            patch.object(launcher, "EVIDENCE", FakePath(fs)),
            patch.object(launcher, "sealed_json", fs.seal),
        ):
            with self.assertRaisesRegex(AssertionError, "S3_SUPERVISOR_INCOMPLETE"):
                launcher._save_run("lab", "request-1", run)
        self.assertEqual(fs.seals[0][1]["first_failure_stage"], "SupervisorIncomplete")

    def test_pid_capture_failure_still_records_popen_created(self):
        class MissingPid(FakeProcess):
            def __init__(self):
                super().__init__()
                del self.pid

        self.factory.return_value = MissingPid()
        run = self.run_owned()
        self.assertTrue(run.data["popen_created"])
        self.assertEqual(run.data["first_failure_stage"], "PopenCapture")
        self.assertFalse(run.data["observed_process_exit"])

    def test_post_package_observation_failure_retains_exit_and_request(self):
        fs = FakeFS()
        with self.assertRaisesRegex(ValueError, "post-package mismatch"):
            self.fake_rehearse(fs, fail_after=True)
        data = fs.seals[-1][1]
        self.assertEqual(data["first_failure_stage"], "PostPackageVerify")
        self.assertTrue(data["observed_process_exit"])
        self.assertEqual(data["original_request"], self.request)
        self.assert_one_input()

    def test_early_worker_exit_does_not_send_or_assume_success(self):
        self.process.alive = False
        self.process.returncode = 2
        run = self.run_owned()
        self.assertIsInstance(run.error, AssertionError)
        self.assertFalse(run.data["request_sent"])
        self.assertTrue(run.data["observed_process_exit"])
        self.assertEqual(self.process.kill_calls, 0)
        self.assert_one_input()


if __name__ == "__main__":
    unittest.main()
