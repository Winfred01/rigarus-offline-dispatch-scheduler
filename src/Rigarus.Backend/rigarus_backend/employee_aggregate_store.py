"""EmployeeSave adapter for a separately verified candidate schema and profile.

No database is opened or upgraded here. The caller owns the connection and must
independently verify its profile and schema before calling. No application route
currently registers this adapter.
"""

import hashlib
import json
import sqlite3
from uuid import UUID

from .employee_foundation import (
    NORMALIZER,
    EmployeeIdentity,
    SkillTag,
    clean_text,
    employee_number,
    positive_id,
    prepare_employee_change,
    skill_name,
)
from .roster import EmployeeDraft

VERSION = "employee-save-proposal-v1"


def _uuid(value):
    if type(value) is not str:
        raise ValueError("Invalid employee request identity.")
    try:
        if str(UUID(value)) != value:
            raise ValueError
    except ValueError as error:
        raise ValueError("Invalid employee request identity.") from error
    return value


def _json(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    )


def _keys(value, expected):
    if type(value) is not dict or set(value) != set(expected):
        raise ValueError("Invalid employee request fields.")


def _request(request, profile_id):
    _keys(request, ("version", "operation", "profile_id", "request_id", "payload"))
    if (
        request["version"] != VERSION
        or request["operation"] != "EmployeeSave"
        or _uuid(request["profile_id"]) != _uuid(profile_id)
    ):
        raise ValueError("Employee request does not match the verified profile.")
    _uuid(request["request_id"])
    p = request["payload"]
    fields = (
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
    if type(p) is not dict or p.get("action") not in ("Create", "Edit"):
        raise ValueError("Invalid employee action.")
    _keys(
        p,
        fields
        + (("employee_id", "expected_revision") if p["action"] == "Edit" else ()),
    )
    clean_text(p["name"], "Employee name", 100)
    EmployeeDraft(
        p["name"],
        p["home_crew_id"],
        p["skill_level"],
        p["foreman_eligible"],
        p["active"],
    )
    if any(type(p[k]) is not bool for k in ("foreman_eligible", "active")):
        raise ValueError("Invalid employee flags.")
    employee_number(p["employee_number"])
    if p["action"] == "Edit" and not all(
        positive_id(p[k]) for k in ("employee_id", "expected_revision")
    ):
        raise ValueError("Invalid employee revision.")
    ids, tags = p["tag_ids"], p["new_tags"]
    if (
        type(ids) is not list
        or type(tags) is not list
        or len(ids) + len(tags) > 50
        or any(not positive_id(i) for i in ids)
        or len(set(ids)) != len(ids)
    ):
        raise ValueError("Invalid employee skill selection.")
    for tag in tags:
        _keys(tag, ("name", "confirmed"))
        if tag["confirmed"] is not True:
            raise ValueError("Confirm each new skill.")
        skill_name(tag["name"])
    raw = _json(request)
    if len(raw.encode("ascii")) > 256 * 1024:
        raise ValueError("Employee request exceeds the supported size.")
    # Detach from the caller's mutable objects before starting the transaction.
    return json.loads(raw), raw, hashlib.sha256(raw.encode("ascii")).hexdigest()


def _connection(db):
    if not isinstance(db, sqlite3.Connection) or db.in_transaction:
        raise ValueError("An idle, verified employee connection is required.")
    if db.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
        raise ValueError("Employee storage requires foreign keys.")


def _validate_snapshot(snapshot):
    _keys(
        snapshot,
        (
            "name",
            "home_crew_id",
            "skill_level",
            "foreman_eligible",
            "active",
            "driver_status",
            "employee_number",
            "skills",
        ),
    )
    if type(snapshot["name"]) is not str or any(
        type(snapshot[k]) is not bool for k in ("foreman_eligible", "active")
    ):
        raise ValueError("Invalid employee snapshot flags.")
    draft = EmployeeDraft(
        snapshot["name"],
        snapshot["home_crew_id"],
        snapshot["skill_level"],
        snapshot["foreman_eligible"],
        snapshot["active"],
    )
    clean_text(snapshot["name"], "Employee name", 100)
    if (
        draft.name != snapshot["name"]
        or snapshot["driver_status"] != "Unverified"
        or employee_number(snapshot["employee_number"])[0]
        != snapshot["employee_number"]
        or type(snapshot["skills"]) is not list
        or len(snapshot["skills"]) > 50
    ):
        raise ValueError("Invalid employee snapshot.")
    previous_id = 0
    keys = set()
    for tag in snapshot["skills"]:
        _keys(tag, ("id", "name", "key"))
        if (
            not positive_id(tag["id"])
            or tag["id"] <= previous_id
            or skill_name(tag["name"]) != (tag["name"], tag["key"])
            or tag["key"] in keys
        ):
            raise ValueError("Invalid employee snapshot skills.")
        previous_id = tag["id"]
        keys.add(tag["key"])


def _matches_request(snapshot, payload):
    if (
        snapshot["name"] != payload["name"].strip()
        or snapshot["home_crew_id"] != payload["home_crew_id"]
        or snapshot["skill_level"] != payload["skill_level"]
        or snapshot["foreman_eligible"] != payload["foreman_eligible"]
        or snapshot["active"] != payload["active"]
        or snapshot["employee_number"] != employee_number(payload["employee_number"])[0]
    ):
        return False
    by_key = {tag["key"]: tag["id"] for tag in snapshot["skills"]}
    expected = set(payload["tag_ids"])
    for tag in payload["new_tags"]:
        key = skill_name(tag["name"])[1]
        if key not in by_key:
            return False
        expected.add(by_key[key])
    return expected == {tag["id"] for tag in snapshot["skills"]}


def _receipt(db, request, raw, digest):
    row = db.execute(
        "SELECT ProfileId, Operation, DtoVersion, PayloadJson, PayloadSha, ResultJson, Outcome "
        "FROM EmployeeSaveReceipts WHERE RequestId = ?",
        (request["request_id"],),
    ).fetchone()
    if row is None:
        return None
    if (
        tuple(row[:5]) != (request["profile_id"], "EmployeeSave", VERSION, raw, digest)
        or row[6] != "Committed"
    ):
        raise ValueError("Employee request identity conflicts with its receipt.")
    try:
        if type(row[5]) is not str or len(row[5].encode("ascii")) > 1024 * 1024:
            raise ValueError
        result = json.loads(row[5])
        _keys(result, ("outcome", "employee_id", "revision", "normalizer", "snapshot"))
        if (
            result["outcome"] != "Committed"
            or result["normalizer"] != NORMALIZER
            or not positive_id(result["employee_id"])
            or not positive_id(result["revision"])
            or type(result["snapshot"]) is not dict
            or _json(result) != row[5]
        ):
            raise ValueError
        _validate_snapshot(result["snapshot"])
        payload = request["payload"]
        if not _matches_request(result["snapshot"], payload):
            raise ValueError
        if payload["action"] == "Create":
            if result["revision"] != 1:
                raise ValueError
        elif (
            result["employee_id"] != payload["employee_id"]
            or result["revision"] != payload["expected_revision"] + 1
        ):
            raise ValueError
        audit = db.execute(
            "SELECT AfterJson, NormalizerVersion FROM EmployeeAudit "
            "WHERE EmployeeId = ? AND Revision = ? AND RequestId = ?",
            (result["employee_id"], result["revision"], request["request_id"]),
        ).fetchone()
        if audit is None or tuple(audit) != (_json(result["snapshot"]), NORMALIZER):
            raise ValueError
    except (ValueError, TypeError, KeyError, UnicodeError) as error:
        raise ValueError("Employee receipt evidence needs review.") from error
    return result


def resolve_save(db, verified_profile_id, request):
    """Read the original receipt. Absence means unknown, never rejection."""
    request, raw, digest = _request(request, verified_profile_id)
    _connection(db)
    db.execute("BEGIN")
    try:
        return _receipt(db, request, raw, digest)
    finally:
        db.rollback()


def _catalogue(db):
    tags = []
    for tag_id, name, key, revision, active, normalizer in db.execute(
        "SELECT Id, Name, NameKey, Revision, Active, NormalizerVersion FROM SkillTags ORDER BY Id"
    ):
        if (
            not positive_id(tag_id)
            or not positive_id(revision)
            or active not in (0, 1)
            or normalizer != NORMALIZER
            or skill_name(name) != (name, key)
        ):
            raise ValueError("The skill catalogue needs review.")
        tags.append(SkillTag(tag_id, name, bool(active)))
    return tuple(tags)


def _identities(db):
    identities = []
    for employee_id, active, number, key, revision, normalizer in db.execute(
        "SELECT e.Id, e.Active, p.Number, p.NumberKey, p.Revision, p.NormalizerVersion "
        "FROM Employees e LEFT JOIN EmployeeProfiles p ON p.EmployeeId = e.Id ORDER BY e.Id"
    ):
        if (
            not positive_id(employee_id)
            or not positive_id(revision)
            or active not in (0, 1)
            or normalizer != NORMALIZER
            or employee_number(number) != (number, key)
        ):
            raise ValueError("The employee profiles need review.")
        identities.append(EmployeeIdentity(employee_id, revision, number, bool(active)))
    return tuple(identities)


def _snapshot(db, employee_id):
    row = db.execute(
        "SELECT e.Name, e.HomeCrewId, e.SkillLevel, e.ForemanEligible, e.Active, "
        "e.DriverStatus, p.Number FROM Employees e JOIN EmployeeProfiles p "
        "ON p.EmployeeId = e.Id WHERE e.Id = ?",
        (employee_id,),
    ).fetchone()
    if row is None or row[3] not in (0, 1) or row[4] not in (0, 1):
        raise ValueError("The employee profile needs review.")
    skills = [
        {"id": tag_id, "name": name, "key": key}
        for tag_id, name, key in db.execute(
            "SELECT t.Id, t.Name, t.NameKey FROM EmployeeSkills s "
            "JOIN SkillTags t ON t.Id = s.SkillTagId WHERE s.EmployeeId = ? ORDER BY t.Id",
            (employee_id,),
        )
    ]
    snapshot = {
        "name": row[0],
        "home_crew_id": row[1],
        "skill_level": row[2],
        "foreman_eligible": bool(row[3]),
        "active": bool(row[4]),
        "driver_status": row[5],
        "employee_number": row[6],
        "skills": skills,
    }
    _validate_snapshot(snapshot)
    return snapshot


def read_employee(db, verified_profile_id, employee_id):
    """Read the current aggregate, separately from any historical save receipt."""
    _uuid(verified_profile_id)
    if not positive_id(employee_id):
        raise ValueError("Invalid employee identity.")
    _connection(db)
    db.execute("BEGIN")
    try:
        row = db.execute(
            "SELECT Number, NumberKey, Revision, NormalizerVersion FROM EmployeeProfiles WHERE EmployeeId = ?",
            (employee_id,),
        ).fetchone()
        if (
            row is None
            or employee_number(row[0]) != (row[0], row[1])
            or not positive_id(row[2])
            or row[3] != NORMALIZER
        ):
            raise ValueError("The employee profile needs review.")
        return {
            "employee_id": employee_id,
            "revision": row[2],
            "normalizer": NORMALIZER,
            "snapshot": _snapshot(db, employee_id),
        }
    finally:
        db.rollback()


def save_employee(db, verified_profile_id, request):
    """Commit one aggregate or replay its exact original receipt under one lock."""
    return _save_employee(db, verified_profile_id, request, guard_check=None)


def _save_employee(db, verified_profile_id, request, *, guard_check):
    request, raw, digest = _request(request, verified_profile_id)
    _connection(db)
    db.execute("BEGIN IMMEDIATE")
    try:
        if guard_check is not None:
            guard_check(db)
        previous = _receipt(db, request, raw, digest)
        if previous is not None:
            db.commit()
            return previous
        p = request["payload"]
        tags = _catalogue(db)
        identities = _identities(db)
        crews = tuple(row[0] for row in db.execute("SELECT Id FROM Crews ORDER BY Id"))
        draft = EmployeeDraft(
            p["name"],
            p["home_crew_id"],
            p["skill_level"],
            p["foreman_eligible"],
            p["active"],
        )
        plan = prepare_employee_change(
            draft,
            p["employee_number"],
            tuple(p["tag_ids"]),
            tuple(tag["name"] for tag in p["new_tags"]),
            tags,
            crews,
            identities,
            employee_id=p.get("employee_id"),
            expected_revision=p.get("expected_revision"),
        )
        before = (
            _snapshot(db, plan.employee_id) if plan.employee_id is not None else None
        )
        values = (
            draft.name,
            draft.home_crew_id,
            draft.skill_level,
            draft.foreman_eligible,
            draft.active,
        )
        if plan.employee_id is None:
            employee_id = db.execute(
                "INSERT INTO Employees (Name, HomeCrewId, SkillLevel, ForemanEligible, Active) VALUES (?, ?, ?, ?, ?)",
                values,
            ).lastrowid
            if not positive_id(employee_id):
                raise ValueError("The employee identity exceeds the supported range.")
            revision = 1
            db.execute(
                "INSERT INTO EmployeeProfiles (EmployeeId, Number, NumberKey, Revision, NormalizerVersion) VALUES (?, ?, ?, ?, ?)",
                (employee_id, plan.number, plan.number_key, revision, NORMALIZER),
            )
        else:
            employee_id = plan.employee_id
            revision = plan.expected_revision + 1
            if not positive_id(revision):
                raise ValueError("The employee revision exceeds the supported range.")
            changed = db.execute(
                "UPDATE EmployeeProfiles SET Number = ?, NumberKey = ?, Revision = ? WHERE EmployeeId = ? AND Revision = ?",
                (
                    plan.number,
                    plan.number_key,
                    revision,
                    employee_id,
                    plan.expected_revision,
                ),
            )
            if changed.rowcount != 1:
                raise ValueError("This employee changed. Reload it.")
            db.execute(
                "UPDATE Employees SET Name = ?, HomeCrewId = ?, SkillLevel = ?, ForemanEligible = ?, Active = ? WHERE Id = ?",
                (*values, employee_id),
            )
        skill_ids = list(plan.tag_ids)
        for name, key in plan.new_tags:
            tag_id = db.execute(
                "INSERT INTO SkillTags (Name, NameKey, Revision, Active, NormalizerVersion) VALUES (?, ?, 1, 1, ?)",
                (name, key, NORMALIZER),
            ).lastrowid
            if not positive_id(tag_id):
                raise ValueError("The skill identity exceeds the supported range.")
            tag_snapshot = {"id": tag_id, "name": name, "key": key, "active": True}
            db.execute(
                "INSERT INTO SkillTagAudit (SkillTagId, Revision, RequestId, EventKind, BeforeJson, AfterJson, NormalizerVersion) "
                "VALUES (?, 1, ?, 'Created', NULL, ?, ?)",
                (tag_id, request["request_id"], _json(tag_snapshot), NORMALIZER),
            )
            skill_ids.append(tag_id)
        db.execute("DELETE FROM EmployeeSkills WHERE EmployeeId = ?", (employee_id,))
        db.executemany(
            "INSERT INTO EmployeeSkills (EmployeeId, SkillTagId) VALUES (?, ?)",
            ((employee_id, tag_id) for tag_id in skill_ids),
        )
        after = _snapshot(db, employee_id)
        db.execute(
            "INSERT INTO EmployeeAudit (EmployeeId, Revision, RequestId, EventKind, BeforeJson, AfterJson, NormalizerVersion) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                employee_id,
                revision,
                request["request_id"],
                p["action"],
                None if before is None else _json(before),
                _json(after),
                NORMALIZER,
            ),
        )
        result = {
            "outcome": "Committed",
            "employee_id": employee_id,
            "revision": revision,
            "normalizer": NORMALIZER,
            "snapshot": after,
        }
        result_json = _json(result)
        if len(result_json.encode("ascii")) > 1024 * 1024:
            raise ValueError("Employee result exceeds the supported size.")
        db.execute(
            "INSERT INTO EmployeeSaveReceipts (RequestId, ProfileId, Operation, DtoVersion, PayloadJson, PayloadSha, ResultJson, Outcome) "
            "VALUES (?, ?, 'EmployeeSave', ?, ?, ?, ?, 'Committed')",
            (
                request["request_id"],
                request["profile_id"],
                VERSION,
                raw,
                digest,
                result_json,
            ),
        )
        db.commit()
        return result
    except BaseException:
        if db.in_transaction:
            db.rollback()
        raise
