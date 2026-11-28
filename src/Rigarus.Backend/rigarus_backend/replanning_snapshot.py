"""Coherent query-only chain inputs. Supplied dependencies are not stored policy."""

import json
import os
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass, field
from pathlib import Path
from time import monotonic
from uuid import UUID

from . import storage
from .assignments import local_date
from .availability import range_dates
from .daily_calendar_store import DailyNotFound, DailySourceError
from .daily_capability_validation import (
    snapshot_capability_inputs,
    DailyCapabilitySources,
)
from .daily_driver_validation import day_driver_workers
from .daily_rig_validation import snapshot_rig_inputs
from .daily_weekend_store import snapshot_consent_facts
from .day_drafts import ConfirmedRemainingDays, positive_id
from .day_personnel_validation import ProposedDayMembers
from .day_recommendation_adapter import (
    DayRecommendationQuery,
    ReadBudget,
    _read_day_sources,
    canonical,
    day_staffed_visits,
)
from .day_rig_proposal import ProposedDayRig
from .recommendation_adapter import (
    SnapshotContextError,
    SnapshotFreshness,
    SnapshotNotFound,
    SnapshotReadError,
    _digest,
    _read_schema,
)
from .recommendation_comparison import validate_comparison_settings
from .replanning import (
    CONTRACT,
    MAX_EDGES,
    MAX_EVIDENCE,
    MAX_NODES,
    MAX_SAVED,
    Arrangement,
    CrewPlan,
    Dependency,
    Limits,
    Locks,
    Node,
    Replacement,
    Request,
    Resources,
    replan,
)

FORMAT = "rigarus-replanning-snapshot-v1"
READ_SECONDS = 30
MAX_SOURCE_BYTES = 8_000_000


def _records(rows, cls, maximum):
    if (
        type(rows) is not tuple
        or len(rows) > maximum
        or any(type(x) is not cls for x in rows)
    ):
        raise ValueError("Supply bounded immutable typed chain inputs.")


@dataclass(frozen=True)
class CrewChoice:
    crew_id: int
    members: tuple[ProposedDayMembers, ...]
    rigs: tuple[ProposedDayRig, ...]

    def __post_init__(self):
        positive_id(self.crew_id)
        for rows, cls in (
            (self.members, ProposedDayMembers),
            (self.rigs, ProposedDayRig),
        ):
            _records(rows, cls, 366)
            if len({x.local_date for x in rows}) != len(rows):
                raise ValueError("Resolve duplicate per-date resource choices.")
        for name in ("members", "rigs"):
            object.__setattr__(
                self,
                name,
                tuple(sorted(getattr(self, name), key=lambda x: x.local_date)),
            )


@dataclass(frozen=True)
class NodeInput:
    work_item_id: int
    expected_project_id: int
    original_crew_id: int
    remaining: ConfirmedRemainingDays | None
    earliest_start_date: str
    choices: tuple[CrewChoice, ...]
    locks: Locks | None
    previous_remaining: ConfirmedRemainingDays | None = None

    def __post_init__(self):
        for identity in (
            self.work_item_id,
            self.expected_project_id,
            self.original_crew_id,
        ):
            positive_id(identity)
        local_date(self.earliest_start_date)
        _records(self.choices, CrewChoice, 3)
        if not self.choices or len({c.crew_id for c in self.choices}) != len(
            self.choices
        ):
            raise ValueError("Supply distinct explicit Crew choices.")
        if any(
            x is not None and type(x) is not ConfirmedRemainingDays
            for x in (self.remaining, self.previous_remaining)
        ):
            raise ValueError("No estimate or saved-row fallback for confirmed effort.")
        if self.locks is not None and type(self.locks) is not Locks:
            raise ValueError("Supply explicit typed locks or Unknown.")
        object.__setattr__(
            self, "choices", tuple(sorted(self.choices, key=lambda x: x.crew_id))
        )


@dataclass(frozen=True)
class ReplanningQuery:
    contract: str
    expected_database_identity: str
    start_date: str
    end_date: str
    nodes: tuple[NodeInput, ...]
    edges: tuple[Dependency, ...]
    changed_work_item_ids: tuple[int, ...]
    traversal_order: tuple[int, ...]
    dependency_coverage_complete: bool
    replacements: tuple[Replacement, ...]
    order: str = "EarliestFinish"
    max_options: int = 3
    limits: Limits = Limits()

    def __post_init__(self):
        if self.contract != CONTRACT:
            raise ValueError("Explicit synthetic FS/calendar-day contract required.")
        if (
            type(self.expected_database_identity) is not str
            or str(UUID(self.expected_database_identity))
            != self.expected_database_identity
        ):
            raise ValueError("Supply the expected canonical database UUID.")
        range_dates(self.start_date, self.end_date)
        _records(self.nodes, NodeInput, MAX_NODES)
        _records(self.edges, Dependency, MAX_EDGES)
        _records(self.replacements, Replacement, MAX_SAVED)
        units = sum(
            len(c.members)
            + len(c.rigs)
            + sum(len(m.employee_ids or ()) for m in c.members)
            for n in self.nodes
            for c in n.choices
        )
        if units > MAX_EVIDENCE:
            raise ValueError("REVIEW_INPUT_LIMIT")
        identities = {n.work_item_id for n in self.nodes}
        if not identities or len(identities) != len(self.nodes):
            raise ValueError("Supply distinct WorkItem nodes.")
        for ids in (self.changed_work_item_ids, self.traversal_order):
            if type(ids) is not tuple or not 1 <= len(ids) <= MAX_NODES:
                raise ValueError("Supply explicit bounded node order/scope.")
            for identity in ids:
                positive_id(identity)
            if len(set(ids)) != len(ids) or not set(ids) <= identities:
                raise ValueError("Resolve duplicate or missing node identity.")
        if set(self.traversal_order) != identities:
            raise ValueError("Traversal must cover the supplied nodes exactly.")
        if (
            type(self.dependency_coverage_complete) is not bool
            or type(self.limits) is not Limits
        ):
            raise ValueError("Declare coverage and bounded computation explicitly.")
        for node in self.nodes:
            if not self.start_date <= node.earliest_start_date <= self.end_date:
                raise ValueError("Node earliest date is outside the read horizon.")
            for choice in node.choices:
                if any(
                    not self.start_date <= x.local_date <= self.end_date
                    for x in (*choice.members, *choice.rigs)
                ):
                    raise ValueError("Proposed resources are outside the read horizon.")
        validate_comparison_settings(max_options=self.max_options, order=self.order)
        for name in ("nodes", "edges", "replacements"):
            object.__setattr__(
                self,
                name,
                tuple(sorted(getattr(self, name), key=lambda x: canonical(asdict(x)))),
            )
        object.__setattr__(
            self, "changed_work_item_ids", tuple(sorted(self.changed_work_item_ids))
        )


@dataclass(frozen=True)
class WorkInfo:
    work_item_id: int
    project_id: int
    work_type: str
    required_crew_count: int
    estimated_half_days: int
    job_number: str
    site_id: str
    site_name: str


@dataclass(frozen=True)
class ReplanningSnapshot:
    database_identity: str
    source_scope: str
    migrations: tuple[str, ...]
    query: ReplanningQuery
    node_observations: tuple[tuple[int, str], ...]
    work_info: tuple[WorkInfo, ...]
    target_index: tuple[tuple, ...]
    request: Request
    input_fingerprint: str = field(default="", init=False)
    dependency_source: str = field(
        default="Explicit synthetic review; not stored", init=False
    )
    lock_source: str = field(
        default="Explicit synthetic review; not stored", init=False
    )
    applyable: bool = field(default=False, init=False)
    publishable: bool = field(default=False, init=False)

    def __post_init__(self):
        payload = asdict(self)
        payload.pop("input_fingerprint")
        object.__setattr__(self, "input_fingerprint", _digest((FORMAT, payload)))


def _merge(groups, key):
    merged = {}
    for group in groups:
        for row in group:
            identity = key(row)
            if identity in merged and merged[identity] != row:
                raise SnapshotReadError("SOURCE_OBSERVATIONS_DISAGREE")
            merged[identity] = row
    return tuple(merged[k] for k in sorted(merged))


def _read_in(connection, path, query):
    c = ReadBudget(connection)
    c.remaining_bytes = min(c.remaining_bytes, MAX_SOURCE_BYTES)
    migrations = _read_schema(c)  # First read pins every later source.
    row = c.execute("SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1").fetchone()
    if row is None or type(row[0]) is not str or str(UUID(row[0])) != row[0]:
        raise SnapshotReadError("DATABASE_IDENTITY_INVALID")
    if row[0] != query.expected_database_identity:
        raise SnapshotContextError("DATABASE_IDENTITY_CHANGED")
    source_scope = _digest(os.path.normcase(str(path.resolve())))
    identities = tuple(sorted(n.work_item_id for n in query.nodes))
    marks = ",".join("?" for _ in identities)
    target_index = tuple(
        c.execute(
            f"SELECT 'FullDayDraft',Id,WorkItemId,CrewId,LocalDate,Status,Revision,Notes FROM DayDraftAssignments WHERE WorkItemId IN ({marks}) "
            f"UNION ALL SELECT 'LegacyHalfDay',Id,WorkItemId,CrewId,LocalDate,Status,Revision,Notes FROM DraftAssignments WHERE WorkItemId IN ({marks}) ORDER BY 1,2",
            (*identities, *identities),
        ).fetchall()
    )
    if any(
        r[0] == "FullDayDraft"
        and r[5] == "Draft"
        and not query.start_date <= r[4] <= query.end_date
        for r in target_index
    ):
        raise SnapshotContextError("TARGET_FULL_DAY_SCOPE_OUTSIDE_HORIZON")
    crews = tuple(
        sorted(
            {
                i
                for n in query.nodes
                for i in (n.original_crew_id, *(c.crew_id for c in n.choices))
            }
        )
    )
    if len(crews) > 100:
        raise SnapshotReadError("SOURCE_CREW_LIMIT")
    employees = tuple(
        sorted(
            {
                e
                for n in query.nodes
                for choice in n.choices
                for m in choice.members
                for e in m.employee_ids or ()
            }
        )
    )
    rigs = tuple(
        sorted(
            {
                r.actual_rig_id
                for n in query.nodes
                for choice in n.choices
                for r in choice.rigs
                if r.actual_rig_id is not None
            }
        )
    )
    snapshots, info, nodes = [], [], []
    for supplied in sorted(query.nodes, key=lambda n: n.work_item_id):
        q = DayRecommendationQuery(
            supplied.work_item_id,
            crews,
            supplied.remaining,
            query.start_date,
            query.end_date,
            supplied.expected_project_id,
            query.order,
            query.max_options,
            employees,
            rigs,
        )
        snapshot = _read_day_sources(c, q, source_scope, migrations)
        snapshots.append(snapshot)
        details = c.execute(
            "SELECT w.Id,w.ProjectId,w.Type,w.RequiredCrewCount,w.EstimatedHalfDays,p.JobNumber,p.SiteId,p.SiteName FROM WorkItems w JOIN Projects p ON p.Id=w.ProjectId WHERE w.Id=?",
            (supplied.work_item_id,),
        ).fetchone()
        if details is None:
            raise SnapshotNotFound("SOURCE_WORK_ITEM_MISSING")
        info.append(WorkInfo(*details))
        calendars = {
            (d.scope, d.entity_id): d.calendar()
            for d in snapshot.daily_inputs
            if d.scope in ("Project", "Crew")
        }
        nodes.append(
            Node(
                supplied.work_item_id,
                supplied.expected_project_id,
                supplied.original_crew_id,
                supplied.remaining,
                supplied.earliest_start_date,
                calendars["Project", supplied.expected_project_id],
                tuple(
                    CrewPlan(
                        choice.crew_id,
                        calendars["Crew", choice.crew_id],
                        choice.members,
                        choice.rigs,
                    )
                    for choice in sorted(supplied.choices, key=lambda x: x.crew_id)
                ),
                supplied.locks,
                snapshot.work_item.required_crew_count,
                supplied.previous_remaining,
            )
        )
    primary = snapshots[0]
    visits = day_staffed_visits(primary)
    notes = dict(
        c.execute(
            "SELECT Id,Notes FROM DraftAssignments WHERE LocalDate BETWEEN ? AND ? ORDER BY Id",
            (query.start_date, query.end_date),
        ).fetchall()
    )
    if set(notes) != {a.assignment_id for a in primary.legacy_assignments}:
        raise SnapshotReadError("LEGACY_NOTES_SCOPE_DISAGREES")
    notes_by_key = {
        ("FullDayDraft", a.assignment_id): json.loads(a.payload_json)["current"][
            "notes"
        ]
        for a in primary.day_assignments
    }
    notes_by_key.update(
        {("LegacyHalfDay", identity): value for identity, value in notes.items()}
    )
    rig_inputs = [snapshot_rig_inputs(s) for s in snapshots]
    observations = _merge((r[0] for r in rig_inputs), lambda r: r.visit.key)
    visit_map = {v.key: v for v in visits}
    for observed in observations:
        if observed.visit.key not in visit_map:
            raise SnapshotContextError("OUTSIDE_HORIZON_RIG_CLAIM_UNSUPPORTED")
        if observed.visit != visit_map[observed.visit.key]:
            raise SnapshotReadError("RIG_VISIT_CONTEXT_DISAGREES")
    by_key = {o.visit.key: o for o in observations}
    saved = tuple(
        Arrangement(v, notes_by_key[v.record_kind, v.record_id], by_key[v.key])
        for v in visits
    )
    capability = [snapshot_capability_inputs(s) for s in snapshots]
    resources = Resources(
        _merge((day_driver_workers(s) for s in snapshots), lambda w: w.employee_id),
        _merge((x[0] for x in capability), lambda w: w.employee_id),
        DailyCapabilitySources(
            _merge((x[1].crews for x in capability), lambda x: x.crew_id),
            _merge((x[1].work_items for x in capability), lambda x: x.work_item_id),
            _merge(
                (x[1].requirements for x in capability),
                lambda x: (x.work_item_id, x.local_date),
            ),
            _merge(
                (x[1].qualifications for x in capability),
                lambda x: (x.employee_id, x.code, x.local_date),
            ),
        ),
        _merge((r[1] for r in rig_inputs), lambda x: x.rig_id),
        _merge((r[2] for r in rig_inputs), lambda x: x.period_id),
        _merge(
            (snapshot_consent_facts(s) for s in snapshots),
            lambda x: (
                x.context.work_item_id,
                x.context.project_id,
                x.context.crew_id,
                x.context.local_date,
                x.employee_id,
            ),
        ),
        True,
    )
    request = Request(
        query.contract,
        query.start_date,
        query.end_date,
        tuple(nodes),
        query.edges,
        query.changed_work_item_ids,
        query.traversal_order,
        query.dependency_coverage_complete,
        saved,
        query.replacements,
        resources,
        query.order,
        query.max_options,
        query.limits,
    )
    result = ReplanningSnapshot(
        row[0],
        source_scope,
        migrations,
        query,
        tuple((s.work_item.work_item_id, s.input_fingerprint) for s in snapshots),
        tuple(info),
        target_index,
        request,
    )
    c.charge_bytes(len(canonical(asdict(result)).encode("utf-8")))
    return result


def build_replanning_snapshot(path: Path, query: ReplanningQuery) -> ReplanningSnapshot:
    if not isinstance(path, Path) or type(query) is not ReplanningQuery:
        raise ValueError("Supply a local Path and immutable ReplanningQuery.")
    expired = False
    deadline = monotonic() + READ_SECONDS

    def progress():
        nonlocal expired
        expired = monotonic() >= deadline
        return int(expired)

    try:
        with closing(storage.connect(path, read_only=True)) as c, c:
            c.set_progress_handler(progress, 1000)
            c.execute("BEGIN")
            result = _read_in(c, path, query)
            if progress():
                raise SnapshotReadError("READ_DEADLINE_EXCEEDED")
            return result
    except (SnapshotNotFound, SnapshotContextError, SnapshotReadError):
        raise
    except storage.UnsupportedDatabaseError:
        raise SnapshotReadError("DATABASE_SCHEMA_UNSUPPORTED") from None
    except (
        DailySourceError,
        DailyNotFound,
        ValueError,
        TypeError,
        OverflowError,
        KeyError,
        IndexError,
    ):
        raise SnapshotReadError("DATABASE_INVALID") from None
    except sqlite3.Error as error:
        code = getattr(error, "sqlite_errorcode", 0) & 0xFF
        label = (
            "READ_DEADLINE_EXCEEDED"
            if expired
            else "DATABASE_BUSY"
            if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
            else "DATABASE_INVALID"
            if code in (sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB)
            else "DATABASE_UNAVAILABLE"
            if code == sqlite3.SQLITE_CANTOPEN
            else "DATABASE_READ_FAILED"
        )
        raise SnapshotReadError(label) from None
    except OSError:
        raise SnapshotReadError("DATABASE_UNAVAILABLE") from None


def replan_from_snapshot(snapshot: ReplanningSnapshot):
    if type(snapshot) is not ReplanningSnapshot:
        raise ValueError("Supply a detached ReplanningSnapshot.")
    return replan(snapshot.request)


def check_replanning_freshness(
    path: Path, snapshot: ReplanningSnapshot, *, query: ReplanningQuery | None = None
):
    """Same supplied review + DB equality at this read, never graph truth/dispatch."""
    if type(snapshot) is not ReplanningSnapshot:
        raise ValueError("Supply the original immutable chain snapshot.")
    if query is not None:
        if type(query) is not ReplanningQuery:
            raise ValueError("Supply the current typed review query.")
        if query != snapshot.query:
            return SnapshotFreshness(
                "Stale", snapshot.input_fingerprint, None, "REVIEW_INPUTS_CHANGED"
            )
    try:
        current = build_replanning_snapshot(path, snapshot.query)
    except (SnapshotNotFound, SnapshotContextError):
        return SnapshotFreshness(
            "Stale", snapshot.input_fingerprint, None, "SOURCE_CONTEXT_CHANGED"
        )
    same = current.input_fingerprint == snapshot.input_fingerprint
    return SnapshotFreshness(
        "Current" if same else "Stale",
        snapshot.input_fingerprint,
        current.input_fingerprint,
        "SUPPLIED_REVIEW_AND_DB_UNCHANGED" if same else "INPUTS_CHANGED",
    )
