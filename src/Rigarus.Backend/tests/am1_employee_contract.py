"""Proposed EmployeeSave wire/receipt contract; pure, no storage or dispatch.

Not an API, canonical hash registration or normalizer replacement. PR209 owns
business normalization. Only future independently authenticated immutable receipt
rows may feed an implemented resolver; this model does not authenticate evidence.
"""

from dataclasses import dataclass
import hashlib
import json
from uuid import UUID


VERSION = "employee-save-proposal-v1"
NORMALIZER = "employee-skills-nfc-casefold-v1"
AGGREGATE_WRITES = (
    "Employee",
    "EmployeeProfile",
    "ConfirmedNewTags",
    "EmployeeSkills",
    "EmployeeAudit",
    "SkillTagAudit",
    "EmployeeSaveReceipt",
)


def exact(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ValueError("CONTRACT_SHAPE")


def positive(value):
    if type(value) is not int or value <= 0:
        raise ValueError("CONTRACT_POSITIVE_ID")


def uid(value):
    if type(value) is not str or str(UUID(value)) != value:
        raise ValueError("CONTRACT_UUID")


def canonical_request(request):
    exact(request, ("version", "operation", "profile_id", "request_id", "payload"))
    if request["version"] != VERSION or request["operation"] != "EmployeeSave":
        raise ValueError("CONTRACT_OPERATION")
    uid(request["profile_id"])
    uid(request["request_id"])
    payload = request["payload"]
    if type(payload) is not dict:
        raise ValueError("CONTRACT_PAYLOAD")
    keys = (
        "action",
        "name",
        "home_crew_id",
        "skill_level",
        "foreman_eligible",
        "active",
        "employee_number",
        "tag_ids",
        "new_tags",
    )
    if payload.get("action") == "Edit":
        keys += ("employee_id", "expected_revision")
        positive(payload["employee_id"])
        positive(payload["expected_revision"])
    elif payload.get("action") != "Create":
        raise ValueError("CONTRACT_ACTION")
    exact(payload, keys)
    if type(payload["name"]) is not str or not payload["name"].strip():
        raise ValueError("CONTRACT_NAME")
    if payload["home_crew_id"] is not None:
        positive(payload["home_crew_id"])
    if type(payload["skill_level"]) is not int or payload["skill_level"] not in (
        1,
        2,
        3,
    ):
        raise ValueError("CONTRACT_LEVEL")
    if any(type(payload[k]) is not bool for k in ("foreman_eligible", "active")):
        raise ValueError("CONTRACT_BOOLEAN")
    if (
        payload["employee_number"] is not None
        and type(payload["employee_number"]) is not str
    ):
        raise ValueError("CONTRACT_NUMBER")
    ids, tags = payload["tag_ids"], payload["new_tags"]
    if type(ids) is not list or type(tags) is not list or len(ids) + len(tags) > 50:
        raise ValueError("CONTRACT_SELECTION")
    for value in ids:
        positive(value)
    if len(set(ids)) != len(ids):
        raise ValueError("CONTRACT_DUPLICATE_ID")
    for tag in tags:
        exact(tag, ("name", "confirmed"))
        if (
            type(tag["name"]) is not str
            or not tag["name"].strip()
            or tag["confirmed"] is not True
        ):
            raise ValueError("CONTRACT_NEW_TAG_CONFIRMATION")
    raw = json.dumps(
        request,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")
    if len(raw) > 256 * 1024:
        raise ValueError("CONTRACT_LIMIT")
    return raw


@dataclass(frozen=True)
class Receipt:
    profile_id: str
    request_id: str
    operation: str
    payload_sha: str
    result_json: str


@dataclass(frozen=True)
class Knowledge:
    native_state: str
    server_outcome: str | None = None
    result_json: str | None = None


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("CONTRACT_DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def receipt_result(raw):
    if type(raw) is not str or len(raw.encode("utf-8")) > 1024 * 1024:
        raise ValueError("CONTRACT_RESULT_LIMIT")

    def invalid_number(_):
        raise ValueError("CONTRACT_NONFINITE_JSON")

    result = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number)
    exact(result, ("outcome", "employee_id", "revision", "normalizer", "snapshot"))
    if result["normalizer"] != NORMALIZER:
        raise ValueError("CONTRACT_NORMALIZER")
    if result["outcome"] == "Committed":
        positive(result["employee_id"])
        positive(result["revision"])
        if type(result["snapshot"]) is not dict:
            raise ValueError("CONTRACT_SNAPSHOT")
        # Full audited snapshot semantics/DB authority are future integration
        # obligations; the pure model never calls this a production proof.
    elif result["outcome"] == "Rejected":
        if any(result[k] is not None for k in ("employee_id", "revision", "snapshot")):
            raise ValueError("CONTRACT_REJECTED_MUTATION")
    else:
        raise ValueError("CONTRACT_OUTCOME")
    return result["outcome"]


def resolve_model(request, receipt, known=Knowledge("Unknown")):
    """No receipt includes timeout/Busy/not-found: retain, never retry/reject.

    Known authoritative evidence is sticky, including first Committed plus
    native terminal-write failure. Conflicts cannot overwrite it. No terminal
    file or durable client proof is created by this test-only model.
    """
    try:
        digest = hashlib.sha256(canonical_request(request)).hexdigest()
        if receipt is None:
            return Knowledge(
                "Blocked" if known.server_outcome else "Unknown",
                known.server_outcome,
                known.result_json,
            )
        if type(receipt) is not Receipt or (
            receipt.profile_id != request["profile_id"]
            or receipt.request_id != request["request_id"]
            or receipt.operation != request["operation"]
            or receipt.payload_sha != digest
        ):
            raise ValueError("CONTRACT_RECEIPT_MISMATCH")
        outcome = receipt_result(receipt.result_json)
        if known.server_outcome and (
            known.server_outcome != outcome or known.result_json != receipt.result_json
        ):
            raise ValueError("CONTRACT_EVIDENCE_CONFLICT")
        return Knowledge("ModelReceiptMatched", outcome, receipt.result_json)
    except (ValueError, TypeError, KeyError, AttributeError):
        return Knowledge("Blocked", known.server_outcome, known.result_json)
