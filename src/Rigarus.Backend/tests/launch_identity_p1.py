"""Explicit one-launch No-Pipe identity probe. Standard library only.

No backend/native-pipe import, no database, no captured subprocess output.
All paths/tokens/PIDs/handles are evidence-local, never public report fields.
"""

import argparse
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import UUID, uuid4

REPO = Path(__file__).resolve().parents[3]
ROOT = REPO.parent.parent / ".local" / "experiment-a-p1-7470506689"
OLD = REPO.parent.parent / ".local" / "experiment-a-7470043735"
FORMAT = "rigarus-a-p1-no-pipe-v1"


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def source():
    # Read worktree metadata directly: no Git child/capture pipe.
    gd = Path(
        (REPO / ".git").read_text(encoding="utf-8").strip().removeprefix("gitdir: ")
    )
    common = (gd / (gd / "commondir").read_text(encoding="utf-8").strip()).resolve()
    ref = (gd / "HEAD").read_text(encoding="utf-8").strip()
    assert ref == "ref: refs/heads/codex/issue-169-a-launch-identity"
    value = (common / ref.removeprefix("ref: ")).read_text(encoding="utf-8").strip()
    assert len(value) == 40 and set(value) <= set("0123456789abcdef")
    return value


def sealed(path, value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=True).encode()
    assert len(raw) <= 65536
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    assert path.read_bytes() == raw


def read(path):
    raw = path.read_bytes()
    assert len(raw) <= 65536
    return json.loads(raw)


def await_file(path, deadline):
    while not path.exists():
        if time.monotonic() >= deadline:
            raise TimeoutError("P1_FILE_DEADLINE")
        time.sleep(0.01)  # Finite file handshake, never Pipe/event/alternate launch.
    return read(path)


class Entry(c.Structure):
    _fields_ = [
        ("size", w.DWORD),
        ("usage", w.DWORD),
        ("pid", w.DWORD),
        ("heap", c.c_size_t),
        ("module", w.DWORD),
        ("threads", w.DWORD),
        ("parent", w.DWORD),
        ("priority", w.LONG),
        ("flags", w.DWORD),
        ("exe", w.WCHAR * 260),
    ]


class Native:
    def __init__(self):
        self.k = c.WinDLL("kernel32", use_last_error=True)
        declarations = {
            "OpenProcess": ([w.DWORD, w.BOOL, w.DWORD], w.HANDLE),
            "CloseHandle": ([w.HANDLE], w.BOOL),
            "GetProcessId": ([w.HANDLE], w.DWORD),
            "GetProcessTimes": ([w.HANDLE] + [c.POINTER(w.FILETIME)] * 4, w.BOOL),
            "QueryFullProcessImageNameW": (
                [w.HANDLE, w.DWORD, w.LPWSTR, c.POINTER(w.DWORD)],
                w.BOOL,
            ),
            "WaitForSingleObject": ([w.HANDLE, w.DWORD], w.DWORD),
            "GetExitCodeProcess": ([w.HANDLE, c.POINTER(w.DWORD)], w.BOOL),
            "CreateToolhelp32Snapshot": ([w.DWORD, w.DWORD], w.HANDLE),
            "Process32FirstW": ([w.HANDLE, c.POINTER(Entry)], w.BOOL),
            "Process32NextW": ([w.HANDLE, c.POINTER(Entry)], w.BOOL),
        }
        for name, (args, result) in declarations.items():
            getattr(self.k, name).argtypes = args
            getattr(self.k, name).restype = result
        self.owned, self.closed = [], []

    def open(self, pid):
        handle = self.k.OpenProcess(0x100000 | 0x1000, False, pid)
        if not handle:
            raise OSError("P1_OPEN_PROCESS")
        self.owned.append(handle)
        return handle

    def state(self, handle):
        created, exited, kernel, user = [w.FILETIME() for _ in range(4)]
        assert self.k.GetProcessTimes(
            handle, c.byref(created), c.byref(exited), c.byref(kernel), c.byref(user)
        ), "P1_PROCESS_TIMES"
        state, code = self.k.WaitForSingleObject(handle, 0), w.DWORD()
        assert state in (0, 258), "P1_WAIT_STATE"
        assert self.k.GetExitCodeProcess(handle, c.byref(code)), "P1_EXIT_CODE"
        return dict(
            pid=int(self.k.GetProcessId(handle)),
            created=(created.dwHighDateTime << 32) | created.dwLowDateTime,
            alive=state == 258,
            exit_code=None if state == 258 else int(code.value),
        )

    def info(self, handle):
        result = self.state(handle)
        assert result["alive"], "P1_LIVE_IMAGE_REQUIRED"
        name, size = c.create_unicode_buffer(32768), w.DWORD(32768)
        assert self.k.QueryFullProcessImageNameW(handle, 0, name, c.byref(size)), (
            "P1_IMAGE"
        )
        return result | dict(
            image=name.value, image_sha=sha(name.value), handle=int(handle)
        )

    def edges(self, wanted):
        handle = self.k.CreateToolhelp32Snapshot(2, 0)
        assert handle and handle != c.c_void_p(-1).value, "P1_SNAPSHOT"
        result = {}
        try:
            entry = Entry()
            entry.size = c.sizeof(entry)
            assert self.k.Process32FirstW(handle, c.byref(entry)), "P1_SNAPSHOT_FIRST"
            while True:
                if int(entry.pid) in wanted:
                    result[int(entry.pid)] = int(entry.parent)
                if not self.k.Process32NextW(handle, c.byref(entry)):
                    assert c.get_last_error() == 18, "P1_SNAPSHOT_INCOMPLETE"
                    break
        finally:
            assert self.k.CloseHandle(handle), "P1_SNAPSHOT_CLOSE"
        return result

    def close(self):
        while self.owned:
            handle = self.owned.pop()
            ok = bool(self.k.CloseHandle(handle))
            self.closed.append(ok)


def generation(a, b):
    return all(a[k] == b[k] for k in ("pid", "created", "image_sha"))


def exited_generation(before, after):
    # Same retained handle's PID/time, using image proof obtained while alive.
    return (
        before["pid"] == after["pid"]
        and before["created"] == after["created"]
        and after["alive"] is False
        and type(after["exit_code"]) is int
    )


def classify(attempt, launch, child, observed):
    """Diagnostic ownership proof only. Never changes the old direct-parent rule."""
    try:
        if (
            type(attempt["token"]) is not str
            or str(UUID(attempt["token"])) != attempt["token"]
        ):
            return "INCONCLUSIVE", "MISSING_TOKEN"
        if child["received_token"] != attempt["token"]:
            return "FAIL", "TOKEN_MISMATCH"
        root, popen, actual = attempt["root"], launch["popen"], child["self"]
        nodes = [
            root,
            popen,
            actual,
            child["root"],
            child["launcher"],
            observed["root"],
            observed["popen"],
            observed["child"],
        ]
        for n in nodes:
            if (
                any(type(n[k]) is not int or n[k] <= 0 for k in ("pid", "created"))
                or type(n["image_sha"]) is not str
                or len(n["image_sha"]) != 64
            ):
                return "INCONCLUSIVE", "MISSING_GENERATION"
            if type(n["alive"]) is not bool:
                return "INCONCLUSIVE", "MISSING_LIVENESS"
            if n["alive"] is not True:
                return "FAIL", "PROCESS_NOT_LIVE"
        if not generation(root, child["root"]) or not generation(
            root, observed["root"]
        ):
            return "FAIL", "ROOT_GENERATION_MISMATCH"
        if not generation(popen, child["launcher"]) or not generation(
            popen, observed["popen"]
        ):
            return "FAIL", "POPEN_GENERATION_MISMATCH"
        if not generation(actual, observed["child"]):
            return "FAIL", "CHILD_GENERATION_MISMATCH"
        if (
            child["source"] != attempt["source"]
            or child["script_sha"] != attempt["script_sha"]
        ):
            return "FAIL", "SOURCE_MISMATCH"
        if (
            actual["image_sha"] != root["image_sha"]
            or popen["image_sha"] != attempt["requested_sha"]
        ):
            return "FAIL", "IMAGE_MISMATCH"
        # Native snapshots from both observers must agree on exact known edges.
        p, d, t = str(popen["pid"]), str(root["pid"]), str(actual["pid"])
        first, second = child["edges"], observed["edges"]
        if first[p] != int(d) or second[p] != int(d):
            return "FAIL", "POPEN_PARENT_MISMATCH"
        if actual["pid"] == popen["pid"]:
            valid = (
                child["ppid"] == root["pid"]
                and first[t] == root["pid"]
                and second[t] == root["pid"]
            )
            kind = "DIRECT"
        else:
            valid = (
                child["ppid"] == popen["pid"]
                and first[t] == popen["pid"]
                and second[t] == popen["pid"]
            )
            valid = valid and root["created"] <= popen["created"] <= actual["created"]
            kind = "EXACT_OWNED_VENV_REDIRECTOR"
        return ("PASS", kind) if valid else ("FAIL", "UNKNOWN_PARENT_CHAIN")
    except (KeyError, TypeError, ValueError):
        return "INCONCLUSIVE", "MISSING_IDENTITY"


def child(token):
    attempt = read(ROOT / "attempt.json")
    deadline = attempt["deadline"]
    launch = await_file(ROOT / "launch.json", deadline)
    sealed(ROOT / "child-started.json", dict(token=token, pid=os.getpid()))
    api = Native()
    try:
        root = api.info(api.open(attempt["root"]["pid"]))
        own = api.info(api.open(os.getpid()))
        launcher = api.info(api.open(launch["popen"]["pid"]))
        wanted = {root["pid"], own["pid"], launcher["pid"]}
        result = dict(
            format=FORMAT,
            received_token=token,
            token_length=len(token),
            ppid=os.getppid(),
            self=own,
            root=root,
            launcher=launcher,
            edges=api.edges(wanted),
            source=source(),
            script_sha=sha(__file__),
            python=sys.version,
            sys_executable=sys.executable,
            base_executable=sys._base_executable,
        )
        sealed(ROOT / "child-info.json", result)
        decision = await_file(ROOT / "ack.json", deadline)
    finally:
        api.close()
    sealed(ROOT / "child-close.json", dict(closed=api.closed))
    return {"PASS": 0, "FAIL": 2, "INCONCLUSIVE": 3}[decision["outcome"]]


def parent():
    assert (
        sys.platform == "win32"
        and sys.maxsize > 2**32
        and sys.getwindowsversion().build >= 22000
    )
    assert not c.windll.shell32.IsUserAnAdmin()
    assert REPO.name == "issue-169-a-launch-identity" and REPO.parent.name == ".local"
    assert not ROOT.exists(), "P1_GUARD_CONSUMED"
    for path in ROOT.parents:
        assert (
            not path.is_symlink()
            and not getattr(path.lstat(), "st_file_attributes", 0) & 0x400
        )
    old_hash = sha(OLD / "attempt.json")
    api = Native()
    process = None
    report = dict(
        format=FORMAT,
        outcome="INCONCLUSIVE",
        reason="UNOBSERVED",
        source=source(),
        launch_count=0,
    )
    try:
        root_handle = api.open(os.getpid())
        root = api.info(root_handle)
        assert root["alive"] and root["pid"] == os.getpid()
        requested = str(Path(sys.executable).resolve())
        ROOT.mkdir()  # Approval-specific exclusive guard, never reset/replaced.
        attempt = dict(
            format=FORMAT,
            token=str(uuid4()),
            approval="7470506689",
            source=source(),
            script_sha=sha(__file__),
            root=root,
            requested=requested,
            requested_sha=sha(requested),
            old_guard_sha=old_hash,
            deadline=time.monotonic() + 8,
            windows=list(sys.getwindowsversion()),
            python=sys.version,
        )
        sealed(ROOT / "attempt.json", attempt)
        with (
            (ROOT / "stdout.bin").open("xb") as stdout,
            (ROOT / "stderr.bin").open("xb") as stderr,
        ):
            process = subprocess.Popen(
                [requested, str(Path(__file__).resolve()), "--child", attempt["token"]],
                stdin=subprocess.DEVNULL,
                stdout=stdout,
                stderr=stderr,
                creationflags=subprocess.CREATE_NO_WINDOW,
                close_fds=True,
            )
            report["launch_count"] = 1
            popen = api.info(int(process._handle))
            assert popen["pid"] == process.pid
            launch = dict(popen=popen)
            sealed(ROOT / "launch.json", launch)
            info = await_file(ROOT / "child-info.json", attempt["deadline"])
            child_handle = api.open(info["self"]["pid"])
            observed = dict(
                root=api.info(root_handle),
                popen=api.info(int(process._handle)),
                child=api.info(child_handle),
                edges=api.edges({root["pid"], popen["pid"], info["self"]["pid"]}),
            )
            # JSON object keys have a single canonical representation for pure tests too.
            observed = json.loads(json.dumps(observed))
            outcome, reason = classify(attempt, launch, info, observed)
            sealed(ROOT / "parent-info.json", observed)
            sealed(ROOT / "ack.json", dict(outcome=outcome, reason=reason))
            exit_code = process.wait(
                timeout=max(0, attempt["deadline"] - time.monotonic())
            )
            end_child, end_launcher = (
                api.state(child_handle),
                api.state(int(process._handle)),
            )
            closed = read(ROOT / "child-close.json")
            if (
                not exited_generation(info["self"], end_child)
                or not exited_generation(popen, end_launcher)
                or not closed["closed"]
                or not all(closed["closed"])
            ):
                outcome, reason = "INCONCLUSIVE", "EXIT_OR_CLOSE_UNPROVEN"
            if outcome == "PASS" and (exit_code != 0 or end_child["exit_code"] != 0):
                outcome, reason = "INCONCLUSIVE", "EXIT_MISMATCH"
            report.update(
                outcome=outcome,
                reason=reason,
                token_match=info["received_token"] == attempt["token"],
                direct_parent_match=info["ppid"] == root["pid"],
                popen_equals_child=popen["pid"] == info["self"]["pid"],
                child_exit=end_child["exit_code"],
                popen_exit=exit_code,
                owned_live_residual=sum(n["alive"] for n in [end_child, end_launcher]),
                root=root,
                popen=popen,
                child=info["self"],
                child_ppid=info["ppid"],
                child_close=closed,
            )
    except Exception as error:
        report.update(outcome="INCONCLUSIVE", reason=type(error).__name__)
        if ROOT.exists():
            sealed(ROOT / "parent-error.json", dict(error=repr(error)))
        if process is not None:
            report["popen_exit"] = process.poll()
    finally:
        if process is not None and process.poll() is not None:
            try:
                process._handle.Close()
                report["popen_handle_closed"] = True
            except OSError:
                report.update(outcome="INCONCLUSIVE", reason="POPEN_CLOSE_UNPROVEN")
        api.close()
        report["parent_close"] = api.closed
    if report["outcome"] == "PASS" and not all(api.closed):
        report.update(outcome="INCONCLUSIVE", reason="PARENT_CLOSE_UNPROVEN")
    report.update(
        migration_allowed=False, preparation_allowed=False, verified_quiescent=False
    )
    sealed(ROOT / "result.json", report)
    print(
        json.dumps(
            {
                k: report.get(k)
                for k in [
                    "outcome",
                    "reason",
                    "launch_count",
                    "token_match",
                    "direct_parent_match",
                    "popen_equals_child",
                    "child_exit",
                    "popen_exit",
                    "owned_live_residual",
                ]
            }
        )
    )
    return {"PASS": 0, "FAIL": 2, "INCONCLUSIVE": 3}[report["outcome"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--child")
    args = parser.parse_args()
    if args.child:
        sys.exit(child(args.child))
    if args.once:
        sys.exit(parent())
    parser.error("Explicit --once required; no other execution mode")
