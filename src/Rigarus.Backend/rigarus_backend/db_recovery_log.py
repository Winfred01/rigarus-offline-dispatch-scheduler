"""Immutable request and append-only phase snapshots; not Draft journals."""

from .db_recovery_scope import canonical, digest, exact, read_json, require, uid
from .db_recovery_io import new_json
from .db_recovery_contract import request_contract, proofs_contract

PHASES = {
    "Created",
    "PreflightVerified",
    "SafetyBackupPending",
    "SafetyBackupVerified",
    "Staged",
    "TargetQuiesced",
    "ReplacementPrepared",
    "ActivationInProgress",
    "ActivatedPendingVerification",
    "Committed",
    "RollingBack",
    "RollbackPrepared",
    "RolledBack",
    "RecoveryBlocked",
    "Rejected",
    "Cancelled",
}
TERMINAL = {"Committed", "RolledBack", "Rejected", "Cancelled"}


def transition(previous, phase, kind):
    forward = {
        "Created": "PreflightVerified",
        "PreflightVerified": "SafetyBackupPending",
        "SafetyBackupPending": "SafetyBackupVerified",
        "SafetyBackupVerified": "Staged",
        "Staged": "TargetQuiesced",
        "TargetQuiesced": "ReplacementPrepared",
        "ReplacementPrepared": "ActivationInProgress",
        "ActivationInProgress": "ActivatedPendingVerification",
        "ActivatedPendingVerification": "Committed",
        "RollingBack": "RollbackPrepared",
    }
    require(previous not in TERMINAL, "TERMINAL_JOURNAL_CHANGED")
    allowed = (
        phase in ("RecoveryBlocked", "RolledBack", "RollingBack")
        or forward.get(previous) == phase
        or (previous == "Created" and phase == "Rejected")
        or (
            kind == "Checkpoint"
            and phase in ("Committed", "Rejected")
            and previous in ("Created", "PreflightVerified")
        )
    )
    require(allowed, "INVALID_RECOVERY_TRANSITION")


class Journal:
    def __init__(self, scope, request_id, request=None):
        self.scope = scope
        self.id = uid(request_id)
        self.folder = scope.lab / "jobs" / self.id
        if request is not None:
            parent = self.folder.parent
            parent.mkdir(exist_ok=True)
            require(
                sum(1 for _ in parent.iterdir()) < 32 or self.folder.exists(),
                "RECOVERY_CATALOG_LIMIT",
            )
            if not self.folder.exists():
                self.folder.mkdir()
                new_json(
                    self.folder / "request.json",
                    dict(
                        format="rigarus-db-request-v1",
                        lab_id=scope.lab_id,
                        request_id=self.id,
                        source_root_id=scope.source_id,
                        request=request,
                        request_sha256=digest(request),
                    ),
                )
        self.header = read_json(self.folder / "request.json")
        exact(
            self.header,
            (
                "format",
                "lab_id",
                "request_id",
                "source_root_id",
                "request",
                "request_sha256",
            ),
        )
        require(
            self.header["format"] == "rigarus-db-request-v1"
            and self.header["lab_id"] == scope.lab_id
            and self.header["request_id"] == self.id
            and self.header["source_root_id"] == scope.source_id,
            "REQUEST_CONTEXT_MISMATCH",
        )
        require(
            self.header["request_sha256"] == digest(self.header["request"]),
            "REQUEST_PROOF_MISMATCH",
        )
        if request is not None:
            require(self.header["request"] == request, "REQUEST_ID_REUSED")
        self.header_sha = digest(self.header)
        request_contract(self.header["request"], scope)
        self.events = []
        entries = sorted(self.folder.glob("event-*.json"))
        require(len(entries) <= 64, "JOURNAL_LIMIT")
        previous = "0" * 64
        for n, p in enumerate(entries, 1):
            require(p.name == f"event-{n:04}.json", "JOURNAL_SEQUENCE_INVALID")
            value = read_json(p)
            exact(
                value,
                (
                    "format",
                    "request_id",
                    "header_sha256",
                    "sequence",
                    "previous_sha256",
                    "phase",
                    "proofs",
                    "error",
                ),
            )
            require(
                value["format"] == "rigarus-db-phase-v1"
                and value["request_id"] == self.id
                and value["header_sha256"] == self.header_sha
                and type(value["sequence"]) is int
                and value["sequence"] == n
                and value["previous_sha256"] == previous
                and value["phase"] in PHASES
                and type(value["proofs"]) is dict,
                "JOURNAL_SEQUENCE_INVALID",
            )
            if value["error"] is not None:
                require(
                    isinstance(value["error"], str)
                    and len(value["error"]) <= 80
                    and value["error"].replace("_", "").isupper(),
                    "INVALID_RECOVERY_ERROR",
                )
            if self.events:
                require(
                    self.events[-1]["phase"] not in TERMINAL, "TERMINAL_JOURNAL_CHANGED"
                )
                require(
                    all(
                        value["proofs"].get(k) == v
                        for k, v in self.events[-1]["proofs"].items()
                        if k != "rollback_file"
                    ),
                    "JOURNAL_PROOF_CHANGED",
                )
            proofs_contract(value["proofs"])
            if self.events:
                transition(
                    self.events[-1]["phase"],
                    value["phase"],
                    self.header["request"]["kind"],
                )
            else:
                require(value["phase"] == "Created", "INVALID_INITIAL_PHASE")
            previous = digest(value)
            self.events.append(value)

    @property
    def phase(self):
        return self.events[-1]["phase"] if self.events else "Created"

    @property
    def proofs(self):
        return dict(self.events[-1]["proofs"]) if self.events else {}

    def append(self, phase, *, error=None, **proofs):
        require(
            phase in PHASES
            and len(self.events) < 64
            and (not self.events or self.phase not in TERMINAL),
            "INVALID_RECOVERY_TRANSITION",
        )
        value = dict(
            format="rigarus-db-phase-v1",
            request_id=self.id,
            header_sha256=self.header_sha,
            sequence=len(self.events) + 1,
            previous_sha256=digest(self.events[-1]) if self.events else "0" * 64,
            phase=phase,
            proofs=self.proofs | proofs,
            error=error,
        )
        require(len(canonical(value)) <= 65536, "JOURNAL_LIMIT")
        if self.events:
            transition(self.phase, phase, self.header["request"]["kind"])
        else:
            require(phase == "Created", "INVALID_INITIAL_PHASE")
        proofs_contract(value["proofs"])
        new_json(self.folder / f"event-{len(self.events) + 1:04}.json", value)
        self.events.append(value)
        return value

    def pointer(self, root_id, role):
        folder = self.scope.path(root_id) / "db-recovery"
        folder.mkdir(exist_ok=True)
        p = folder / "current.json"
        value = dict(
            format="rigarus-db-current-v1",
            lab_id=self.scope.lab_id,
            root_id=root_id,
            source_root_id=self.scope.source_id,
            request_id=self.id,
            header_sha256=self.header_sha,
            role=role,
        )
        if p.exists():
            require(read_json(p) == value, "ANOTHER_RECOVERY_PENDING")
        else:
            new_json(p, value)

    def summary(self):
        request = self.header["request"]
        p = self.proofs
        phase = self.phase
        return dict(
            request_id=self.id,
            kind=request["kind"],
            phase=phase,
            sequence=len(self.events),
            state="Running" if phase not in TERMINAL | {"RecoveryBlocked"} else phase,
            source_root_id=self.scope.source_id,
            target_root_id=request.get("target_root_id"),
            source_profile_id=p.get("source_profile_id"),
            target_before_profile_id=p.get("target_before_profile_id"),
            recovered_profile_id=p.get("recovered_profile_id"),
            source_backup_id=request.get("backup_id"),
            safety_backup_id=p.get("safety_backup_id"),
            source_sha256=p.get("source_sha256"),
            safety_sha256=p.get("safety_sha256"),
            before_logical_sha256=p.get("before_logical_sha256"),
            after_logical_sha256=p.get("after_logical_sha256"),
            error=self.events[-1]["error"] if self.events else None,
        )
