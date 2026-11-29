"""Bounded authenticated desktop projections. No writer or raw snapshot export."""

import json
import hashlib
import sqlite3
from collections import OrderedDict
from contextlib import closing
from dataclasses import asdict
from threading import Lock
from time import monotonic
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Request as HttpRequest
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    ValidationError,
    field_validator,
)

from . import storage
from .assignment_api import SafeId
from .day_drafts import ConfirmedRemainingDays
from .day_personnel_validation import ProposedDayMembers
from .day_rig_proposal import ProposedDayRig
from .recommendation_adapter import (
    SnapshotContextError,
    SnapshotNotFound,
    SnapshotReadError,
    _read_schema,
)
from .replanning import CONTRACT, Dependency, Limits, Locks, Replacement
from .replanning_snapshot import (
    CrewChoice,
    NodeInput,
    ReplanningQuery,
    build_replanning_snapshot,
    check_replanning_freshness,
    replan_from_snapshot,
)

FORMAT = "rigarus-chain-desktop-v2"
INPUT_LIMIT = 2_000_000
OUTPUT_LIMIT = 4_000_000
CACHE_SECONDS = 300
CACHE_COUNT = 2


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Effort(Strict):
    days: SafeId
    confirmed_by_operator: StrictBool

    @field_validator("confirmed_by_operator")
    @classmethod
    def confirmation(cls, value):
        if value is not True:
            raise ValueError("Explicit confirmation required.")
        return value


class Members(Strict):
    local_date: str = Field(min_length=10, max_length=10)
    employee_ids: list[SafeId] | None = Field(max_length=1000)


class Rig(Strict):
    local_date: str = Field(min_length=10, max_length=10)
    actual_rig_id: SafeId | None
    operational_confirmed: bool
    reference: str = Field(min_length=1, max_length=200)
    original_rig_id: SafeId | None = None


class Choice(Strict):
    crew_id: SafeId
    members: list[Members] = Field(max_length=366)
    rigs: list[Rig] = Field(max_length=366)


class LockInput(Strict):
    confirmed: bool
    start_date: str | None = Field(min_length=10, max_length=10)
    crew_id: SafeId | None
    full_assignment: bool


class Node(Strict):
    work_item_id: SafeId
    expected_project_id: SafeId
    original_crew_id: SafeId
    remaining: Effort | None
    earliest_start_date: str = Field(min_length=10, max_length=10)
    choices: list[Choice] = Field(min_length=1, max_length=3)
    locks: LockInput | None
    previous_remaining: Effort | None = None


class Edge(Strict):
    predecessor: SafeId
    successor: SafeId
    kind: Literal["FinishToStart"]
    lag: int = Field(ge=0, le=366)
    lag_unit: Literal["CalendarDaysAfterFinish"]


class Scope(Strict):
    record_kind: Literal["FullDayDraft"]
    record_id: SafeId
    expected_revision: SafeId


class Budget(Strict):
    work_units: int = Field(default=2_000_000, ge=1, le=2_000_000)
    expansions: int = Field(default=96, ge=1, le=96)


class Review(Strict):
    contract: Literal["rigarus-synthetic-fs-calendar-days-v1"]
    expected_database_identity: str
    start_date: str = Field(min_length=10, max_length=10)
    end_date: str = Field(min_length=10, max_length=10)
    nodes: list[Node] = Field(min_length=1, max_length=64)
    edges: list[Edge] = Field(max_length=256)
    changed_work_item_ids: list[SafeId] = Field(min_length=1, max_length=64)
    traversal_order: list[SafeId] = Field(min_length=1, max_length=64)
    dependency_coverage_complete: bool
    replacements: list[Scope] = Field(max_length=512)
    order: Literal["EarliestFinish", "EarliestStart"] = "EarliestFinish"
    max_options: int = Field(default=3, ge=1, le=3)
    limits: Budget = Field(default_factory=Budget)

    @field_validator("expected_database_identity")
    @classmethod
    def identity(cls, value):
        if str(UUID(value)) != value:
            raise ValueError("Canonical UUID required.")
        return value

    def query(self):
        def effort(v):
            return (
                ConfirmedRemainingDays(v.days, v.confirmed_by_operator) if v else None
            )

        return ReplanningQuery(
            CONTRACT,
            self.expected_database_identity,
            self.start_date,
            self.end_date,
            tuple(
                NodeInput(
                    n.work_item_id,
                    n.expected_project_id,
                    n.original_crew_id,
                    effort(n.remaining),
                    n.earliest_start_date,
                    tuple(
                        CrewChoice(
                            c.crew_id,
                            tuple(
                                ProposedDayMembers(
                                    m.local_date,
                                    tuple(m.employee_ids)
                                    if m.employee_ids is not None
                                    else None,
                                )
                                for m in c.members
                            ),
                            tuple(ProposedDayRig(**r.model_dump()) for r in c.rigs),
                        )
                        for c in n.choices
                    ),
                    Locks(**n.locks.model_dump()) if n.locks else None,
                    effort(n.previous_remaining),
                )
                for n in self.nodes
            ),
            tuple(Dependency(**e.model_dump()) for e in self.edges),
            tuple(self.changed_work_item_ids),
            tuple(self.traversal_order),
            self.dependency_coverage_complete,
            tuple(Replacement(**r.model_dump()) for r in self.replacements),
            self.order,
            self.max_options,
            Limits(**self.limits.model_dump()),
        )


class Freshness(Strict):
    review_id: str
    query: Review
    input_fingerprint: str = Field(pattern=r"^[a-f0-9]{64}$")

    _id = field_validator("review_id")(Review.identity.__func__)


def flags():
    return dict(
        format=FORMAT, validation_status="Pending", applyable=False, publishable=False
    )


def wire_hash(value):
    return hashlib.sha256(
        json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode()
    ).hexdigest()


def sealed(value, original):
    value = value | dict(request_fingerprint=wire_hash(original))
    return value | dict(response_fingerprint=wire_hash(value))


def arrangement(a):
    # Deliberate projection, not a serialization of private validator sources.
    return dict(
        **asdict(a.visit),
        notes=a.notes,
        rig=asdict(a.rig) | {"visit": None} if a.rig else None,
    )


def projection(snapshot, result, review_id):
    nodes = {n.work_item_id: n for n in snapshot.query.nodes}
    return dict(
        **flags(),
        review_id=review_id,
        database_identity=snapshot.database_identity,
        input_fingerprint=snapshot.input_fingerprint,
        proposal_fingerprint=result.proposal_fingerprint,
        freshness="Not checked",
        status=result.status,
        order=snapshot.query.order,
        policy_status=result.policy_status,
        coverage_complete=result.coverage_complete,
        calculation_complete=result.calculation_complete,
        omitted_by_limit=result.omitted_by_limit,
        work_units=result.work_units,
        affected_work_item_ids=result.affected_work_item_ids,
        explicit_edges=[asdict(e) for e in result.explicit_edges],
        work_info=[asdict(w) for w in snapshot.work_info],
        locks=[
            dict(work_item_id=i, observation=asdict(n.locks) if n.locks else None)
            for i, n in sorted(nodes.items())
        ],
        saved_scope=[arrangement(a) for a in snapshot.request.saved],
        protected_assignments=[arrangement(a) for a in result.protected_assignments],
        protected_rig_claims=[asdict(r) for r in result.protected_rig_claims],
        diagnostics=[asdict(d) for d in result.diagnostics],
        options=[
            dict(
                option_id=o.option_id,
                start_date=o.start_date,
                finish_date=o.finish_date,
                proposal_fingerprint=o.proposal_fingerprint,
                validation_status=o.validation_status,
                applyable=o.applyable,
                publishable=o.publishable,
                plans=[
                    dict(
                        work_item_id=p.work_item_id,
                        project_id=p.project_id,
                        original_crew_id=p.original_crew_id,
                        proposed_crew_id=p.proposed_crew_id,
                        confirmed_remaining_days=p.confirmed_remaining_days,
                        previous_confirmed_remaining_days=p.previous_confirmed_remaining_days,
                        before=[arrangement(a) for a in p.before],
                        proposed=[arrangement(a) for a in p.proposed],
                        start_date=p.start_date,
                        finish_date=p.finish_date,
                        dependency_reasons=p.dependency_reasons,
                        skipped_dates=[asdict(s) for s in p.skipped_dates],
                        checks=[
                            dict(local_date=d, checks=[asdict(c) for c in checks])
                            for d, checks in p.checks
                        ],
                    )
                    for p in o.plans
                ],
            )
            for o in result.options
        ],
    )


def replanning_router(path):
    router = APIRouter(prefix="/chain-preview")
    retained = OrderedDict()
    guard = Lock()

    async def parse(request, model):
        body = bytearray()
        async for part in request.stream():
            if len(body) + len(part) > INPUT_LIMIT:
                raise HTTPException(413, "CHAIN_INPUT_LIMIT")
            body.extend(part)
        try:
            return model.model_validate_json(bytes(body)), json.loads(body)
        except ValidationError as error:
            fields = [
                ".".join(str(p) for p in e["loc"])[:160]
                for e in error.errors(include_input=False)[:12]
            ]
            raise HTTPException(
                422, dict(code="CHAIN_REVIEW_INVALID", fields=fields)
            ) from None
        except ValueError:
            raise HTTPException(
                422, "Check the explicit synthetic review contract."
            ) from None

    def execute(fn):
        if not guard.acquire(blocking=False):
            raise HTTPException(409, "CHAIN_REVIEW_BUSY")
        try:
            for key, (expires, _) in list(retained.items()):
                if expires < monotonic():
                    del retained[key]
            return fn()
        except (SnapshotContextError, SnapshotNotFound) as error:
            reason = str(error)
            allowed = {
                "DATABASE_IDENTITY_CHANGED",
                "SOURCE_WORK_ITEM_MISSING",
                "TARGET_FULL_DAY_SCOPE_OUTSIDE_HORIZON",
                "OUTSIDE_HORIZON_RIG_CLAIM_UNSUPPORTED",
            }
            raise HTTPException(
                409, reason if reason in allowed else "SOURCE_CONTEXT_CHANGED"
            ) from None
        except (
            SnapshotReadError,
            sqlite3.Error,
            storage.UnsupportedDatabaseError,
            OSError,
        ):
            raise HTTPException(
                503, "SOURCE_ERROR — no Current or safe preview certified."
            ) from None
        except (ValueError, TypeError, OverflowError):
            raise HTTPException(
                422, "Check IDs, dates, exact scope and explicit review inputs."
            ) from None
        finally:
            guard.release()

    @router.get("/context")
    def context():
        def read():
            with closing(storage.connect(path, read_only=True)) as c:
                c.execute("BEGIN")
                _read_schema(c)
                identity = c.execute(
                    "SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1"
                ).fetchone()[0]
                if str(UUID(identity)) != identity:
                    raise SnapshotReadError("INVALID_IDENTITY")
            return dict(**flags(), database_identity=identity)

        return execute(read)

    @router.post("/preview")
    async def preview(request: HttpRequest):
        review, original = await parse(request, Review)

        def read():
            snapshot = build_replanning_snapshot(path, review.query())
            result = replan_from_snapshot(snapshot)
            key = str(uuid4())
            value = sealed(projection(snapshot, result, key), original)
            if (
                len(json.dumps(value, ensure_ascii=False, allow_nan=False).encode())
                > OUTPUT_LIMIT
            ):
                raise HTTPException(413, "CHAIN_RESPONSE_LIMIT — narrow the scope.")
            retained[key] = (monotonic() + CACHE_SECONDS, snapshot)
            while len(retained) > CACHE_COUNT:
                retained.popitem(last=False)
            return value

        # Keep heavy SQLite/compute work off the ASGI event loop.
        from starlette.concurrency import run_in_threadpool

        return await run_in_threadpool(lambda: execute(read))

    @router.post("/freshness")
    async def freshness(request: HttpRequest):
        body, original = await parse(request, Freshness)

        def read():
            item = retained.get(body.review_id)
            if item is None:
                return sealed(
                    dict(
                        **flags(),
                        review_id=body.review_id,
                        input_fingerprint=body.input_fingerprint,
                        status="Stale",
                        reason="REVIEW_EXPIRED_RECOMPUTE",
                    ),
                    original,
                )
            snapshot = item[1]
            if body.input_fingerprint != snapshot.input_fingerprint:
                raise HTTPException(409, "REVIEW_IDENTITY_MISMATCH")
            result = check_replanning_freshness(
                path, snapshot, query=body.query.query()
            )
            return sealed(
                dict(
                    **flags(),
                    review_id=body.review_id,
                    input_fingerprint=body.input_fingerprint,
                    status=result.status,
                    reason=result.reason,
                ),
                original,
            )

        from starlette.concurrency import run_in_threadpool

        return await run_in_threadpool(lambda: execute(read))

    return router
