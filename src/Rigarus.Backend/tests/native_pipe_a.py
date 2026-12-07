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
from launch_identity_p1 import Native, await_file  # noqa: E402
from pipe_process_identity import (  # noqa: E402
    OwnedChain,
    admitted_action,
    require,
    terminal_complete,
)

# Importing this driver for pure tests must not load the backend/native suite.
LabOutput = original = None

APPROVAL = "7470043735"
FORMAT = "rigarus-native-pipe-a-v1"
METHOD = "test_real_full_pipe_deadline_cancels_only_own_io_and_cannot_retry"
REPO = Path(__file__).resolve().parents[3]


def native_authorization():
    # Preparation only: NO freeze/release records are provisioned by this slice.
    # Records may be supplied only after owner freeze AND later run permission.
    # No CLI/env enable flag. Missing/invalid fixed records cannot reach Guard IO.
    from datetime import datetime, timezone
    import native_pipe_a_authorization as approval

    common = approval.common_root(REPO)
    frozen, released = approval.records(common)

    def runtime():
        return dict(
            platform=sys.platform,
            windows=tuple(sys.getwindowsversion()[:3])
            if sys.platform == "win32"
            else (),
            python=tuple(sys.version_info[:3]),
            bits=64 if sys.maxsize > 2**32 else 32,
            admin=bool(ctypes.windll.shell32.IsUserAnAdmin())
            if sys.platform == "win32"
            else True,
            optimize=sys.flags.optimize,
            clean_python_env=all(
                not os.environ.get(k)
                for k in ("PYTHONHOME", "PYTHONPATH", "PYTHONOPTIMIZE")
            ),
        )

    return approval.authorize(
        frozen,
        released,
        lambda: approval.measure(
            REPO,
            common,
            lambda: git("rev-parse", "HEAD"),
            Path(sys.executable),
            Path(sys._base_executable),
            runtime,
        ),
        common,
        lambda: datetime.now(timezone.utc),
    )


def manifest():
    files = dict(
        driver=Path(__file__),
        identity=Path(__file__).with_name("pipe_process_identity.py"),
        native=Path(__file__).with_name("launch_identity_p1.py"),
        original=Path(__file__).with_name("test_offline_lab_output.py"),
        product=REPO / "src/Rigarus.Backend/rigarus_backend/offline_lab.py",
    )
    return {k: sha(p) for k, p in files.items()}


def load_native_test():
    global LabOutput, original
    from rigarus_backend.offline_lab import LabOutput
    import test_offline_lab_output as original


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
    authority = native_authorization()  # Before any file/native/backend access.
    return _authorized_child(execution, authority)


def _authorized_child(execution, authority):
    root = authority["root"]
    attempt = json.loads((root / "attempt.json").read_bytes())
    sealed(
        root / "child-identity.json",
        identity_snapshot(execution, attempt, os.getpid(), os.getppid()),
    )
    require(execution == attempt["execution"], "TOKEN_MISMATCH")
    launch = await_file(root / "launch.json", attempt["deadline"])
    api = Native()
    try:
        driver_handle = api.open(attempt["driver"]["pid"])
        own_handle = api.open(os.getpid())
        launcher_handle = api.open(launch["popen"]["pid"])
        driver, own, launcher = (
            api.info(driver_handle),
            api.info(own_handle),
            api.info(launcher_handle),
        )
        claim = dict(
            execution=execution,
            source=git("rev-parse", "HEAD"),
            manifest=manifest(),
            self=own,
            driver=driver,
            launcher=launcher,
            ppid=os.getppid(),
            edges={
                str(k): v
                for k, v in api.edges(
                    {driver["pid"], own["pid"], launcher["pid"]}
                ).items()
            },
        )
        sealed(root / "child-live.json", claim)
        decision = await_file(root / "admission.json", attempt["deadline"])
        require(
            decision["execution"] == execution
            and decision["source"] == claim["source"],
            "RELEASE_MISMATCH",
        )
        require(
            decision["topology"] in ("DIRECT", "EXACT_OWNED_VENV_REDIRECTOR"),
            "NO_RELEASE",
        )
        # Driver owns the actual Popen handle; a child's self-report cannot grant
        # entry. Release was sealed only by admitted_action after native proof.
        from pipe_process_identity import same

        require(
            same(driver, api.info(driver_handle))
            and same(own, api.info(own_handle))
            and same(launcher, api.info(launcher_handle)),
            "PREENTRY_GENERATION_CHANGED",
        )
        require(
            time.monotonic() < attempt["deadline"]
            and claim["manifest"] == attempt["manifest"],
            "PREENTRY_SOURCE_OR_DEADLINE",
        )
    finally:
        api.close()
        sealed(root / "child-handle-close.json", dict(closed=api.closed))
    require(len(api.closed) == 3 and all(api.closed), "CHILD_HANDLE_CLOSE")
    sealed(
        root / "child-started.json",
        dict(execution=execution, pid=os.getpid(), source=attempt["source"]),
    )
    return _full_pipe_body(root, execution, attempt)


def _full_pipe_body(root, execution, attempt):
    load_native_test()  # First backend import, only beyond the ownership gate.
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
    authority = native_authorization()  # No new guard/native/child in A-P2.
    return _authorized_parent(authority)


def _authorized_parent(authority):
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
    # Future activation is intentionally absent. Even a proposed authority must
    # not reuse either consumed experiment approval or its evidence directory.
    require(authority["approval"] not in (APPROVAL, "7470506689"), "CONSUMED_APPROVAL")
    require(authority["source"] == git("rev-parse", "HEAD"), "APPROVED_SOURCE")
    require(authority["manifest"] == manifest(), "APPROVED_MANIFEST")
    require(authority["requested_sha"] == sha(sys.executable), "APPROVED_LAUNCHER")
    require(
        authority["interpreter_sha"] == sha(sys._base_executable),
        "APPROVED_INTERPRETER",
    )
    root = authority["root"]
    require(root.name == "experiment-a-" + authority["approval"], "GUARD_BINDING")
    old = evidence_root()
    require(root.parent == old.parent, "GUARD_PARENT")
    require(authority["old_guard_sha"] == sha(old / "attempt.json"), "ORIGINAL_A_GUARD")
    require(
        authority["p1_guard_sha"]
        == sha(old.parent / "experiment-a-p1-7470506689/attempt.json"),
        "ORIGINAL_P1_GUARD",
    )
    for parent in root.parents:
        assert (
            not parent.is_symlink()
            and not getattr(parent.lstat(), "st_file_attributes", 0) & 0x400
        )
    root.mkdir()  # Future independently approved exclusive scope; never reset.
    execution = str(uuid4())
    attempt = dict(
        format=FORMAT,
        approval=authority["approval"],
        execution=execution,
        source=git("rev-parse", "HEAD"),
        parent_pid=os.getpid(),
        windows=list(sys.getwindowsversion()),
        python_version=sys.version,
        python_sha256=sha(sys.executable),
        driver_sha256=sha(__file__),
        python_path=sys.executable,
        effective_administrator=False,
        manifest=manifest(),
        requested_sha=authority["requested_sha"],
        interpreter_sha=authority["interpreter_sha"],
        deadline=time.monotonic() + 8,
    )
    api = Native()
    chain = None
    observed = dict(outcome="INCONCLUSIVE", execution=execution, reason="EXIT_UNPROVEN")
    try:
        chain = OwnedChain(api, os.getpid(), authority["interpreter_sha"])
        attempt["driver"] = chain.driver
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
            launch = chain.register(process, authority["requested_sha"])
            sealed(root / "launch.json", launch)
            claim = await_file(root / "child-live.json", attempt["deadline"])

            def release(proof):
                sealed(root / "parent-live.json", chain.observed)
                sealed(root / "admission.json", proof)

            admitted_action(
                chain,
                attempt,
                claim,
                release,
            )
            observed.update(chain.finish(attempt["deadline"], time.monotonic))
    except Exception as error:
        observed["reason"] = type(error).__name__  # Raw details stay local.
    finally:
        if chain is not None:
            observed["parent_close"] = chain.close()
        else:
            api.close()
            observed["parent_close"] = dict(
                query_handles_closed=False, popen_handle_closed=False
            )
    close_path = root / "child-handle-close.json"
    if (
        not close_path.exists()
        or not terminal_complete(
            observed,
            observed["parent_close"],
            json.loads(close_path.read_bytes())["closed"],
        )
        or not (root / "child-result.json").exists()
    ):
        sealed(root / "observed-exit.json", observed)
        print(json.dumps(dict(outcome="INCONCLUSIVE", reason="EXIT_OR_CLOSE_UNPROVEN")))
        return 3
    record = json.loads((root / "child-result.json").read_bytes())
    code = observed["child_exit"]
    if (
        observed["popen_exit"] != code
        or record["execution"] != execution
        or record["source"] != attempt["source"]
        or {"PASS": 0, "FAIL": 2, "INCONCLUSIVE": 3}.get(record["outcome"]) != code
    ):
        observed["reason"] = "RESULT_IDENTITY_OR_EXIT_MISMATCH"
        sealed(root / "observed-exit.json", observed)
        return 3
    observed.update(outcome=record["outcome"], reason="OWNED_EXIT_OBSERVED")
    sealed(root / "observed-exit.json", observed)
    print(
        json.dumps(
            dict(
                outcome=record["outcome"],
                child_exit=code,
                forced=False,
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
