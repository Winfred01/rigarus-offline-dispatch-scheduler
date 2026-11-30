"""Explicit one-shot faults in a newly registered synthetic worker only."""

import os
from .backup_build import build_commit
from .db_recovery_scope import Scope, exact, read_json, require, uid
from .db_recovery_io import new_json

PHASES = {
    "preflight-verified",
    "safety-backup",
    "safety-verified",
    "staging-write",
    "stage-written",
    "target-quiesced",
    "replacement-prepared",
    "activation-intent",
    "activated",
    "activation-verify",
    "before-commit",
    "committed",
    "rollback-entry",
    "rollback-copy",
    "rollback-activate",
    "rollback-activated",
}


class Faults:
    def __init__(self, root, request):
        require(
            os.environ.get("RIGARUS_DATABASE_RECOVERY_TEST") == "1"
            and os.environ.get("RIGARUS_DATABASE_RECOVERY_FAULT_TEST") == "1",
            "FAULT_GATE_CLOSED",
        )
        scope = Scope(root, enabled=True, commit=build_commit())
        require(
            request["action"] in ("restore", "reconcile"), "FAULT_ACTION_UNSUPPORTED"
        )
        self.value = read_json(root / "database-recovery-fault.json", 4096)
        exact(
            self.value,
            ("format", "lab_id", "source_root_id", "request_id", "phase", "mode"),
        )
        require(
            self.value["format"] == 1
            and self.value["lab_id"] == scope.lab_id
            and self.value["source_root_id"] == scope.source_id
            and self.value["request_id"] == uid(request["input"]["request_id"])
            and self.value["phase"] in PHASES
            and self.value["mode"] in ("raise", "crash", "corrupt-staging"),
            "FAULT_CONTEXT_MISMATCH",
        )
        self.marker = root / ("fault-fired-" + self.value["request_id"] + ".json")

    def __call__(self, phase, journal):
        if phase != self.value["phase"] or self.marker.exists():
            return
        require(journal.id == self.value["request_id"], "FAULT_REQUEST_MISMATCH")
        new_json(self.marker, self.value)
        if self.value["mode"] == "crash":
            # Only this task-owned maintenance process; no arbitrary PID control.
            os._exit(86)
        if self.value["mode"] == "corrupt-staging":
            require(phase == "stage-written", "FAULT_PHASE_UNSUPPORTED")
            with (journal.folder / "staged.db").open("r+b") as f:
                f.write(b"Synthetic corrupt staging")
            return
        raise OSError("Controlled synthetic recovery failure")
