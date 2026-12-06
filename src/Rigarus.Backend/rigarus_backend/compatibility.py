"""Opt-in synthetic C0 admission/safety components. Never a migration engine."""

import hashlib
import json
import os
import re
import shutil
import sqlite3
from itertools import islice
from contextlib import closing, contextmanager, ExitStack
from pathlib import Path
from time import monotonic

from .backup_paths import pin
from .backup_paths import ordinary
from .day_backup import logical_digest, verified_copy
from .db_recovery_io import new_json
from .db_recovery_scope import Lease, directories, exact, read_json, uid
from .schema_registry import dependencies, validate

MARKER = "c0-synthetic-profile.json"
FORMAT = "rigarus-c0-synthetic-v1"


@contextmanager
def _held_output(path):
    """S2-only new file: pin its whole directory chain and original FileId.

    Retain the no-delete metadata handle after closing the creator, so SQLite
    may open it for writing and the independent verifier may open it read-only.
    There is no unpinned pathname handoff or overwrite of a prior file.
    """
    with _s2_pin_tree(path.parent), path.open("xb") as creator:
        original = os.fstat(creator.fileno())
        with _s2_pin_tree(path):
            current = path.stat()
            require(
                original.st_nlink == current.st_nlink == 1
                and (original.st_dev, original.st_ino)
                == (current.st_dev, current.st_ino),
                "S2_OUTPUT_IDENTITY",
            )
            creator.close()
            yield


@contextmanager
def _s2_pin_tree(path):
    """Private S2 no-delete handles with actual read access, not attrs-only.

    Windows metadata-only handles do not establish the required rename denial.
    This is deliberately separate from unchanged public C0/path APIs.
    """
    import ctypes
    from types import SimpleNamespace
    from .db_recovery_io import Image, api

    require(
        os.name == "nt" and os.environ.get("RIGARUS_S2_TEST") == "1",
        "S2_WINDOWS_SCOPE_REQUIRED",
    )
    path = Path(path).absolute()
    require(".." not in path.parts and not str(path).startswith("\\\\"), "PATH_UNSAFE")
    k = api()
    with ExitStack() as stack:
        for part in reversed([path, *path.parents]):
            directory = part != path or part.is_dir()
            before = ordinary(part, directory)
            handle = k.CreateFileW(
                str(part),
                0x80000000,
                3,
                None,
                3,
                0x200000 | (0x2000000 if directory else 0),
                None,
            )
            require(
                handle is not None and handle != ctypes.c_void_p(-1).value,
                "S2_PATH_HANDLE_UNAVAILABLE",
            )
            stack.callback(k.CloseHandle, handle)
            Image.file_id(SimpleNamespace(k=k, handle=handle))
            after = ordinary(part, directory)
            require(
                (before.st_dev, before.st_ino) == (after.st_dev, after.st_ino),
                "S2_PATH_IDENTITY",
            )
        yield


class CompatibilityError(sqlite3.DatabaseError):
    pass


def require(ok, code):
    if not ok:
        raise CompatibilityError(code)


def create_synthetic_profile(root):
    """Test-only bootstrap; cannot adopt an existing directory or database."""
    from .storage import initialize_database

    root = Path(root).absolute()
    with directories(root.parent):
        root.mkdir()  # Exclusive: no exist_ok, no upgrade of an old profile.
        (root / "data").mkdir()
        db = root / "data/rigarus.db"
        initialize_database(db)
        with closing(sqlite3.connect(db)) as c:
            _, identity = validate(c)
        new_json(
            root / MARKER, dict(format=FORMAT, synthetic_only=True, profile_id=identity)
        )
    return identity


class Scope:
    def __init__(self, root):
        self.root = Path(root).absolute()
        require(
            os.environ.get("RIGARUS_C0_TEST") == "1"
            and os.environ.get("RIGARUS_SMOKE_DATA_ROOT")
            and Path(os.environ["RIGARUS_SMOKE_DATA_ROOT"]).absolute() == self.root,
            "C0_SYNTHETIC_SCOPE_CLOSED",
        )
        self.db = self.root / "data/rigarus.db"
        with (
            directories(self.root),
            pin(self.root / "data", directory=True),
            pin(self.db),
        ):
            marker = read_json(self.root / MARKER, 4096)
            exact(marker, ("format", "synthetic_only", "profile_id"))
            require(
                marker["format"] == FORMAT and marker["synthetic_only"] is True,
                "C0_MARKER_INVALID",
            )
            self.profile = uid(marker["profile_id"])

    def _connection(self, lease, *, reserve=False, _deadline=None):
        # Private callers hold this profile's OS lease and pinned directories.
        require(
            lease.root == self.root and lease.handle is not None,
            "C0_ADMISSION_REQUIRED",
        )
        c = sqlite3.connect(
            self.db.as_uri() + ("?mode=rw" if reserve else "?mode=ro"),
            uri=True,
            timeout=1,
        )
        deadline = monotonic() + 30 if _deadline is None else _deadline
        c.set_progress_handler(lambda: int(monotonic() > deadline), 1000)
        try:
            c.execute("PRAGMA foreign_keys=ON")
            c.execute("BEGIN IMMEDIATE" if reserve else "BEGIN")
            if not reserve:
                c.execute("PRAGMA query_only=ON")
            _, identity = validate(c)
            require(identity == self.profile, "C0_PROFILE_MISMATCH")
        except BaseException:
            c.close()
            raise
        return c

    def external_state(self):
        # Presence checks only in this registered fresh root. No guessing which
        # receipt/journal can be cleared. No user AppData/WebView search.
        for relative in ("attachments", "data/draft-recovery", "db-recovery"):
            path = self.root / relative
            if path.exists() or path.is_symlink():
                with pin(path, directory=True):
                    require(
                        next(path.iterdir(), None) is None,
                        "C0_EXTERNAL_STATE_REVIEW_REQUIRED",
                    )

    def state(self):
        folder = self.root / "compatibility"
        if not folder.exists() and not folder.is_symlink():
            return "OriginalSchema", None
        with pin(folder, directory=True):
            require(
                {p.name for p in islice(folder.iterdir(), 4)}
                <= {"attempt.json", "result.json", "safety"},
                "C0_UNKNOWN_STATE_FILES",
            )
            attempt = read_json(folder / "attempt.json")
            exact(attempt, ("format", "request_id", "profile_id", "source_digest"))
            require(
                attempt["format"] == FORMAT and attempt["profile_id"] == self.profile,
                "C0_STATE_IDENTITY_MISMATCH",
            )
            uid(attempt["request_id"])
            require(
                isinstance(attempt["source_digest"], str)
                and re.fullmatch("[a-f0-9]{64}", attempt["source_digest"]),
                "C0_STATE_INVALID",
            )
            if not (folder / "result.json").exists():
                return "PreparationInterrupted", attempt
            result = read_json(folder / "result.json")
            exact(result, ("format", "request_id", "profile_id", "phase"))
            require(
                all(
                    result[k] == attempt[k]
                    for k in ("format", "request_id", "profile_id")
                ),
                "C0_STATE_IDENTITY_MISMATCH",
            )
            require(
                result["phase"]
                in ("SafetyPointVerified", "Cancelled", "PreparationFailed"),
                "C0_OUTCOME_UNKNOWN",
            )
            safety = folder / "safety"
            with pin(safety, directory=True):
                require(
                    {p.name for p in islice(safety.iterdir(), 3)}
                    <= {
                        attempt["request_id"] + ".sqlite",
                        attempt["request_id"] + ".json",
                    },
                    "C0_UNKNOWN_SAFETY_FILES",
                )
            if result["phase"] == "SafetyPointVerified":
                proof = self.verify(attempt["request_id"])
                require(
                    proof["logical_sha256"] == attempt["source_digest"],
                    "C0_STATE_PROOF_MISMATCH",
                )
            return result["phase"], attempt

    def status(self):
        with (
            directories(self.root),
            Lease(self.root) as lease,
            pin(self.db),
            closing(self._connection(lease)) as c,
        ):
            self.external_state()
            state, _ = self.state()
            return dict(
                state=state,
                profile_id=self.profile,
                schema_version=21,
                webview_state="Unsupported",
                migration_allowed=False,
                preparation_allowed=False,
                dependencies=dependencies(c),
                logical_sha256=logical_digest(c, deadline=monotonic() + 10),
            )

    def verify(self, request):
        return self._verify(request, monotonic() + 30, lambda: None)

    def _verify(self, request, deadline, check):
        check()
        uid(request)
        folder = self.root / "compatibility/safety"
        with directories(folder):
            proof = read_json(folder / (request + ".json"))
            exact(
                proof,
                (
                    "format",
                    "request_id",
                    "profile_id",
                    "schema_version",
                    "schema_sha256",
                    "logical_sha256",
                    "size",
                    "sha256",
                ),
            )
            require(
                proof["format"] == FORMAT
                and proof["request_id"] == request
                and proof["profile_id"] == self.profile
                and type(proof["schema_version"]) is int
                and proof["schema_version"] == 21,
                "C0_SAFETY_IDENTITY_MISMATCH",
            )
            path = folder / (request + ".sqlite")
            with pin(path, immutable=True), path.open("rb") as f:
                require(
                    type(proof["size"]) is int
                    and 0 < proof["size"] <= 256 * 1024 * 1024
                    and path.stat().st_size == proof["size"],
                    "C0_SAFETY_SIZE",
                )
                require(
                    hashlib.file_digest(f, "sha256").hexdigest() == proof["sha256"],
                    "C0_SAFETY_HASH",
                )
                with closing(
                    sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
                ) as c:
                    c.set_progress_handler(lambda: int(monotonic() > deadline), 1000)
                    schema, identity = validate(c)
                    require(
                        identity == self.profile
                        and schema.sha256 == proof["schema_sha256"]
                        and logical_digest(c, deadline=deadline, check=check)
                        == proof["logical_sha256"],
                        "C0_SAFETY_CONTENT_MISMATCH",
                    )
            check()
            return proof

    def _capture_held(
        self,
        request,
        session,
        *,
        cancel=lambda: False,
        _hook=lambda phase: None,
        _fault=None,
    ):
        """S2 only. Does not acquire/reacquire a Lease or release its caller."""
        from .maintenance_attestation import Session

        uid(request)
        require(
            type(session) is Session
            and session.scope.root == self.root
            and session.scope.profile == self.profile,
            "S2_LIVE_SESSION_REQUIRED",
        )
        require(
            _fault in (None, "BackupWrite", "Sync", "Readback", "Verify"),
            "S2_FAULT_UNSUPPORTED",
        )

        def check():
            session._assert_lab_held()
            require(not cancel(), "S2_CANCELLED")

        check()
        self.external_state()
        require(self.state()[0] == "OriginalSchema", "S2_PRIOR_ATTEMPT")
        original = logical_digest(
            session.connection, deadline=session.deadline, check=check
        )
        require(original == session.digest, "S2_SOURCE_CHANGED")
        folder = self.root / "compatibility"
        folder.mkdir()
        attempt = dict(
            format=FORMAT,
            request_id=request,
            profile_id=self.profile,
            source_digest=original,
        )
        new_json(folder / "attempt.json", attempt)
        require(read_json(folder / "attempt.json") == attempt, "S2_READBACK")
        safety = folder / "safety"
        safety.mkdir()
        path = safety / (request + ".sqlite")
        # All this attempt's files, including incomplete ones, remain evidence.
        _hook("reserved")
        check()
        require(
            shutil.disk_usage(safety).free
            > 3
            * session.connection.execute("PRAGMA page_count").fetchone()[0]
            * session.connection.execute("PRAGMA page_size").fetchone()[0]
            + 8 * 1024 * 1024,
            "C0_SPACE",
        )
        with _held_output(path):
            session._readers += 1
            session._reader_opens += 1
            try:
                with (
                    closing(
                        self._connection(session._lease, _deadline=session.deadline)
                    ) as source,
                    closing(
                        sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
                        if _fault == "BackupWrite"
                        else sqlite3.connect(path)
                    ) as target,
                ):
                    require(
                        verified_copy(
                            source, target, deadline=session.deadline, check=check
                        )
                        == original,
                        "S2_SOURCE_CHANGED",
                    )
            finally:
                session._readers -= 1
                session._reader_closes += 1
            check()
            if _fault == "Verify":
                # Only this attempt's still-unsealed output, never source/old proof.
                with path.open("r+b") as stream:
                    stream.write(b"S2 damaged test!")
            with path.open("rb+") as stream:
                if _fault == "Sync":
                    raise OSError("S2_INJECTED_SYNC_FAILURE")
                os.fsync(stream.fileno())
                size = path.stat().st_size
                sha = hashlib.file_digest(stream, "sha256").hexdigest()
            _hook("flushed")
            check()
            schema, profile = validate(session.connection)
            require(profile == self.profile, "S2_PROFILE_MISMATCH")
            proof = dict(
                format=FORMAT,
                request_id=request,
                profile_id=self.profile,
                schema_version=21,
                schema_sha256=schema.sha256,
                logical_sha256=original,
                size=size,
                sha256=sha,
            )
            new_json(safety / (request + ".json"), proof)
            require(
                _fault != "Readback"
                and read_json(safety / (request + ".json")) == proof,
                "S2_READBACK",
            )
            self._verify(request, session.deadline, check)
            _hook("verified")
            check()
            require(
                logical_digest(
                    session.connection, deadline=session.deadline, check=check
                )
                == original
                and session._readers == 0,
                "S2_FINAL_SOURCE_CHANGED",
            )
            result = dict(
                format=FORMAT,
                request_id=request,
                profile_id=self.profile,
                phase="SafetyPointVerified",
            )
            new_json(folder / "result.json", result)
            require(read_json(folder / "result.json") == result, "S2_READBACK")
            check()
            return proof

    def capture(self, request, *, cancel=lambda: False, hook=lambda phase: None):
        uid(request)
        with (
            directories(self.root),
            Lease(self.root, maintenance=True) as lease,
            pin(self.db),
            closing(self._connection(lease, reserve=True)) as reservation,
        ):
            self.external_state()
            state, old = self.state()
            if state == "SafetyPointVerified" and old["request_id"] == request:
                return self.verify(request)
            require(state == "OriginalSchema", "C0_PREPARATION_ALREADY_EXISTS")
            original = logical_digest(reservation, deadline=monotonic() + 30)
            folder = self.root / "compatibility"
            folder.mkdir()
            new_json(
                folder / "attempt.json",
                dict(
                    format=FORMAT,
                    request_id=request,
                    profile_id=self.profile,
                    source_digest=original,
                ),
            )
            safety = folder / "safety"
            safety.mkdir()
            path = safety / (request + ".sqlite")
            created = False
            try:

                def check():
                    require(not cancel(), "C0_CANCELLED")

                check()
                hook("reserved")
                require(
                    shutil.disk_usage(safety).free
                    > 3
                    * reservation.execute("PRAGMA page_count").fetchone()[0]
                    * reservation.execute("PRAGMA page_size").fetchone()[0]
                    + 8 * 1024 * 1024,
                    "C0_SPACE",
                )
                with path.open("xb"):
                    created = True
                with (
                    closing(self._connection(lease)) as source,
                    closing(sqlite3.connect(path)) as target,
                ):
                    digest = verified_copy(
                        source, target, deadline=monotonic() + 30, check=check
                    )
                    require(digest == original, "C0_SOURCE_CHANGED")
                with path.open("rb+") as f:
                    os.fsync(f.fileno())
                    size = path.stat().st_size
                    sha = hashlib.file_digest(f, "sha256").hexdigest()
                hook("flushed")
                check()
                schema, _ = validate(reservation)
                proof = dict(
                    format=FORMAT,
                    request_id=request,
                    profile_id=self.profile,
                    schema_version=21,
                    schema_sha256=schema.sha256,
                    logical_sha256=original,
                    size=size,
                    sha256=sha,
                )
                new_json(safety / (request + ".json"), proof)
                self.verify(request)
                hook("verified")
                new_json(
                    folder / "result.json",
                    dict(
                        format=FORMAT,
                        request_id=request,
                        profile_id=self.profile,
                        phase="SafetyPointVerified",
                    ),
                )
                return proof
            except BaseException as error:
                # A verified/uncertain published proof is retained. Only this
                # request's exclusively created unsealed file may be removed.
                if created and not (safety / (request + ".json")).exists():
                    path.unlink(missing_ok=True)
                if not (folder / "result.json").exists():
                    new_json(
                        folder / "result.json",
                        dict(
                            format=FORMAT,
                            request_id=request,
                            profile_id=self.profile,
                            phase="Cancelled"
                            if str(error) == "C0_CANCELLED"
                            else "PreparationFailed",
                        ),
                    )
                raise


class GuardedConnection(sqlite3.Connection):
    lease = None

    def close(self):
        try:
            super().close()
        finally:
            if self.lease is not None:
                self.lease.__exit__(None, None, None)
                self.lease = None

    def __del__(self):
        self.close()


def admit(path):
    root = Path(path).absolute().parent.parent
    if (
        not (root / MARKER).exists()
        and not (root / MARKER).is_symlink()
        and not (root / "compatibility").exists()
    ):
        return None
    scope = Scope(root)
    require(Path(path).absolute() == scope.db, "C0_DATABASE_PATH_MISMATCH")
    lease = Lease(root)
    lease.__enter__()
    try:
        with directories(root), pin(scope.db), closing(scope._connection(lease)):
            scope.external_state()
            state, _ = scope.state()
            require(
                state
                in (
                    "OriginalSchema",
                    "SafetyPointVerified",
                    "Cancelled",
                    "PreparationFailed",
                ),
                "C0_MAINTENANCE_REQUIRED",
            )
        return lease
    except BaseException:
        lease.__exit__(None, None, None)
        raise


def cli(database, action, request):
    try:
        scope = Scope(Path(database).absolute().parent.parent)
        require(Path(database).absolute() == scope.db, "C0_DATABASE_PATH_MISMATCH")
        if action == "status":
            value = scope.status()
        elif action == "capture":
            value = dict(
                safety_point=scope.capture(request),
                migration_allowed=False,
                webview_state="Unsupported",
            )
        elif action == "verify":
            value = dict(safety_point=scope.verify(request), migration_allowed=False)
        else:
            raise CompatibilityError("C0_ACTION_UNSUPPORTED")
        print(json.dumps(value, separators=(",", ":")))
        return 2 if value.get("state") == "PreparationInterrupted" else 0
    except (ValueError, OSError, sqlite3.Error) as error:
        code = (
            str(error)
            if re.fullmatch("[A-Z][A-Z0-9_]{1,80}", str(error))
            else "C0_SOURCE_OR_STATE_UNREADABLE"
        )
        print(json.dumps(dict(state="Blocked", code=code, migration_allowed=False)))
        return 2
