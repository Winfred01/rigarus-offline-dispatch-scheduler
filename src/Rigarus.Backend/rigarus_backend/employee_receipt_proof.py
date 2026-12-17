"""Unregistered EmployeeSave receipt proof and reconciliation candidate.

The caller must independently verify the database/profile and authenticate the
proof producer. Hashes bind content; they do not authenticate a sender. This
module has no dispatch, filesystem, migration, or cleanup capability.
"""

import hashlib
import json
from dataclasses import dataclass, field
from typing import Literal

from . import employee_aggregate_store as store
from .employee_foundation import NORMALIZER, positive_id

FORMAT = "employee-save-receipt-proof-candidate-v1"
PROOF_LIMIT = 1024 * 1024
_FIELDS = (
    "format",
    "operation",
    "profile_id",
    "request_id",
    "canonical_request",
    "payload_sha256",
    "result",
    "result_sha256",
)


def _encoded(value):
    return store._json(value).encode("ascii")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("INVALID_EMPLOYEE_PROOF")
        obj[key] = value
    return obj


def _invalid_number(_):
    raise ValueError("INVALID_EMPLOYEE_PROOF")


def verify_proof(profile_id, request, raw):
    """Check consistency with the original request; does not authenticate raw."""
    original, canonical, digest = store._request(request, profile_id)
    if type(raw) is not bytes or not 0 < len(raw) <= PROOF_LIMIT:
        raise ValueError("INVALID_EMPLOYEE_PROOF")
    try:
        value = json.loads(
            raw.decode("ascii", "strict"),
            object_pairs_hook=_unique,
            parse_constant=_invalid_number,
        )
        store._keys(value, _FIELDS)
        result = value["result"]
        store._keys(
            result, ("outcome", "employee_id", "revision", "normalizer", "snapshot")
        )
        if (
            _encoded(value) != raw
            or value["format"] != FORMAT
            or value["operation"] != "EmployeeSave"
            or value["profile_id"] != original["profile_id"]
            or value["request_id"] != original["request_id"]
            or value["canonical_request"] != canonical
            or value["payload_sha256"] != digest
            or value["result_sha256"] != _sha(_encoded(result))
            or result["outcome"] != "Committed"
            or result["normalizer"] != NORMALIZER
            or not positive_id(result["employee_id"])
            or not positive_id(result["revision"])
        ):
            raise ValueError
        store._validate_snapshot(result["snapshot"])
        payload = original["payload"]
        if not store._matches_request(result["snapshot"], payload):
            raise ValueError
        if payload["action"] == "Create":
            if result["revision"] != 1:
                raise ValueError
        elif (
            result["employee_id"] != payload["employee_id"]
            or result["revision"] != payload["expected_revision"] + 1
        ):
            raise ValueError
        return result
    except (ValueError, TypeError, KeyError, UnicodeError, RecursionError) as error:
        raise ValueError("INVALID_EMPLOYEE_PROOF") from error


def read_proof(db, verified_profile_id, request):
    """Read the original immutable receipt. Missing evidence stays unknown."""
    original, canonical, digest = store._request(request, verified_profile_id)
    result = store.resolve_save(db, verified_profile_id, original)
    if result is None:
        return None
    raw = _encoded(
        dict(
            format=FORMAT,
            operation="EmployeeSave",
            profile_id=verified_profile_id,
            request_id=original["request_id"],
            canonical_request=canonical,
            payload_sha256=digest,
            result=result,
            result_sha256=_sha(_encoded(result)),
        )
    )
    verify_proof(verified_profile_id, original, raw)
    return raw


@dataclass(frozen=True)
class Observation:
    state: Literal["Unknown", "Committed", "Blocked"]
    proof: bytes | None = field(default=None, repr=False)


def reconcile(profile_id, request, previous, incoming):
    """Model observations only. Incoming must come from an authenticated reader.

    A missing fresh proof retains the historical first proof without claiming
    fresh confirmation. A conflict is sticky. No transition dispatches or
    deletes anything. The caller must retain original evidence separately.
    """
    store._request(request, profile_id)
    retained = None
    if previous is not None:
        if type(previous) is not Observation:
            return Observation("Blocked")
        if type(previous.proof) is bytes and len(previous.proof) <= PROOF_LIMIT:
            retained = previous.proof
        if previous.state not in ("Unknown", "Committed", "Blocked"):
            return Observation("Blocked", retained)
        if retained is not None:
            try:
                verify_proof(profile_id, request, retained)
            except ValueError:
                return Observation("Blocked", retained)
        elif previous.proof is not None or previous.state == "Committed":
            return Observation("Blocked")
        if previous.state == "Blocked":
            return Observation("Blocked", retained)
    if incoming is None:
        return Observation("Unknown", retained)
    try:
        verify_proof(profile_id, request, incoming)
    except ValueError:
        return Observation("Blocked", retained)
    if retained is not None and retained != incoming:
        return Observation("Blocked", retained)
    return Observation("Committed", incoming)
