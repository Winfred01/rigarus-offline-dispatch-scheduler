"""Exact packaged S2 backpressure control; parent stays alive, no stdout drain."""

import ctypes
import json
import os
import sqlite3
import subprocess
import time
from ctypes import wintypes as w

from offline_lab_launcher import CREATE_NO_WINDOW, EVIDENCE, IMAGE, ROOT, OwnedLab, sha
from rigarus_backend.offline_lab import sealed_json


def matched_commit():
    value = json.loads((IMAGE.parent / "_internal/rigarus-build.json").read_text())
    assert (
        set(value) == {"application_version", "build_commit"}
        and value["application_version"] == "0.1.0"
    )
    commit = value["build_commit"]
    # Reusing an original image for its negative control requires exact runtime
    # source equivalence, not merely a manually supplied build label.
    for name in (
        "compatibility.py",
        "maintenance_attestation.py",
        "offline_lab.py",
        "sidecar.py",
    ):
        relative = "src/Rigarus.Backend/rigarus_backend/" + name
        original = subprocess.check_output(
            ["git", "show", commit + ":" + relative],
            cwd=ROOT,
            creationflags=CREATE_NO_WINDOW,
        )
        assert original.replace(b"\r\n", b"\n") == (
            ROOT / relative
        ).read_bytes().replace(b"\r\n", b"\n")
    return commit


def occupancy(process):
    import msvcrt

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.PeekNamedPipe.argtypes = [
        w.HANDLE,
        ctypes.c_void_p,
        w.DWORD,
        ctypes.c_void_p,
        ctypes.POINTER(w.DWORD),
        ctypes.c_void_p,
    ]
    available = w.DWORD()
    assert k.PeekNamedPipe(
        msvcrt.get_osfhandle(process.stdout.fileno()),
        None,
        0,
        None,
        ctypes.byref(available),
        None,
    )
    return available.value


def reservation(db):
    c = sqlite3.connect(db, timeout=0)
    try:
        try:
            c.execute("BEGIN IMMEDIATE")
            c.rollback()  # No business DML, even if called before Worker enters.
            return False
        except sqlite3.OperationalError as error:
            assert error.sqlite_errorcode == sqlite3.SQLITE_BUSY
            return True
    finally:
        c.close()


def qualify(*, cancel=False, original_failure=False):
    commit = matched_commit()
    lab = OwnedLab()
    raw_path = EVIDENCE / (lab.lab + "-stalled-stdout.bin")
    try:
        ready = lab.start(changes={"build_commit": commit}, _stop_after_ready=True)
        assert ready["kind"] == "Ready"
        lab.reader.join(1)
        assert not lab.reader.is_alive()
        before = lab.audit()
        started = time.monotonic()
        lab.send("Inspect")
        deadline = started + 3
        samples = []
        while time.monotonic() < deadline:
            queued = occupancy(lab.process)
            held = reservation(lab.root / "profile/data/rigarus.db")
            samples.append(
                dict(at=time.monotonic(), pipe_bytes=queued, sqlite_busy=held)
            )
            if queued and held:
                break
            time.sleep(0.02)
        assert samples[-1]["pipe_bytes"] > 0 and samples[-1]["sqlite_busy"]
        if cancel:
            lab.send("Cancel")
        # Same natural30s Session deadline and original8s owned-exit budget.
        # A healthy parent intentionally leaves stdout unread throughout.
        try:
            lab.process.wait(
                timeout=8 if cancel else max(0.1, started + 32 - time.monotonic())
            )
            missed = False
        except subprocess.TimeoutExpired:
            missed = True
        still_reserved = (
            reservation(lab.root / "profile/data/rigarus.db") if missed else False
        )
        if missed:
            lab.process.kill()  # Only the exact handle created by this fixture.
            lab.process.wait(timeout=8)
        raw = lab.process.stdout.read(65537)
        assert len(raw) <= 65536
        with raw_path.open("xb") as stream:
            stream.write(raw)
        observed = lab.observe_exit(killed=missed)
        after = lab.audit()
        assert before == after
        record = dict(
            format="rigarus-s2-output-control-v1",
            source_commit=commit,
            exe_sha256=sha(IMAGE),
            lab_id=lab.lab,
            profile_id=lab.registration["profile_id"],
            request_id=lab.request,
            session_id=lab.session,
            samples=samples,
            elapsed=time.monotonic() - started,
            missed_deadline=missed,
            reservation_after_deadline=still_reserved,
            parent_remained_alive=True,
            exit=observed,
            before=before,
            after=after,
            raw_stdout_sha256=sha(raw_path),
            raw_stdout_bytes=len(raw),
            capture_attempted=False,
        )
        reopens = []
        for _ in range(2):
            lab.start("Reopen", changes={"build_commit": commit})
            lab.send("Inspect")
            reopened = lab.next("Reopened")
            assert (
                not reopened["lab_evidence_held"]
                and reopened["request_id"] == lab.request
            )
            reopens.append(lab.close()[1])
            assert lab.audit() == before
        record["reopens"] = reopens
        record["status"] = "FAIL" if missed else "PASS"
        sealed_json(
            EVIDENCE / (lab.lab + "-output-control.json"),
            json.loads(json.dumps(record)),
        )
        print(json.dumps(record), flush=True)
        if original_failure:
            assert missed and still_reserved, "Original failure was not reproduced"
            return 2  # A reproduced old failure remains FAIL, not PASS.
        assert not missed and observed["exit_code"] == 2
        return 0
    finally:
        if hasattr(lab, "process") and lab.process.poll() is None:
            lab.process.kill()
            lab.process.wait(timeout=8)


if __name__ == "__main__":
    raise SystemExit(
        qualify(
            cancel=os.environ.get("RIGARUS_S2_OUTPUT_CANCEL") == "1",
            original_failure=os.environ.get("RIGARUS_S2_OUTPUT_ORIGINAL") == "1",
        )
    )
