"""Managed synthetic snapshot backups. No restore, migration or source DML."""

import errno
import hashlib
import json
import os
import re
import shutil
import sqlite3
import threading
import time
import uuid as ids
import zipfile
from contextlib import closing
from datetime import datetime, timezone

from . import backup_format as fmt
from .backup_build import build_commit
from .backup_paths import controlled_root, ordinary, pin
from .day_backup import verified_copy
from .storage import UnsupportedDatabaseError, connect

FILE = re.compile(r"^([a-f0-9-]{36})\.zip$")


class BackupError(ValueError):
    pass


class Budget:
    def __init__(self, cancel=None, seconds=60):
        self.cancel = cancel or threading.Event()
        self.deadline = time.monotonic() + seconds

    def check(self):
        if self.cancel.is_set():
            raise BackupError("CANCELLED")
        if time.monotonic() > self.deadline:
            raise BackupError("DEADLINE_EXCEEDED")

    def progress(self):
        try:
            self.check()
            return 0
        except BackupError:
            return 1


class BackupManager:
    def __init__(
        self, database, *, enable_test=False, test_root=None, commit=None, hook=None
    ):
        self.database = database.absolute()
        self.root = self.database.parent.parent
        self.enable_test = (
            enable_test is True
            and test_root is not None
            and test_root.absolute() == self.root
        )
        self.commit = commit
        # Test injection is constructor-only. No HTTP/environment fault controls.
        self.hook = hook or (lambda _phase: None)
        self.lock = threading.Lock()
        self.jobs = {}
        self.active = None
        self.closed = False

    def _paths(self, **kwargs):
        if self.database.name != "rigarus.db" or self.database.parent.name != "data":
            raise BackupError("PATH_UNSAFE")
        return controlled_root(self.root, **kwargs)

    def _commit(self):
        result = self.commit if self.commit is not None else build_commit()
        if not isinstance(result, str) or not re.fullmatch("[a-f0-9]{40}", result):
            raise BackupError("BUILD_IDENTITY_UNAVAILABLE")
        return result

    def _source(self, budget):
        c = connect(self.database, read_only=True)
        c.set_progress_handler(budget.progress, 1000)
        c.execute("BEGIN")
        return c

    def identity(self):
        with self._paths(), closing(self._source(Budget(seconds=10))) as c:
            from .day_editor_store import profile
            from .recommendation_adapter import _read_schema

            _read_schema(c)
            return profile(c)

    def gate(self, profile):
        if not self.enable_test:
            return False
        marker = self.root / "safe-backup-test.json"
        try:
            with self._paths(), pin(marker, immutable=True), marker.open("rb") as f:
                raw = f.read(4097)
            value = json.loads(raw) if len(raw) <= 4096 else None
            return (
                isinstance(value, dict)
                and type(value.get("format")) is int
                and type(value.get("synthetic_only")) is bool
                and value
                == {
                    "format": 1,
                    "synthetic_only": True,
                    "profile_id": profile,
                }
            )
        except (OSError, ValueError):
            return False

    @property
    def capturing(self):
        with self.lock:
            return bool(self.active and self.jobs[self.active]["kind"] == "Create")

    def envelope(self, profile, **fields):
        return dict(
            protocol=1,
            profile_id=profile,
            application_version="0.1.0",
            build_commit=self._commit(),
            creation_enabled=self.gate(profile),
            coverage=fmt.Coverage().model_dump(),
            backups=fields.get("backups", []),
            job=fields.get("job"),
            inspection=fields.get("inspection"),
        )

    def context(self):
        profile = self.identity()
        rows = []
        with self._paths() as folder:
            if folder.exists():
                for n, p in enumerate(folder.iterdir()):
                    if n >= 1000:
                        raise BackupError("CATALOG_LIMIT")
                    match = FILE.fullmatch(p.name)
                    if not match:
                        continue
                    identifier = fmt.uuid(match[1])
                    with pin(p, immutable=True):
                        s = ordinary(p)
                        if not 0 < s.st_size <= fmt.ARCHIVE_LIMIT:
                            raise BackupError("ARCHIVE_LIMIT")
                        rows.append(
                            dict(
                                backup_id=identifier,
                                size=s.st_size,
                                modified_utc=datetime.fromtimestamp(
                                    s.st_mtime, timezone.utc
                                ).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                validation_status="Unverified",
                            )
                        )
                    if len(rows) > 200:
                        raise BackupError("CATALOG_LIMIT")
        with self.lock:
            job = self._public(self.jobs[self.active]) if self.active else None
        return self.envelope(
            profile,
            backups=sorted(
                rows, key=lambda r: (r["modified_utc"], r["backup_id"]), reverse=True
            ),
            job=job,
        )

    def _attachments(self):
        folder = self.root / "attachments"
        if folder.exists() or folder.is_symlink():
            with pin(folder, directory=True):
                if next(folder.iterdir(), None) is not None:
                    raise BackupError("ATTACHMENTS_UNSUPPORTED")

    @staticmethod
    def _new(path, owned):
        with path.open("xb") as f:
            s = os.fstat(f.fileno())
            owned[path] = (s.st_dev, s.st_ino)

    @staticmethod
    def _cleanup(owned):
        for path, identity in owned.items():
            try:
                s = ordinary(path)
                if (s.st_dev, s.st_ino) == identity:
                    path.unlink()
            except (OSError, ValueError):
                pass  # Retain uncertain files; never delete a replacement.

    def _inspect(self, folder, backup_id, profile):
        p = folder / (fmt.uuid(backup_id) + ".zip")
        with pin(p, immutable=True), p.open("rb") as stream:
            manifest = fmt.read_metadata(
                stream, expected_id=backup_id, expected_profile=profile
            )
            return dict(
                backup_id=backup_id,
                archive_size=os.fstat(stream.fileno()).st_size,
                archive_sha256=None,
                validation_status="MetadataOnly",
                manifest=manifest.model_dump(),
            )

    def inspect(self, identifier, expected_profile):
        profile = self.identity()
        if profile != expected_profile:
            raise BackupError("PROFILE_CHANGED")
        with self._paths() as folder:
            result = self._inspect(folder, identifier, profile)
        return self.envelope(profile, inspection=result)

    def _verify(self, path, folder, identifier, profile, budget, owned):
        scratch = folder / (".verify-" + ids.uuid4().hex + ".partial")
        self._new(scratch, owned)
        with pin(path, immutable=True), path.open("rb") as stream:
            manifest = fmt.read_metadata(
                stream, expected_id=identifier, expected_profile=profile
            )
            stream.seek(0)
            size, digest = fmt.hash_stream(stream, budget.check)
            stream.seek(0)
            with (
                zipfile.ZipFile(stream) as z,
                z.open("data/rigarus.db") as db,
                scratch.open("wb") as f,
            ):
                checksum = hashlib.sha256()
                count = 0
                while chunk := db.read(fmt.CHUNK):
                    budget.check()
                    self.hook("verify_chunk")
                    count += len(chunk)
                    if count > fmt.DB_LIMIT:
                        raise BackupError("ARCHIVE_LIMIT")
                    checksum.update(chunk)
                    f.write(chunk)
                if (
                    count != manifest.members[0].size
                    or checksum.hexdigest() != manifest.members[0].sha256
                ):
                    raise BackupError("HASH_MISMATCH")
            with closing(fmt.readonly_database(scratch)) as c:
                c.set_progress_handler(budget.progress, 1000)
                metadata = fmt.database_metadata(
                    c, deadline=budget.deadline, check=budget.check
                )
                if metadata != manifest.database:
                    raise BackupError("DATABASE_PROOF_MISMATCH")
            budget.check()
            return dict(
                backup_id=identifier,
                archive_size=size,
                archive_sha256=digest,
                validation_status="Verified",
                manifest=manifest.model_dump(),
            )

    def _capture(self, folder, identifier, profile, budget, owned, phase):
        snapshot = folder / (".snapshot-" + ids.uuid4().hex + ".partial")
        archive = folder / (".archive-" + ids.uuid4().hex + ".partial")
        self._new(snapshot, owned)
        phase("Reserve source")
        with closing(connect(self.database)) as guard:
            # No close-time checkpoint, source repair, initialization, DML or DDL.
            guard.setconfig(sqlite3.SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE, True)
            guard.execute("PRAGMA busy_timeout=250")
            while True:
                budget.check()
                try:
                    guard.execute("BEGIN IMMEDIATE")
                    break
                except sqlite3.OperationalError as e:
                    if (
                        "locked" not in str(e).lower()
                        or time.monotonic() > budget.deadline - 55
                    ):
                        raise BackupError("SOURCE_BUSY") from e
            guard.execute("PRAGMA query_only=ON")
            try:
                self.hook("reserved")
                self._attachments()
                with (
                    closing(self._source(budget)) as source,
                    closing(sqlite3.connect(snapshot)) as target,
                ):
                    source_size = (
                        source.execute("PRAGMA page_count").fetchone()[0]
                        * source.execute("PRAGMA page_size").fetchone()[0]
                    )
                    if source_size > fmt.DB_LIMIT:
                        raise BackupError("DATABASE_LIMIT")
                    metadata = fmt.database_metadata(
                        source, deadline=budget.deadline, check=budget.check
                    )
                    if metadata.profile_id != profile:
                        raise BackupError("PROFILE_CHANGED")
                    if (
                        shutil.disk_usage(folder).free
                        < 3 * source_size + 8 * 1024 * 1024
                    ):
                        raise BackupError("INSUFFICIENT_SPACE")
                    phase("Snapshot")
                    target.set_progress_handler(budget.progress, 1000)
                    proof = verified_copy(
                        source, target, deadline=budget.deadline, check=budget.check
                    )
                    if proof != metadata.logical_sha256:
                        raise BackupError("DATABASE_PROOF_MISMATCH")
            finally:
                guard.rollback()  # Release empty reservation; no source data rollback.
        budget.check()
        with snapshot.open("rb") as f:
            size, sha = fmt.hash_stream(f, budget.check)
        if size > fmt.DB_LIMIT:
            raise BackupError("DATABASE_LIMIT")
        manifest = fmt.Manifest(
            backup_format="rigarus-sqlite-backup-v1",
            backup_id=identifier,
            created_utc=fmt.utc(),
            application_version="0.1.0",
            build_commit=self._commit(),
            database=metadata,
            coverage=fmt.Coverage(),
            encryption="NoneSyntheticOnly",
            members=[fmt.Member(path="data/rigarus.db", size=size, sha256=sha)],
            restore_compatibility=fmt.COMPATIBILITY,
        )
        self._new(archive, owned)
        phase("Write archive")
        with archive.open("wb") as f:
            with zipfile.ZipFile(
                f, "w", compression=zipfile.ZIP_STORED, allowZip64=False
            ) as z:
                with (
                    snapshot.open("rb") as source,
                    z.open("data/rigarus.db", "w") as dest,
                ):
                    while chunk := source.read(fmt.CHUNK):
                        budget.check()
                        self.hook("write_chunk")
                        dest.write(chunk)
                z.writestr("manifest.json", manifest.model_dump_json().encode())
            self.hook("flush")
            f.flush()
            os.fsync(f.fileno())
        phase("Verify archive")
        result = self._verify(archive, folder, identifier, profile, budget, owned)
        self.hook("before_publish")
        budget.check()
        phase("Publish")
        with pin(archive):
            # Atomic no-overwrite on the same managed volume; no replace fallback.
            os.link(archive, folder / (identifier + ".zip"))
        return result

    def _public(self, job):
        return {
            key: job[key]
            for key in (
                "request_id",
                "kind",
                "backup_id",
                "state",
                "phase",
                "error",
                "inspection",
            )
        }

    def start(self, request_id, kind, backup_id, expected_profile):
        identifier = fmt.uuid(request_id)
        target = identifier if kind == "Create" else fmt.uuid(backup_id)
        if kind not in ("Create", "Verify"):
            raise BackupError("INVALID_OPERATION")
        profile = self.identity()
        if profile != expected_profile:
            raise BackupError("PROFILE_CHANGED")
        if kind == "Create" and not self.gate(profile):
            raise BackupError("SYNTHETIC_BACKUP_CREATION_CLOSED")
        with self.lock:
            old = self.jobs.get(identifier)
            if old:
                if (old["kind"], old["backup_id"], old["profile_id"]) != (
                    kind,
                    target,
                    profile,
                ):
                    raise BackupError("REQUEST_ID_REUSED")
                return self.envelope(profile, job=self._public(old))
            if self.closed or self.active:
                raise BackupError("BACKUP_BUSY")
            while len(self.jobs) >= 64:
                del self.jobs[next(iter(self.jobs))]
            job = dict(
                request_id=identifier,
                kind=kind,
                backup_id=target,
                profile_id=profile,
                state="Queued",
                phase="Queued",
                error=None,
                inspection=None,
                cancel=threading.Event(),
            )
            self.jobs[identifier] = job
            self.active = identifier
            worker = threading.Thread(target=self._run, args=(job,), daemon=True)
            job["thread"] = worker
            worker.start()
            result = self._public(job)
        return self.envelope(profile, job=result)

    def _run(self, job):
        owned = {}
        budget = Budget(job["cancel"])

        def phase(value):
            with self.lock:
                job["phase"] = value

        try:
            with self.lock:
                job["state"] = "Running"
            with self._paths(create_catalog=job["kind"] == "Create") as folder:
                if job["kind"] == "Create":
                    result = self._capture(
                        folder,
                        job["backup_id"],
                        job["profile_id"],
                        budget,
                        owned,
                        phase,
                    )
                else:
                    phase("Verify archive")
                    result = self._verify(
                        folder / (job["backup_id"] + ".zip"),
                        folder,
                        job["backup_id"],
                        job["profile_id"],
                        budget,
                        owned,
                    )
                with self.lock:
                    job.update(state="Committed", phase="Completed", inspection=result)
        except Exception as e:
            if job["cancel"].is_set():
                code = "CANCELLED"
            elif isinstance(e, UnsupportedDatabaseError):
                code = "UNSUPPORTED_SCHEMA"
            elif isinstance(e, FileExistsError):
                code = "BACKUP_ALREADY_EXISTS"
            elif isinstance(e, OSError) and e.errno == errno.ENOSPC:
                code = "INSUFFICIENT_SPACE"
            elif isinstance(e, BackupError):
                code = str(e)
            else:
                code = "BACKUP_FAILED"
            with self.lock:
                job.update(
                    state="Cancelled" if code == "CANCELLED" else "Failed",
                    phase="Stopped",
                    error=code,
                )
        finally:
            self._cleanup(owned)
            with self.lock:
                self.active = None

    def status(self, identifier, expected_profile, *, cancel=False):
        fmt.uuid(identifier)
        if self.identity() != expected_profile:
            raise BackupError("PROFILE_CHANGED")
        with self.lock:
            job = self.jobs.get(identifier)
            if job is None:
                raise LookupError("BACKUP_JOB_NOT_FOUND")
            if job["profile_id"] != expected_profile:
                raise BackupError("PROFILE_CHANGED")
            if cancel and job["state"] in ("Queued", "Running"):
                job["cancel"].set()
            result = self._public(job)
        return self.envelope(expected_profile, job=result)

    def close(self):
        with self.lock:
            self.closed = True
            jobs = list(self.jobs.values())
            for j in jobs:
                j["cancel"].set()
        deadline = time.monotonic() + 5
        for j in jobs:
            j["thread"].join(max(0, deadline - time.monotonic()))
