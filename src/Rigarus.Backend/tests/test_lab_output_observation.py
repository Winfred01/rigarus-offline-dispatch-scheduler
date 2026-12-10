"""Pure fake kernel/thread tests: never initialize LabOutput or create a pipe."""

from queue import Queue
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from rigarus_backend import offline_lab as lab
from rigarus_backend.compatibility import CompatibilityError


class Flag:
    def __init__(self, value=False):
        self.value = value

    def is_set(self):
        return self.value

    def set(self):
        self.value = True

    def clear(self):
        self.value = False


class FakeThread:
    def __init__(self, joined=True):
        self.alive = True
        self.joined = joined
        self.waits = []

    def is_alive(self):
        return self.alive

    def join(self, budget):
        self.waits.append(budget)
        if self.joined:
            self.alive = False


class ObservationTests(unittest.TestCase):
    def output(self, cancellations=(True, False), joined=True, release=True):
        output = object.__new__(lab.LabOutput)
        output._reset_observation()
        output.handle = 123  # Fake only; never passed to a real kernel API.
        output.thread = FakeThread(joined)
        output.active, output.stop = Flag(True), Flag()
        output.closed = output.poisoned = False
        output.cancel_result = output.last_error = None
        self.calls = []
        results = iter(cancellations)

        def cancel(handle):
            self.calls.append(("Cancel", handle))
            return next(results)

        def close(handle):
            self.calls.append(("Close", handle))
            return release

        output.k = SimpleNamespace(CancelSynchronousIo=cancel, CloseHandle=close)
        return output

    def test_first_success_then_close_not_found_remains_separate(self):
        output = self.output()
        with patch.object(lab.ctypes, "get_last_error", return_value=1168):
            output._cancel("send")
            self.assertTrue(output.close())
        attempts = output.observation["cancellations"]
        self.assertEqual([a["origin"] for a in attempts], ["send", "close"])
        self.assertEqual([a["error"] for a in attempts], [0, 1168])
        self.assertEqual(output.cancel_result, 1168)  # No behavior repair/whitelist.
        self.assertEqual(self.calls, [("Cancel", 123), ("Cancel", 123), ("Close", 123)])

    def test_first_not_found_never_implies_io_completion(self):
        output = self.output((False,))
        with patch.object(lab.ctypes, "get_last_error", return_value=1168):
            output._cancel("send")
        self.assertFalse(output.observation["cancellations"][0]["api_succeeded"])
        self.assertEqual(output.observation["ticket"], {})
        self.assertEqual(output.observation["io"], {})
        self.assertFalse(output.observation["thread_exited"])

    def test_active_before_io_does_not_prove_pending(self):
        output = self.output((False,))
        with patch.object(lab.ctypes, "get_last_error", return_value=1168):
            output._cancel("send")
        self.assertTrue(output.active.is_set())
        self.assertEqual(output.observation["io"], {})

    def test_completion_racing_cancel_stays_distinct(self):
        output = self.output((False,))
        output._observe("io", state="ReturnedSuccess", positive_write=True)
        output._observe("ticket", completed=True, error=None)
        with patch.object(lab.ctypes, "get_last_error", return_value=1168):
            output._cancel("close")
        self.assertTrue(output.observation["ticket"]["completed"])
        self.assertFalse(output.observation["cancellations"][0]["api_succeeded"])

    def test_unjoined_close_keeps_false_and_existing_budget(self):
        output = self.output((True,), joined=False)
        self.assertFalse(output.close())
        self.assertFalse(output.observation["cleanup"]["thread_exited"])
        self.assertEqual(output.thread.waits, [1])
        self.assertIsNone(output.handle)  # Preserve original cleanup, even on failure.
        calls = list(self.calls)
        self.assertFalse(output.close())
        self.assertEqual(self.calls, calls)

    def test_handle_release_error_does_not_change_close_return(self):
        output = self.output((True,), release=False)
        with patch.object(lab.ctypes, "get_last_error", return_value=6):
            self.assertTrue(output.close())
        self.assertFalse(output.observation["cleanup"]["handle_close_succeeded"])
        self.assertEqual(output.observation["cleanup"]["handle_close_error"], 6)

    def test_skipped_cancel_has_no_fake_success(self):
        output = self.output(())
        output.active.clear()
        output._cancel("close")
        self.assertEqual(self.calls, [])
        self.assertEqual(
            output.observation["cancellations"], [dict(origin="close", attempted=False)]
        )
        self.assertIsNone(output.cancel_result)

    def test_records_bounded_and_no_sensitive_fields(self):
        output = self.output((True,) * 9)
        for _ in range(9):
            output._cancel("send")
        self.assertEqual(len(output.observation["cancellations"]), 4)
        self.assertEqual(output.observation["cancellation_overflow"], 5)
        text = repr(output.observation)
        for forbidden in ("123", "payload", "path", "profile", "token"):
            self.assertNotIn(forbidden, text)

    def test_diagnostic_loss_does_not_change_cancel_result(self):
        output = self.output((True,))
        output.observation = None
        output._cancel("send")
        self.assertEqual(output.cancel_result, 0)

    def test_fake_write_records_actual_error_without_new_native_calls(self):
        output = self.output(())
        output.pipe = 456
        seen = []

        def write(*args):
            seen.append("WriteFile")
            return 0

        error = OSError("synthetic")
        error.winerror = 995
        output.k.WriteFile = write
        with (
            patch.object(lab.ctypes, "get_last_error", return_value=995),
            patch.object(lab.ctypes, "WinError", return_value=error),
            self.assertRaises(OSError),
        ):
            output._write(b"synthetic")
        self.assertEqual(seen, ["WriteFile"])
        self.assertEqual(
            output.observation["io"], dict(state="ReturnedError", error=995)
        )

    def test_fake_ticket_error_and_loop_exit_are_independent(self):
        output = self.output(())
        ticket = dict(raw=b"synthetic", done=Flag(), error=None)
        output.queue = Queue()
        output.queue.put(ticket)
        error = OSError("synthetic")
        error.winerror = 995

        def write(_):
            output.stop.set()
            raise error

        output._write = write
        output._run()  # Same calling thread, fake IO only.
        self.assertTrue(ticket["done"].is_set())
        self.assertEqual(output.last_error, 995)
        self.assertEqual(output.observation["ticket"], dict(completed=False, error=995))
        self.assertTrue(output.observation["thread_exited"])

    def test_fake_write_success_does_not_mean_cancel_success(self):
        output = self.output(())
        output.pipe = 456

        def write(pipe, buffer, length, count, overlapped):
            count._obj.value = length
            return 1

        output.k.WriteFile = write
        output._write(b"synthetic")
        self.assertEqual(output.observation["io"]["state"], "ReturnedSuccess")
        self.assertEqual(output.observation["cancellations"], [])
        self.assertIsNone(output.cancel_result)

    def test_poisoned_send_cannot_enqueue_or_cancel_again(self):
        output = self.output(())
        import os
        import threading

        output.owner = os.getpid(), threading.get_ident()
        output.poisoned = True
        with self.assertRaisesRegex(CompatibilityError, "S2_OUTPUT_UNAVAILABLE"):
            output.send(b"synthetic", 0)
        self.assertEqual(self.calls, [])

    def test_send_deadline_still_poisoned_and_single_cancel(self):
        output = self.output((True,))
        import os
        import threading

        output.owner = os.getpid(), threading.get_ident()
        output.queue = Queue()
        # Expired before enqueue: pure clock input, no waiting thread or pipe.
        with self.assertRaisesRegex(CompatibilityError, "S2_OUTPUT_DEADLINE"):
            output.send(b"synthetic", 0)
        self.assertTrue(output.poisoned)
        self.assertTrue(output.queue.empty())
        self.assertEqual(self.calls, [("Cancel", 123)])
        self.assertEqual(output.observation["cancellations"][0]["origin"], "send")


    def test_first_failure_then_close_success_keeps_both_raw_results(self):
        output = self.output((False, True))
        with patch.object(lab.ctypes, "get_last_error", side_effect=(1168, 0)):
            output._cancel("send")
            self.assertTrue(output.close())
        attempts = output.observation["cancellations"]
        self.assertEqual([item["error"] for item in attempts], [1168, 0])
        self.assertEqual(
            [item["api_succeeded"] for item in attempts], [False, True]
        )
        self.assertEqual(output.cancel_result, 0)
        self.assertTrue(output.observation["cleanup"]["handle_close_succeeded"])

    def test_both_cancel_calls_fail_and_latest_failure_is_preserved(self):
        output = self.output((False, False))
        with patch.object(lab.ctypes, "get_last_error", side_effect=(1168, 6)):
            output._cancel("send")
            self.assertTrue(output.close())
        attempts = output.observation["cancellations"]
        self.assertEqual([item["error"] for item in attempts], [1168, 6])
        self.assertEqual(
            [item["api_succeeded"] for item in attempts], [False, False]
        )
        self.assertEqual(output.cancel_result, 6)

    def test_cancellation_targets_only_retained_own_thread_handle(self):
        output = self.output((True,))
        output._cancel("send")
        self.assertEqual(self.calls, [("Cancel", 123)])

    def test_cancel_result_never_overwrites_io_ticket_or_cleanup_evidence(self):
        output = self.output((True, False))
        io = dict(state="ReturnedError", error=995)
        ticket = dict(completed=False, error=995)
        cleanup = dict(thread_exited=True, handle_close_succeeded=True)
        output._observe("io", **io)
        output._observe("ticket", **ticket)
        output._observe("cleanup", **cleanup)
        output._observe("thread_exited", value=True)
        with patch.object(lab.ctypes, "get_last_error", return_value=1168):
            output._cancel("send")
            self.assertTrue(output.close())
        self.assertEqual(output.observation["io"], io)
        self.assertEqual(output.observation["ticket"], ticket)
        self.assertTrue(output.observation["cleanup"]["thread_exited"])
        self.assertTrue(output.observation["cleanup"]["handle_close_succeeded"])
        self.assertIsNone(output.observation["cleanup"]["handle_close_error"])
        self.assertTrue(output.observation["thread_exited"])
        self.assertEqual(output.cancel_result, 1168)

if __name__ == "__main__":
    unittest.main()

