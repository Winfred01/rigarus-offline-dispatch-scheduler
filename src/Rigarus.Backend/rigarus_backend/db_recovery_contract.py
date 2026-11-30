"""Strict retained requests and proofs; no path-bearing recovery records."""

from .backup_format import Database
from .db_recovery_scope import digest, exact, require, sha, uid

PLAN_KEYS = (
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
)


def plan_contract(plan, scope):
    exact(plan, PLAN_KEYS)
    require(
        plan["format"] == "rigarus-synthetic-db-plan-v1"
        and plan["lab_id"] == scope.lab_id
        and plan["source_root_id"] == scope.source_id
        and plan["build_commit"] == scope.commit
        and plan["synthetic_only"] is True
        and plan["production_restore"] is False
        and plan["disaster_recovery_complete"] is False,
        "RECOVERY_PLAN_MISMATCH",
    )
    target = uid(plan["target_root_id"])
    require(
        target in scope.roots and target != scope.source_id, "INVALID_RECOVERY_TARGET"
    )
    uid(plan["source_backup_id"])
    sha(plan["source_archive_sha256"])
    sha(plan["eligibility_sha256"])
    for key, root_id in (
        ("source_database", scope.source_id),
        ("target_database", target),
    ):
        database = Database.model_validate(plan[key]).model_dump()
        require(
            database == plan[key]
            and database["profile_id"] == scope.roots[root_id]["profile_id"],
            "PLAN_LINEAGE_MISMATCH",
        )
    unsigned = {k: v for k, v in plan.items() if k != "plan_fingerprint"}
    require(sha(plan["plan_fingerprint"]) == digest(unsigned), "PLAN_PROOF_MISMATCH")


def request_contract(request, scope):
    require(type(request) is dict, "INVALID_RECOVERY_REQUEST")
    if request.get("kind") == "Checkpoint":
        exact(request, ("kind",))
    else:
        exact(request, ("kind", "backup_id", "target_root_id", "plan", "confirmed"))
        require(
            request["kind"] == "Restore" and request["confirmed"] is True,
            "INVALID_RECOVERY_REQUEST",
        )
        plan_contract(request["plan"], scope)
        require(
            request["backup_id"] == request["plan"]["source_backup_id"]
            and request["target_root_id"] == request["plan"]["target_root_id"],
            "REQUEST_PLAN_MISMATCH",
        )


def proofs_contract(proofs):
    ids = {
        "source_profile_id",
        "target_before_profile_id",
        "recovered_profile_id",
        "safety_backup_id",
    }
    hashes = {
        "source_sha256",
        "safety_sha256",
        "before_logical_sha256",
        "after_logical_sha256",
        "old_sha256",
        "new_sha256",
    }
    files = {"old_file", "new_file", "rollback_file"}
    require(
        type(proofs) is dict and set(proofs) <= ids | hashes | files,
        "INVALID_RECOVERY_PROOF",
    )
    for key, value in proofs.items():
        if key in ids:
            uid(value)
        elif key in hashes:
            sha(value)
        else:
            exact(value, ("volume", "file_id", "size"))
            require(
                all(type(v) is int and v >= 0 for v in value.values())
                and 0 < value["size"] <= 268435456,
                "INVALID_FILE_IDENTITY",
            )
