"""Pure evidence-wrapper contracts; never call run_once/child/native case.run."""

from types import SimpleNamespace
import ast
from pathlib import Path
import unittest
from unittest.mock import patch

import native_pipe_a as probe


class DriverTests(unittest.TestCase):
    def test_identity_snapshot_distinguishes_without_weakening_matches(self):
        attempt = dict(execution="original", parent_pid=11)
        snap = probe.identity_snapshot("original", attempt, 22, 33)
        self.assertTrue(snap["execution_match"])
        self.assertFalse(snap["parent_match"])
        self.assertEqual(snap["expected_parent"], 11)

    def test_supervisor_timeout_never_waits_a_second_budget(self):
        events = []

        def wait(timeout):
            events.append(("wait", timeout))
            raise probe.subprocess.TimeoutExpired("owned", timeout)

        process = SimpleNamespace(
            wait=wait, terminate=lambda: events.append("terminate"), poll=lambda: None
        )
        self.assertEqual(probe.observe_exit(process), (None, True))
        self.assertEqual(events, [("wait", 8), "terminate"])

    def test_git_metadata_uses_explicit_utf8_before_native_launch(self):
        with patch.object(
            probe.subprocess, "check_output", return_value="synthetic-common\n"
        ) as command:
            self.assertEqual(
                probe.git("rev-parse", "--git-common-dir"), "synthetic-common"
            )
        self.assertEqual(command.call_args.kwargs["encoding"], "utf-8")
        self.assertTrue(command.call_args.kwargs["text"])

    def trace(self):
        self.error = 88
        self.restored = []
        return probe.Trace(lambda: self.error, self.restored.append)

    def test_cancel_success_preserves_return_args_and_cached_error(self):
        trace = self.trace()
        trace.origin = "send"
        calls = []

        def api(*args):
            calls.append(args)
            return 1

        result = trace.call("CancelSynchronousIo", api, (123,))
        self.assertEqual(result, 1)
        self.assertEqual(calls, [(123,)])
        self.assertEqual(self.restored, [88])
        self.assertEqual(trace.events[-1]["error"], 0)
        self.assertEqual(trace.events[-1]["origin"], "send")

    def test_first_success_then_not_found_is_not_whitelisted(self):
        trace = self.trace()
        trace.origin = "send"
        trace.call("CancelSynchronousIo", lambda _: 1, (123,))
        trace.origin, self.error = "close", 1168
        self.assertEqual(trace.call("CancelSynchronousIo", lambda _: 0, (123,)), 0)
        returned = [e for e in trace.events if e["kind"].endswith("Return")]
        self.assertEqual([e["error"] for e in returned], [0, 1168])
        self.assertEqual([e["ordinal"] for e in returned], [1, 2])
        self.assertEqual(self.restored[-1], 1168)

    def test_io_error_preserves_995_and_written_count(self):
        trace = self.trace()
        self.error = 995
        count = SimpleNamespace(_obj=SimpleNamespace(value=0))
        self.assertEqual(
            trace.call("WriteFile", lambda *args: 0, (123, None, 60000, count, None)), 0
        )
        self.assertEqual(trace.events[-1]["error"], 995)
        self.assertEqual(trace.events[-1]["written"], 0)
        self.assertEqual(self.restored, [995])

    def test_kernel_proxy_calls_each_original_once(self):
        trace = self.trace()
        calls = []
        raw = SimpleNamespace(CloseHandle=lambda h: calls.append(h) or 1)
        wrapped = probe.KernelProbe(raw, trace)
        self.assertEqual(wrapped.CloseHandle(123), 1)
        self.assertEqual(calls, [123])
        self.assertEqual(trace.native_calls["CloseHandle"], 1)

    def test_queue_probe_retains_same_ticket_and_operation(self):
        trace = self.trace()
        calls = []
        ticket = dict(done=SimpleNamespace(is_set=lambda: False), error=None)
        raw = SimpleNamespace(put_nowait=lambda value: calls.append(value))
        probe.QueueProbe(raw, trace).put_nowait(ticket)
        self.assertIs(calls[0], ticket)
        self.assertIs(trace.tickets[0], ticket)
        self.assertEqual(trace.ticket(), dict(done=False, error=None))

    def test_original_native_method_is_inherited_unchanged(self):
        # Inspect the wrapper rather than importing the native suite/backend.
        tree = ast.parse(Path(probe.__file__).read_text(encoding="utf-8"))
        wrapper = next(
            n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "case"
        )
        body = next(n for n in wrapper.body if isinstance(n, ast.ClassDef))
        self.assertEqual(ast.unparse(body.bases[0]), "original.OutputTests")
        self.assertNotIn(
            probe.METHOD, [n.name for n in body.body if isinstance(n, ast.FunctionDef)]
        )
        self.assertIsNone(probe.original)
        self.assertIsNone(probe.LabOutput)

    def test_api_exception_is_not_replaced(self):
        trace = self.trace()
        error = ValueError("synthetic")

        def fail(_):
            raise error

        with self.assertRaises(ValueError) as actual:
            trace.call("CancelSynchronousIo", fail, (123,))
        self.assertIs(actual.exception, error)
        self.assertEqual(self.restored, [])

    def test_event_bounds_mark_overflow(self):
        trace = self.trace()
        for _ in range(130):
            trace.add("synthetic")
        self.assertEqual(len(trace.events), 128)
        self.assertEqual(trace.overflow, 2)


if __name__ == "__main__":
    unittest.main()
