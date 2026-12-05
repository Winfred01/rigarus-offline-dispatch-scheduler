"""Real socket/SQLite/owned-process controls; packaged by the existing sidecar flag."""

import concurrent.futures
from contextlib import closing
import ctypes
import hashlib
import http.client
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from uuid import uuid4

import test_sidecar as baseline
from c2b_native_fixture import snapshot


def json_write(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=True)
        f.flush()
        os.fsync(f.fileno())


def plan(root, request, mode, arm=False):
    marker = json.loads((root / "c2b-scope.json").read_text(encoding="utf-8"))
    data = dict(
        format="rigarus-c2b-fault-plan-v1",
        mode=mode,
        fixture_id=marker["fixture_id"],
        request=request,
    )
    json_write(root / "c2b-fault-plan.json", data)
    digest = hashlib.sha256(
        json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if arm:
        control(root, "arm", digest)
    return digest


def control(root, name, digest):
    json_write(
        root / ("c2b-fault-" + name + ".json"),
        dict(format="rigarus-c2b-fault-control-v1", plan_sha256=digest),
    )


def event(root, name, seconds=10):
    deadline = time.monotonic() + seconds
    path = root / ("c2b-fault-" + name + ".json")
    while time.monotonic() < deadline:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            time.sleep(0.02)
    raise AssertionError("Missing owned fault checkpoint: " + name)


def terminate_verified(process, expected_exe, code=79, server_pid=None):
    if os.name != "nt":
        raise RuntimeError("Windows owned-handle qualification only")
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD),
    ]
    kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]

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
    handle = kernel.OpenProcess(
        0x1000 | 0x400 | 0x1 | 0x100000, False, server_pid or process.pid
    )
    assert handle
    buffer = ctypes.create_unicode_buffer(32768)
    size = wintypes.DWORD(len(buffer))
    assert process.poll() is None
    try:
        assert kernel.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size))
        assert Path(buffer.value).resolve() == Path(expected_exe).resolve()
        info = Basic()
        assert query(handle, 0, ctypes.byref(info), ctypes.sizeof(info), None) == 0
        assert info.pid == (server_pid or process.pid)
        assert info.pid == process.pid or info.parent == process.pid
        assert kernel.TerminateProcess(handle, code)
        assert process.wait(timeout=12) == code
    finally:
        kernel.CloseHandle(handle)


class CreateFaultTests(unittest.TestCase):
    launch = baseline.SidecarTests.launch
    read_port = staticmethod(baseline.SidecarTests.read_port)
    request = staticmethod(baseline.SidecarTests.request)
    cleanup_process = staticmethod(baseline.SidecarTests.cleanup_process)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "owned"
        result = subprocess.run(
            [
                sys.executable,
                "tests/c2b_native_fixture.py",
                "setup",
                str(self.root),
                str(uuid4()),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=45,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.body = json.loads(result.stdout)["request"]
        self.database = self.root / "data/rigarus.db"
        self.before = snapshot(self.database)
        self.token, self.instance = secrets.token_hex(32), str(uuid4())

    def start(self, mode, arm=False):
        self.plan_sha = plan(self.root, self.body, mode, arm)
        self.process = self.launch(
            self.token, editor_test=True, c2b_instance=self.instance, c2b_faults=True
        )
        self.port = self.read_port(self.process)
        self.headers = {"x-rigarus-c2b-instance": self.instance}

    def post(self, route):
        # New observer budget8s contains the unchanged SQLite5s busy deadline.
        with closing(
            http.client.HTTPConnection("127.0.0.1", self.port, timeout=8)
        ) as c:
            c.request(
                "POST",
                route,
                json.dumps(self.body),
                {
                    **self.headers,
                    "Authorization": "Bearer " + self.token,
                    "Content-Type": "application/json",
                },
            )
            response = c.getresponse()
            return response.status, json.loads(response.read())

    def stop(self):
        self.process.stdin.close()
        self.assertEqual(self.process.wait(timeout=12), 0)

    def test_socket_is_aborted_only_after_independent_committed_receipt(self):
        self.start("socket-loss", True)
        with self.assertRaises((http.client.RemoteDisconnected, ConnectionResetError)):
            self.post("/day-editor/submit")
        committed = event(self.root, "commit-before-abort")
        aborted = event(self.root, "socket-aborted")
        self.assertEqual(committed["observed_submit_posts"], 1)
        self.assertEqual(committed["wire_submit_posts"], 1)
        self.assertEqual(
            committed["payload_sha256"], committed["receipt_payload_sha256"]
        )
        self.assertEqual(committed["response_headers_forwarded"], 0)
        self.assertTrue(aborted["transport_closing"])
        self.assertEqual(
            json.loads(committed["receipt_result_json"])["outcome"], "Committed"
        )
        after = snapshot(self.database)
        status, proof = self.post("/day-editor/prototype/resolve-create")
        self.assertEqual(
            (status, proof["outcome"], proof["observed_submit_posts"]),
            (200, "Committed", 1),
        )
        self.assertEqual(after, snapshot(self.database))
        self.stop()

    def test_short_client_timeout_is_real_socket_wait_not_native_qualification(self):
        self.start("proof-timeout")
        self.assertEqual(self.post("/day-editor/submit")[1]["outcome"], "Committed")
        after = snapshot(self.database)
        control(self.root, "arm", self.plan_sha)
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=0.5)
        try:
            connection.request(
                "POST",
                "/day-editor/prototype/resolve-create",
                json.dumps(self.body),
                {
                    **self.headers,
                    "Authorization": "Bearer " + self.token,
                    "Content-Type": "application/json",
                },
            )
            with self.assertRaises(TimeoutError):
                connection.getresponse()
        finally:
            connection.close()
            control(self.root, "release", self.plan_sha)
        self.assertTrue(event(self.root, "proof-timeout-entered")["in_transaction"])
        event(self.root, "proof-timeout-released")
        self.assertEqual(
            self.post("/day-editor/prototype/resolve-create")[1]["outcome"], "Committed"
        )
        self.assertEqual(after, snapshot(self.database))
        self.stop()

    def test_delete_journal_exclusive_lock_produces_observed_sqlite_busy(self):
        with closing(sqlite3.connect(self.database)) as c:
            self.assertEqual(
                c.execute("PRAGMA journal_mode=DELETE").fetchone()[0], "delete"
            )
        self.start("busy-observe")
        self.assertEqual(self.post("/day-editor/submit")[1]["outcome"], "Committed")
        after = snapshot(self.database)
        control(self.root, "arm", self.plan_sha)
        with closing(sqlite3.connect(self.database)) as lock:
            lock.execute("BEGIN EXCLUSIVE")
            code, _ = self.post("/day-editor/prototype/resolve-create")
            self.assertEqual(code, 503)
            busy = event(self.root, "sqlite-error")
            self.assertEqual(busy["sqlite_errorcode"], sqlite3.SQLITE_BUSY)
            self.assertEqual(busy["sqlite_errorname"], "SQLITE_BUSY")
            self.assertEqual(self.post("/day-editor/prototype/resolve-create")[0], 503)
            repeated = [
                json.loads(p.read_text(encoding="utf-8"))
                for p in self.root.glob("c2b-fault-sqlite-error-*.json")
            ]
            self.assertEqual(len(repeated), 1)
            self.assertEqual(repeated[0]["sqlite_errorcode"], sqlite3.SQLITE_BUSY)
            lock.rollback()
        self.assertEqual(
            self.post("/day-editor/prototype/resolve-create")[1]["outcome"], "Committed"
        )
        self.assertEqual(after, snapshot(self.database))
        self.stop()

    def test_wal_writer_does_not_fabricate_busy(self):
        with closing(sqlite3.connect(self.database)) as c:
            self.assertEqual(c.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
        self.start("busy-observe")
        self.assertEqual(self.post("/day-editor/submit")[1]["outcome"], "Committed")
        after = snapshot(self.database)
        control(self.root, "arm", self.plan_sha)
        with closing(sqlite3.connect(self.database)) as lock:
            lock.execute("BEGIN IMMEDIATE")
            code, proof = self.post("/day-editor/prototype/resolve-create")
            self.assertEqual((code, proof["outcome"]), (200, "Committed"))
            lock.rollback()
        self.assertFalse((self.root / "c2b-fault-sqlite-error.json").exists())
        self.assertEqual(after, snapshot(self.database))
        self.stop()

    @unittest.skipUnless(os.name == "nt", "requires an owned Windows process handle")
    def test_owned_process_ends_inside_business_transaction_without_receipt(self):
        self.start("transaction-pause", True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(self.post, "/day-editor/submit")
            checkpoint = event(self.root, "transaction-open")
            self.assertTrue(checkpoint["in_transaction"])
            self.assertFalse(checkpoint["receipt_present"])
            self.assertEqual(checkpoint["observed_submit_posts"], 1)
            self.assertEqual(checkpoint["wire_submit_posts"], 1)
            self.assertLess(
                time.monotonic_ns() - checkpoint["monotonic_ns"], 20_000_000_000
            )
            terminate_verified(
                self.process,
                os.environ.get("RIGARUS_SIDECAR_TEST_EXE") or sys._base_executable,
                server_pid=checkpoint["sidecar_pid"],
            )
            with self.assertRaises(
                (http.client.RemoteDisconnected, ConnectionResetError)
            ):
                future.result(timeout=12)
        self.assertEqual(self.before, snapshot(self.database))

    def test_invalid_fixed_plan_cannot_start_or_modify_database(self):
        plan(self.root, self.body, "not-supported")
        process = self.launch(
            self.token, editor_test=True, c2b_instance=self.instance, c2b_faults=True
        )
        self.assertNotEqual(process.wait(timeout=12), 0)
        self.assertEqual(self.before, snapshot(self.database))

    def test_fault_plan_without_separate_flag_keeps_normal_response(self):
        plan(self.root, self.body, "socket-loss", True)
        self.process = self.launch(
            self.token, editor_test=True, c2b_instance=self.instance
        )
        self.port = self.read_port(self.process)
        self.headers = {"x-rigarus-c2b-instance": self.instance}
        self.assertEqual(self.post("/day-editor/submit")[1]["outcome"], "Committed")
        self.assertFalse((self.root / "c2b-fault-socket-aborted.json").exists())
        self.stop()

    def test_fault_switch_without_owned_prototype_is_rejected(self):
        process = self.launch(self.token, c2b_faults=True)
        self.assertEqual(process.wait(timeout=12), 2)
        self.assertEqual(self.before, snapshot(self.database))
