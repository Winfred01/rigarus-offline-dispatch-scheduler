"""Bounded synthetic whole-database recovery. No HTTP or production writer."""

import hashlib
import shutil
import threading
import uuid
import zipfile
from contextlib import closing, ExitStack

from . import backup_format as fmt
from .backup_build import build_commit
from .backup_paths import pin
from .safe_backup import BackupManager, Budget
from .db_recovery_scope import (
    Scope,
    Lease,
    RecoveryError,
    digest,
    exact,
    read_json,
    require,
    uid,
    directories,
)
from .db_recovery_io import Image, new_json, ntfs, retire_pointer, flush
from .db_recovery_log import Journal, TERMINAL
from .db_recovery_contract import plan_contract

PROTOCOL = "rigarus-synthetic-db-desktop-v1"
SCHEMA_SHA = "79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af"
ELIGIBILITY = "rigarus-synthetic-db-eligibility-v1"


def metadata(path, budget, *, closed=False):
    from .storage import connect

    with closing(
        fmt.readonly_database(path) if closed else connect(path, read_only=True)
    ) as c:
        c.set_progress_handler(budget.progress, 1000)
        if not closed:
            c.execute("BEGIN")
        require(
            c.execute("PRAGMA page_count").fetchone()[0]
            * c.execute("PRAGMA page_size").fetchone()[0]
            <= fmt.DB_LIMIT,
            "DATABASE_LIMIT",
        )
        value = fmt.database_metadata(
            c, deadline=budget.deadline, check=budget.check
        ).model_dump()
        require(value["schema_sha256"] == SCHEMA_SHA, "UNSUPPORTED_SCHEMA_OBJECTS")
        return value


def file_sha(path, budget):
    with pin(path, immutable=True), path.open("rb") as f:
        return fmt.hash_stream(f, budget.check)[1]


def code(error):
    if isinstance(error, RecoveryError):
        return str(error)
    if isinstance(error, OSError) and error.errno == 28:
        return "INSUFFICIENT_SPACE"
    if isinstance(error, TimeoutError):
        return "RECOVERY_DEADLINE"
    return "RECOVERY_IO_OR_VALIDATION_FAILED"


class Engine:
    def __init__(self, root, *, enabled=False, commit=None, cancel=None, hook=None):
        self.commit = commit or build_commit()
        self.scope = Scope(root, commit=self.commit, enabled=enabled)
        self.cancel = cancel or threading.Event()
        self.hook = hook or (lambda _phase, _journal: None)

    def envelope(self, **fields):
        return dict(
            protocol=PROTOCOL,
            enabled=True,
            synthetic_only=True,
            production_restore=False,
            disaster_recovery_complete=False,
            build_commit=self.commit,
            source_root_id=self.scope.source_id,
            targets=fields.get("targets", []),
            checkpoints=fields.get("checkpoints", []),
            plan=fields.get("plan"),
            job=fields.get("job"),
            error=fields.get("error"),
        )

    def _root_ready(self, key):
        self.scope.validate_root(key)
        self.scope.clean_external(key)
        p = self.scope.path(key) / "db-recovery" / "current.json"
        require(not p.exists(), "DATABASE_RECOVERY_REQUIRED")

    def _capture(self, key, identifier, budget, journal):
        root = self.scope.path(key)
        db = self.scope.db(key)
        m = BackupManager(
            db,
            enable_test=True,
            test_root=root,
            commit=self.commit,
            hook=lambda phase: self.hook("backup-" + phase, journal),
        )
        owned = {}
        try:
            require(m.gate(m.identity()), "SYNTHETIC_BACKUP_CREATION_CLOSED")
            with m._paths(create_catalog=True) as folder:
                result = m._capture(
                    folder,
                    identifier,
                    m.identity(),
                    budget,
                    owned,
                    lambda _: budget.check(),
                )
                return result
        finally:
            m._cleanup(owned)
            m.close()

    def _verify(self, backup_id, budget, *, stage=None, root_id=None):
        key = root_id or self.scope.source_id
        root = self.scope.path(key)
        profile = self.scope.roots[key]["profile_id"]
        p = root / "backups" / (uid(backup_id) + ".zip")
        m = BackupManager(self.scope.db(key), commit=self.commit)
        owned = {}
        try:
            with m._paths() as folder, pin(p, immutable=True):
                result = m._verify(p, folder, backup_id, profile, budget, owned)
                manifest = result["manifest"]
                require(
                    manifest["build_commit"] == self.commit
                    and manifest["database"]["schema_sha256"] == SCHEMA_SHA,
                    "UNSUPPORTED_RECOVERY_BUILD_OR_SCHEMA",
                )
                if stage:
                    h = hashlib.sha256()
                    n = 0
                    with (
                        zipfile.ZipFile(p) as z,
                        z.open("data/rigarus.db") as source,
                        stage.open("xb") as target,
                    ):
                        while chunk := source.read(fmt.CHUNK):
                            budget.check()
                            target.write(chunk)
                            h.update(chunk)
                            n += len(chunk)
                        flush(target)
                    require(
                        n == manifest["members"][0]["size"]
                        and h.hexdigest() == manifest["members"][0]["sha256"],
                        "STAGING_HASH_MISMATCH",
                    )
                    require(
                        metadata(stage, budget, closed=True) == manifest["database"],
                        "STAGING_PROOF_MISMATCH",
                    )
                return result
        finally:
            m._cleanup(owned)
            m.close()

    def _eligibility(self, backup_id, result):
        proof = read_json(self.scope.lab / "eligibilities" / (uid(backup_id) + ".json"))
        exact(
            proof,
            (
                "format",
                "lab_id",
                "source_root_id",
                "source_profile_id",
                "backup_id",
                "archive_sha256",
                "database",
                "build_commit",
                "synthetic_only",
                "production_restore",
                "disaster_recovery_complete",
                "attachments",
                "external_recovery",
                "scope",
            ),
        )
        require(
            proof
            == dict(
                format=ELIGIBILITY,
                lab_id=self.scope.lab_id,
                source_root_id=self.scope.source_id,
                source_profile_id=result["manifest"]["database"]["profile_id"],
                backup_id=backup_id,
                archive_sha256=result["archive_sha256"],
                database=result["manifest"]["database"],
                build_commit=self.commit,
                synthetic_only=True,
                production_restore=False,
                disaster_recovery_complete=False,
                attachments="AbsentNoModel",
                external_recovery="AbsentAtCheckpoint",
                scope="DatabaseOnlyFreshSynthetic",
            ),
            "RESTORE_NOT_ELIGIBLE",
        )
        return proof

    def checkpoint(self, request_id):
        request = dict(kind="Checkpoint")
        journal = Journal(self.scope, request_id, request)
        if journal.events:
            return self.envelope(job=journal.summary())
        journal.append("Created")
        budget = Budget(self.cancel, seconds=180)
        try:
            with Lease(self.scope.root, maintenance=True), directories(self.scope.root):
                self._root_ready(self.scope.source_id)
                require(
                    metadata(self.scope.db(self.scope.source_id), budget)["profile_id"]
                    == self.scope.roots[self.scope.source_id]["profile_id"],
                    "SOURCE_LINEAGE_CHANGED",
                )
                journal.append("PreflightVerified")
                self.hook("checkpoint-before-capture", journal)
                result = self._capture(
                    self.scope.source_id, uid(request_id), Budget(self.cancel), journal
                )
                self.scope.clean_external(self.scope.source_id)
                proof = dict(
                    format=ELIGIBILITY,
                    lab_id=self.scope.lab_id,
                    source_root_id=self.scope.source_id,
                    source_profile_id=result["manifest"]["database"]["profile_id"],
                    backup_id=request_id,
                    archive_sha256=result["archive_sha256"],
                    database=result["manifest"]["database"],
                    build_commit=self.commit,
                    synthetic_only=True,
                    production_restore=False,
                    disaster_recovery_complete=False,
                    attachments="AbsentNoModel",
                    external_recovery="AbsentAtCheckpoint",
                    scope="DatabaseOnlyFreshSynthetic",
                )
                folder = self.scope.lab / "eligibilities"
                folder.mkdir(exist_ok=True)
                new_json(folder / (request_id + ".json"), proof)
                journal.append(
                    "Committed",
                    source_profile_id=proof["source_profile_id"],
                    source_sha256=result["archive_sha256"],
                    after_logical_sha256=proof["database"]["logical_sha256"],
                )
        except Exception as e:
            journal.append("Rejected", error=code(e))
        return self.envelope(job=journal.summary())

    def prepare(self, backup_id, target_id):
        target_id = uid(target_id)
        require(target_id != self.scope.source_id, "SOURCE_EQUALS_TARGET")
        for key in (self.scope.source_id, target_id):
            self._root_ready(key)
        require(
            ntfs(self.scope.root) == ntfs(self.scope.path(target_id)),
            "CROSS_VOLUME_REFUSED",
        )
        require(
            not list(
                (self.scope.path(target_id) / "db-recovery").glob("completed-*.json")
            ),
            "TARGET_ALREADY_USED",
        )
        budget = Budget(seconds=90)
        result = self._verify(uid(backup_id), budget)
        proof = self._eligibility(backup_id, result)
        before = metadata(self.scope.db(target_id), budget)
        require(
            before["profile_id"] == self.scope.roots[target_id]["profile_id"],
            "TARGET_LINEAGE_MISMATCH",
        )
        plan = dict(
            format="rigarus-synthetic-db-plan-v1",
            lab_id=self.scope.lab_id,
            source_root_id=self.scope.source_id,
            target_root_id=target_id,
            source_backup_id=backup_id,
            source_archive_sha256=result["archive_sha256"],
            eligibility_sha256=digest(proof),
            source_database=result["manifest"]["database"],
            target_database=before,
            build_commit=self.commit,
            synthetic_only=True,
            production_restore=False,
            disaster_recovery_complete=False,
        )
        plan["plan_fingerprint"] = digest(plan)
        return self.envelope(plan=plan)

    def _lease_set(self, keys, stack):
        for key in sorted(set(keys)):
            root = self.scope.path(key)
            stack.enter_context(directories(root))
            stack.enter_context(directories(root / "data"))
            stack.enter_context(Lease(root, maintenance=True))

    def _quiesce(self, target, budget):
        from .storage import connect

        with closing(connect(target)) as c:
            c.set_progress_handler(budget.progress, 1000)
            c.execute("PRAGMA busy_timeout=1000")
            row = c.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
            require(row is not None and tuple(row) == (0, 0, 0), "WAL_NOT_QUIESCED")
        # SQLite owns clean closure/removal. Never delete WAL/SHM ourselves.
        for suffix in ("-wal", "-shm"):
            p = target.with_name(target.name + suffix)
            require(not p.exists(), "SQLITE_SIDECAR_HANDLE_REMAINS")

    def restore(self, request_id, plan, confirmed):
        require(confirmed is True, "RESTORE_CONFIRMATION_REQUIRED")
        plan_contract(plan, self.scope)
        exact(
            plan,
            (
                "format",
                "lab_id",
                "source_root_id",
                "target_root_id",
                "source_backup_id",
                "source_archive_sha256",
                "eligibility_sha256",
                "source_database",
                "target_database",
                "build_commit",
                "synthetic_only",
                "production_restore",
                "disaster_recovery_complete",
                "plan_fingerprint",
            ),
        )
        request = dict(
            kind="Restore",
            backup_id=uid(plan["source_backup_id"]),
            target_root_id=uid(plan["target_root_id"]),
            plan=plan,
            confirmed=True,
        )
        journal = Journal(self.scope, request_id, request)
        if journal.events:
            return self.envelope(job=journal.summary())
        journal.append("Created")
        budget = Budget(self.cancel, seconds=180)
        target_id = request["target_root_id"]
        target = self.scope.db(target_id)
        try:
            with ExitStack() as stack:
                self._lease_set((self.scope.source_id, target_id), stack)
                current = self.prepare(request["backup_id"], target_id)["plan"]
                require(current == plan, "STALE_RECOVERY_PLAN")
                p = plan["target_database"]
                source = plan["source_database"]
                journal.append(
                    "PreflightVerified",
                    source_profile_id=source["profile_id"],
                    target_before_profile_id=p["profile_id"],
                    before_logical_sha256=p["logical_sha256"],
                    source_sha256=plan["source_archive_sha256"],
                )
                journal.pointer(self.scope.source_id, "Source")
                journal.pointer(target_id, "Target")
                self.hook("preflight-verified", journal)
                budget.check()
                safety_id = str(uuid.uuid5(uuid.UUID(request_id), "pre-restore-safety"))
                journal.append("SafetyBackupPending", safety_backup_id=safety_id)
                self.hook("safety-backup", journal)
                result = self._capture(
                    target_id, safety_id, Budget(self.cancel), journal
                )
                require(
                    result["manifest"]["database"] == p, "TARGET_CHANGED_DURING_SAFETY"
                )
                journal.append(
                    "SafetyBackupVerified", safety_sha256=result["archive_sha256"]
                )
                self.hook("safety-verified", journal)
                require(
                    shutil.disk_usage(self.scope.path(target_id)).free
                    >= 6 * result["manifest"]["members"][0]["size"] + 32 * 1024 * 1024,
                    "INSUFFICIENT_SPACE",
                )
                stage = journal.folder / "staged.db"
                self.hook("staging-write", journal)
                verified = self._verify(request["backup_id"], budget, stage=stage)
                require(
                    verified["archive_sha256"] == plan["source_archive_sha256"],
                    "SOURCE_ARCHIVE_CHANGED",
                )
                self.hook("stage-written", journal)
                require(
                    metadata(stage, budget, closed=True) == source,
                    "STAGING_PROOF_MISMATCH",
                )
                journal.append("Staged")
                self.scope.clean_external(target_id)
                self._quiesce(target, budget)
                journal.append("TargetQuiesced")
                self.hook("target-quiesced", journal)
                safety = self._verify(safety_id, budget, root_id=target_id)
                require(
                    safety["archive_sha256"] == journal.proofs["safety_sha256"]
                    and safety["manifest"]["database"] == p,
                    "SAFETY_BACKUP_CHANGED",
                )
                with Image(target) as old, Image(stage) as new:
                    old_sha = old.checksum(budget.check)
                    rollback = journal.folder / "rollback.db"
                    require(
                        old.copy(rollback, budget.check) == old_sha,
                        "ROLLBACK_COPY_FAILED",
                    )
                    require(
                        metadata(rollback, budget, closed=True) == p,
                        "TARGET_CHANGED_BEFORE_ACTIVATION",
                    )
                    require(
                        new.identity["volume"] == old.identity["volume"],
                        "CROSS_VOLUME_REFUSED",
                    )
                    new_sha = new.checksum(budget.check)
                    journal.append(
                        "ReplacementPrepared",
                        old_sha256=old_sha,
                        new_sha256=new_sha,
                        old_file=old.identity,
                        new_file=new.identity,
                    )
                    self.hook("replacement-prepared", journal)
                    budget.check()
                    journal.append("ActivationInProgress")
                    self.hook("activation-intent", journal)
                    budget.check()
                    new.activate(target)
                    self.hook("activated", journal)
                    journal.append("ActivatedPendingVerification")
                    budget.check()
                    observed = journal.folder / "activated-verification.db"
                    require(
                        new.copy(observed, budget.check) == new_sha,
                        "ACTIVATED_HASH_MISMATCH",
                    )
                    self.hook("activation-verify", journal)
                    require(
                        metadata(observed, budget, closed=True) == source,
                        "ACTIVATED_PROOF_MISMATCH",
                    )
                    self.scope.clean_external(target_id)
                    self.hook("before-commit", journal)
                    budget.check()
                    journal.append(
                        "Committed",
                        recovered_profile_id=source["profile_id"],
                        after_logical_sha256=source["logical_sha256"],
                    )
                    self.hook("committed", journal)
        except Exception as e:
            if journal.phase == "Committed":
                return self.envelope(job=journal.summary())
            try:
                with ExitStack() as stack:
                    self._lease_set((self.scope.source_id, target_id), stack)
                    if (
                        self.scope.path(target_id) / "db-recovery" / "current.json"
                    ).exists():
                        self._rollback(journal, error=code(e))
                    else:
                        journal.append("Rejected", error=code(e))
            except Exception as failure:
                if journal.phase not in TERMINAL:
                    journal.append("RecoveryBlocked", error=code(failure))
        return self.envelope(job=journal.summary())

    def _rollback(self, journal, *, error="INTERRUPTED_RECOVERY"):
        request = journal.header["request"]
        plan = request["plan"]
        target = self.scope.db(request["target_root_id"])
        p = journal.proofs
        budget = Budget(seconds=90)
        self.hook("rollback-entry", journal)
        self.scope.clean_external(request["target_root_id"])
        if "safety_sha256" in p:
            safety = self._verify(
                p["safety_backup_id"], budget, root_id=request["target_root_id"]
            )
            require(
                safety["archive_sha256"] == p["safety_sha256"]
                and safety["manifest"]["database"] == plan["target_database"],
                "SAFETY_BACKUP_CHANGED",
            )
        # Before any activation intent, prove the old logical data and retain it.
        if "old_sha256" not in p:
            require(
                metadata(target, budget) == plan["target_database"],
                "UNRECOGNIZED_TARGET_STATE",
            )
            journal.append(
                "RolledBack",
                error=error,
                after_logical_sha256=plan["target_database"]["logical_sha256"],
            )
            return
        with Image(target) as active:
            current = active.checksum(budget.check)
            known_ids = [p["old_file"], p["new_file"]]
            if "rollback_file" in p:
                known_ids.append(p["rollback_file"])
            require(active.identity in known_ids, "UNRECOGNIZED_TARGET_FILE")
            if current == p["old_sha256"]:
                verify = journal.folder / (
                    "old-verification-" + uuid.uuid4().hex + ".db"
                )
                active.copy(verify, budget.check)
                require(
                    metadata(verify, budget, closed=True) == plan["target_database"],
                    "ROLLBACK_PROOF_MISMATCH",
                )
            else:
                require(current == p["new_sha256"], "UNRECOGNIZED_TARGET_STATE")
                rollback = journal.folder / "rollback.db"
                require(
                    file_sha(rollback, budget) == p["old_sha256"],
                    "ROLLBACK_COPY_INVALID",
                )
                require(
                    metadata(rollback, budget, closed=True) == plan["target_database"],
                    "ROLLBACK_PROOF_MISMATCH",
                )
                journal.append("RollingBack", error=error)
                self.hook("rollback-copy", journal)
                staged = journal.folder / (
                    "rollback-activation-" + uuid.uuid4().hex + ".db"
                )
                with Image(rollback) as old:
                    require(
                        old.copy(staged, budget.check) == p["old_sha256"],
                        "ROLLBACK_COPY_INVALID",
                    )
                with Image(staged) as ready:
                    journal.append(
                        "RollbackPrepared", error=error, rollback_file=ready.identity
                    )
                    self.hook("rollback-activate", journal)
                    ready.activate(target)
                    self.hook("rollback-activated", journal)
                    verify = journal.folder / (
                        "rollback-verification-" + uuid.uuid4().hex + ".db"
                    )
                    require(
                        ready.copy(verify, budget.check) == p["old_sha256"],
                        "ROLLBACK_PROOF_MISMATCH",
                    )
                    require(
                        metadata(verify, budget, closed=True)
                        == plan["target_database"],
                        "ROLLBACK_PROOF_MISMATCH",
                    )
            journal.append(
                "RolledBack",
                error=error,
                after_logical_sha256=plan["target_database"]["logical_sha256"],
            )

    def reconcile(self, request_id):
        journal = Journal(self.scope, request_id)
        request = journal.header["request"]
        require(request["kind"] == "Restore", "NOT_A_RESTORE_REQUEST")
        with ExitStack() as stack:
            self._lease_set((self.scope.source_id, request["target_root_id"]), stack)
            if journal.phase not in TERMINAL:
                try:
                    self._rollback(journal)
                except Exception as e:
                    journal.append("RecoveryBlocked", error=code(e))
        return self.envelope(job=journal.summary())

    def status(self, request_id):
        return self.envelope(job=Journal(self.scope, request_id).summary())

    def verify_recovered(self, request_id):
        journal = Journal(self.scope, request_id)
        require(journal.phase in ("Committed", "RolledBack"), "RECOVERY_NOT_TERMINAL")
        request = journal.header["request"]
        target_id = request["target_root_id"]
        wanted = request["plan"][
            "source_database" if journal.phase == "Committed" else "target_database"
        ]
        with Lease(self.scope.path(target_id), maintenance=True):
            require(
                metadata(self.scope.db(target_id), Budget(seconds=90)) == wanted,
                "RECOVERED_DATABASE_STALE",
            )
        return self.envelope(job=journal.summary())

    def context(self):
        budget = Budget(seconds=30)
        targets = []
        checkpoints = []
        last = None
        for key, row in self.scope.roots.items():
            if key != self.scope.source_id:
                targets.append(
                    dict(
                        root_id=key,
                        label=row["label"],
                        original_profile_id=row["profile_id"],
                    )
                )
        folder = self.scope.lab / "eligibilities"
        if folder.exists():
            entries = list(folder.iterdir())
            require(len(entries) <= 32, "RECOVERY_CATALOG_LIMIT")
            for p in sorted(entries):
                value = read_json(p)
                require(
                    p.name == uid(value["backup_id"]) + ".json", "INVALID_ELIGIBILITY"
                )
                if value["source_root_id"] == self.scope.source_id:
                    checkpoints.append(
                        dict(
                            backup_id=value["backup_id"],
                            source_profile_id=value["source_profile_id"],
                            archive_sha256=value["archive_sha256"],
                            eligibility="NeedsFreshPreflight",
                        )
                    )
        jobs = self.scope.lab / "jobs"
        if jobs.exists():
            entries = list(jobs.iterdir())
            require(len(entries) <= 32, "RECOVERY_CATALOG_LIMIT")
            for p in sorted(entries, key=lambda p: p.stat().st_mtime):
                budget.check()
                header = read_json(p / "request.json")
                if header["source_root_id"] == self.scope.source_id:
                    last = Journal(self.scope, uid(p.name)).summary()
        return self.envelope(targets=targets, checkpoints=checkpoints, job=last)


def bootstrap(root, *, enabled, commit):
    """Repair only the retained original task request, before SQLite startup."""
    scope = Scope(root, commit=commit, enabled=True)
    key = scope.source_id
    folder = scope.path(key) / "db-recovery"
    pointer = folder / "current.json"
    if pointer.exists():
        require(enabled is True, "DATABASE_RECOVERY_REQUIRED")
        value = read_json(pointer)
        exact(
            value,
            (
                "format",
                "lab_id",
                "root_id",
                "source_root_id",
                "request_id",
                "header_sha256",
                "role",
            ),
        )
        require(
            value["format"] == "rigarus-db-current-v1"
            and value["lab_id"] == scope.lab_id
            and value["root_id"] == key
            and value["role"] in ("Source", "Target"),
            "INVALID_RECOVERY_POINTER",
        )
        engine = Engine(
            scope.path(uid(value["source_root_id"])), enabled=True, commit=commit
        )
        journal = Journal(engine.scope, uid(value["request_id"]))
        require(
            value["header_sha256"] == journal.header_sha, "JOURNAL_POINTER_MISMATCH"
        )
        require(
            (value["role"] == "Source" and key == engine.scope.source_id)
            or (
                value["role"] == "Target"
                and key == journal.header["request"].get("target_root_id")
            ),
            "JOURNAL_ROLE_MISMATCH",
        )
        if journal.phase not in TERMINAL:
            engine.reconcile(journal.id)
            journal = Journal(engine.scope, journal.id)
        require(journal.phase in TERMINAL, "DATABASE_RECOVERY_REQUIRED")
        with Lease(root, maintenance=True):
            if value["role"] == "Target" and "old_sha256" in journal.proofs:
                proofs = journal.proofs
                wanted_sha = (
                    proofs["new_sha256"]
                    if journal.phase == "Committed"
                    else proofs["old_sha256"]
                )
                identities = (
                    [proofs["new_file"]]
                    if journal.phase == "Committed"
                    else [proofs["old_file"], proofs.get("rollback_file")]
                )
                with (
                    directories(scope.path(key) / "data"),
                    Image(scope.db(key)) as active,
                ):
                    require(
                        active.identity in identities
                        and active.checksum(Budget(seconds=90).check) == wanted_sha,
                        "TERMINAL_RECOVERY_FILE_MISMATCH",
                    )
            observed = metadata(scope.db(key), Budget(seconds=90))
            if value["role"] == "Target":
                plan = journal.header["request"]["plan"]
                wanted = plan[
                    "source_database"
                    if journal.phase == "Committed"
                    else "target_database"
                ]
                require(observed == wanted, "TERMINAL_RECOVERY_DATA_MISMATCH")
                if journal.phase == "Committed":
                    active = dict(
                        format="rigarus-db-restored-root-v1",
                        root_id=key,
                        lab_id=scope.lab_id,
                        request_id=journal.id,
                        source_root_id=engine.scope.source_id,
                        original_profile_id=scope.roots[key]["profile_id"],
                        current_profile_id=wanted["profile_id"],
                        header_sha256=journal.header_sha,
                    )
                    p = folder / ("restored-" + journal.id + ".json")
                    if p.exists():
                        require(read_json(p) == active, "ROOT_LINEAGE_RECORD_MISMATCH")
                    else:
                        new_json(p, active)
            else:
                require(
                    observed["profile_id"] == scope.roots[key]["profile_id"],
                    "SOURCE_LINEAGE_CHANGED",
                )
            retire_pointer(
                pointer,
                folder / ("completed-" + value["role"] + "-" + journal.id + ".json"),
            )
    # Later business changes are allowed; only the explicit retained lineage is
    # checked after the first fully verified terminal open. Never roll back commit.
    expected = scope.roots[key]["profile_id"]
    records = list(folder.glob("restored-*.json"))
    require(len(records) <= 1, "MULTIPLE_RESTORED_LINEAGES")
    if records:
        record = read_json(records[0])
        exact(
            record,
            (
                "format",
                "root_id",
                "lab_id",
                "request_id",
                "source_root_id",
                "original_profile_id",
                "current_profile_id",
                "header_sha256",
            ),
        )
        require(
            record["format"] == "rigarus-db-restored-root-v1"
            and record["root_id"] == key
            and record["lab_id"] == scope.lab_id
            and record["original_profile_id"] == expected,
            "ROOT_LINEAGE_RECORD_MISMATCH",
        )
        journal = Journal(
            Scope(scope.path(record["source_root_id"]), commit=commit, enabled=True),
            record["request_id"],
        )
        require(
            journal.phase == "Committed"
            and journal.header_sha == record["header_sha256"]
            and journal.header["request"]["target_root_id"] == key
            and record["current_profile_id"]
            == journal.header["request"]["plan"]["source_database"]["profile_id"],
            "ROOT_LINEAGE_RECORD_MISMATCH",
        )
        expected = uid(record["current_profile_id"])
    require(
        metadata(scope.db(key), Budget(seconds=90))["profile_id"] == expected,
        "REGISTERED_LINEAGE_MISMATCH",
    )


def admission(database, *, enabled=False):
    """Context manager used only before normal sidecar/SQLite initialization."""
    from contextlib import contextmanager
    from .db_recovery_scope import registered_root, assert_initialization_allowed

    @contextmanager
    def enter():
        root = registered_root(database)
        if root is None:
            assert_initialization_allowed(database)
            yield
            return
        commit = build_commit()
        bootstrap(root, enabled=enabled, commit=commit)
        with Lease(root):
            assert_initialization_allowed(database)
            yield

    return enter()
