"""Own-thread native pipe IO tests, no database or host configuration changes."""

import os
import queue
import threading
import time
import unittest

from rigarus_backend.offline_lab import LabOutput


class OutputTests(unittest.TestCase):
    def pipe(self):
        reader, writer = os.pipe()
        self.addCleanup(os.close, reader)
        self.addCleanup(os.close, writer)
        output = LabOutput(writer)
        self.addCleanup(output.close)
        return reader, output

    def test_normal_delivery_uses_exact_own_thread_and_joins(self):
        reader, output = self.pipe()
        raw = b'{"synthetic":true}\n'
        output.send(raw, time.monotonic() + 1)
        self.assertEqual(os.read(reader, len(raw)), raw)
        self.assertTrue(output.close())
        self.assertIsNone(output.last_error)

    def test_real_full_pipe_deadline_cancels_only_own_io_and_cannot_retry(self):
        _, output = self.pipe()
        started = time.monotonic()
        with self.assertRaisesRegex(Exception, "S2_OUTPUT_DEADLINE"):
            output.send(b"SYN" * 20000, started + 0.15)
        self.assertTrue(output.poisoned, output.observation)
        self.assertTrue(output.close(), output.observation)
        self.assertLess(time.monotonic() - started, 1.5, output.observation)

        observation = output.observation
        self.assertFalse(observation["observation_lost"], observation)
        self.assertEqual(observation["cancellation_overflow"], 0, observation)
        attempts = observation["cancellations"]
        self.assertTrue(attempts, observation)
        self.assertTrue(
            any(item["origin"] == "send" and item["attempted"] for item in attempts),
            observation,
        )
        attempted = [item for item in attempts if item["attempted"]]
        self.assertTrue(attempted, observation)
        self.assertEqual(output.cancel_result, attempted[-1]["error"], observation)
        self.assertEqual(observation["io"], dict(state="ReturnedError", error=995))
        self.assertEqual(
            observation["ticket"], dict(completed=False, error=995)
        )
        self.assertTrue(observation["thread_exited"], observation)
        self.assertTrue(observation["cleanup"]["thread_exited"], observation)
        self.assertTrue(
            observation["cleanup"]["handle_close_succeeded"], observation
        )
        self.assertIsNone(observation["cleanup"]["handle_close_error"], observation)
        self.assertEqual(output.last_error, 995)  # Actual ERROR_OPERATION_ABORTED.

        before_retry = repr(observation)
        with self.assertRaisesRegex(Exception, "S2_OUTPUT_UNAVAILABLE"):
            output.send(b"no retry", time.monotonic() + 1)
        self.assertEqual(repr(output.observation), before_retry, output.observation)

    def test_cancel_check_interrupts_real_pending_write(self):
        import ctypes
        import msvcrt
        from ctypes import wintypes as w

        reader, output = self.pipe()
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.PeekNamedPipe.argtypes = [
            w.HANDLE,
            ctypes.c_void_p,
            w.DWORD,
            ctypes.c_void_p,
            ctypes.POINTER(w.DWORD),
            ctypes.c_void_p,
        ]

        def check():
            available = w.DWORD()
            self.assertTrue(
                kernel.PeekNamedPipe(
                    msvcrt.get_osfhandle(reader),
                    None,
                    0,
                    None,
                    ctypes.byref(available),
                    None,
                )
            )
            # Thread activation alone is not proof WriteFile entered the OS.
            # No consumer drains this oversized real pipe write.
            if available.value:
                raise ValueError("SYN_CANCEL")

        with self.assertRaisesRegex(ValueError, "SYN_CANCEL"):
            output.send(b"SYN" * 20000, time.monotonic() + 1, check)
        self.assertTrue(output.close())
        self.assertEqual(output.last_error, 995)

    def test_other_thread_cannot_enqueue(self):
        _, output = self.pipe()
        errors = queue.Queue()

        def other():
            try:
                output.send(b"SYN", time.monotonic() + 1)
            except Exception as error:
                errors.put(str(error))

        thread = threading.Thread(target=other)
        thread.start()
        thread.join(1)
        self.assertEqual(errors.get_nowait(), "S2_OUTPUT_OWNER")
        self.assertFalse(output.poisoned)

    def test_broken_pipe_never_completes_successfully(self):
        reader, writer = os.pipe()
        os.close(reader)
        output = LabOutput(writer)
        try:
            with self.assertRaisesRegex(Exception, "S2_OUTPUT_LOST"):
                output.send(b"SYN", time.monotonic() + 1)
            # Windows reports a real closing/broken-pipe failure (observed232
            # locally). No native error is accepted as successful delivery.
            self.assertIsInstance(output.last_error, int)
            self.assertGreater(output.last_error, 0)
            self.assertTrue(output.poisoned)
        finally:
            output.close()
            os.close(writer)

    def test_stale_held_frame_is_rejected_by_launcher(self):
        from offline_lab_launcher import OwnedLab

        lab = object.__new__(OwnedLab)
        lab.lines = queue.Queue()

        class Alive:
            @staticmethod
            def poll():
                return None

        lab.process = Alive()
        for invalid in (0, None, False, "future", float("inf"), float("nan")):
            lab.lines.put(
                dict(
                    kind="Inspected", lab_evidence_held=True, evidence_deadline=invalid
                )
            )
            with (
                self.subTest(invalid=invalid),
                self.assertRaisesRegex(AssertionError, "S2_STALE_HELD_RESPONSE"),
            ):
                lab.next("Inspected")
        lab.lines.put(dict(kind="Inspected", lab_evidence_held=True))
        with self.assertRaisesRegex(AssertionError, "S2_STALE_HELD_RESPONSE"):
            lab.next("Inspected")


if __name__ == "__main__":
    unittest.main()

