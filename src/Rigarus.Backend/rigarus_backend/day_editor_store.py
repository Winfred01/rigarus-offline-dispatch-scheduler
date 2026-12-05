"""Transactional manual Draft recording and durable recovery, independent of HTTP."""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from time import monotonic
from uuid import UUID
from .assignments import AssignmentConflict, AssignmentNotFound
from .day_draft_store import DayDraftStore, read_day
from .recommendation_adapter import _read_schema, SnapshotReadError
from .day_recommendation_adapter import ReadBudget
from .schedule_workbench import _week
from .storage import connect


def prototype_scope(path, root, instance):
    """Only a test-owned fixture, never an ordinary profile or browser Store."""
    from pathlib import Path
    from .db_recovery_scope import directories, read_json
    from .schema_registry import validate

    root, path = Path(root).absolute(), Path(path).absolute()
    if path != root / "data/rigarus.db" or str(UUID(instance)) != instance:
        raise ValueError("C2B_SCOPE_MISMATCH")
    with directories(root), directories(root / "data"):
        marker = read_json(root / "c2b-scope.json", 4096)
        if (
            type(marker) is not dict
            or set(marker) != {"format", "synthetic_only", "profile_id", "fixture_id"}
            or marker["format"] != "rigarus-c2b-scope-v1"
            or marker["synthetic_only"] is not True
            or not isinstance(marker["fixture_id"], str)
            or str(UUID(marker["fixture_id"])) != marker["fixture_id"]
        ):
            raise ValueError("C2B_SCOPE_INVALID")
        with closing(connect(path, read_only=True)) as c, c:
            c.execute("BEGIN")
            _, identity = validate(c)
            if identity != marker["profile_id"]:
                raise ValueError("C2B_PROFILE_MISMATCH")
    return marker["profile_id"]


def resolve_create(path, request):
    """Read-only exact proof; existing submit/hash/receipt semantics are untouched."""
    from .db_recovery_scope import unique
    from .schema_registry import validate

    if (
        request.action != "Create"
        or request.id is not None
        or request.expected_revision is not None
    ):
        raise ValueError("C2B_CREATE_ONLY")
    # Intentionally the identical expression used by submit; ASCII escaping matters.
    encoded = json.dumps(
        request.model_dump(mode="json"), sort_keys=True, separators=(",", ":")
    )
    if len(encoded.encode("utf-8")) > 64000:
        raise ValueError("C2B_REQUEST_LIMIT")
    sha = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    with closing(connect(path, read_only=True)) as c, c:
        c.execute("BEGIN")
        _, identity = validate(c)
        proof = dict(
            format="rigarus-c2b-create-proof-v1",
            operation="FullDayCreate",
            database_identity=identity,
            request_id=str(request.request_id),
            canonical_request=encoded,
            payload_sha256=sha,
            receipt_payload_sha256=None,
            outcome="Unknown",
            result=None,
        )
        if identity != str(request.profile_id):
            proof["outcome"] = "Blocked"
            return proof
        row = receipt_in(c, request.request_id)
        if row is None:
            return proof
        proof["receipt_payload_sha256"] = row[0]
        if row[0] != sha:
            proof["outcome"] = "Blocked"
            return proof
        result = json.loads(row[1], object_pairs_hook=unique)
        if not _create_result_matches(request, result):
            proof["outcome"] = "Blocked"
            return proof
        proof.update(outcome=result["outcome"], result=result)
        if len(json.dumps(proof).encode()) > 1_048_576:
            raise ValueError("C2B_PROOF_LIMIT")
        return proof


def _create_result_matches(request, result):
    if (
        not isinstance(result, dict)
        or result.get("request_id") != str(request.request_id)
        or result.get("validation_status") != "Pending"
        or result.get("applyable") is not False
        or result.get("publishable") is not False
    ):
        return False
    if result.get("outcome") == "Rejected":
        return result.get("code") in {
            "STALE_PROJECT",
            "STAFFING_RECONFIRM",
            "NOT_FOUND",
            "OCCUPANCY_OR_REVISION",
            "INVALID_DRAFT",
            "SQL_GUARD",
        }
    r = result.get("record")
    if result.get("outcome") != "Committed" or not isinstance(r, dict):
        return False
    return (
        type(r.get("id")) is int
        and 0 < r["id"] <= 9_007_199_254_740_991
        and type(r.get("revision")) is int
        and r["revision"] == 1
        and r.get("record_kind") == "FullDayDraft"
        and all(
            type(r.get(k)) is int and 0 < r[k] <= 9_007_199_254_740_991
            for k in ("work_item_id", "project_id", "crew_id")
        )
        and r.get("status") == "Draft"
        and r.get("work_item_id") == request.work_item_id
        and r.get("project_id") == request.expected_project_id
        and r.get("crew_id") == request.crew_id
        and r.get("local_date") == request.local_date
        and r.get("notes") == request.notes
        and r.get("employee_ids")
        == (None if request.employee_ids is None else sorted(request.employee_ids))
        and r.get("staffing_configured") is (request.employee_ids is not None)
        and r.get("validation_status") == "Pending"
        and r.get("applyable") is False
        and r.get("publishable") is False
    )


def profile(c):
    row = c.execute("SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1").fetchone()
    if row is None or str(UUID(row[0])) != row[0]:
        raise ValueError("The editor workspace identity needs review.")
    return row[0]


def receipt_in(c, request_id):
    return c.execute(
        "SELECT PayloadSha,ResultJson FROM DayEditorReceipts WHERE RequestId=?",
        (str(request_id),),
    ).fetchone()


def rejected(request, code, message):
    return dict(
        outcome="Rejected",
        request_id=str(request.request_id),
        code=code,
        message=message,
        validation_status="Pending",
        applyable=False,
        publishable=False,
    )


def apply_request(c, path, request):
    store = DayDraftStore(path)
    if request.action == "Create":
        if request.id is not None or request.expected_revision is not None:
            raise ValueError("New Drafts cannot supply an existing ID or revision.")
    else:
        if request.id is None or request.expected_revision is None:
            raise ValueError("Reload the saved Draft and its revision before editing.")
        old = read_day(c, request.id)
        if old["revision"] != request.expected_revision:
            return rejected(
                request,
                "STALE_REVISION",
                "The Draft changed. Reload its current revision; your unsaved fields were retained.",
            )
    if request.action == "Cancel":
        return store.cancel_in(c, request.id, request.expected_revision)
    draft = request.draft()
    parent = c.execute(
        "SELECT ProjectId FROM WorkItems WHERE Id=?", (draft.work_item_id,)
    ).fetchone()
    if not parent or parent[0] != request.expected_project_id:
        return rejected(
            request,
            "STALE_PROJECT",
            "The WorkItem no longer belongs to this Project. Reload before saving.",
        )
    if draft.employee_ids is not None and not request.staffing_confirmed:
        return rejected(
            request,
            "STAFFING_RECONFIRM",
            "Explicitly confirm the actual employee list for this WorkItem, Crew and date.",
        )
    return store.save_in(c, draft, request.id, request.expected_revision)


def submit(path, request):
    encoded = json.dumps(
        request.model_dump(mode="json"), sort_keys=True, separators=(",", ":")
    )
    if len(encoded.encode("utf-8")) > 64000:
        raise ValueError("Draft request exceeds the bounded editor size.")
    sha = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    deadline = monotonic() + 30
    with closing(connect(path)) as c, c:
        c.set_progress_handler(lambda: int(monotonic() >= deadline), 1000)
        c.execute("BEGIN IMMEDIATE")
        if profile(c) != str(request.profile_id):
            return rejected(
                request,
                "WRONG_PROFILE",
                "This recovery request belongs to a different database. No write was made.",
            )
        existing = receipt_in(c, request.request_id)
        if existing:
            if existing[0] != sha:
                return rejected(
                    request,
                    "REQUEST_REUSED",
                    "This request ID already has a different payload. Resolve the original request; do not replace it.",
                )
            return json.loads(existing[1])
        migrations = _read_schema(ReadBudget(c))
        c.execute("SAVEPOINT editor_change")
        try:
            row = apply_request(c, path, request)
            if row.get("outcome") == "Rejected":
                result = row
            else:
                checks = None
                if row["status"] == "Draft":
                    week = _week(
                        ReadBudget(c), row["local_date"], row["local_date"], migrations
                    )
                    checks = next(
                        r
                        for r in week["records"]
                        if r["record_kind"] == "FullDayDraft" and r["id"] == row["id"]
                    )
                result = dict(
                    outcome="Committed",
                    request_id=str(request.request_id),
                    record=row,
                    observation=checks,
                    validation_status="Pending",
                    applyable=False,
                    publishable=False,
                )
        except AssignmentNotFound:
            result = rejected(
                request,
                "NOT_FOUND",
                "This Full Day Draft no longer exists. Reload; no replacement was created.",
            )
        except AssignmentConflict as e:
            result = rejected(request, "OCCUPANCY_OR_REVISION", str(e))
        except ValueError as e:
            result = rejected(request, "INVALID_DRAFT", str(e))
        except sqlite3.IntegrityError:
            result = rejected(
                request,
                "SQL_GUARD",
                "Crew/date, legacy occupancy, Rig or reference conflict. Reload and review; existing records were retained.",
            )
        if result["outcome"] == "Rejected":
            c.execute("ROLLBACK TO editor_change")
        c.execute("RELEASE editor_change")
        if monotonic() >= deadline:
            raise SnapshotReadError("EDITOR_DEADLINE")
        result = json.loads(json.dumps(result))
        c.execute(
            "INSERT INTO DayEditorReceipts VALUES(?,?,?,?)",
            (
                str(request.request_id),
                sha,
                json.dumps(result),
                datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            ),
        )
        return result
