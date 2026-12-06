"""Owned S2 synthetic launcher/qualification, never an installed application path.

No CLI database/SQL/URL/process arguments. Images and evidence derive from this
checkout's fixed lab bundle and a new UUID directory under its ignored .local.
"""

import ctypes
import hashlib
import json
import math
import os
import queue
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from rigarus_backend.backup_paths import pin
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.offline_lab import LAB_FORMAT, physical, sealed_json
from rigarus_backend.schema_registry import validate

ROOT = Path(__file__).resolve().parents[3]
IMAGE = ROOT / "artifacts/sqlite-lab-runtime/Rigarus.Sidecar/Rigarus.Sidecar.exe"
EVIDENCE = ROOT / ".local/evidence/s2-native"
CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW
OWNED = []


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def created(pid):
    from ctypes import wintypes as w

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    k.OpenProcess.restype = w.HANDLE
    k.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
    k.CloseHandle.argtypes = [w.HANDLE]
    handle = k.OpenProcess(0x1000, False, pid)
    assert handle
    try:
        values = [w.FILETIME() for _ in range(4)]
        assert k.GetProcessTimes(handle, *[ctypes.byref(v) for v in values])
        return (values[0].dwHighDateTime << 32) | values[0].dwLowDateTime
    finally:
        k.CloseHandle(handle)


class OwnedLab:
    def __init__(self, *, fault=None, pause=None):
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        self.lab = str(uuid4())
        self.root = EVIDENCE / ("rigarus-s2-" + self.lab)
        self.root.mkdir()  # Exclusive new container; never adopt another root.
        self.constructor = str(uuid4())
        self.request = str(uuid4())
        self.registration_sha = None
        self.registration = None
        self.events = []
        self.generation = 0
        self.fault, self.pause = fault, pause
        OWNED.append(self)

    def start(self, mode="Construct", *, changes=None, _stop_after_ready=False):
        self.generation += 1
        self.session = None
        self.observed = False
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
            creationflags=CREATE_NO_WINDOW,
        ).strip()
        env = dict(os.environ, RIGARUS_S2_TEST="1", RIGARUS_S2_LAB_ROOT=str(self.root))
        for key in ("RIGARUS_S2_FAULT", "RIGARUS_S2_PAUSE"):
            env.pop(key, None)
        if self.fault:
            env["RIGARUS_S2_FAULT"] = self.fault
        if self.pause:
            env["RIGARUS_S2_PAUSE"] = self.pause
        # Capture these before dispatch; Popen owns the actual OS process handle.
        self.process = subprocess.Popen(
            [str(IMAGE), "--offline-lab-worker"],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=CREATE_NO_WINDOW,
        )
        self.worker_created = created(self.process.pid)
        self.lines = queue.Queue()

        def drain():
            trace = EVIDENCE / (
                self.lab + "-generation-" + str(self.generation) + ".jsonl"
            )
            with trace.open("xb") as stream:
                for raw in self.process.stdout:
                    value = json.loads(raw)
                    event = dict(
                        at=time.monotonic(),
                        pid=self.process.pid,
                        generation=self.generation,
                        event=value,
                    )
                    self.events.append(event)
                    stream.write((json.dumps(event) + "\n").encode())
                    stream.flush()
                    self.lines.put(value)
                    if _stop_after_ready and value["kind"] == "Ready":
                        return

        self.reader = threading.Thread(target=drain, daemon=True)
        self.reader.start()
        init = dict(
            format=LAB_FORMAT,
            mode=mode,
            lab_id=self.lab,
            constructor_id=self.constructor,
            request_id=self.request,
            generation=self.generation,
            container_id=physical(self.root, directory=True),
            parent_pid=os.getpid(),
            parent_created=created(os.getpid()),
            build_commit=commit,
            exe_sha256=sha(IMAGE),
            registration_sha256=self.registration_sha,
        )
        init.update(changes or {})
        self.process.stdin.write((json.dumps(init) + "\n").encode())
        self.process.stdin.flush()
        ready = self.next("Ready", "Refused")
        if ready["kind"] == "Ready":
            self.session = ready["session_id"]
            if self.registration is None:
                self.registration = ready["registration"]
                self.registration_sha = sha(self.root / "profile/lab-registration.json")
            self.started_sha = ready["started_sha256"]
        return ready

    def next(self, *kinds, timeout=8):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            value = self.lines.get(timeout=max(0.01, deadline - time.monotonic()))
            if value.get("lab_evidence_held"):
                bound = value.get("evidence_deadline")
                assert (
                    type(bound) in (int, float)
                    and math.isfinite(bound)
                    and self.process.poll() is None
                    and time.monotonic() < bound
                ), "S2_STALE_HELD_RESPONSE"
            if value["kind"] in kinds:
                return value
            if value["kind"] == "Refused":
                raise AssertionError(value)
        raise AssertionError("S2_WORKER_RESPONSE_MISSING")

    def send(self, op):
        self.process.stdin.write(
            (
                json.dumps(
                    dict(
                        op=op,
                        session_id=self.session,
                        request_id=self.request,
                        generation=self.generation,
                    )
                )
                + "\n"
            ).encode()
        )
        self.process.stdin.flush()

    def observe_exit(self, *, killed=False):
        # Only this launcher may observe its own retained Popen handle. An exit
        # record is historical, never a live Lease/Reservation certificate.
        code = self.process.wait(timeout=8)
        self.reader.join(2)
        error = self.process.stderr.read().decode("utf-8", errors="replace")
        record = dict(
            format=LAB_FORMAT,
            session_id=getattr(self, "session", None),
            request_id=self.request,
            generation=self.generation,
            worker_pid=self.process.pid,
            worker_created=self.worker_created,
            launcher_pid=os.getpid(),
            exit_code=code,
            killed=killed,
            state="ClosedObserved" if code == 0 and not killed else "Abandoned",
            lab_evidence_held=False,
            migration_allowed=False,
            preparation_allowed=False,
            verified_quiescent=False,
            events_sha256=hashlib.sha256(
                json.dumps(self.events, sort_keys=True).encode()
            ).hexdigest(),
        )
        if getattr(self, "session", None):
            folder = self.root / "profile/maintenance-lab" / self.session
            if folder.exists():
                record["started_sha256"] = self.started_sha
                sealed_json(folder / "observed-exit.json", record)
        # Raw traces remain in this ignored, task-owned container, outside the
        # profile allowlist. No database, logs or absolute paths are committed.
        destination = EVIDENCE / (
            self.lab + "-generation-" + str(self.generation) + ".json"
        )
        sealed_json(destination, dict(exit=record, events=self.events, stderr=error))
        for stream in (self.process.stdin, self.process.stdout, self.process.stderr):
            stream.close()
        self.observed = True
        return record

    def close(self):
        self.send("Close")
        value = self.next("Closed", "Refused")
        return value, self.observe_exit()

    def audit(self):
        db = self.root / "profile/data/rigarus.db"
        with pin(db), closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as c:
            c.execute("PRAGMA foreign_keys=ON")
            c.execute("PRAGMA query_only=ON")
            c.execute("BEGIN")
            schema, profile = validate(c)
            names = [
                row[0]
                for row in c.execute(
                    "SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name"
                )
            ]
            result = dict(
                profile_id=profile,
                db_id=physical(db),
                schema_sha256=schema.sha256,
                logical_sha256=logical_digest(c),
                integrity=c.execute("PRAGMA integrity_check").fetchall(),
                fk=c.execute("PRAGMA foreign_key_check").fetchall(),
                tables={
                    name: c.execute(
                        'SELECT count(*) FROM "' + name.replace('"', '""') + '"'
                    ).fetchone()[0]
                    for name in names
                },
                sequences=c.execute(
                    "SELECT * FROM sqlite_sequence ORDER BY name"
                ).fetchall(),
            )
        assert result["logical_sha256"] == self.registration["wal"]["baseline_digest"]
        assert result["profile_id"] == self.registration["profile_id"]
        assert result["integrity"] == [("ok",)] and result["fk"] == []
        return result

    def control(self, kind):
        env = dict(
            os.environ,
            RIGARUS_C0_TEST="1",
            RIGARUS_SMOKE_DATA_ROOT=str(self.root / "profile"),
            RIGARUS_S2_CONTROL=kind,
        )
        completed = subprocess.run(
            [sys.executable, str(Path(__file__))],
            env=env,
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=CREATE_NO_WINDOW,
        )
        assert completed.returncode == 0, completed.stderr
        result = json.loads(completed.stdout)
        self.events.append(dict(control=result, exit_code=completed.returncode))
        return result


def control():
    from rigarus_backend import storage

    kind = os.environ["RIGARUS_S2_CONTROL"]
    identity = dict(
        process_id=os.getpid(),
        process_created=created(os.getpid()),
        executable_sha256=sha(Path(sys.executable)),
        control_source_sha256=sha(Path(__file__)),
    )
    db = Path(os.environ["RIGARUS_SMOKE_DATA_ROOT"]) / "data/rigarus.db"
    assert (
        db.parent.parent.name == "profile"
        and db.parent.parent.parent.name.startswith("rigarus-s2-")
    )
    try:
        if kind == "SupportedWriter":
            with closing(storage.connect(db)) as c:
                c.execute(
                    "UPDATE DemoProjects SET Note='SYN forbidden supported write'"
                )
        elif kind == "RawWriter":
            with closing(sqlite3.connect(db, timeout=0.1)) as c:
                c.execute("UPDATE DemoProjects SET Note='SYN forbidden raw write'")
        elif kind == "Reader":
            with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as c:
                c.execute("PRAGMA query_only=ON")
                print(
                    json.dumps(
                        dict(kind=kind, logical_sha256=logical_digest(c), **identity)
                    )
                )
                return
        else:
            raise AssertionError("fixed control only")
        raise AssertionError("unexpected write admission")
    except (ValueError, sqlite3.Error, OSError) as error:
        print(
            json.dumps(
                dict(
                    kind=kind,
                    refused=True,
                    error_type=type(error).__name__,
                    code=getattr(error, "sqlite_errorcode", None),
                    reason=str(error),
                    **identity,
                )
            )
        )


def qualification(*, only_normal=False):
    """One bounded native matrix, each scenario owns a new synthetic fixture."""
    results = []

    def run(name, function):
        if only_normal and name != "normal-held-writers-wal-backup-two-reopens":
            return
        first = len(OWNED)
        try:
            value = function()
            results.append(dict(name=name, status="PASS", result=value))
        except Exception as error:
            results.append(dict(name=name, status="FAIL", error=repr(error)))
        finally:
            for lab in OWNED[first:]:
                if hasattr(lab, "process") and not lab.observed:
                    if lab.process.poll() is None:
                        lab.process.kill()  # This invocation's exact owned handle.
                    lab.observe_exit(killed=True)
        print(json.dumps(results[-1]), flush=True)

    def normal():
        lab = OwnedLab()
        assert lab.start()["kind"] == "Ready"
        lab.send("Inspect")
        held = lab.next("Inspected")
        supported = lab.control("SupportedWriter")
        raw = lab.control("RawWriter")
        reader = lab.control("Reader")
        assert supported["refused"] and raw["code"] == 5
        assert reader["logical_sha256"] == held["logical_sha256"]
        lab.send("CaptureSafetyPoint")
        captured = lab.next("Captured", "Refused")
        assert captured["kind"] == "Captured", captured
        assert captured["reader_opens"] == captured["reader_closes"] == 1
        lab.send("Verify")
        assert lab.next("Verified")["proof"] == captured["proof"]
        assert lab.control("RawWriter")["code"] == 5
        assert lab.close()[1]["exit_code"] == 0
        baseline = lab.audit()
        reopens = []
        for _ in range(2):
            assert lab.start("Reopen")["kind"] == "Ready"
            lab.send("Inspect")
            reopened = lab.next("Reopened", "Refused")
            assert reopened["kind"] == "Reopened", reopened
            assert reopened["logical_sha256"] == baseline["logical_sha256"]
            reopens.append(lab.close()[1])
            assert lab.audit() == baseline
        return dict(
            lab_id=lab.lab,
            request_id=lab.request,
            captured=captured,
            supported=supported,
            raw=raw,
            reader=reader,
            audit=baseline,
            reopens=reopens,
        )

    def fault_case(fault):
        lab = OwnedLab(fault=fault)
        assert lab.start()["kind"] == "Ready"
        lab.send("Inspect")
        lab.next("Inspected")
        lab.send("CaptureSafetyPoint")
        refusal = lab.next("Refused")
        assert lab.observe_exit()["exit_code"] == 2
        result = lab.audit()
        for _ in range(2):
            assert lab.start("Reopen")["kind"] == "Ready"
            lab.send("Inspect")
            assert lab.next("Reopened")["lab_evidence_held"] is False
            lab.close()
            assert lab.audit() == result
        return dict(
            lab_id=lab.lab, request_id=lab.request, refusal=refusal, audit=result
        )

    def interrupted(kill):
        lab = OwnedLab(pause="verified")
        lab.start()
        lab.send("Inspect")
        lab.next("Inspected")
        lab.send("CaptureSafetyPoint")
        while lab.next("Checkpoint")["phase"] != "verified":
            pass
        if kill:
            lab.process.kill()  # Only the exact Popen handle created above.
            exit_record = lab.observe_exit(killed=True)
        else:
            lab.send("Cancel")
            lab.next("Refused")
            exit_record = lab.observe_exit()
            assert exit_record["exit_code"] == 2
        audit = lab.audit()
        proof = lab.root / "profile/compatibility/safety" / (lab.request + ".json")
        retained = sha(proof)
        for _ in range(2):
            lab.start("Reopen")
            lab.send("Inspect")
            assert lab.next("Reopened")["lab_evidence_held"] is False
            lab.close()
            assert sha(proof) == retained and lab.audit() == audit
        return dict(
            lab_id=lab.lab,
            request_id=lab.request,
            exit=exit_record,
            proof_sha256=retained,
            audit=audit,
        )

    def negative(kind):
        lab = OwnedLab()
        if kind == "Existing":
            (lab.root / "prior-file").write_bytes(b"SYN existing data")
            refused = lab.start()
            assert refused["kind"] == "Refused"
            assert (lab.root / "prior-file").read_bytes() == b"SYN existing data"
        elif kind == "Copied":
            source = OWNED[0].root / "profile"
            before = sha(source / "data/rigarus.db")
            shutil.copytree(source, lab.root / "profile")
            refused = lab.start()
            assert refused["kind"] == "Refused"
            assert sha(lab.root / "profile/data/rigarus.db") == before
        elif kind == "ProfileBuild":
            refused = lab.start(changes={"build_commit": "0" * 40})
            assert refused["kind"] == "Refused" and not (lab.root / "profile").exists()
        else:
            lab.start()
            path = lab.root / "profile/unknown-pending.json"
            path.write_bytes(b"SYN original pending must survive")
            lab.send("Inspect")
            refused = lab.next("Refused")
            assert path.read_bytes() == b"SYN original pending must survive"
        record = lab.observe_exit()
        assert record["exit_code"] == 2
        return dict(lab_id=lab.lab, refusal=refused, exit=record)

    def replaced_file():
        lab = OwnedLab()
        lab.start()
        lab.send("Inspect")
        lab.next("Inspected")
        lab.close()
        db = lab.root / "profile/data/rigarus.db"
        original = lab.root / "retained-original.sqlite"
        digest = sha(db)
        # Only this already-closed synthetic source. Retain the original file;
        # byte-identical copying must not impersonate its physical identity.
        db.rename(original)
        shutil.copyfile(original, db)
        assert sha(original) == sha(db) == digest
        refused = lab.start("Reopen")
        assert (
            refused["kind"] == "Refused" and refused["reason"] == "S2_PHYSICAL_MISMATCH"
        )
        assert lab.observe_exit()["exit_code"] == 2
        assert sha(original) == sha(db) == digest
        return dict(lab_id=lab.lab, refusal=refused, retained_sha256=digest)

    def resource_loss(kind):
        lab = OwnedLab(fault=kind)
        lab.start()
        lab.send("Inspect")
        refused = lab.next("Refused")
        assert lab.observe_exit()["exit_code"] == 2
        return dict(lab_id=lab.lab, refusal=refused, audit=lab.audit())

    def deadline():
        lab = OwnedLab()
        lab.start()
        lab.send("Inspect")
        lab.next("Inspected")
        # Observe the unchanged natural 30-second Session budget, not a patched
        # clock or extended deadline. No command is dispatched after expiry.
        refused = lab.next("Refused", timeout=32)
        assert refused["reason"] == "S2_DEADLINE"
        assert lab.observe_exit()["exit_code"] == 2
        return dict(lab_id=lab.lab, refusal=refused, audit=lab.audit())

    def path_guard():
        lab = OwnedLab(pause="flushed")
        lab.start()
        lab.send("Inspect")
        lab.next("Inspected")
        lab.send("CaptureSafetyPoint")
        while lab.next("Checkpoint")["phase"] != "flushed":
            pass
        root = lab.root / "profile"
        backup = root / "compatibility/safety" / (lab.request + ".sqlite")
        guarded = [root / "data/rigarus.db", root / "data", backup, backup.parent, root]
        refused = []
        for path in guarded:
            try:
                path.rename(path.with_name(path.name + ".unexpected"))
            except OSError as error:
                refused.append(
                    dict(role=path.name, winerror=getattr(error, "winerror", None))
                )
            else:
                raise AssertionError("S2_HELD_PATH_RENAME_WAS_ALLOWED")
        lab.send("Inspect")  # Finite checkpoint acknowledgment, no SQL callback.
        captured = lab.next("Captured")
        lab.close()
        audit = lab.audit()
        # Positive control after release proves denial was a held-handle fact,
        # not a changed ACL. Same owned files are renamed back, never replaced.
        for path in (root / "data/rigarus.db", backup):
            before = sha(path)
            moved = path.with_name(path.name + ".released-control")
            path.rename(moved)
            moved.rename(path)
            assert sha(path) == before
        assert lab.audit() == audit
        return dict(
            lab_id=lab.lab,
            captured=captured,
            refused=refused,
            released_rename_controls=True,
            audit=audit,
        )

    run("normal-held-writers-wal-backup-two-reopens", normal)
    for fault in ("BackupWrite", "Sync", "Readback", "Verify"):
        run("fault-" + fault, lambda fault=fault: fault_case(fault))
    run("cancel-held", lambda: interrupted(False))
    run("worker-terminate-held", lambda: interrupted(True))
    for kind in ("Existing", "Copied", "ProfileBuild", "UnknownPending"):
        run("negative-" + kind, lambda kind=kind: negative(kind))
    for kind in ("LoseLease", "LoseReservation"):
        run("resource-" + kind, lambda kind=kind: resource_loss(kind))
    run("natural-session-deadline", deadline)
    run("replaced-physical-source-refused", replaced_file)
    run("source-output-directory-live-handles", path_guard)
    sealed_json(
        EVIDENCE / ("qualification-" + str(uuid4()) + ".json"),
        json.loads(json.dumps(results)),
    )
    return 0 if all(r["status"] == "PASS" for r in results) else 2


if __name__ == "__main__":
    if "RIGARUS_S2_CONTROL" in os.environ:
        control()
    else:
        raise SystemExit(qualification())
