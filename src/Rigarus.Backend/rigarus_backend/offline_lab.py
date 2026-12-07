"""S2 runtime preflight only. No Profile construction or maintenance authority."""

import ctypes
import hashlib
import json
import os
import platform
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import _sqlite3

from .backup_build import build_commit
from .backup_paths import ordinary
from .compatibility import require

FORMAT = "rigarus-offline-lab-runtime-v1"
REFERENCE = "https://www.sqlite.org/wal.html"


def patched_wal_runtime(version):
    """Official WAL-reset fixes, not a general SQLite security certification."""
    require(
        isinstance(version, str) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version),
        "S2_RUNTIME_VERSION_UNKNOWN",
    )
    parts = tuple(map(int, version.split(".")))
    return (
        parts >= (3, 51, 3)
        or (3, 50, 7) <= parts < (3, 51, 0)
        or (3, 44, 6) <= parts < (3, 45, 0)
    )


def image_identity(path):
    path = Path(path)
    before = ordinary(path)
    require(0 < before.st_size <= 64 * 1024 * 1024, "S2_IMAGE_LIMIT")
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    after = ordinary(path)
    require(
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
        "S2_IMAGE_CHANGED",
    )
    return dict(name=path.name, size=after.st_size, sha256=sha)


def loaded_sqlite():
    """Inspect this process only; never load/switch/install another Runtime."""
    require(os.name == "nt", "S2_WINDOWS_RUNTIME_REQUIRED")
    from ctypes import wintypes as w

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.GetCurrentProcess.restype = w.HANDLE
    psapi.EnumProcessModules.argtypes = [
        w.HANDLE,
        ctypes.POINTER(w.HMODULE),
        w.DWORD,
        ctypes.POINTER(w.DWORD),
    ]
    kernel.GetModuleFileNameW.argtypes = [w.HMODULE, w.LPWSTR, w.DWORD]
    modules = (w.HMODULE * 512)()
    needed = w.DWORD()
    require(
        psapi.EnumProcessModules(
            kernel.GetCurrentProcess(),
            modules,
            ctypes.sizeof(modules),
            ctypes.byref(needed),
        )
        and needed.value <= ctypes.sizeof(modules),
        "S2_MODULE_INVENTORY_UNKNOWN",
    )
    matches = []
    for handle in modules[: needed.value // ctypes.sizeof(w.HMODULE)]:
        buffer = ctypes.create_unicode_buffer(32768)
        length = kernel.GetModuleFileNameW(handle, buffer, len(buffer))
        require(0 < length < len(buffer), "S2_MODULE_PATH_UNKNOWN")
        path = Path(buffer.value)
        if path.name.lower() == "sqlite3.dll":
            matches.append((handle, path))
    require(len(matches) == 1, "S2_SQLITE_MODULE_AMBIGUOUS")
    handle, path = matches[0]
    # Passing the already-loaded handle does not call LoadLibrary.
    library = ctypes.CDLL(str(path), handle=handle)
    library.sqlite3_libversion.restype = ctypes.c_char_p
    library.sqlite3_sourceid.restype = ctypes.c_char_p
    return (
        library.sqlite3_libversion().decode("ascii"),
        library.sqlite3_sourceid().decode("ascii"),
        image_identity(path),
    )


def runtime_report():
    require(os.environ.get("RIGARUS_S2_TEST") == "1", "S2_TEST_SCOPE_CLOSED")
    # No disk database, Profile, URI, SQL or path comes from a caller.
    with closing(sqlite3.connect(":memory:")) as connection:
        version, source = connection.execute(
            "SELECT sqlite_version(), sqlite_source_id()"
        ).fetchone()
    dll_version, dll_source, dll = loaded_sqlite()
    require(
        version == sqlite3.sqlite_version == dll_version and source == dll_source,
        "S2_RUNTIME_BINDING_MISMATCH",
    )
    require(
        re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d [a-f0-9]{40,64}", source),
        "S2_SOURCE_ID_UNKNOWN",
    )
    patched = patched_wal_runtime(version)
    return dict(
        format=FORMAT,
        scope="FreshOfflineLabOnly",
        component="RuntimePreflightOnly",
        evidence_layer="PackagedSidecar"
        if getattr(sys, "frozen", False)
        else "SourcePython",
        build_commit=build_commit(),
        application_version="0.1.0",
        process_id=os.getpid(),
        windows_version=platform.version(),
        machine=platform.machine(),
        sqlite_version=version,
        sqlite_source_id=source,
        sqlite_module=dll,
        sqlite_extension=image_identity(_sqlite3.__file__),
        executable=image_identity(sys.executable),
        wal_reset_patch="RecognizedPatchedVersion" if patched else "BlockedUnpatched",
        runtime_gate="PatchRecognizedOnly" if patched else "Blocked",
        reference=REFERENCE,
        database_opened="MemoryOnly",
        profile_created=False,
        held_session_created=False,
        lab_evidence_held=False,
        physical_store_verified=False,
        preparation_allowed=False,
        migration_allowed=False,
        verified_quiescent=False,
    )


def cli():
    try:
        report = runtime_report()
        print(json.dumps(report, separators=(",", ":")))
        return 0 if report["runtime_gate"] == "PatchRecognizedOnly" else 2
    except (OSError, ValueError, sqlite3.Error, AttributeError, UnicodeError):
        # No raw path, payload, exception chain, or inferred positive state.
        print(
            json.dumps(
                dict(
                    format=FORMAT,
                    scope="FreshOfflineLabOnly",
                    component="RuntimePreflightOnly",
                    runtime_gate="Blocked",
                    reason="S2_RUNTIME_OR_SCOPE_UNPROVEN",
                    preparation_allowed=False,
                    migration_allowed=False,
                    verified_quiescent=False,
                    lab_evidence_held=False,
                ),
                separators=(",", ":"),
            )
        )
        return 2


# S2 is a private, non-HTTP synthetic worker. It cannot open an arbitrary
# database, execute supplied SQL, initialize an adopted profile or run business.
LAB_FORMAT = "rigarus-fresh-offline-lab-v1"
LAB_DLL = "4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea"
LAB_SOURCE = "2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76"


def physical(path, *, directory=False):
    value = ordinary(path, directory)
    require(directory or value.st_nlink == 1, "S2_FILE_LINKS")
    return [value.st_dev, value.st_ino]


class Parent:
    """A real process handle and creation time, not a reusable PID assertion."""

    def __init__(self, pid, created):
        from ctypes import wintypes as w

        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
        self.k.OpenProcess.restype = w.HANDLE
        self.k.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
        self.k.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
        self.k.CloseHandle.argtypes = [w.HANDLE]
        require(type(pid) is int and pid == os.getppid(), "S2_PARENT_MISMATCH")
        self.handle = self.k.OpenProcess(0x100000 | 0x1000, False, pid)
        require(bool(self.handle), "S2_PARENT_UNREADABLE")
        try:
            times = [w.FILETIME() for _ in range(4)]
            require(
                self.k.GetProcessTimes(self.handle, *[ctypes.byref(t) for t in times]),
                "S2_PARENT_UNREADABLE",
            )
            require(
                created == (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime,
                "S2_PARENT_GENERATION",
            )
            self.check()
        except BaseException:
            self.close()
            raise

    def check(self):
        require(
            self.handle and self.k.WaitForSingleObject(self.handle, 0) == 258,
            "S2_PARENT_EXITED",
        )

    def close(self):
        if self.handle:
            self.k.CloseHandle(self.handle)
            self.handle = None


def sealed_json(path, value):
    from .db_recovery_io import new_json
    from .db_recovery_scope import read_json

    new_json(path, value)
    require(read_json(path) == value, "S2_REGISTRATION_READBACK")


def lab_inventory(root):
    from .backup_paths import pin
    from .db_recovery_scope import uid

    allowed = {
        "data",
        "c0-synthetic-profile.json",
        "database-access.guard",
        "lab-registration.json",
        "maintenance-lab",
        "compatibility",
    }
    require(
        len(list(root.iterdir())) <= len(allowed)
        and {p.name for p in root.iterdir()} <= allowed,
        "S2_UNKNOWN_ROOT_STATE",
    )
    for item in root.iterdir():
        with pin(item, directory=item.is_dir()):
            if item.name == "data":
                require(
                    {p.name for p in item.iterdir()}
                    <= {"rigarus.db", "rigarus.db-wal", "rigarus.db-shm"},
                    "S2_UNKNOWN_DATA_STATE",
                )
                for child in item.iterdir():
                    ordinary(child)
            elif item.name == "maintenance-lab":
                sessions = list(item.iterdir())
                require(len(sessions) <= 16, "S2_SESSION_LIMIT")
                for session in sessions:
                    uid(session.name)
                    with pin(session, directory=True):
                        require(
                            {p.name for p in session.iterdir()}
                            <= {"started.json", "observed-exit.json"},
                            "S2_UNKNOWN_SESSION_STATE",
                        )
                        for child in session.iterdir():
                            ordinary(child)


def seed_lab(db):
    """Fixed initialization BEFORE the maintenance baseline. Keep WAL live."""
    from .day_backup import logical_digest

    before = image_identity(db)["sha256"]
    c = sqlite3.connect(db)
    try:
        c.execute("PRAGMA foreign_keys=ON")
        require(
            c.execute("PRAGMA journal_mode").fetchone() == ("wal",), "S2_WAL_REQUIRED"
        )
        c.execute("PRAGMA wal_autocheckpoint=0")
        initial = logical_digest(c)
        stamp = "2026-12-01T00:00:00Z"
        with c:
            c.execute("INSERT INTO Crews VALUES(1,'SYN Crew','Civil',1)")
            c.execute(
                "INSERT INTO Employees VALUES(1,'SYN Person',1,2,1,1,'Unverified')"
            )
            c.execute("UPDATE sqlite_sequence SET seq=1010 WHERE name='Employees'")
            c.execute("INSERT INTO Projects VALUES(1,'SYN-S2','0001','SYN Site')")
            c.execute("INSERT INTO WorkItems VALUES(1,1,'Civil',1,2)")
            c.execute(
                "INSERT INTO DraftAssignments VALUES(1,1,1,'2026-12-01','PM','SYN PM','Draft',1,?,?)",
                (stamp, stamp),
            )
            c.execute(
                "INSERT INTO AssignmentStaffingChanges VALUES(1,1,1,1,1,'2026-12-01','PM',1,?)",
                (stamp,),
            )
            c.execute(
                "INSERT INTO AssignmentStaffingMembers VALUES(1,1,'SYN Person',1)"
            )
            c.execute(
                "INSERT INTO DayDraftAssignments VALUES(1,1,1,'2026-12-02','SYN FullDay','Draft',1,?,?)",
                (stamp, stamp),
            )
            c.execute(
                "INSERT INTO DayDraftChanges VALUES(1,1,1,1,1,'2026-12-02','SYN FullDay','Draft',1,?)",
                (stamp,),
            )
            c.execute("INSERT INTO DayDraftMembers VALUES(1,1,'SYN Person',1)")
            c.execute(
                "UPDATE DemoProjects SET Note='SYN committed uncheckpointed S2 WAL'"
            )
        c.execute("PRAGMA query_only=ON")
        c.execute("BEGIN")
        baseline = logical_digest(c)
        require(
            before == image_identity(db)["sha256"] and initial != baseline,
            "S2_WAL_WITNESS_UNPROVEN",
        )
        return c, dict(
            main_sha256=before,
            initial_digest=initial,
            baseline_digest=baseline,
            committed_in_wal=True,
        )
    except BaseException:
        c.close()
        raise


class LabPipe:
    """Bounded Windows pipe reads without a buffered-stdin shutdown lock."""

    def __init__(self, stop):
        import msvcrt
        from ctypes import wintypes as w

        self.stop = stop
        self.fd = sys.stdin.fileno()
        self.handle = msvcrt.get_osfhandle(self.fd)
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k.PeekNamedPipe.argtypes = [
            w.HANDLE,
            ctypes.c_void_p,
            w.DWORD,
            ctypes.c_void_p,
            ctypes.POINTER(w.DWORD),
            ctypes.c_void_p,
        ]
        self.buffer = bytearray()

    def line(self, deadline=None):
        from ctypes import wintypes as w
        from time import monotonic

        while not self.stop.is_set():
            if b"\n" in self.buffer:
                line, _, rest = self.buffer.partition(b"\n")
                self.buffer = bytearray(rest)
                require(len(line) < 16384, "S2_PIPE_LIMIT")
                return bytes(line) + b"\n"
            require(len(self.buffer) <= 16384, "S2_PIPE_LIMIT")
            require(deadline is None or monotonic() < deadline, "S2_INIT_TIMEOUT")
            available = w.DWORD()
            require(
                self.k.PeekNamedPipe(
                    self.handle, None, 0, None, ctypes.byref(available), None
                ),
                "S2_PIPE_LOST",
            )
            if available.value:
                chunk = os.read(self.fd, min(4096, available.value))
                require(bool(chunk), "S2_PIPE_LOST")
                self.buffer.extend(chunk)
            else:
                self.stop.wait(0.02)
        raise ValueError("S2_PIPE_STOPPED")


class LabOutput:
    """One private output thread; SQLite never waits inside a blocking WriteFile.

    The caller retains its existing deadline. Cancellation targets only the
    retained handle of this object's own thread. Neither a queued nor a partly
    written response is a live maintenance capability.
    """

    def __init__(self, fd=None):
        import msvcrt
        import threading
        from queue import Queue
        from ctypes import wintypes as w

        self.owner = (os.getpid(), threading.get_ident())
        self.pipe = msvcrt.get_osfhandle(sys.stdout.fileno() if fd is None else fd)
        self.queue = Queue(maxsize=1)
        self.stop = threading.Event()
        self.active = threading.Event()
        self.poisoned = False
        self.closed = False
        self.last_error = None
        self.cancel_result = None
        self._reset_observation()
        self.handle = None
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k.OpenThread.argtypes = [w.DWORD, w.BOOL, w.DWORD]
        self.k.OpenThread.restype = w.HANDLE
        self.k.GetThreadId.argtypes = [w.HANDLE]
        self.k.GetThreadId.restype = w.DWORD
        self.k.GetProcessIdOfThread.argtypes = [w.HANDLE]
        self.k.GetProcessIdOfThread.restype = w.DWORD
        self.k.CancelSynchronousIo.argtypes = [w.HANDLE]
        self.k.CloseHandle.argtypes = [w.HANDLE]
        self.k.WriteFile.argtypes = [
            w.HANDLE,
            ctypes.c_void_p,
            w.DWORD,
            ctypes.POINTER(w.DWORD),
            ctypes.c_void_p,
        ]
        self.thread = threading.Thread(
            target=self._run, daemon=True, name="S2-fixed-output"
        )
        self.thread.start()
        try:
            self.handle = self.k.OpenThread(0x801, False, self.thread.native_id)
            require(
                self.handle
                and self.k.GetThreadId(self.handle) == self.thread.native_id
                and self.k.GetProcessIdOfThread(self.handle) == os.getpid(),
                "S2_OUTPUT_THREAD_IDENTITY",
            )
        except BaseException:
            self.close()
            raise

    def _reset_observation(self):
        # Diagnostics only: no paths, handles, payloads or new native queries.
        self.observation = dict(
            cancellations=[],
            cancellation_overflow=0,
            io={},
            ticket={},
            thread_exited=False,
            cleanup={},
            observation_lost=False,
        )

    def _observe(self, channel, **values):
        try:
            if channel == "cancellations":
                if len(self.observation[channel]) < 4:
                    self.observation[channel].append(values)
                else:
                    self.observation["cancellation_overflow"] += 1
            elif channel == "thread_exited":
                self.observation[channel] = True
            else:
                self.observation[channel] = values
        except Exception:
            # Missing diagnostics cannot replace an IO exception or admit a send.
            try:
                self.observation["observation_lost"] = True
            except Exception:
                pass

    def _write(self, raw):
        from ctypes import wintypes as w

        buffer = ctypes.create_string_buffer(raw)
        offset = 0
        while offset < len(raw):
            written = w.DWORD()
            self._observe("io", state="BeforeCall")  # Not proof of kernel-pending IO.
            ok = self.k.WriteFile(
                self.pipe,
                ctypes.byref(buffer, offset),
                len(raw) - offset,
                ctypes.byref(written),
                None,
            )
            if not ok:
                error = ctypes.get_last_error()
                self._observe("io", state="ReturnedError", error=error)
                raise ctypes.WinError(error)
            self._observe(
                "io", state="ReturnedSuccess", positive_write=written.value > 0
            )
            require(written.value > 0, "S2_OUTPUT_LOST")
            offset += written.value

    def _run(self):
        from queue import Empty

        while not self.stop.is_set():
            try:
                ticket = self.queue.get(timeout=0.05)
            except Empty:
                continue
            try:
                require(not self.stop.is_set(), "S2_OUTPUT_CLOSED")
                self.active.set()
                self._write(ticket["raw"])
            except (OSError, ValueError, sqlite3.Error) as error:
                ticket["error"] = error
                self.last_error = getattr(error, "winerror", None)
            finally:
                self.active.clear()
                self._observe(
                    "ticket",
                    completed=ticket["error"] is None,
                    error=getattr(ticket["error"], "winerror", None),
                )
                ticket["done"].set()
        self._observe("thread_exited")

    def _cancel(self, origin):
        if self.handle and self.thread.is_alive() and self.active.is_set():
            ok = bool(self.k.CancelSynchronousIo(self.handle))
            self.cancel_result = 0 if ok else ctypes.get_last_error()
            self._observe(
                "cancellations",
                origin=origin,
                attempted=True,
                api_succeeded=ok,
                error=self.cancel_result,
            )
        else:
            self._observe("cancellations", origin=origin, attempted=False)

    def send(self, raw, deadline, check=lambda: None):
        import threading
        from time import monotonic
        from queue import Full

        require(self.owner == (os.getpid(), threading.get_ident()), "S2_OUTPUT_OWNER")
        require(
            not self.poisoned
            and not self.closed
            and type(raw) is bytes
            and 0 < len(raw) <= 65536,
            "S2_OUTPUT_UNAVAILABLE",
        )
        ticket = dict(raw=raw, done=threading.Event(), error=None)
        try:
            check()
            require(monotonic() < deadline, "S2_OUTPUT_DEADLINE")
            self.queue.put_nowait(ticket)
            while not ticket["done"].wait(0.02):
                check()
                require(monotonic() < deadline, "S2_OUTPUT_DEADLINE")
            check()
            require(monotonic() < deadline, "S2_OUTPUT_DEADLINE")
            require(ticket["error"] is None, "S2_OUTPUT_LOST")
        except (ValueError, OSError, sqlite3.Error, Full):
            self.poisoned = True
            self._cancel("send")
            raise

    def close(self):
        if self.closed:
            return not self.thread.is_alive()
        self.closed = True
        self.stop.set()
        self._cancel("close")
        self.thread.join(1)
        released = None
        release_error = None
        if self.handle:
            released = bool(self.k.CloseHandle(self.handle))
            if not released:
                release_error = ctypes.get_last_error()
            self.handle = None
        exited = not self.thread.is_alive()
        self._observe(
            "cleanup",
            thread_exited=exited,
            handle_close_succeeded=released,
            handle_close_error=release_error,
        )
        return exited


def worker_cli():
    """Finite private pipe protocol; every refusal exits without HTTP fallback."""
    from contextlib import ExitStack
    from queue import Queue, Empty, Full
    from threading import Event, Thread
    from time import monotonic
    from .compatibility import create_synthetic_profile
    from .db_recovery_scope import directories, exact, read_json, uid, unique
    from .day_backup import logical_digest
    from .maintenance_attestation import Session
    from .schema_registry import validate, dependencies

    messages, cancelled, resume = Queue(maxsize=8), Event(), Event()
    stopping = Event()
    pipe = None
    input_thread = None
    session = None
    state = "Created"
    reader_error = []
    runtime = None
    original = None
    session_id = None
    keeper = None
    output = None
    parent = None

    def emit(kind, **values):
        nonlocal output
        if output is None:
            output = LabOutput()
        held = values.get("lab_evidence_held", False)
        deadline = (
            session.deadline
            if session is not None and session.stack is not None
            else None
        )
        raw = (
            json.dumps(
                dict(
                    kind=kind,
                    state=state,
                    session_id=session_id,
                    request_id=original,
                    migration_allowed=False,
                    preparation_allowed=False,
                    verified_quiescent=False,
                    observed_monotonic=monotonic(),
                    evidence_deadline=deadline if held else None,
                    output_thread_id=output.thread.native_id,
                    **values,
                ),
                separators=(",", ":"),
            )
            + "\n"
        ).encode()
        require(len(raw) <= 65536, "S2_OUTPUT_LIMIT")

        def live():
            if parent is not None:
                parent.check()
            require(not cancelled.is_set(), "S2_CANCELLED_OR_PIPE_LOST")
            if held:
                session._assert_lab_held()

        # Refusal/Close reports carry no authority and occur after release.
        # Their <=1s flush stays inside the original8s exit budget. A poisoned
        # channel is never retried; an absent final line means Unknown.
        output.send(
            raw,
            deadline
            if deadline is not None and kind != "Refused"
            else monotonic() + (1 if kind in ("Refused", "Closed") else 5),
            check=live if kind not in ("Refused", "Closed") else lambda: None,
        )

    def read_pipe():
        try:
            for _ in range(64):
                raw = pipe.line()
                require(
                    raw and len(raw) <= 16384 and raw.endswith(b"\n"), "S2_PIPE_LOST"
                )
                value = json.loads(
                    raw,
                    object_pairs_hook=unique,
                    parse_constant=lambda _: require(False, "S2_INVALID_JSON"),
                )
                exact(value, ("op", "session_id", "request_id", "generation"))
                require(
                    value["op"]
                    in ("Inspect", "CaptureSafetyPoint", "Verify", "Cancel", "Close")
                    and value["session_id"] == session_id
                    and value["request_id"] == original
                    and type(value["generation"]) is int
                    and value["generation"] == generation,
                    "S2_COMMAND_IDENTITY",
                )
                if value["op"] == "Cancel":
                    cancelled.set()
                if value["op"] == "Inspect":
                    resume.set()
                messages.put_nowait(value)
            require(False, "S2_COMMAND_LIMIT")
        except (ValueError, OSError, Full, RecursionError, sqlite3.Error) as error:
            reader_error.append(type(error).__name__)
            cancelled.set()
            resume.set()

    try:
        runtime = runtime_report()
        require(
            runtime["evidence_layer"] == "PackagedSidecar"
            and runtime["sqlite_version"] == "3.54.1"
            and runtime["sqlite_source_id"] == LAB_SOURCE
            and runtime["sqlite_module"]["sha256"] == LAB_DLL,
            "S2_EXACT_LAB_RUNTIME_REQUIRED",
        )
        pipe = LabPipe(stopping)
        raw = pipe.line(monotonic() + 5)
        require(raw and len(raw) <= 16384 and raw.endswith(b"\n"), "S2_INIT_LIMIT")
        init = json.loads(raw, object_pairs_hook=unique)
        exact(
            init,
            (
                "format",
                "mode",
                "lab_id",
                "constructor_id",
                "request_id",
                "generation",
                "container_id",
                "parent_pid",
                "parent_created",
                "build_commit",
                "exe_sha256",
                "registration_sha256",
            ),
        )
        require(
            init["format"] == LAB_FORMAT
            and init["mode"] in ("Construct", "Reopen")
            and type(init["generation"]) is int
            and 1 <= init["generation"] <= 16,
            "S2_INIT_INVALID",
        )
        for key in ("lab_id", "constructor_id", "request_id"):
            uid(init[key])
        original, generation = init["request_id"], init["generation"]
        require(
            init["build_commit"] == runtime["build_commit"]
            and init["exe_sha256"] == runtime["executable"]["sha256"],
            "S2_BUILD_MISMATCH",
        )
        container = Path(os.environ["RIGARUS_S2_LAB_ROOT"]).absolute()
        require(
            container.name == "rigarus-s2-" + init["lab_id"]
            and physical(container, directory=True) == init["container_id"],
            "S2_CONTAINER_IDENTITY",
        )
        root = container / "profile"
        with ExitStack() as stack:
            stack.enter_context(directories(container))
            parent = Parent(init["parent_pid"], init["parent_created"])
            stack.callback(parent.close)
            fresh = init["mode"] == "Construct"
            if fresh:
                require(
                    generation == 1
                    and init["registration_sha256"] is None
                    and not list(container.iterdir()),
                    "S2_NOT_FRESH",
                )
                profile = create_synthetic_profile(root)
                keeper, wal = seed_lab(root / "data/rigarus.db")
                registration = dict(
                    format=LAB_FORMAT,
                    lab_id=init["lab_id"],
                    constructor_id=init["constructor_id"],
                    request_id=original,
                    profile_id=profile,
                    container_id=init["container_id"],
                    root_id=physical(root, directory=True),
                    db_id=physical(root / "data/rigarus.db"),
                    build_commit=runtime["build_commit"],
                    runtime=runtime,
                    wal=wal,
                )
                sealed_json(root / "lab-registration.json", registration)
                (root / "maintenance-lab").mkdir()
            else:
                registration = read_json(root / "lab-registration.json")
                require(
                    image_identity(root / "lab-registration.json")["sha256"]
                    == init["registration_sha256"],
                    "S2_REGISTRATION_MISMATCH",
                )
                require(
                    all(
                        registration[key] == init[key]
                        for key in (
                            "lab_id",
                            "constructor_id",
                            "request_id",
                            "container_id",
                            "build_commit",
                        )
                    ),
                    "S2_REGISTRATION_IDENTITY",
                )
                require(
                    generation == len(list((root / "maintenance-lab").iterdir())) + 1,
                    "S2_GENERATION_MISMATCH",
                )
            require(
                registration["root_id"] == physical(root, directory=True)
                and registration["db_id"] == physical(root / "data/rigarus.db"),
                "S2_PHYSICAL_MISMATCH",
            )
            lab_inventory(root)
            os.environ.update(
                RIGARUS_C0_TEST="1",
                RIGARUS_C1_TEST="1",
                RIGARUS_SMOKE_DATA_ROOT=str(root),
            )
            session = Session._fresh_lab(root) if fresh else Session(root)

            def release():
                if keeper is not None:
                    keeper.close()
                session.__exit__()

            stack.callback(release)
            session_id = session.session
            require(
                session.scope.profile == registration["profile_id"],
                "S2_PROFILE_MISMATCH",
            )
            folder = root / "maintenance-lab" / session_id
            folder.mkdir()
            started = dict(
                format=LAB_FORMAT,
                session_id=session_id,
                request_id=original,
                profile_id=session.scope.profile,
                generation=generation,
                worker_pid=os.getpid(),
                parent_pid=os.getppid(),
                build_commit=runtime["build_commit"],
                state="Created",
                registration_sha256=image_identity(root / "lab-registration.json")[
                    "sha256"
                ],
            )
            sealed_json(folder / "started.json", started)
            registration_hash = image_identity(root / "lab-registration.json")["sha256"]
            emit(
                "Ready",
                registration=registration,
                runtime=runtime,
                generation=generation,
                started_sha256=image_identity(folder / "started.json")["sha256"],
            )
            input_thread = Thread(target=read_pipe, daemon=True)
            input_thread.start()
            initial_deadline = monotonic() + 30

            def check():
                parent.check()
                require(
                    image_identity(root / "lab-registration.json")["sha256"]
                    == registration_hash,
                    "S2_REGISTRATION_CHANGED",
                )
                require(
                    physical(root, directory=True) == registration["root_id"],
                    "S2_ROOT_CHANGED",
                )
                require(
                    physical(session.scope.db) == registration["db_id"],
                    "S2_DATABASE_IDENTITY",
                )
                require(
                    not cancelled.is_set() and not reader_error,
                    "S2_CANCELLED_OR_PIPE_LOST",
                )
                if session.stack is not None:
                    if fresh:
                        session._assert_lab_held()
                    else:
                        require(monotonic() < session.deadline, "S2_DEADLINE")
                else:
                    require(monotonic() < initial_deadline, "S2_DEADLINE")
                lab_inventory(root)

            def checkpoint(phase):
                check()
                emit(
                    "Checkpoint",
                    phase=phase,
                    lab_evidence_held=True,
                    readers=session._readers,
                    lease_id=session.lease_id,
                    physical_db=registration["db_id"],
                )
                if os.environ.get("RIGARUS_S2_PAUSE") == phase:
                    resume.clear()
                    while not resume.wait(0.05):
                        check()
                check()

            while True:
                check()
                try:
                    command = messages.get(timeout=0.05)
                except Empty:
                    continue
                operation = command["op"]
                if operation in ("Close", "Cancel"):
                    state = "Closing"
                    if session.stack is not None:
                        require(
                            logical_digest(
                                session.connection, deadline=session.deadline
                            )
                            == registration["wal"]["baseline_digest"],
                            "S2_FINAL_SOURCE_CHANGED",
                        )
                        if keeper is not None:
                            keeper.close()
                        session.__exit__()
                    emit("Closed", lab_evidence_held=False)
                    return 0
                if not fresh:
                    # A reopen may only inspect the existing database read-only.
                    # It cannot seal a fresh capability or initiate any capture.
                    require(operation in ("Inspect", "Verify"), "S2_REOPEN_READ_ONLY")
                    if session.stack is None:
                        session._inspect_lab_enter()
                    schema, identity = validate(session.connection)
                    current = logical_digest(
                        session.connection, deadline=session.deadline
                    )
                    require(
                        identity == registration["profile_id"]
                        and current == registration["wal"]["baseline_digest"],
                        "S2_REOPEN_SOURCE_CHANGED",
                    )
                    historical = None
                    if operation == "Verify":
                        historical = session.scope._verify(
                            original, session.deadline, check
                        )
                    # Missing or non-clean observations remain blocking. These
                    # are historical facts, never a transferable held authority.
                    prior = []
                    for previous in (root / "maintenance-lab").iterdir():
                        if previous.name == session_id:
                            continue
                        start = read_json(previous / "started.json")
                        require(
                            start["session_id"] == previous.name
                            and start["request_id"] == original
                            and start["profile_id"] == registration["profile_id"],
                            "S2_PRIOR_SESSION_MISMATCH",
                        )
                        observed = previous / "observed-exit.json"
                        if not observed.exists():
                            prior.append("Abandoned")
                        else:
                            value = read_json(observed)
                            require(
                                value["session_id"] == previous.name
                                and value["request_id"] == original
                                and value["started_sha256"]
                                == image_identity(previous / "started.json")["sha256"]
                                and value["state"] in ("ClosedObserved", "Abandoned"),
                                "S2_PRIOR_OBSERVATION_MISMATCH",
                            )
                            prior.append(value["state"])
                    emit(
                        "Reopened",
                        lab_evidence_held=False,
                        logical_sha256=current,
                        schema_sha256=schema.sha256,
                        historical_only=True,
                        historical_proof=historical,
                        prior_outcome=prior,
                        maintenance_state="Blocked"
                        if "Abandoned" in prior
                        else "AuditOnly",
                    )
                    continue
                if session.stack is None:
                    require(operation == "Inspect", "S2_INSPECT_FIRST")
                    session.__enter__()
                    session._seal_lab()
                    state = "Reserved"
                    if os.environ.get("RIGARUS_S2_FAULT") == "LoseLease":
                        session._lease.__exit__()
                    elif os.environ.get("RIGARUS_S2_FAULT") == "LoseReservation":
                        session.connection.close()
                    check()
                    require(
                        session.digest == registration["wal"]["baseline_digest"],
                        "S2_BASELINE_MISMATCH",
                    )
                    state = "SourceVerified"
                if operation == "Inspect":
                    check()
                    emit(
                        "Inspected",
                        lab_evidence_held=True,
                        logical_sha256=session.digest,
                        lease_id=session.lease_id,
                        dependencies=dependencies(session.connection),
                        readers=session._readers,
                        reader_opens=session._reader_opens,
                        reader_closes=session._reader_closes,
                        foreign_keys=1,
                        reservation=True,
                    )
                elif operation == "CaptureSafetyPoint":
                    require(state == "SourceVerified", "S2_CAPTURE_ALREADY_ATTEMPTED")
                    state = "Capturing"
                    proof = session.scope._capture_held(
                        original,
                        session,
                        cancel=cancelled.is_set,
                        _hook=checkpoint,
                        _fault=os.environ.get("RIGARUS_S2_FAULT"),
                    )
                    state = "SafetyPointVerifiedHeld"
                    emit(
                        "Captured",
                        lab_evidence_held=True,
                        proof=proof,
                        reader_opens=session._reader_opens,
                        reader_closes=session._reader_closes,
                    )
                elif operation == "Verify":
                    proof = session.scope._verify(original, session.deadline, check)
                    check()
                    emit("Verified", lab_evidence_held=True, proof=proof)
    except (
        ValueError,
        OSError,
        sqlite3.Error,
        KeyError,
        TypeError,
        RecursionError,
        Empty,
    ) as error:
        state = (
            "Abandoned"
            if str(error) in ("S2_PARENT_EXITED", "S2_CANCELLED_OR_PIPE_LOST")
            else "Blocked"
        )
        code = (
            str(error)
            if re.fullmatch("[A-Z][A-Z0-9_]{1,80}", str(error))
            else "S2_SOURCE_OR_CONTROL_UNPROVEN"
        )
        try:
            emit(
                "Refused",
                lab_evidence_held=False,
                reason=code,
                error_type=type(error).__name__,
                sqlite_errorcode=getattr(error, "sqlite_errorcode", None),
            )
        except (ValueError, OSError, sqlite3.Error):
            pass  # Lost/poisoned channel: retain original records, exit2.
        return 2
    finally:
        stopping.set()
        if input_thread is not None:
            input_thread.join(1)
        if session is not None:
            session.__exit__()
        if output is not None and not output.close():
            return 2  # Never declare a clean exit with unobserved output cleanup.
