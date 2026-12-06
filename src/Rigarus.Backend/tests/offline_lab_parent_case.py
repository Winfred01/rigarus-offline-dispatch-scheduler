"""Exact-owned launcher interruption; no PID-name scans or unknown processes."""

import ctypes
import json
import os
import queue
import subprocess
import sys
import threading
import time
from ctypes import wintypes as w
from pathlib import Path

from offline_lab_launcher import (
    CREATE_NO_WINDOW,
    EVIDENCE,
    IMAGE,
    OwnedLab,
    created,
    sha,
)
from rigarus_backend.offline_lab import sealed_json


def child():
    lab = OwnedLab(pause="verified")
    lab.start()
    lab.send("Inspect")
    lab.next("Inspected")
    lab.send("CaptureSafetyPoint")
    while lab.next("Checkpoint")["phase"] != "verified":
        pass
    print(
        json.dumps(
            dict(
                lab=lab.lab,
                constructor=lab.constructor,
                request=lab.request,
                registration=lab.registration,
                registration_sha=lab.registration_sha,
                session=lab.session,
                worker_pid=lab.process.pid,
                worker_created=lab.worker_created,
                image_sha256=sha(IMAGE),
            )
        ),
        flush=True,
    )
    # Parent terminates only this owned launcher handle at the announced point.
    # This finite fallback is not a new maintenance/session budget.
    time.sleep(15)
    lab.process.kill()
    lab.observe_exit(killed=True)
    return 2


def qualification():
    child_process = subprocess.Popen(
        [sys.executable, str(Path(__file__))],
        env=dict(os.environ, RIGARUS_S2_PARENT_CHILD="1"),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=CREATE_NO_WINDOW,
    )
    lines = queue.Queue()
    threading.Thread(
        target=lambda: lines.put(child_process.stdout.readline()), daemon=True
    ).start()
    worker = None
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    k.OpenProcess.restype = w.HANDLE
    k.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    k.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
    k.QueryFullProcessImageNameW.argtypes = [
        w.HANDLE,
        w.DWORD,
        w.LPWSTR,
        ctypes.POINTER(w.DWORD),
    ]
    k.CloseHandle.argtypes = [w.HANDLE]
    try:
        value = json.loads(lines.get(timeout=10))
        assert value["image_sha256"] == sha(IMAGE)
        worker = k.OpenProcess(0x100000 | 0x1000, False, value["worker_pid"])
        assert worker and created(value["worker_pid"]) == value["worker_created"]
        path = ctypes.create_unicode_buffer(32768)
        count = w.DWORD(len(path))
        assert k.QueryFullProcessImageNameW(worker, 0, path, ctypes.byref(count))
        assert Path(path.value).resolve() == IMAGE.resolve()
        child_process.kill()  # Retained real launcher handle, never a PID scan.
        launcher_exit = child_process.wait(timeout=5)
        assert k.WaitForSingleObject(worker, 8000) == 0
        exit_code = w.DWORD()
        assert k.GetExitCodeProcess(worker, ctypes.byref(exit_code))
        sealed_json(
            EVIDENCE / (value["lab"] + "-supervisor-exit.json"),
            dict(
                launcher_exit=launcher_exit,
                worker_exit=exit_code.value,
                worker_pid=value["worker_pid"],
                worker_created=value["worker_created"],
                image_sha256=value["image_sha256"],
                request_id=value["request"],
                original_session=value["session"],
                observed_by="OwnedGrandparentHandle",
            ),
        )
        assert exit_code.value == 2
        # The creator was this exact owned child; this is audit-only adoption
        # of its retained receipt, never constructor or held authority.
        lab = object.__new__(OwnedLab)
        lab.lab, lab.constructor, lab.request = (
            value["lab"],
            value["constructor"],
            value["request"],
        )
        lab.root = EVIDENCE / ("rigarus-s2-" + lab.lab)
        lab.registration, lab.registration_sha = (
            value["registration"],
            value["registration_sha"],
        )
        lab.events, lab.generation, lab.fault, lab.pause = [], 1, None, None
        old_folder = lab.root / "profile/maintenance-lab" / value["session"]
        assert not (old_folder / "observed-exit.json").exists()
        before = lab.audit()
        reopens = []
        for _ in range(2):
            lab.start("Reopen")
            lab.send("Inspect")
            result = lab.next("Reopened")
            assert (
                result["maintenance_state"] == "Blocked"
                and not result["lab_evidence_held"]
            )
            reopens.append(lab.close()[1])
            assert lab.audit() == before
            assert not (old_folder / "observed-exit.json").exists()
        result = dict(
            status="PASS",
            lab_id=lab.lab,
            request_id=lab.request,
            launcher_exit=launcher_exit,
            worker_exit=exit_code.value,
            original_observed_exit_missing=True,
            audit=before,
            reopens=reopens,
        )
        sealed_json(
            EVIDENCE / (lab.lab + "-launcher-interruption.json"),
            json.loads(json.dumps(result)),
        )
        print(json.dumps(result), flush=True)
        return 0
    finally:
        if child_process.poll() is None:
            child_process.kill()
            child_process.wait(timeout=5)
        if worker:
            k.CloseHandle(worker)
        child_process.stdout.close()
        child_process.stderr.close()


if __name__ == "__main__":
    raise SystemExit(
        child() if os.environ.get("RIGARUS_S2_PARENT_CHILD") == "1" else qualification()
    )
