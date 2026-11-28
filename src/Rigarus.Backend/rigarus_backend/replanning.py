"""Bounded synthetic FS/calendar-day chain preview. No I/O or dispatch authority."""

import hashlib
import json
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date

from .assignments import local_date
from .availability import range_dates
from .day_drafts import ConfirmedRemainingDays, positive_id
from .day_recommendation_generator import (
    DayCalendar,
    DayGenerationRequest,
    DayOccupancy,
    generate_day_candidate,
)
from .daily_calendars import resolve_daily
from .daily_personnel_conflicts import DailyStaffedVisit
from .daily_driver_validation import DailyDriverWorker, validate_daily_drivers
from .daily_capability_validation import (
    DailyCapabilityWorker,
    DailyCapabilitySources,
    validate_daily_capabilities,
)
from .daily_rig_validation import (
    DailyRigMaster,
    RigCondition,
    RigVisit,
    validate_daily_rigs,
)
from .daily_weekend_consent import WeekendConsentFact, validate_weekend_consent
from .day_personnel_validation import ProposedDayMembers
from .day_rig_proposal import ProposedDayRig
from .recommendation_comparison import (
    ConstraintEvidence,
    ProposedDay,
    _rank_evaluated,
    validate_comparison_settings,
)

CONTRACT = "rigarus-synthetic-fs-calendar-days-v1"
MAX_NODES, MAX_EDGES, MAX_SAVED, MAX_EVIDENCE = 64, 256, 512, 8192
MAX_INPUT_BYTES, MAX_OUTPUT_BYTES = 2_000_000, 4_000_000


def _value(value):
    if is_dataclass(value):
        return {f.name: _value(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, tuple):
        rows = [_value(v) for v in value]
        # Records are sets; scalar tuples (Level minima/traversal order) are not.
        if value and all(is_dataclass(v) for v in value):
            rows.sort(key=_json)
        elif value and all(isinstance(v, tuple) for v in value):
            rows.sort(key=_json)
        return rows
    return value


def _json(value):
    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    )


def _sha(value):
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _tuple(values, cls, limit):
    if (
        type(values) is not tuple
        or len(values) > limit
        or any(type(v) is not cls for v in values)
    ):
        raise ValueError("Supply bounded immutable typed records.")


@dataclass(frozen=True)
class Arrangement:
    visit: DailyStaffedVisit
    notes: str
    rig: RigVisit | None = None

    def __post_init__(self):
        if type(self.visit) is not DailyStaffedVisit:
            raise ValueError("Saved input requires a typed day/legacy visit.")
        if (
            not isinstance(self.notes, str)
            or len(self.notes) > 2000
            or "\0" in self.notes
        ):
            raise ValueError("Supply bounded saved notes.")
        if self.rig is not None and (
            type(self.rig) is not RigVisit
            or self.rig.visit != self.visit
            or self.rig.evidence_source
            != ("Proposed" if self.visit.record_kind == "Proposal" else "Saved")
        ):
            raise ValueError("Bind saved Rig evidence to the exact saved visit.")


@dataclass(frozen=True)
class Replacement:
    record_kind: str
    record_id: int
    expected_revision: int

    def __post_init__(self):
        positive_id(self.record_id)
        positive_id(self.expected_revision)
        if self.record_kind != "FullDayDraft":
            raise ValueError("Only explicitly reviewed FullDayDraft can be released.")


@dataclass(frozen=True)
class Dependency:
    predecessor: int
    successor: int
    kind: str
    lag: int
    lag_unit: str

    def __post_init__(self):
        positive_id(self.predecessor)
        positive_id(self.successor)
        if self.kind != "FinishToStart" or self.lag_unit != "CalendarDaysAfterFinish":
            raise ValueError("Explicit synthetic FS/calendar-day convention required.")
        if type(self.lag) is not int or not 0 <= self.lag <= 366:
            raise ValueError("Supply nonnegative bounded calendar-day lag.")


@dataclass(frozen=True)
class Locks:
    confirmed: bool
    start_date: str | None
    crew_id: int | None
    full_assignment: bool

    def __post_init__(self):
        if type(self.confirmed) is not bool or type(self.full_assignment) is not bool:
            raise ValueError("Declare lock evidence explicitly.")
        if self.start_date is not None:
            local_date(self.start_date)
        if self.crew_id is not None:
            positive_id(self.crew_id)


@dataclass(frozen=True)
class CrewPlan:
    crew_id: int
    calendar: DayCalendar
    members: tuple[ProposedDayMembers, ...]
    rigs: tuple[ProposedDayRig, ...]

    def __post_init__(self):
        positive_id(self.crew_id)
        if type(self.calendar) is not DayCalendar or (
            self.calendar.scope,
            self.calendar.entity_id,
        ) != ("Crew", self.crew_id):
            raise ValueError("Crew calendar must match its Crew.")
        _tuple(self.members, ProposedDayMembers, 366)
        _tuple(self.rigs, ProposedDayRig, 366)
        if any(
            len({r.local_date for r in rows}) != len(rows)
            for rows in (self.members, self.rigs)
        ):
            raise ValueError("Duplicate planned per-date resource input.")


@dataclass(frozen=True)
class Node:
    work_item_id: int
    project_id: int
    original_crew_id: int
    remaining: ConfirmedRemainingDays | None
    earliest_start_date: str
    project_calendar: DayCalendar
    crews: tuple[CrewPlan, ...]
    locks: Locks | None
    required_crew_count: int = 1
    previous_remaining: ConfirmedRemainingDays | None = None

    def __post_init__(self):
        for v in (
            self.work_item_id,
            self.project_id,
            self.original_crew_id,
            self.required_crew_count,
        ):
            positive_id(v)
        local_date(self.earliest_start_date)
        if any(
            value is not None and type(value) is not ConfirmedRemainingDays
            for value in (self.remaining, self.previous_remaining)
        ):
            raise ValueError(
                "Use the unchanged positive ConfirmedRemainingDays contract."
            )
        if type(self.project_calendar) is not DayCalendar or (
            self.project_calendar.scope,
            self.project_calendar.entity_id,
        ) != ("Project", self.project_id):
            raise ValueError(
                "WorkItems inherit their explicit parent Project calendar."
            )
        _tuple(self.crews, CrewPlan, 3)
        if not self.crews or len({c.crew_id for c in self.crews}) != len(self.crews):
            raise ValueError("Supply distinct explicit Crew alternatives.")
        if self.locks is not None and type(self.locks) is not Locks:
            raise ValueError("Supply typed explicit lock observations or Unknown.")


@dataclass(frozen=True)
class Resources:
    drivers: tuple[DailyDriverWorker, ...]
    workers: tuple[DailyCapabilityWorker, ...]
    capabilities: DailyCapabilitySources
    rigs: tuple[DailyRigMaster, ...]
    conditions: tuple[RigCondition, ...]
    consent: tuple[WeekendConsentFact, ...]
    scope_complete: bool

    def __post_init__(self):
        for rows, cls in (
            (self.drivers, DailyDriverWorker),
            (self.workers, DailyCapabilityWorker),
            (self.rigs, DailyRigMaster),
            (self.conditions, RigCondition),
            (self.consent, WeekendConsentFact),
        ):
            _tuple(rows, cls, MAX_EVIDENCE)
        if (
            type(self.capabilities) is not DailyCapabilitySources
            or type(self.scope_complete) is not bool
        ):
            raise ValueError(
                "Supply explicit immutable resource scope and raw capability evidence."
            )


@dataclass(frozen=True)
class Limits:
    work_units: int = 2_000_000
    expansions: int = 96

    def __post_init__(self):
        if type(self.work_units) is not int or not 1 <= self.work_units <= 2_000_000:
            raise ValueError("Invalid deterministic work bound.")
        if type(self.expansions) is not int or not 1 <= self.expansions <= 96:
            raise ValueError("Invalid search expansion bound.")


@dataclass(frozen=True)
class Request:
    contract: str
    start_date: str
    end_date: str
    nodes: tuple[Node, ...]
    edges: tuple[Dependency, ...]
    changed_work_item_ids: tuple[int, ...]
    traversal_order: tuple[int, ...]
    dependency_coverage_complete: bool
    saved: tuple[Arrangement, ...]
    replacements: tuple[Replacement, ...]
    resources: Resources
    order: str = "EarliestFinish"
    max_options: int = 3
    limits: Limits = Limits()


@dataclass(frozen=True)
class Check:
    check: str
    state: str
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class SkippedDate:
    local_date: str
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class NodePlan:
    work_item_id: int
    project_id: int
    original_crew_id: int
    proposed_crew_id: int
    confirmed_remaining_days: int
    before: tuple[Arrangement, ...]
    proposed: tuple[Arrangement, ...]
    start_date: str
    finish_date: str
    dependency_reasons: tuple[str, ...]
    skipped_dates: tuple[SkippedDate, ...]
    checks: tuple[tuple[str, tuple[Check, ...]], ...]
    previous_confirmed_remaining_days: int | None = None


@dataclass(frozen=True)
class ChainOption:
    option_id: int
    plans: tuple[NodePlan, ...]
    start_date: str
    finish_date: str
    proposal_fingerprint: str
    validation_status: str = field(default="Pending", init=False)
    applyable: bool = field(default=False, init=False)
    publishable: bool = field(default=False, init=False)


@dataclass(frozen=True)
class Diagnostic:
    work_item_id: int | None
    state: str
    reason: str
    local_date: str | None = None
    crew_id: int | None = None
    details: tuple[str, ...] = ()


@dataclass(frozen=True)
class Result:
    affected_work_item_ids: tuple[int, ...]
    explicit_edges: tuple[Dependency, ...]
    protected_assignments: tuple[Arrangement, ...]
    options: tuple[ChainOption, ...]
    diagnostics: tuple[Diagnostic, ...]
    coverage_complete: bool
    calculation_complete: bool
    status: str
    input_fingerprint: str
    proposal_fingerprint: str
    work_units: int
    omitted_by_limit: int = 0
    protected_rig_claims: tuple[RigVisit, ...] = ()
    freshness: str = field(default="Not checked", init=False)
    policy_status: str = field(
        default="Synthetic contract; customer policy Proposed", init=False
    )
    validation_status: str = field(default="Pending", init=False)
    applyable: bool = field(default=False, init=False)
    publishable: bool = field(default=False, init=False)


class _Bound(Exception):
    pass


class _Budget:
    def __init__(self, limit):
        self.used, self.limit = 0, limit

    def charge(self, n):
        if self.used + n > self.limit:
            raise _Bound("WORK_LIMIT")
        self.used += n


def _evidence_size(r):
    c = r.capabilities
    return (
        sum(
            map(
                len,
                (
                    r.drivers,
                    r.workers,
                    r.rigs,
                    r.conditions,
                    r.consent,
                    c.crews,
                    c.work_items,
                    c.requirements,
                    c.qualifications,
                ),
            )
        )
        + sum(len(w.facts) for w in r.drivers)
        + sum(len(w.availability) for w in r.workers)
    )


def _resource_checks(request, world, target, budget):
    """Run existing independent validators on the entire detached branch."""
    r = request.resources
    budget.charge(
        5
        * (
            1
            + _evidence_size(r)
            + len(world)
            + sum(len(a.visit.employee_ids) for a in world)
        )
    )
    visits = tuple(a.visit for a in world)
    args = dict(
        start_date=request.start_date,
        end_date=request.end_date,
        scope_complete=r.scope_complete,
    )
    driver = validate_daily_drivers(visits, r.drivers, **args)
    capability = validate_daily_capabilities(visits, r.workers, r.capabilities, **args)
    observed = {a.visit.key for a in world}
    rig_inputs = tuple(
        a.rig or RigVisit(a.visit, None, None, False, False, 0) for a in world
    )
    rig_inputs += tuple(
        a.rig
        for a in request.saved
        if a.rig and a.rig.context_stale and a.visit.key not in observed
    )
    rig = validate_daily_rigs(
        rig_inputs,
        r.rigs,
        r.conditions,
        **args,
    )
    weekend = validate_weekend_consent(
        visits, r.consent, scope_complete=r.scope_complete
    )
    key = target.visit.key
    d = next(c for c in driver.checks if c.visit.key == key)
    p = next(c for c in driver.personnel.checks if c.visit.key == key)
    c = next(c for c in capability.checks if c.visit.key == key)
    v = next(c for c in rig.checks if c.observation.visit.key == key)
    w = next(c for c in weekend.checks if c.visit.key == key)
    checks = [
        Check("PersonnelConflicts", p.state, p.reasons),
        Check("ApprovedDriver", d.state, d.reasons),
        Check("CrewType", c.crew_state, (c.crew_reason,)),
    ]
    checks += [Check(n.check, n.state, (n.reason,)) for n in c.counts]
    checks += [
        Check("Foreman", "Pending", ("FOREMAN_POLICY_PENDING",)),
        Check("RigAvailability", v.availability_state, v.reasons),
        Check("RigConflicts", v.occupancy_state, v.reasons),
        Check("RigDriverCategory", "Pending", ("CATEGORY_POLICY_PENDING",)),
        Check("WeekendConsent", w.state, w.reasons),
    ]
    # Availability is independent of the at-least-one-driver/minimum-count test.
    workers = {x.employee_id: x for x in r.workers}
    states = []
    for identity in target.visit.employee_ids:
        worker = workers.get(identity)
        state = (
            dict(worker.availability).get(target.visit.local_date) if worker else None
        )
        resolved = resolve_daily("Employee", state, ())
        states.append(
            "Blocked"
            if resolved["known_blocked"] or (worker and not worker.active)
            else "Pending"
            if resolved["needs_review"]
            else "Satisfied"
        )
    checks.append(
        Check(
            "EmployeeAvailability",
            "Blocked"
            if "Blocked" in states
            else "Pending"
            if not states or "Pending" in states
            else "Satisfied",
            ("EXPLICIT_DATED_EMPLOYEE_AVAILABILITY",),
        )
    )
    return tuple(checks)


def _proposed(node, crew, day, resources):
    members = next((m.employee_ids for m in crew.members if m.local_date == day), None)
    visit = DailyStaffedVisit(
        "Proposal",
        node.work_item_id,
        node.work_item_id,
        node.project_id,
        crew.crew_id,
        day,
        1,
        "Draft",
        members is not None,
        members or (),
    )
    choice = next((c for c in crew.rigs if c.local_date == day), None)
    master = next(
        (m for m in resources.rigs if choice and m.rig_id == choice.actual_rig_id), None
    )
    rig = RigVisit(
        visit,
        choice.original_rig_id if choice else None,
        choice.actual_rig_id if choice else None,
        choice.operational_confirmed if choice else False,
        True,
        master.condition_revision if master else 0,
        evidence_source="Proposed",
    )
    return Arrangement(visit, "", rig)


def _validate(r):
    if (
        type(r) is not Request
        or type(r.resources) is not Resources
        or type(r.limits) is not Limits
    ):
        raise ValueError("TYPED_REQUEST_REQUIRED")
    if r.contract != CONTRACT:
        raise ValueError("EXPLICIT_SYNTHETIC_CONTRACT_REQUIRED")
    _tuple(r.nodes, Node, MAX_NODES)
    _tuple(r.edges, Dependency, MAX_EDGES)
    _tuple(r.saved, Arrangement, MAX_SAVED)
    _tuple(r.replacements, Replacement, MAX_SAVED)
    range_dates(r.start_date, r.end_date)
    validate_comparison_settings(max_options=r.max_options, order=r.order)
    if type(r.dependency_coverage_complete) is not bool:
        raise ValueError("EXPLICIT_DEPENDENCY_COVERAGE_REQUIRED")
    for ids in (r.changed_work_item_ids, r.traversal_order):
        if type(ids) is not tuple or not 1 <= len(ids) <= MAX_NODES:
            raise ValueError("BOUNDED_EXPLICIT_TRAVERSAL_REQUIRED")
        for identity in ids:
            positive_id(identity)
        if len(set(ids)) != len(ids):
            raise ValueError("DUPLICATE_NODE_ID")
    nodes = {n.work_item_id: n for n in r.nodes}
    if len(nodes) != len(r.nodes) or set(r.traversal_order) != set(nodes):
        raise ValueError("DUPLICATE_OR_MISSING_TRAVERSAL_NODE")
    if not set(r.changed_work_item_ids) <= set(nodes):
        raise ValueError("CHANGED_NODE_MISSING")
    c = r.resources.capabilities
    from .capability_validation import CapabilityCrew, CapabilityWorkItem
    from .daily_capability_validation import DailyRequirement, DailyQualification

    for rows, cls in (
        (c.crews, CapabilityCrew),
        (c.work_items, CapabilityWorkItem),
        (c.requirements, DailyRequirement),
        (c.qualifications, DailyQualification),
    ):
        _tuple(rows, cls, MAX_EVIDENCE)
    if (
        _evidence_size(r.resources) + sum(len(a.visit.employee_ids) for a in r.saved)
        > MAX_EVIDENCE
    ):
        raise ValueError("EVIDENCE_LIMIT")
    node_units = sum(
        len(n.project_calendar.cells)
        + sum(
            len(c.calendar.cells)
            + len(c.members)
            + len(c.rigs)
            + sum(len(m.employee_ids or ()) for m in c.members)
            for c in n.crews
        )
        for n in r.nodes
    )
    if node_units > MAX_EVIDENCE:
        raise ValueError("NODE_EVIDENCE_LIMIT")
    # Duplicate/contradictory inputs are errors, not a last-value-wins source.
    for rows, key in (
        (r.resources.drivers, lambda x: x.employee_id),
        (r.resources.workers, lambda x: x.employee_id),
        (r.resources.rigs, lambda x: x.rig_id),
        (r.resources.conditions, lambda x: x.period_id),
        (c.crews, lambda x: x.crew_id),
        (c.work_items, lambda x: x.work_item_id),
        (c.requirements, lambda x: (x.work_item_id, x.local_date)),
        (c.qualifications, lambda x: (x.employee_id, x.code, x.local_date)),
    ):
        if len({key(x) for x in rows}) != len(rows):
            raise ValueError("DUPLICATE_RESOURCE_EVIDENCE")
    for worker in r.resources.workers:
        driver = next(
            (d for d in r.resources.drivers if d.employee_id == worker.employee_id),
            None,
        )
        if driver:
            availability = dict(worker.availability)
            if driver.active != worker.active or any(
                f.availability_state != availability[f.local_date]
                for f in driver.facts
                if f.local_date in availability
            ):
                raise ValueError("INCONSISTENT_EMPLOYEE_EVIDENCE")
    saved = {}
    for a in r.saved:
        v = a.visit
        key = (v.record_kind, v.record_id)
        if v.record_kind == "Proposal" or key in saved:
            raise ValueError("DUPLICATE_OR_NON_SAVED_IDENTITY")
        if not r.start_date <= v.local_date <= r.end_date:
            raise ValueError("SAVED_SCOPE_OUTSIDE_HORIZON")
        if v.work_item_id in nodes and v.project_id != nodes[v.work_item_id].project_id:
            raise ValueError("WRONG_PARENT_PROJECT")
        saved[key] = a
    selected = set()
    for ref in r.replacements:
        key = (ref.record_kind, ref.record_id)
        a = saved.get(key)
        if key in selected:
            raise ValueError("DUPLICATE_REPLACEMENT")
        if (
            a is None
            or a.visit.revision != ref.expected_revision
            or a.visit.status != "Draft"
        ):
            raise ValueError("STALE_REPLACEMENT_REVISION")
        selected.add(key)
    edge_keys = [(e.predecessor, e.successor) for e in r.edges]
    if len(set(edge_keys)) != len(edge_keys):
        raise ValueError("DUPLICATE_DEPENDENCY")
    if any(e.predecessor == e.successor for e in r.edges):
        raise ValueError("SELF_DEPENDENCY")
    if any(e.predecessor not in nodes or e.successor not in nodes for e in r.edges):
        raise ValueError("DEPENDENCY_NODE_MISSING")
    indegree = {i: 0 for i in nodes}
    outgoing = {i: [] for i in nodes}
    for edge in r.edges:
        indegree[edge.successor] += 1
        outgoing[edge.predecessor].append(edge.successor)
    order, rank = [], {n: i for i, n in enumerate(r.traversal_order)}
    queue = [n for n in nodes if indegree[n] == 0]
    while queue:
        queue.sort(key=rank.__getitem__)
        current = queue.pop(0)
        order.append(current)
        for successor in outgoing[current]:
            indegree[successor] -= 1
            if indegree[successor] == 0:
                queue.append(successor)
    if len(order) != len(nodes):
        raise ValueError("DEPENDENCY_CYCLE")
    affected = set(r.changed_work_item_ids)
    for n in order:
        if n in affected:
            affected.update(outgoing[n])
    if any(saved[k].visit.work_item_id not in affected for k in selected):
        raise ValueError("REPLACEMENT_OUTSIDE_AFFECTED_SCOPE")
    for n in nodes.values():
        if not r.start_date <= n.earliest_start_date <= r.end_date:
            raise ValueError("NODE_FLOOR_OUTSIDE_HORIZON")
        for cal in (n.project_calendar, *(p.calendar for p in n.crews)):
            if any(not r.start_date <= d.local_date <= r.end_date for d in cal.cells):
                raise ValueError("CALENDAR_OUTSIDE_HORIZON")
        for crew in n.crews:
            if any(
                not r.start_date <= d.local_date <= r.end_date
                for d in (*crew.members, *crew.rigs)
            ):
                raise ValueError("PROPOSED_RESOURCE_OUTSIDE_HORIZON")
        for work in c.work_items:
            if work.work_item_id == n.work_item_id and work.project_id != n.project_id:
                raise ValueError("RESOURCE_PARENT_MISMATCH")
    released = {
        k
        for k in selected
        if not (
            nodes[saved[k].visit.work_item_id].locks
            and nodes[saved[k].visit.work_item_id].locks.full_assignment
        )
    }
    return (
        nodes,
        tuple(n for n in order if n in affected),
        tuple(
            sorted(
                (a for k, a in saved.items() if k not in released),
                key=lambda a: a.visit.key,
            )
        ),
        selected,
    )


def _node_options(r, node, floor, reasons, world, selected, budget):
    before = tuple(
        sorted(
            (a for a in r.saved if a.visit.work_item_id == node.work_item_id),
            key=lambda a: a.visit.key,
        )
    )
    active = tuple(a for a in before if a.visit.status == "Draft")
    lock = node.locks
    if lock is None or not lock.confirmed:
        return (), (
            Diagnostic(node.work_item_id, "Needs Review", "LOCK_EVIDENCE_UNKNOWN"),
        )
    if lock.crew_id is not None and lock.crew_id != node.original_crew_id:
        return (), (
            Diagnostic(
                node.work_item_id, "Needs Review", "CREW_LOCK_BASELINE_MISMATCH"
            ),
        )
    if node.required_crew_count != 1 or len({a.visit.crew_id for a in active}) > 1:
        return (), (
            Diagnostic(node.work_item_id, "Needs Review", "MULTI_CREW_UNSUPPORTED"),
        )
    if node.remaining is None:
        return (), (
            Diagnostic(
                node.work_item_id, "Needs Review", "CONFIRMED_REMAINING_MISSING"
            ),
        )
    if floor > r.end_date:
        return (), (Diagnostic(node.work_item_id, "Needs Review", "HORIZON_OVERFLOW"),)
    if any(a.visit.crew_id != node.original_crew_id for a in active):
        return (), (
            Diagnostic(node.work_item_id, "Needs Review", "ORIGINAL_CREW_MISMATCH"),
        )
    if lock.start_date is not None and floor > lock.start_date:
        return (), (
            Diagnostic(node.work_item_id, "Blocked", "START_DATE_LOCK_CONFLICT"),
        )
    if lock.full_assignment:
        dates = tuple(sorted(a.visit.local_date for a in active))
        if not active or any(a.visit.record_kind != "FullDayDraft" for a in active):
            return (), (
                Diagnostic(
                    node.work_item_id, "Needs Review", "FULL_LOCK_BASELINE_UNSUPPORTED"
                ),
            )
        if (
            len(dates) != node.remaining.days
            or dates[0] < floor
            or (lock.start_date and lock.start_date != dates[0])
            or (lock.crew_id and lock.crew_id != node.original_crew_id)
        ):
            return (), (
                Diagnostic(
                    node.work_item_id, "Blocked", "FULL_ASSIGNMENT_LOCK_CONFLICT"
                ),
            )
        crew = next((c for c in node.crews if c.crew_id == node.original_crew_id), None)
        if crew is None:
            return (), (
                Diagnostic(
                    node.work_item_id, "Needs Review", "FULL_LOCK_CREW_CONTEXT_MISSING"
                ),
            )
        checks = []
        for a in active:
            calendar_states = tuple(
                next(
                    (c.state for c in cal.cells if c.local_date == a.visit.local_date),
                    "Unknown",
                )
                for cal in (crew.calendar, node.project_calendar)
            )
            if any(state != "Working" for state in calendar_states):
                return (), (
                    Diagnostic(
                        node.work_item_id,
                        "Blocked"
                        if "NotWorking" in calendar_states
                        else "Needs Review",
                        "FULL_LOCK_CALENDAR_CONFLICT",
                    ),
                )
            checked = _resource_checks(r, world, a, budget)
            if any(c.state == "Blocked" for c in checked):
                return (), (
                    Diagnostic(
                        node.work_item_id, "Blocked", "FULL_LOCK_RESOURCE_CONFLICT"
                    ),
                )
            checks.append((a.visit.local_date, checked))
        plan = NodePlan(
            node.work_item_id,
            node.project_id,
            node.original_crew_id,
            node.original_crew_id,
            node.remaining.days,
            before,
            before,
            dates[0],
            dates[-1],
            reasons,
            (),
            tuple(checks),
            node.previous_remaining.days if node.previous_remaining else None,
        )
        return (plan,), ()
    if any(
        a.visit.record_kind == "FullDayDraft"
        and (a.visit.record_kind, a.visit.record_id) not in selected
        for a in active
    ):
        return (), (
            Diagnostic(
                node.work_item_id, "Needs Review", "REPLACEMENT_SCOPE_INCOMPLETE"
            ),
        )
    plans, failed = [], []
    for crew in sorted(node.crews, key=lambda c: c.crew_id):
        budget.charge(1)
        if lock.crew_id is not None and crew.crew_id != lock.crew_id:
            failed.append(
                Diagnostic(
                    node.work_item_id, "Blocked", "CREW_LOCK_ALTERNATIVE_REJECTED"
                )
            )
            continue
        first = lock.start_date or floor
        if first < floor or first > r.end_date:
            failed.append(
                Diagnostic(node.work_item_id, "Blocked", "START_DATE_LOCK_CONFLICT")
            )
            continue
        occupied = {
            a.visit.local_date
            for a in world
            if a.visit.status == "Draft" and a.visit.crew_id == crew.crew_id
        }
        days, checked_by_day, proposed_by_day = range_dates(first, r.end_date), {}, {}
        crew_cells = {c.local_date: c for c in crew.calendar.cells}
        project_cells = {c.local_date: c for c in node.project_calendar.cells}
        for day in days:
            budget.charge(1)
            if day in occupied or any(
                day not in cells or cells[day].state != "Working"
                for cells in (crew_cells, project_cells)
            ):
                continue
            proposed = _proposed(node, crew, day, r.resources)
            checked = _resource_checks(r, (*world, proposed), proposed, budget)
            checked_by_day[day], proposed_by_day[day] = checked, proposed
        evidence = []
        names = {
            "PersonnelConflicts",
            "ApprovedDriver",
            "CrewType",
            "MinimumStaffing",
            "RigAvailability",
            "RigConflicts",
            "WeekendConsent",
            "EmployeeAvailability",
        }
        for day, checks in checked_by_day.items():
            mapped = [
                ConstraintEvidence(c.check, c.state)
                for c in checks
                if c.check in names
                and (
                    c.check != "WeekendConsent"
                    or date.fromisoformat(day).weekday() >= 5
                )
            ]
            for name, prefix in (
                ("Skills", "SkillsLevel"),
                ("Qualifications", "Qualification:"),
            ):
                states = [c.state for c in checks if c.check.startswith(prefix)]
                mapped.append(
                    ConstraintEvidence(
                        name,
                        "Blocked"
                        if "Blocked" in states
                        else "Pending"
                        if "Pending" in states or not states
                        else "Satisfied",
                    )
                )
            evidence.append(ProposedDay(day, tuple(mapped)))
        request = DayGenerationRequest(
            crew.crew_id,
            node.work_item_id,
            node.project_id,
            crew.crew_id,
            1,
            node.remaining,
            first,
            r.end_date,
            replace(
                crew.calendar,
                cells=tuple(c for c in crew.calendar.cells if c.local_date >= first),
            ),
            replace(
                node.project_calendar,
                cells=tuple(
                    c for c in node.project_calendar.cells if c.local_date >= first
                ),
            ),
            DayOccupancy(
                crew.crew_id,
                first,
                r.end_date,
                tuple(sorted(d for d in occupied if d >= first)),
            ),
            tuple(evidence),
        )
        generated = generate_day_candidate(request)
        if generated.option is None or (
            lock.start_date and generated.proposed_start_date != lock.start_date
        ):
            for skipped in generated.skipped:
                detail = skipped.reasons + tuple(
                    f"{c.check}:{reason}"
                    for c in checked_by_day.get(skipped.local_date, ())
                    if c.state == "Blocked"
                    for reason in c.reasons
                )
                failed.append(
                    Diagnostic(
                        node.work_item_id,
                        "Blocked"
                        if skipped.calendar_status == "Blocked"
                        or any(
                            c.state == "Blocked"
                            for c in checked_by_day.get(skipped.local_date, ())
                        )
                        else "Needs Review",
                        "DATE_NOT_ALLOCATED",
                        skipped.local_date,
                        crew.crew_id,
                        detail,
                    )
                )
            blocked = any(
                c.state == "Blocked" for cs in checked_by_day.values() for c in cs
            )
            for name in sorted(
                {
                    c.check
                    for cs in checked_by_day.values()
                    for c in cs
                    if c.state == "Blocked"
                }
            ):
                failed.append(
                    Diagnostic(node.work_item_id, "Blocked", f"RESOURCE_BLOCKED:{name}")
                )
            failed.append(
                Diagnostic(
                    node.work_item_id,
                    "Blocked" if blocked or lock.start_date else "Needs Review",
                    "START_DATE_LOCK_CONFLICT"
                    if lock.start_date
                    else "RESOURCE_OR_CAPACITY_UNFILLED",
                )
            )
            continue
        allocated = generated.allocated_working_dates
        plans.append(
            NodePlan(
                node.work_item_id,
                node.project_id,
                node.original_crew_id,
                crew.crew_id,
                node.remaining.days,
                before,
                tuple(proposed_by_day[d] for d in allocated),
                allocated[0],
                allocated[-1],
                reasons,
                tuple(
                    SkippedDate(
                        d.local_date,
                        d.reasons
                        + tuple(
                            f"{c.check}:{reason}"
                            for c in checked_by_day.get(d.local_date, ())
                            if c.state == "Blocked"
                            for reason in c.reasons
                        ),
                    )
                    for d in generated.skipped
                ),
                tuple((d, checked_by_day[d]) for d in allocated),
                node.previous_remaining.days if node.previous_remaining else None,
            )
        )
    return tuple(plans), tuple(failed)


@dataclass(frozen=True)
class _RankIdentity:
    crew_id: int
    option_id: int


@dataclass(frozen=True)
class _Ranked:
    option: _RankIdentity
    start: str
    finish: str
    evidence_status: str = "Pending"


def replan(request: Request) -> Result:
    """Only explicit synthetic input; no saved writes, inferred edges or live Current."""
    fingerprint, affected, protected, diagnostics, budget = "", (), (), [], None

    def result(
        options=(), complete=False, coverage=False, status="Needs Review", omitted=0
    ):
        output = Result(
            affected,
            tuple(sorted(request.edges, key=lambda e: (e.predecessor, e.successor)))
            if type(request) is Request
            and type(request.edges) is tuple
            and len(request.edges) <= MAX_EDGES
            and all(type(e) is Dependency for e in request.edges)
            else (),
            protected,
            options,
            tuple(
                sorted(
                    set(diagnostics),
                    key=lambda d: (
                        d.work_item_id or 0,
                        d.state,
                        d.reason,
                        d.local_date or "",
                        d.crew_id or 0,
                        d.details,
                    ),
                )
            ),
            coverage,
            complete,
            status,
            fingerprint,
            "",
            budget.used if budget else 0,
            omitted,
        )
        if (
            type(request) is Request
            and type(request.saved) is tuple
            and len(request.saved) <= MAX_SAVED
            and all(type(a) is Arrangement for a in request.saved)
        ):
            output = replace(
                output,
                protected_rig_claims=tuple(
                    sorted(
                        (a.rig for a in request.saved if a.rig and a.rig.context_stale),
                        key=lambda a: a.visit.key,
                    )
                ),
            )
        raw = _value(output)
        if len(_json(raw).encode("utf-8")) > MAX_OUTPUT_BYTES:
            raise _Bound("OUTPUT_LIMIT")
        return (
            replace(output, proposal_fingerprint=_sha((CONTRACT, raw)))
            if complete
            else output
        )

    try:
        nodes, affected, protected, selected = _validate(request)
        normalized = _value(
            replace(
                request,
                changed_work_item_ids=tuple(sorted(request.changed_work_item_ids)),
            )
        )
        if len(_json(normalized).encode("utf-8")) > MAX_INPUT_BYTES:
            raise _Bound("INPUT_BYTES_LIMIT")
        fingerprint = _sha((CONTRACT, normalized))
        budget = _Budget(request.limits.work_units)
        if not request.dependency_coverage_complete:
            protected = tuple(sorted(request.saved, key=lambda a: a.visit.key))
            diagnostics.append(
                Diagnostic(None, "Needs Review", "UNSUPPORTED_DEPENDENCY_COVERAGE")
            )
            return result()
        branches = [((), protected)]
        expansions = 0
        for identity in affected:
            next_branches = []
            for previous, world in branches:
                expansions += 1
                if expansions > request.limits.expansions:
                    raise _Bound("SEARCH_LIMIT")
                by_id = {p.work_item_id: p for p in previous}
                floor, reasons = nodes[identity].earliest_start_date, []
                for edge in sorted(
                    request.edges, key=lambda e: (e.predecessor, e.successor)
                ):
                    if edge.successor != identity:
                        continue
                    upstream = by_id.get(edge.predecessor)
                    if upstream:
                        finish = upstream.finish_date
                    else:
                        if nodes[edge.predecessor].required_crew_count != 1:
                            raise ValueError("MULTI_CREW_UPSTREAM_UNSUPPORTED")
                        saved = [
                            a.visit.local_date
                            for a in request.saved
                            if a.visit.work_item_id == edge.predecessor
                            and a.visit.status == "Draft"
                            and a.visit.record_kind == "FullDayDraft"
                        ]
                        if not saved:
                            raise ValueError("UPSTREAM_BASELINE_MISSING")
                        finish = max(saved)
                    ordinal = date.fromisoformat(finish).toordinal() + 1 + edge.lag
                    if ordinal > date.max.toordinal():
                        raise ValueError("DEPENDENCY_DATE_OVERFLOW")
                    bound = date.fromordinal(ordinal).isoformat()
                    floor = max(floor, bound)
                    reasons.append(
                        f"FS:{edge.predecessor}->{identity};finish={finish};calendar_lag={edge.lag};floor={bound};source={'Proposed' if upstream else 'Saved planned baseline'}"
                    )
                prior = nodes[identity].previous_remaining
                desired = nodes[identity].remaining
                reasons.append(
                    f"CONFIRMED_REMAINING:{prior.days if prior else 'Not recorded'}->{desired.days if desired else 'Not recorded'}"
                )
                plans, failures = _node_options(
                    request,
                    nodes[identity],
                    floor,
                    tuple(reasons),
                    world,
                    selected,
                    budget,
                )
                diagnostics.extend(failures)
                if len(diagnostics) > MAX_EVIDENCE:
                    diagnostics.clear()
                    raise _Bound("DIAGNOSTICS_LIMIT")
                for plan in plans:
                    # Fixed records already belong to the protected world.
                    additions = tuple(
                        a for a in plan.proposed if a.visit.record_kind == "Proposal"
                    )
                    next_branches.append(((*previous, plan), (*world, *additions)))
            branches = next_branches
            if not branches:
                return result(
                    status="Blocked"
                    if diagnostics and all(d.state == "Blocked" for d in diagnostics)
                    else "Needs Review"
                )
        options, spans, output_bytes = [], [], 0
        for plans, world in branches:
            final_plans = []
            blocked = False
            for plan in plans:
                checks = tuple(
                    (a.visit.local_date, _resource_checks(request, world, a, budget))
                    for a in plan.proposed
                    if a.visit.status == "Draft"
                )
                failed = {
                    c.check for _, rows in checks for c in rows if c.state == "Blocked"
                }
                if failed:
                    diagnostics.extend(
                        Diagnostic(
                            plan.work_item_id,
                            "Blocked",
                            f"FINAL_SCENARIO_BLOCKED:{name}",
                        )
                        for name in sorted(failed)
                    )
                    blocked = True
                final_plans.append(replace(plan, checks=checks))
            if blocked:
                continue
            plans = tuple(final_plans)
            i = len(options) + 1
            start, finish = (
                min(p.start_date for p in plans),
                max(p.finish_date for p in plans),
            )
            option = ChainOption(
                i, plans, start, finish, _sha((CONTRACT, fingerprint, _value(plans)))
            )
            output_bytes += len(_json(_value(option)).encode("utf-8"))
            if output_bytes > MAX_OUTPUT_BYTES:
                raise _Bound("OUTPUT_LIMIT")
            options.append(option)
            spans.append(
                _Ranked(_RankIdentity(plans[0].proposed_crew_id, i), start, finish)
            )
        if not options:
            return result(status="Blocked")
        ranked, _, omitted = _rank_evaluated(spans, request.max_options, request.order)
        ordered = tuple(options[r.option.option_id - 1] for r in ranked)
        if not request.resources.scope_complete:
            diagnostics.append(
                Diagnostic(None, "Needs Review", "RESOURCE_SCOPE_INCOMPLETE")
            )
        return result(
            ordered,
            True,
            request.resources.scope_complete,
            "Pending" if request.resources.scope_complete else "Needs Review",
            omitted,
        )
    except (_Bound, ValueError) as error:
        diagnostics.append(Diagnostic(None, "Needs Review", str(error)))
        # Bounded errors never return a seemingly accepted partial chain.
        try:
            return result()
        except _Bound:
            return Result(
                (),
                (),
                (),
                (),
                (Diagnostic(None, "Needs Review", "OUTPUT_LIMIT"),),
                False,
                False,
                "Needs Review",
                fingerprint,
                "",
                budget.used if budget else 0,
            )
