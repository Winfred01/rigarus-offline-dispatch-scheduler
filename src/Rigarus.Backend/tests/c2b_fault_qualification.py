"""Manual Windows native qualification. New synthetic roots only; no installer/GUI.

Usage: python tests/c2b_fault_qualification.py ABSOLUTE_RELEASE_EXE
Raw evidence is written exclusively under backend/.local; never commit it.
"""

import ctypes
from ctypes import wintypes
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import queue
import sqlite3
import subprocess
import sys
import threading
import time
import traceback
from uuid import uuid4

from c2b_native_fixture import snapshot
from test_day_create_faults import control, event, json_write, plan

BACKEND = Path(__file__).resolve().parents[1]
K = ctypes.WinDLL("kernel32", use_last_error=True) if os.name == "nt" else None
if K:
    K.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    K.OpenProcess.restype = wintypes.HANDLE
    K.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    K.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    K.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD),
    ]
    K.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    K.CloseHandle.argtypes = [wintypes.HANDLE]
OWNED = []


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snap(root):
    assert (root / "data/rigarus.db").is_file(), (
        "Never initialize a missing evidence database"
    )
    return json.loads(json.dumps(snapshot(root / "data/rigarus.db")))


def elevated_token():
    K.GetCurrentProcess.restype = wintypes.HANDLE
    security = ctypes.WinDLL("advapi32", use_last_error=True)
    security.OpenProcessToken.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.HANDLE),
    ]
    security.GetTokenInformation.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    handle = wintypes.HANDLE()
    assert security.OpenProcessToken(K.GetCurrentProcess(), 8, ctypes.byref(handle))
    try:
        value, size = wintypes.DWORD(), wintypes.DWORD()
        assert security.GetTokenInformation(
            handle, 20, ctypes.byref(value), ctypes.sizeof(value), ctypes.byref(size)
        )
        return bool(value.value)
    finally:
        K.CloseHandle(handle)


def fixture(parent, name, mode):
    root = parent / name
    result = subprocess.run(
        [
            sys.executable,
            str(BACKEND / "tests/c2b_native_fixture.py"),
            "setup",
            str(root),
            str(uuid4()),
        ],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=45,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    json_write(root / "setup-evidence.json", data)
    digest = plan(root, data["request"], mode)
    return root, data["request"], digest, snap(root)


class Native:
    def __init__(self, exe, root, index, reject=False):
        self.root, self.index = root, index
        self.events, self.errors, self.handle = [], [], None
        self.exe = exe
        env = os.environ.copy()
        for key in (
            "RIGARUS_C0_TEST",
            "RIGARUS_C1_TEST",
            "RIGARUS_DRAFT_TRANSACTIONS_TEST",
            "RIGARUS_DRAFT_RESTORE_TEST",
            "RIGARUS_SAFE_BACKUP_TEST",
            "RIGARUS_DATABASE_RECOVERY_TEST",
            "RIGARUS_CHAIN_PREVIEW_FAULT_TEST",
        ):
            env.pop(key, None)
        env.update(
            RIGARUS_C2B_TEST="1",
            RIGARUS_C2B_FAULT_TEST="1",
            RIGARUS_SMOKE_DATA_ROOT=str(root),
        )
        self.started = time.monotonic()
        self.p = subprocess.Popen(
            [str(exe), "--c2b-native-core"],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        OWNED.append(self)
        self.lines = queue.Queue()

        def stdout():
            for line in self.p.stdout:
                self.lines.put(line)
            self.lines.put(None)

        def stderr():
            for line in self.p.stderr:
                self.errors.append(line)

        self.out = threading.Thread(target=stdout, daemon=True)
        self.err = threading.Thread(target=stderr, daemon=True)
        self.out.start()
        self.err.start()
        while True:
            value = self.receive(30, eof=reject)
            if value is None:
                assert reject
                self.status = None
                break
            if value.get("event") == "C2BSidecarOwned":
                self.side_pid = value["sidecar_pid"]
                self.handle = K.OpenProcess(0x100000 | 0x1000, False, self.side_pid)
                assert self.handle
            if value.get("event") == "C2BNativeReady":
                assert not reject
                self.status = value["status"]
                break

    def receive(self, seconds=75, eof=False):
        # Observer75s contains the unchanged product HTTP60s; not its timeout.
        line = self.lines.get(timeout=seconds)
        if line is None:
            if eof:
                return None
            raise AssertionError("Native ended before expected response")
        value = json.loads(line)
        self.events.append(value)
        return value

    def send_only(self, body):
        self.p.stdin.write(json.dumps(body, ensure_ascii=True) + "\n")
        self.p.stdin.flush()

    def command(self, body):
        self.send_only(body)
        return self.receive()

    def create(self, request, action="submit", wait=True):
        body = dict(
            action=action,
            request=request,
            native_session=self.status["native_session"],
            generation=self.status["generation"],
        )
        self.send_only(body)
        return self.receive() if wait else None

    def resolve(self, request):
        return self.command(dict(action="resolve", request_id=request["request_id"]))

    def kill_owned_sidecar(self, checkpoint):
        pid = checkpoint["sidecar_pid"]
        handle = K.OpenProcess(0x100000 | 0x1000 | 0x400 | 1, False, pid)
        assert handle
        try:
            image = ctypes.create_unicode_buffer(32768)
            length = wintypes.DWORD(len(image))
            assert K.QueryFullProcessImageNameW(handle, 0, image, ctypes.byref(length))
            assert (
                Path(image.value).resolve()
                == (self.exe.parent / "sidecar/Rigarus.Sidecar.exe").resolve()
            )
            if pid != self.side_pid:

                class Basic(ctypes.Structure):
                    _fields_ = [
                        ("reserved", ctypes.c_void_p),
                        ("peb", ctypes.c_void_p),
                        ("reserved2", ctypes.c_void_p * 2),
                        ("pid", ctypes.c_size_t),
                        ("parent", ctypes.c_size_t),
                    ]

                query = ctypes.WinDLL("ntdll").NtQueryInformationProcess
                query.argtypes = [
                    wintypes.HANDLE,
                    wintypes.ULONG,
                    ctypes.c_void_p,
                    wintypes.ULONG,
                    ctypes.c_void_p,
                ]
                info = Basic()
                assert (
                    query(handle, 0, ctypes.byref(info), ctypes.sizeof(info), None) == 0
                )
                assert info.pid == pid and info.parent == self.side_pid
            assert time.monotonic_ns() - checkpoint["monotonic_ns"] < 20_000_000_000
            assert K.TerminateProcess(handle, 79)
            assert K.WaitForSingleObject(handle, 12000) == 0
        finally:
            K.CloseHandle(handle)

    def finish(self, native_exit=0, side_exit=0):
        if self.p.poll() is None:
            self.p.stdin.close()
        actual = self.p.wait(timeout=12)
        self.out.join(2)
        self.err.join(2)
        wait = K.WaitForSingleObject(self.handle, 12000)
        code = wintypes.DWORD()
        assert K.GetExitCodeProcess(self.handle, ctypes.byref(code))
        result = dict(
            native_pid=self.p.pid,
            sidecar_pid=self.side_pid,
            native_exit=actual,
            sidecar_exit=code.value,
            sidecar_wait=wait,
            elapsed_ms=round((time.monotonic() - self.started) * 1000),
            events=self.events,
            stderr=self.errors,
        )
        json_write(self.root / f"native-{self.index}.json", result)
        K.CloseHandle(self.handle)
        self.handle = None
        assert (actual, wait, code.value) == (native_exit, 0, side_exit), result
        return result


def state(value, expected, server=None):
    assert value["ok"], value
    s = value["status"]
    assert len(s["requests"]) == 1
    assert s["requests"][0]["request_state"] == expected, s
    if server:
        assert s["requests"][0]["server_outcome"] == server
    assert all(
        s[k] is False
        for k in ("migration_allowed", "preparation_allowed", "verified_quiescent")
    )
    return s


def originals(root, request):
    folder = root / "c2b-full-day" / request["profile_id"] / request["request_id"]
    return {p.name: sha(p) for p in folder.iterdir()}


def reopens(exe, root, request, after, expected="TerminalConfirmed", start=2):
    before_files = originals(root, request)
    for index in (start, start + 1):
        n = Native(exe, root, index)
        assert n.status["requests"][0]["request_state"] == "Unknown"
        s = state(n.resolve(request), expected)
        assert s["observed_submit_posts"] == 0
        n.finish()
        assert snap(root) == after
        assert originals(root, request) == before_files


def account(before, after, committed):
    assert after["integrity"] == [["ok"]] and after["foreign_keys"] == []
    if not committed:
        assert before == after
        return
    allowed = {
        "DayDraftAssignments",
        "DayDraftChanges",
        "DayDraftMembers",
        "DayEditorReceipts",
        "sqlite_sequence",
    }
    assert {
        k for k in before["tables"] if before["tables"][k] != after["tables"][k]
    } == allowed
    assert all(
        after["counts"][k] == before["counts"][k] + 1
        for k in allowed - {"sqlite_sequence"}
    )


def main():
    assert os.name == "nt"
    exe = Path(sys.argv[1]).resolve()
    parent = BACKEND / ".local/c2b-native-faults" / str(uuid4())
    parent.mkdir(parents=True, exist_ok=False)
    report = dict(
        source_head=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=BACKEND, text=True
        ).strip(),
        exe_sha256=sha(exe),
        sidecar_sha256=sha(exe.parent / "sidecar/Rigarus.Sidecar.exe"),
        cases=[],
    )
    report["token_elevated"] = elevated_token()
    report["qualifier_sha256"] = sha(Path(__file__))

    def save_case(name, root, request, before, committed):
        after = snap(root)
        account(before, after, committed)
        with closing(sqlite3.connect(root / "data/rigarus.db")) as c:
            journal_mode = c.execute("PRAGMA journal_mode").fetchone()[0]
        report["cases"].append(
            dict(
                case=name,
                result="PASS",
                profile_id=request["profile_id"],
                request_id=request["request_id"],
                before=before,
                after=after,
                original_files=originals(root, request),
                journal_mode=journal_mode,
            )
        )
        json_write(
            parent / f"case-{len(report['cases'])}-summary.json", report["cases"][-1]
        )
        return after

    root, q, digest, before = fixture(parent, "B08", "socket-loss")
    control(root, "arm", digest)
    n = Native(exe, root, 1)
    s = state(n.create(q), "TerminalConfirmed", "Committed")
    assert s["observed_submit_posts"] == 1
    committed = event(root, "commit-before-abort")
    aborted = event(root, "socket-aborted")
    assert committed["payload_sha256"] == committed["receipt_payload_sha256"]
    assert committed["observed_submit_posts"] == committed["wire_submit_posts"] == 1
    assert aborted["transport_closing"] and aborted["response_headers_forwarded"] == 0
    n.finish()
    errors = [json.loads(v) for v in n.errors if v.startswith("{")]
    assert any(
        v.get("event") == "C2BFaultTransportError" and v["submit"] for v in errors
    )
    assert any(
        v.get("event") == "C2BFaultUnknownAfterTransport" and not v["terminal_exists"]
        for v in errors
    )
    after = save_case("B08", root, q, before, True)
    reopens(exe, root, q, after)

    root, q, digest, before = fixture(parent, "B09-timeout", "proof-timeout")
    n = Native(exe, root, 1)
    state(n.create(q), "TerminalConfirmed", "Committed")
    files = originals(root, q)
    control(root, "arm", digest)
    s = state(n.resolve(q), "Blocked", "Committed")
    assert event(root, "proof-timeout-entered")["in_transaction"]
    control(root, "release", digest)
    event(root, "proof-timeout-released")
    state(n.resolve(q), "TerminalConfirmed", "Committed")
    assert originals(root, q) == files
    n.finish()
    errors = [json.loads(v) for v in n.errors if v.startswith("{")]
    assert any(
        v.get("event") == "C2BFaultTransportError"
        and not v["submit"]
        and v["is_timeout"]
        and 59000 <= v["elapsed_ms"] <= 70000
        for v in errors
    )
    after = save_case("B09-timeout", root, q, before, True)
    reopens(exe, root, q, after)

    root, q, digest, before = fixture(parent, "B09-unknown", "proof-timeout")
    n = Native(exe, root, 1)
    assert n.create(q, "register-exit")["event"] == "AfterIntentBeforeClaim"
    n.finish(native_exit=77)
    files = originals(root, q)
    n = Native(exe, root, 2)
    control(root, "arm", digest)
    state(n.resolve(q), "Unknown")
    control(root, "release", digest)
    event(root, "proof-timeout-released")
    s = state(n.resolve(q), "Unknown")
    assert s["observed_submit_posts"] == 0
    n.finish()
    errors = [json.loads(v) for v in n.errors if v.startswith("{")]
    assert any(
        v.get("is_timeout") and not v["submit"] and v["elapsed_ms"] >= 59000
        for v in errors
        if v.get("event") == "C2BFaultTransportError"
    )
    n = Native(exe, root, 3)
    assert state(n.resolve(q), "Unknown")["observed_submit_posts"] == 0
    n.finish()
    assert originals(root, q) == files
    save_case("B09-unknown", root, q, before, False)

    for mode in ("WAL", "DELETE"):
        root, q, digest, before = fixture(parent, "B09-" + mode, "busy-observe")
        with closing(sqlite3.connect(root / "data/rigarus.db")) as c:
            assert (
                c.execute("PRAGMA journal_mode=" + mode).fetchone()[0].lower()
                == mode.lower()
            )
        n = Native(exe, root, 1)
        state(n.create(q), "TerminalConfirmed", "Committed")
        files = originals(root, q)
        control(root, "arm", digest)
        with closing(sqlite3.connect(root / "data/rigarus.db")) as lock:
            lock.execute("BEGIN IMMEDIATE" if mode == "WAL" else "BEGIN EXCLUSIVE")
            if mode == "WAL":
                state(n.resolve(q), "TerminalConfirmed", "Committed")
                assert not (root / "c2b-fault-sqlite-error.json").exists()
            else:
                state(n.resolve(q), "Blocked", "Committed")
                busy = event(root, "sqlite-error")
                assert (
                    busy["sqlite_errorcode"] == 5
                    and busy["sqlite_errorname"] == "SQLITE_BUSY"
                )
                assert 4500 <= busy["elapsed_ms"] <= 8000
                state(n.resolve(q), "Blocked", "Committed")
                repeated = [
                    json.loads(p.read_text(encoding="utf-8"))
                    for p in root.glob("c2b-fault-sqlite-error-*.json")
                ]
                assert len(repeated) == 1 and repeated[0]["sqlite_errorcode"] == 5
            lock.rollback()
        state(n.resolve(q), "TerminalConfirmed", "Committed")
        assert originals(root, q) == files
        n.finish()
        after = save_case("B09-" + mode, root, q, before, True)
        reopens(exe, root, q, after)

    root, q, digest, before = fixture(parent, "B11", "transaction-pause")
    control(root, "arm", digest)
    n = Native(exe, root, 1)
    n.create(q, wait=False)
    checkpoint = event(root, "transaction-open")
    assert checkpoint["in_transaction"] and not checkpoint["receipt_present"]
    assert checkpoint["observed_submit_posts"] == checkpoint["wire_submit_posts"] == 1
    assert snap(root) == before
    assert set(originals(root, q)) == {"intent.json", "dispatch-attempt.json"}
    n.kill_owned_sidecar(checkpoint)
    state(n.receive(), "Unknown")
    n.finish(side_exit=79)
    after = save_case("B11", root, q, before, False)
    reopens(exe, root, q, after, expected="Unknown")

    # B18: ordinary junction, both endpoints fresh and task-owned. Never clean it.
    if report["token_elevated"]:
        report["cases"].append(
            dict(
                case="B18",
                result="NOT RUN",
                reason="elevated token is not ordinary-permission evidence; no token change attempted",
            )
        )
        report.update(
            migration_allowed=False, preparation_allowed=False, verified_quiescent=False
        )
        json_write(parent / "qualification.json", report)
        print(
            json.dumps(
                dict(
                    evidence=str(parent),
                    cases=[
                        dict(case=c["case"], result=c["result"])
                        for c in report["cases"]
                    ],
                )
            )
        )
        return
    root, q, digest, before = fixture(parent, "B18", "busy-observe")
    n = Native(exe, root, 1)
    n.create(q, "register-exit")
    n.finish(native_exit=77)
    n = Native(exe, root, 2)
    assert n.status["requests"][0]["request_state"] == "Unknown"
    n.finish()
    original = root / "c2b-full-day" / q["profile_id"]
    target = root / "owned-reparse-target"
    assert original.resolve().is_relative_to(
        parent
    ) and target.resolve().is_relative_to(parent)
    files = originals(root, q)
    assert not target.exists() and not original.is_symlink()
    os.rename(original, target)

    def quoted(p):
        return "'" + str(p).replace("'", "''") + "'"

    command = (
        "New-Item -ItemType Junction -Path "
        + quoted(original)
        + " -Target "
        + quoted(target)
        + " | Out-Null"
    )
    created = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        timeout=12,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    json_write(
        root / "junction-creation.json",
        dict(exit=created.returncode, stdout=created.stdout, stderr=created.stderr),
    )
    if created.returncode != 0:
        report["cases"].append(
            dict(
                case="B18",
                result="NOT RUN",
                reason="ordinary junction unavailable; no escalation or fallback",
            )
        )
        json_write(
            parent / f"case-{len(report['cases'])}-summary.json", report["cases"][-1]
        )
    else:
        assert original.lstat().st_file_attributes & 0x400
        n = Native(exe, root, 3, reject=True)
        n.finish(native_exit=2)
        assert originals(root, q) == files
        save_case("B18", root, q, before, False)
    report.update(
        migration_allowed=False, preparation_allowed=False, verified_quiescent=False
    )
    json_write(parent / "qualification.json", report)
    print(
        json.dumps(
            dict(
                evidence=str(parent),
                cases=[
                    dict(case=c["case"], result=c["result"]) for c in report["cases"]
                ],
            )
        )
    )


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        # Only owned launcher handles; close stdin to stop their owned sidecars.
        for n in OWNED:
            plan_path = n.root / "c2b-fault-plan.json"
            if plan_path.exists() and not (n.root / "c2b-fault-release.json").exists():
                data = json.loads(plan_path.read_text(encoding="utf-8"))
                digest = hashlib.sha256(
                    json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest()
                control(n.root, "release", digest)
            if n.p.poll() is None:
                n.p.stdin.close()
                try:
                    n.p.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    n.p.terminate()
                    n.p.wait(timeout=12)
            if not (n.root / f"native-{n.index}.json").exists():
                json_write(
                    n.root / f"failed-native-{n.index}.json",
                    dict(
                        native_pid=n.p.pid,
                        native_exit=n.p.poll(),
                        events=n.events,
                        stderr=n.errors,
                        exception=traceback.format_exc(),
                    ),
                )
        raise
