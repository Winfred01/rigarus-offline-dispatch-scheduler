"""Explicit single-run A driver. NOT a discovered test or a product entry point.

No DB/worker/build. Existing native unittest is unchanged. Raw evidence is local.
"""

import argparse
import copy
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rigarus_backend.offline_lab import LabOutput  # noqa: E402
import test_offline_lab_output as original  # noqa: E402

APPROVAL = "7470043735"
FORMAT = "rigarus-native-pipe-a-v1"
METHOD = "test_real_full_pipe_deadline_cancels_only_own_io_and_cannot_retry"
REPO = Path(__file__).resolve().parents[3]


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(
        ["git", *args], cwd=REPO, text=True, encoding="utf-8"
    ).strip()


def evidence_root():
    common = Path(git("rev-parse", "--git-common-dir")).resolve()
    return common.parent / ".local" / ("experiment-a-" + APPROVAL)


def sealed(path, value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=True).encode()
    assert len(raw) < 2_000_000
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == raw


def identity_snapshot(execution, attempt, actual_pid, actual_parent):
    # Evidence only. Keep the original conjunction/parent requirement below.
    return dict(
        execution_match=execution == attempt["execution"],
        parent_match=actual_parent == attempt["parent_pid"],
        actual_pid=actual_pid,
        actual_parent=actual_parent,
        expected_parent=attempt["parent_pid"],
    )


def observe_exit(process):
    try:
        return process.wait(timeout=8), False
    except subprocess.TimeoutExpired:
        process.terminate()  # This exact owned Popen object only, no thread operation.
        # Do not add a second8s wait. Unobserved termination stays INCONCLUSIVE.
        return process.poll(), True


class Trace:
    def __init__(
        self, get_error=ctypes.get_last_error, set_error=ctypes.set_last_error
    ):
        self.events, self.tickets, self.sends = [], [], []
        self.origin = None
        self.get_error, self.set_error = get_error, set_error
        self.output = None
        self.elapsed = None
        self.native_calls = dict(WriteFile=0, CancelSynchronousIo=0, CloseHandle=0)
        self.overflow = 0

    def ticket(self):
        if not self.tickets:
            return dict(state="NotRegistered")
        ticket = self.tickets[-1]
        return dict(
            done=ticket["done"].is_set(),
            error=getattr(ticket["error"], "winerror", None),
        )

    def add(self, kind, **fields):
        if len(self.events) < 128:
            self.events.append(
                dict(
                    kind=kind,
                    ns=time.perf_counter_ns(),
                    thread=threading.get_native_id(),
                    **fields,
                )
            )
        else:
            self.overflow += 1

    def call(self, name, function, args):
        self.native_calls[name] += 1
        self.add(
            name + "Enter",
            origin=self.origin if name == "CancelSynchronousIo" else None,
            ticket=self.ticket(),
        )
        result = function(*args)  # Exactly one original API call, same args.
        error = self.get_error()
        try:
            fields = dict(
                return_value=int(result),
                error=0 if result else error,
                ticket=self.ticket(),
                origin=self.origin if name == "CancelSynchronousIo" else None,
                ordinal=self.native_calls[name],
            )
            if name == "WriteFile":
                fields["written"] = args[3]._obj.value
            self.add(name + "Return", **fields)
        finally:
            self.set_error(error)  # Observations must not corrupt cached last-error.
        return result


class KernelProbe:
    def __init__(self, kernel, trace):
        self.kernel, self.trace = kernel, trace

    def __getattr__(self, name):
        function = getattr(self.kernel, name)
        if name in self.trace.native_calls:
            return lambda *args: self.trace.call(name, function, args)
        return function


class QueueProbe:
    def __init__(self, queue, trace):
        self.queue, self.trace = queue, trace

    def put_nowait(self, ticket):
        self.trace.tickets.append(ticket)  # Original ticket, not a new request.
        return self.queue.put_nowait(ticket)

    def __getattr__(self, name):
        return getattr(self.queue, name)


def traced_output(trace):
    class TracedOutput(LabOutput):
        def __init__(self, fd=None):
            super().__init__(fd)
            trace.output = self
            trace.add(
                "OwnedOutput",
                thread_handle=int(self.handle),
                output_thread=self.thread.native_id,
            )
            self.k = KernelProbe(self.k, trace)
            self.queue = QueueProbe(self.queue, trace)

        def _cancel(self, origin):
            trace.origin = origin
            try:
                return super()._cancel(origin)
            finally:
                trace.add("CancelScopeReturn", origin=origin, ticket=trace.ticket())
                trace.origin = None

        def send(self, raw, deadline, check=lambda: None):
            observation = dict(size=len(raw), deadline=deadline, outcome="Entered")
            trace.sends.append(observation)
            try:
                result = super().send(raw, deadline, check)
                observation["outcome"] = "Returned"
                return result
            except Exception as error:
                observation["outcome"] = str(error)
                raise

        def close(self):
            trace.add("CloseEnter", ticket=trace.ticket())
            result = super().close()
            trace.add("CloseReturn", exited=result, ticket=trace.ticket())
            return result

    return TracedOutput


def case(trace):
    class ObservedCase(original.OutputTests):
        def assertLess(self, first, second, *args, **kwargs):
            if second == 1.5:
                trace.elapsed = first
            return super().assertLess(first, second, *args, **kwargs)

        def addCleanup(self, function, *args, **kwargs):
            if function is os.close:

                def cleanup():
                    value = function(*args, **kwargs)
                    trace.add("PipeDescriptorClosed")
                    return value

                return super().addCleanup(cleanup)
            return super().addCleanup(function, *args, **kwargs)

    return ObservedCase(METHOD)


def child(execution):
    root = evidence_root()
    attempt = json.loads((root / "attempt.json").read_bytes())
    sealed(
        root / "child-identity.json",
        identity_snapshot(execution, attempt, os.getpid(), os.getppid()),
    )
    assert execution == attempt["execution"] and os.getppid() == attempt["parent_pid"]
    assert (
        sha(sys.executable) == attempt["python_sha256"]
        and git("rev-parse", "HEAD") == attempt["source"]
    )
    sealed(
        root / "child-started.json",
        dict(execution=execution, pid=os.getpid(), source=attempt["source"]),
    )
    trace, result = Trace(), unittest.TestResult()
    started = time.monotonic()
    with patch.object(original, "LabOutput", traced_output(trace)):
        case(trace).run(result)  # Exactly one unchanged original native method.
    output = trace.output
    retry = dict(status="Unknown", additional_native_write=False)
    if output is not None:
        # Original test may have stopped before its no-retry assertion.
        if len(trace.sends) == 1 and output.poisoned and output.closed:
            before = trace.native_calls["WriteFile"]
            try:
                output.send(b"no retry", time.monotonic() + 1)
            except Exception as error:
                retry["status"] = str(error)
            retry["additional_native_write"] = trace.native_calls["WriteFile"] != before
        elif len(trace.sends) == 2:
            retry["status"] = trace.sends[-1]["outcome"]
    record = dict(
        format=FORMAT,
        execution=execution,
        source=attempt["source"],
        original_success=result.wasSuccessful(),
        original_tests=result.testsRun,
        failures=[text for _, text in result.failures],
        errors=[text for _, text in result.errors],
        events=trace.events,
        sends=trace.sends,
        calls=trace.native_calls,
        assertion_elapsed=trace.elapsed,
        total_seconds=time.monotonic() - started,
        ticket=trace.ticket(),
        retry=retry,
        observation=copy.deepcopy(output.observation) if output else None,
        poisoned=output.poisoned if output else None,
        thread_alive=output.thread.is_alive() if output else None,
        handle_cleared=output.handle is None if output else None,
        trace_overflow=trace.overflow,
        migration_allowed=False,
        preparation_allowed=False,
        verified_quiescent=False,
    )
    complete = (
        output is not None
        and record["ticket"].get("done") is True
        and record["ticket"].get("error") == 995
        and record["thread_alive"] is False
        and record["observation"]["cleanup"].get("handle_close_succeeded") is True
        and record["observation"]["thread_exited"] is True
        and record["poisoned"] is True
        and record["handle_cleared"] is True
        and trace.overflow == 0
        and retry["status"] == "S2_OUTPUT_UNAVAILABLE"
        and not retry["additional_native_write"]
        and sum(e["kind"] == "PipeDescriptorClosed" for e in trace.events) == 2
        and any(
            e["kind"] == "WriteFileReturn" and e["error"] == 995 for e in trace.events
        )
        and any(
            e["kind"] == "CloseHandleReturn" and e["return_value"] != 0
            for e in trace.events
        )
    )
    record["outcome"] = (
        "FAIL"
        if result.failures
        else "PASS"
        if result.wasSuccessful() and complete
        else "INCONCLUSIVE"
    )
    sealed(root / "child-result.json", record)
    return {"PASS": 0, "FAIL": 2, "INCONCLUSIVE": 3}[record["outcome"]]


def run_once():
    assert sys.platform == "win32" and sys.maxsize > 2**32
    assert sys.getwindowsversion().build >= 22000
    assert not ctypes.windll.shell32.IsUserAnAdmin()
    assert not git("status", "--porcelain")
    for name in ["rigarus_backend/offline_lab.py", "tests/test_offline_lab_output.py"]:
        path = "src/Rigarus.Backend/" + name
        assert (REPO / path).read_bytes().replace(
            b"\r\n", b"\n"
        ) == subprocess.check_output(
            ["git", "show", "6fbb9264883cc81c20dd78ca6af9f5920f0c8c79:" + path],
            cwd=REPO,
        )
    root = evidence_root()
    for parent in root.parents:
        assert (
            not parent.is_symlink()
            and not getattr(parent.lstat(), "st_file_attributes", 0) & 0x400
        )
    root.mkdir()  # Fixed approval-specific global one-use guard, never reset.
    execution = str(uuid4())
    attempt = dict(
        format=FORMAT,
        approval=APPROVAL,
        execution=execution,
        source=git("rev-parse", "HEAD"),
        parent_pid=os.getpid(),
        windows=list(sys.getwindowsversion()),
        python_version=sys.version,
        python_sha256=sha(sys.executable),
        driver_sha256=sha(__file__),
        python_path=sys.executable,
        effective_administrator=False,
    )
    sealed(root / "attempt.json", attempt)
    with (
        (root / "stdout.bin").open("xb") as stdout,
        (root / "stderr.bin").open("xb") as stderr,
    ):
        process = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--child", execution],
            cwd=REPO / "src/Rigarus.Backend",
            stdout=stdout,
            stderr=stderr,
            stdin=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        code, forced = observe_exit(process)
    observed = dict(
        format=FORMAT,
        execution=execution,
        child_pid=process.pid,
        child_exit=code,
        forced=forced,
        observed_process_exit=process.poll() is not None,
    )
    sealed(root / "observed-exit.json", observed)
    if forced or not (root / "child-result.json").exists():
        print(json.dumps(dict(outcome="INCONCLUSIVE", child_exit=code, forced=forced)))
        return 3
    record = json.loads((root / "child-result.json").read_bytes())
    print(
        json.dumps(
            dict(
                outcome=record["outcome"],
                child_exit=code,
                forced=forced,
                original_success=record["original_success"],
                calls=record["calls"],
            )
        )
    )
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-once", action="store_true")
    parser.add_argument("--child")
    args = parser.parse_args()
    if args.child:
        sys.exit(child(args.child))
    if args.run_once:
        sys.exit(run_once())
    parser.error("No native execution without explicit --run-once")
