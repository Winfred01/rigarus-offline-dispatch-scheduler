"""One owned packaged descriptor rehearsal, never a qualification runner."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from contextlib import ExitStack
from time import monotonic
from uuid import uuid4

import sqlite_lab_bundle as r0
from launch_identity_p1 import Native
from offline_lab_launcher import created
from rigarus_backend.offline_lab import physical, sealed_json
from rigarus_backend.offline_lab_migration import FORMAT

ROOT = Path(__file__).resolve().parents[3]
IMAGE = ROOT / "artifacts/sqlite-lab-runtime/Rigarus.Sidecar/Rigarus.Sidecar.exe"
EVIDENCE = ROOT / ".local/evidence/s3-descriptor"
# Keep capabilities, not just PIDs, if bounded cleanup cannot prove retirement.
UNRESOLVED_WORKERS = []


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def commit():
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    ).strip()


def prepare():
    """Call unchanged R0 validators on an already verified archive; no download."""
    source = ROOT / "artifacts/sidecar/Rigarus.Sidecar"
    destination = ROOT / "artifacts/sqlite-lab-runtime"
    archive = ROOT / ".local/approved-sqlite-runtime.zip"
    raw = archive.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971"
    )
    payload = r0.archive_dll(raw)
    assert (
        hashlib.sha256(payload).hexdigest()
        == "4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea"
    )
    current = commit()
    with ExitStack() as holds:
        before = r0.check_source(source, current, holds=holds)
        destination.mkdir()
        r0.write_new(destination / "sqlite-runtime.zip", raw)
        bundle = destination / "Rigarus.Sidecar"
        bundle.mkdir()
        for name in sorted(before):
            target = bundle / name
            target.parent.mkdir(parents=True, exist_ok=True)
            r0.write_new(
                target, payload if name == r0.DLL else (source / name).read_bytes()
            )
        expected = before | {
            r0.DLL: dict(size=len(payload), sha256=hashlib.sha256(payload).hexdigest())
        }
        assert r0.catalog(bundle) == expected and r0.catalog(source) == before
        record = dict(
            format=r0.FORMAT,
            lab_only=True,
            application_version="0.1.0",
            build_commit=current,
            sqlite_version=r0.VERSION,
            sqlite_source_id=r0.SOURCE_ID,
            official_url=r0.URL,
            archive_sha3_256=r0.SHA3,
            archive_sha256=hashlib.sha256(raw).hexdigest(),
            archive_size=r0.SIZE,
            original_catalog=before,
            lab_catalog=expected,
            migration_allowed=False,
            preparation_allowed=False,
            verified_quiescent=False,
        )
        r0.write_new(destination / r0.MANIFEST, r0.canonical(record))
    verified = r0.verify(source, destination, current)
    print(
        json.dumps(
            dict(
                prepared=True,
                exe_sha256=sha(IMAGE),
                source_commit=current,
                catalog_sha256=r0.fingerprint(verified["lab_catalog"]),
            )
        )
    )


class _Run:
    def __init__(self):
        self.error = None
        self.stage = "BeforePopen"
        self.stdout = self.stderr = self.result = None
        self.data = dict(
            format=FORMAT,
            supervisor_format="rigarus-s3-supervisor-observation-v1",
            popen_attempted=False,
            popen_created=False,
            worker_pid=None,
            worker_created=None,
            original_request=None,
            request_constructed=False,
            request_sent=False,
            request_delivery="NotAttempted",
            communicate_started=False,
            communicate_completed=False,
            drain_started=False,
            drain_completed=False,
            timeout_observed=False,
            controlled_stop_attempted=False,
            wait_completed=False,
            exit_code=None,
            observed_process_exit=False,
            forced=False,
            stdout_collection="NotObserved",
            stderr_collection="NotObserved",
            owned_stream_close_status={},
            owned_handle_close_status="NotObserved",
            launcher_reader_threads={},
            residual_owned_process_state="NotCreated",
            cleanup_state="NotStarted",
            first_failure_stage=None,
            first_failure_type=None,
            secondary_failures=[],
            unknown_observations=[
                "WorkerInternalThreadJoin",
                "WorkerInternalCloseHandle",
                "SQLiteWALSHM",
                "LauncherOwnProcessExit",
            ],
        )

    def fail(self, stage, error):
        if self.error is None:
            self.error = error  # Original exception, not a cleanup replacement.
            self.data["first_failure_stage"] = stage
            self.data["first_failure_type"] = type(error).__name__
        else:
            self.data["secondary_failures"].append(
                dict(stage=stage, error_type=type(error).__name__)
            )
        if isinstance(error, (subprocess.TimeoutExpired, TimeoutError)):
            self.data["timeout_observed"] = True

    def collect(self, stdout, stderr, status):
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            if type(raw) is bytes:
                setattr(self, name, raw)
                self.data[name + "_collection"] = status


def _strict_result(run):
    worker_code = run.data["exit_code"]
    stdout, stderr = run.stdout, run.stderr
    init = run.data["original_request"]
    assert len(stdout) <= 65536 and len(stderr) <= 65536 and not run.data["forced"]
    result = json.loads(stdout)
    assert (
        worker_code == 0
        and not stderr
        and result["outcome"] == "DescriptorObservedThenRolledBack"
    )
    assert (
        result["request_id"] == init["request_id"]
        and result["source_digest"] == result["final_digest"]
        and result["commit_count"] == 0
    )
    assert all(
        result[k] is False
        for k in ("migration_allowed", "preparation_allowed", "verified_quiescent")
    )
    return result


def _supervise(environment, make_request, *, native=None, clock=None):
    """One owned Popen, one input dispatch, one shared bounded cleanup budget."""
    run = _Run()
    clock = monotonic if clock is None else clock
    worker = handle = None
    identity = None
    contradicted = False

    def owned_state():
        nonlocal identity, contradicted
        assert not contradicted, "S3_SUPERVISOR_OWNERSHIP_LOST"
        assert (
            worker._handle is handle and handle.closed is False and int(handle) > 0
        ), "S3_POPEN_HANDLE"
        state = native.state(int(handle))
        if (
            type(worker.pid) is not int
            or worker.pid <= 0
            or type(state["pid"]) is not int
            or state["pid"] != worker.pid
            or type(state["created"]) is not int
            or state["created"] <= 0
            or (identity is not None and state["created"] != identity)
        ):
            contradicted = True
            raise AssertionError("S3_SUPERVISOR_GENERATION")
        assert type(state["alive"]) is bool, "S3_SUPERVISOR_STATE"
        identity = state["created"]
        run.data["worker_created"] = identity
        return state

    def cleanup():
        end = clock() + 8

        def remaining():
            budget = end - clock()
            if budget <= 0:
                raise TimeoutError("S3_CLEANUP_DEADLINE")
            return budget

        def attempt(stage, operation):
            try:
                return operation()
            except BaseException as error:
                run.fail(stage, error)
                return None

        state = attempt("CleanupIdentity", owned_state)
        if state is not None:
            if state["alive"]:
                if run.data["communicate_completed"] and run.error is None:
                    run.fail(
                        "UnexpectedLiveAfterCommunicate",
                        AssertionError("S3_EXIT_UNCONFIRMED"),
                    )
                run.data["controlled_stop_attempted"] = True
                run.data["forced"] = True
                attempt("ControlledStop", worker.kill)  # Windows uses THIS handle.

            def wait():
                code = worker.wait(timeout=remaining())
                final = owned_state()
                assert (
                    final["alive"] is False
                    and type(final["exit_code"]) is int
                    and type(code) is int
                    and type(worker.returncode) is int
                    and final["exit_code"] == code == worker.returncode
                ), "S3_SUPERVISOR_EXIT"
                run.data.update(
                    wait_completed=True,
                    exit_code=code,
                    observed_process_exit=True,
                    residual_owned_process_state="ExitedObserved",
                )

            attempt("WaitExit", wait)

        exited = run.data["observed_process_exit"]
        if exited and not run.data["communicate_completed"]:

            def drain():
                # NO input: never retry a partially sent original request.
                run.data["drain_started"] = True
                out, err = worker.communicate(timeout=remaining())
                run.collect(out, err, "CollectedAfterExit")
                run.data["drain_completed"] = True

            attempt("CollectAfterExit", drain)

        for name in ("stdout", "stderr"):
            thread = getattr(worker, name + "_thread", None)

            def join():
                if thread is None:
                    return "NotCreated"
                thread.join(timeout=remaining())
                assert not thread.is_alive(), "S3_READER_STILL_RUNNING"
                return "Joined"

            status = attempt("Join_" + name, join)
            run.data["launcher_reader_threads"][name] = status or "Unknown"

        for name in ("stdin", "stdout", "stderr"):
            stream = getattr(worker, name, None)

            def close_stream():
                if stream is None:
                    raise AssertionError("S3_OWNED_STREAM_MISSING")
                # Do not close under a live reader, or flush input into a live
                # process after a partial communication failure.
                assert exited, "S3_STREAM_EXIT_UNKNOWN"
                if name != "stdin":
                    assert run.data["launcher_reader_threads"][name] in (
                        "Joined",
                        "NotCreated",
                    ), "S3_STREAM_READER_UNKNOWN"
                if not stream.closed:
                    stream.close()
                assert stream.closed is True, "S3_STREAM_CLOSE_UNCONFIRMED"
                return "ClosedObserved"

            status = attempt("Close_" + name, close_stream)
            run.data["owned_stream_close_status"][name] = status or "Unknown"

        def close_handle():
            assert exited, "S3_PROCESS_EXIT_UNKNOWN"
            owned_state()  # Same retained handle/generation immediately before close.
            handle.Close()
            assert handle.closed is True, "S3_HANDLE_CLOSE_UNCONFIRMED"
            return "ClosedObserved"

        status = attempt("CloseProcessHandle", close_handle)
        run.data["owned_handle_close_status"] = status or "Unknown"
        complete = (
            exited
            and status == "ClosedObserved"
            and all(
                v == "ClosedObserved"
                for v in run.data["owned_stream_close_status"].values()
            )
            and all(
                v in ("Joined", "NotCreated")
                for v in run.data["launcher_reader_threads"].values()
            )
        )
        run.data["cleanup_state"] = "Complete" if complete else "INCONCLUSIVE"
        if not exited:
            run.data["residual_owned_process_state"] = "Unknown"
        if not complete:
            UNRESOLVED_WORKERS.append(worker)

    try:
        run.stage = "NativeSetup"
        native = native if native is not None else Native()
        expected_image = sha(IMAGE)
        run.stage = "Popen"
        run.data["popen_attempted"] = True
        worker = subprocess.Popen(
            [str(IMAGE), "--offline-lab-migration"],
            env=environment,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        run.data["popen_created"] = True
        run.data["residual_owned_process_state"] = "Unknown"
        run.stage = "PopenCapture"
        handle = worker._handle
        run.data["worker_pid"] = worker.pid
        run.stage = "ChildIdentity"
        before = owned_state()
        live = native.info(int(handle))
        if (
            type(live["pid"]) is not int
            or type(live["created"]) is not int
            or live["pid"] != worker.pid
            or live["created"] != identity
        ):
            contradicted = True
            raise AssertionError("S3_SUPERVISOR_NATIVE_CONTRADICTION")
        queried_created = created(worker.pid)
        if type(queried_created) is not int or queried_created != identity:
            contradicted = True
            raise AssertionError("S3_SUPERVISOR_GENERATION")
        assert (
            before["alive"] is True
            and live["alive"] is True
            and live["image_sha"] == expected_image
        ), "S3_SUPERVISOR_ADMISSION"
        run.stage = "RequestConstruction"
        init = make_request()
        run.data.update(original_request=init, request_constructed=True)
        payload = (json.dumps(init) + "\n").encode()
        run.stage = "Communicate"
        run.data.update(
            communicate_started=True, request_sent=None, request_delivery="Unknown"
        )
        out, err = worker.communicate(payload, timeout=40)
        run.data.update(communicate_completed=True, exit_code=worker.returncode)
        run.collect(out, err, "Collected")
        run.stage = "StrictResult"
        run.result = _strict_result(run)
        run.data.update(request_sent=True, request_delivery="ConfirmedByWorkerResult")
    except BaseException as error:
        run.fail(run.stage, error)
        if isinstance(error, subprocess.TimeoutExpired):
            run.collect(error.output, error.stderr, "Partial")
    finally:
        if worker is None:
            if run.data["popen_attempted"]:
                # Popen raised without returning a capability. Do not invent
                # an OS exit/absence fact or try a PID/name fallback.
                run.data["cleanup_state"] = "NoReturnedProcess"
                run.data["residual_owned_process_state"] = "NotObserved"
                run.data["unknown_observations"].append("PopenFailureInternalCreation")
            else:
                run.data["cleanup_state"] = "NotCreated"
        else:
            try:
                cleanup()
            except BaseException as error:
                run.fail("CleanupObservation", error)
                run.data["cleanup_state"] = "INCONCLUSIVE"
                UNRESOLVED_WORKERS.append(worker)
    return run


def _save_run(lab_id, request_id, run):
    """Best-effort exclusive evidence even after Popen/identity/cleanup failure."""
    if run.error is None:
        try:
            assert (
                run.result is not None
                and run.data["popen_created"] is True
                and run.data["wait_completed"] is True
                and run.data["observed_process_exit"] is True
                and run.data["cleanup_state"] == "Complete"
            ), "S3_SUPERVISOR_INCOMPLETE"
        except BaseException as error:
            run.fail("SupervisorIncomplete", error)
    run.data["request_id"] = request_id
    for name in ("stdout", "stderr"):
        raw = getattr(run, name)
        if raw is None:
            continue
        run.data[name + "_sha256"] = hashlib.sha256(raw).hexdigest()
        try:
            with (EVIDENCE / (lab_id + "-" + name + ".bin")).open("xb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
        except BaseException as error:
            run.fail("Save_" + name, error)
    try:
        sealed_json(EVIDENCE / (lab_id + "-observed-exit.json"), run.data)
    except BaseException as error:
        run.fail("SaveObservation", error)
    if run.error is not None:
        # Even if durable observation saving failed, keep the original error
        # object and its available local evidence together. No error text is
        # copied into the structured observation.
        try:
            run.error.supervisor_observation = run.data
        except BaseException as error:
            run.fail("AttachObservation", error)
        raise run.error


def rehearse():
    # Durable single-use driver guard: never automatically start a second lab.
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    lab_id, request_id = str(uuid4()), str(uuid4())
    sealed_json(
        EVIDENCE / "single-rehearsal.json",
        dict(
            format=FORMAT, lab_id=lab_id, request_id=request_id, source_commit=commit()
        ),
    )
    r0.verify(
        ROOT / "artifacts/sidecar/Rigarus.Sidecar",
        ROOT / "artifacts/sqlite-lab-runtime",
        commit(),
    )
    container = EVIDENCE / lab_id
    container.mkdir()
    environment = {k: v for k, v in os.environ.items() if not k.startswith("RIGARUS_")}
    environment.update(
        RIGARUS_S3_DESCRIPTOR_TEST="1", RIGARUS_S3_LAB_ROOT=str(container)
    )

    def make_request():
        return dict(
            format=FORMAT,
            operation="ConstructDescriptor",
            lab_id=lab_id,
            constructor_id=str(uuid4()),
            request_id=request_id,
            container_id=physical(container, directory=True),
            parent_pid=os.getpid(),
            parent_created=created(os.getpid()),
            build_commit=commit(),
            exe_sha256=sha(IMAGE),
        )

    run = _supervise(environment, make_request)
    if run.error is None:
        try:
            r0.verify(
                ROOT / "artifacts/sidecar/Rigarus.Sidecar",
                ROOT / "artifacts/sqlite-lab-runtime",
                commit(),
            )
        except BaseException as error:
            run.fail("PostPackageVerify", error)
    _save_run(lab_id, request_id, run)
    print(json.dumps(dict(observation=run.data, result=run.result)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "rehearse"))
    args = parser.parse_args()
    prepare() if args.action == "prepare" else rehearse()
