"""Actual pure synthetic chain tests, not customer policy or desktop acceptance."""

import copy
import sqlite3
import socket
import time
import unittest
from dataclasses import FrozenInstanceError, asdict, replace
from datetime import date
from unittest.mock import patch

from rigarus_backend.availability import range_dates
from rigarus_backend.capability_validation import (
    CapabilityCrew,
    CapabilityWorkItem,
    CapabilityRequirements,
)
from rigarus_backend.daily_capability_validation import (
    DailyCapabilitySources,
    DailyCapabilityWorker,
    DailyQualification,
    DailyRequirement,
)
from rigarus_backend.daily_driver_validation import DailyDriverFact, DailyDriverWorker
from rigarus_backend.daily_personnel_conflicts import DailyStaffedVisit
from rigarus_backend.daily_rig_validation import DailyRigMaster, RigCondition, RigVisit
from rigarus_backend.daily_weekend_consent import WeekendContext, WeekendConsentFact
from rigarus_backend.day_drafts import ConfirmedRemainingDays
from rigarus_backend.day_personnel_validation import ProposedDayMembers
from rigarus_backend.day_rig_proposal import ProposedDayRig
from rigarus_backend.day_recommendation_generator import DayCalendar, DayCalendarCell
from rigarus_backend.replanning import (
    CONTRACT,
    Arrangement,
    Replacement,
    Dependency,
    Locks,
    CrewPlan,
    Node,
    Resources,
    Limits,
    Request,
    replan,
)

START, END = "2026-11-23", "2026-12-18"


def fixture(remaining=8, start=START, end=END, weekend=False):
    dates = range_dates(start, end)
    working = [d for d in dates if weekend or date.fromisoformat(d).weekday() < 5]

    def calendar(scope, identity):
        return DayCalendar(
            scope,
            identity,
            tuple(
                DayCalendarCell(d, "Working" if d in working else "NotWorking")
                for d in dates
            ),
        )

    plan = CrewPlan(
        1,
        calendar("Crew", 1),
        tuple(ProposedDayMembers(d, (1,)) for d in dates),
        tuple(
            ProposedDayRig(d, 1, True, "Explicit synthetic dated Rig observation")
            for d in dates
        ),
    )
    nodes = tuple(
        Node(
            i,
            i,
            1,
            ConfirmedRemainingDays(remaining if i == 1 else 2, True),
            start,
            calendar("Project", i),
            (plan,),
            Locks(True, None, None, False),
            previous_remaining=ConfirmedRemainingDays(5 if i == 1 else 2, True),
        )
        for i in (1, 2, 3)
    )
    saved = []
    for node, days in (
        (nodes[0], working[:5]),
        (nodes[1], working[5:7]),
        (nodes[2], working[7:9]),
    ):
        for day in days:
            identity = len(saved) + 1
            saved.append(
                Arrangement(
                    DailyStaffedVisit(
                        "FullDayDraft",
                        identity,
                        node.work_item_id,
                        node.project_id,
                        1,
                        day,
                        1,
                        "Draft",
                        True,
                        (1,),
                    ),
                    f"Synthetic saved note {identity}",
                )
            )
    policy = CapabilityRequirements(1, (0, 1, 0), "Exact", (("SYN-Q", 1),))
    resources = Resources(
        (
            DailyDriverWorker(
                1,
                True,
                tuple(
                    DailyDriverFact(d, "Active", True, True, "Current", "Available", 1)
                    for d in dates
                ),
            ),
        ),
        (DailyCapabilityWorker(1, True, 2, tuple((d, "Available") for d in dates)),),
        DailyCapabilitySources(
            (CapabilityCrew(1, "Civil", True),),
            tuple(CapabilityWorkItem(i, i, "Civil") for i in (1, 2, 3)),
            tuple(DailyRequirement(i, d, policy, 1) for i in (1, 2, 3) for d in dates),
            tuple(
                DailyQualification(1, "SYN-Q", d, "Verified", 1, True) for d in dates
            ),
        ),
        (DailyRigMaster(1, True, None, 1),),
        (),
        (),
        True,
    )
    return Request(
        CONTRACT,
        start,
        end,
        nodes,
        (
            Dependency(1, 2, "FinishToStart", 0, "CalendarDaysAfterFinish"),
            Dependency(2, 3, "FinishToStart", 0, "CalendarDaysAfterFinish"),
        ),
        (1,),
        (1, 2, 3),
        True,
        tuple(saved),
        tuple(Replacement("FullDayDraft", a.visit.record_id, 1) for a in saved),
        resources,
    )


def change_node(r, identity, **changes):
    return replace(
        r,
        nodes=tuple(
            replace(n, **changes) if n.work_item_id == identity else n for n in r.nodes
        ),
    )


def reasons(result):
    return tuple(d.reason for d in result.diagnostics)


class ReplanningTests(unittest.TestCase):
    def assert_complete(self, result):
        self.assertTrue(result.calculation_complete, reasons(result))
        self.assertTrue(result.options)
        self.assertFalse(result.applyable or result.publishable)
        self.assertEqual(result.freshness, "Not checked")
        self.assertEqual(result.validation_status, "Pending")
        self.assertTrue(
            all(not o.applyable and not o.publishable for o in result.options)
        )

    def test_actual_five_to_eight_propagates_three_workitems(self):
        r = fixture()
        original = copy.deepcopy(r)
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(result.affected_work_item_ids, (1, 2, 3))
        self.assertEqual(
            [(p.start_date, p.finish_date) for p in result.options[0].plans],
            [
                ("2026-11-23", "2026-12-02"),
                ("2026-12-03", "2026-12-04"),
                ("2026-12-07", "2026-12-08"),
            ],
        )
        self.assertEqual([len(p.proposed) for p in result.options[0].plans], [8, 2, 2])
        self.assertIn("FS:1->2", result.options[0].plans[1].dependency_reasons[0])
        self.assertEqual(r, original)
        self.assertEqual(
            result.options[0].plans[0].before,
            tuple(a for a in r.saved if a.visit.work_item_id == 1),
        )

    def test_actual_five_to_two_suggests_earlier_not_completion(self):
        r = fixture(2)
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(
            [(p.start_date, p.finish_date) for p in result.options[0].plans],
            [
                ("2026-11-23", "2026-11-24"),
                ("2026-11-25", "2026-11-26"),
                ("2026-11-27", "2026-11-30"),
            ],
        )
        self.assertTrue(all(a.visit.status == "Draft" for a in r.saved))

    def test_before_remaining_requires_independent_confirmation_not_draft_count(self):
        r = fixture()
        plan = replan(r).options[0].plans[0]
        self.assertEqual(plan.previous_confirmed_remaining_days, 5)
        self.assertIn("CONFIRMED_REMAINING:5->8", plan.dependency_reasons)
        unknown = replan(change_node(r, 1, previous_remaining=None)).options[0].plans[0]
        self.assertEqual(len(unknown.before), 5)
        self.assertIsNone(unknown.previous_confirmed_remaining_days)
        self.assertIn("CONFIRMED_REMAINING:Not recorded->8", unknown.dependency_reasons)
        explicit = replan(
            change_node(r, 1, previous_remaining=ConfirmedRemainingDays(99, True))
        )
        self.assertEqual(
            explicit.options[0].plans[0].previous_confirmed_remaining_days, 99
        )

    def test_explicit_calendar_day_lag_then_successor_calendar(self):
        r = fixture(2)
        r = replace(r, edges=(replace(r.edges[0], lag=2), r.edges[1]))
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[1].start_date, "2026-11-27")

    def test_start_date_lock_blocks_without_moving_b(self):
        result = replan(
            change_node(fixture(), 2, locks=Locks(True, "2026-11-30", None, False))
        )
        self.assertFalse(result.options)
        self.assertIn("START_DATE_LOCK_CONFLICT", reasons(result))

    def test_full_assignment_lock_retains_every_original_field(self):
        r = change_node(fixture(2), 2, locks=Locks(True, None, None, True))
        b = tuple(a for a in r.saved if a.visit.work_item_id == 2)
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[1].proposed, b)
        self.assertTrue(all(a in result.protected_assignments for a in b))
        self.assertEqual(result.options[0].plans[2].start_date, "2026-12-02")

    def test_fixed_b_delayed_dependency_is_blocked(self):
        r = change_node(fixture(), 2, locks=Locks(True, None, None, True))
        original = copy.deepcopy(r)
        result = replan(r)
        self.assertFalse(result.options)
        self.assertIn("FULL_ASSIGNMENT_LOCK_CONFLICT", reasons(result))
        self.assertEqual(r, original)

    def test_all_eight_lock_combinations(self):
        for start in (None, START):
            for crew in (None, 1):
                for full in (False, True):
                    with self.subTest(start=start, crew=crew, full=full):
                        self.assert_complete(
                            replan(
                                change_node(
                                    fixture(5), 1, locks=Locks(True, start, crew, full)
                                )
                            )
                        )

    def test_unknown_lock_evidence_not_unlocked(self):
        for lock in (None, Locks(False, None, None, False)):
            result = replan(change_node(fixture(), 1, locks=lock))
            self.assertIn("LOCK_EVIDENCE_UNKNOWN", reasons(result))
            self.assertFalse(result.options)

    def test_crew_lock_rejects_explicit_other_crew(self):
        r = fixture(2)
        n = r.nodes[0]
        alternate = replace(
            n.crews[0], crew_id=2, calendar=replace(n.crews[0].calendar, entity_id=2)
        )
        r = change_node(r, 1, crews=(alternate,), locks=Locks(True, None, 1, False))
        result = replan(r)
        self.assertFalse(result.options)
        self.assertIn("CREW_LOCK_ALTERNATIVE_REJECTED", reasons(result))

    def test_crew_lock_baseline_mismatch_requires_review(self):
        r = fixture(2)
        other = replace(
            r.nodes[0].crews[0],
            crew_id=2,
            calendar=replace(r.nodes[0].crews[0].calendar, entity_id=2),
        )
        r = change_node(r, 1, crews=(other,), locks=Locks(True, None, 2, False))
        caps = replace(
            r.resources.capabilities,
            crews=(*r.resources.capabilities.crews, CapabilityCrew(2, "Civil", True)),
        )
        result = replan(replace(r, resources=replace(r.resources, capabilities=caps)))
        self.assertFalse(result.options)
        self.assertIn("CREW_LOCK_BASELINE_MISMATCH", reasons(result))

    def test_no_edge_does_not_infer_same_crew_adjacency(self):
        r = fixture(2)
        refs = tuple(x for x in r.replacements if x.record_id <= 5)
        r = replace(r, edges=(), replacements=refs)
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(result.affected_work_item_ids, (1,))
        self.assertEqual(
            tuple(a for a in r.saved if a.visit.work_item_id != 1),
            result.protected_assignments,
        )

    def test_incomplete_coverage_returns_no_complete_plan(self):
        original = fixture()
        r = replace(
            original,
            edges=(),
            dependency_coverage_complete=False,
            replacements=original.replacements[:5],
        )
        result = replan(r)
        self.assertFalse(
            result.options or result.coverage_complete or result.calculation_complete
        )
        self.assertIn("UNSUPPORTED_DEPENDENCY_COVERAGE", reasons(result))
        self.assertEqual(len(result.protected_assignments), len(r.saved))

    def test_explicit_cross_crew_cross_project_dependency(self):
        r = fixture(2)
        b = r.nodes[1]
        cp = replace(
            b.crews[0], crew_id=2, calendar=replace(b.crews[0].calendar, entity_id=2)
        )
        saved = tuple(
            replace(a, visit=replace(a.visit, crew_id=2))
            if a.visit.work_item_id == 2
            else a
            for a in r.saved
        )
        r = change_node(replace(r, saved=saved), 2, original_crew_id=2, crews=(cp,))
        caps = replace(
            r.resources.capabilities,
            crews=(*r.resources.capabilities.crews, CapabilityCrew(2, "Civil", True)),
        )
        r = replace(r, resources=replace(r.resources, capabilities=caps))
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[1].proposed_crew_id, 2)
        self.assertEqual(result.options[0].plans[1].start_date, "2026-11-25")

    def test_cycle_self_duplicate_and_missing_nodes(self):
        r = fixture()
        cases = [
            (
                (
                    *r.edges,
                    Dependency(3, 1, "FinishToStart", 0, "CalendarDaysAfterFinish"),
                ),
                "DEPENDENCY_CYCLE",
            ),
            (
                (Dependency(1, 1, "FinishToStart", 0, "CalendarDaysAfterFinish"),),
                "SELF_DEPENDENCY",
            ),
            ((r.edges[0], r.edges[0]), "DUPLICATE_DEPENDENCY"),
            (
                (Dependency(1, 99, "FinishToStart", 0, "CalendarDaysAfterFinish"),),
                "DEPENDENCY_NODE_MISSING",
            ),
        ]
        for edges, reason in cases:
            with self.subTest(reason=reason):
                result = replan(replace(r, edges=edges))
                self.assertFalse(result.options)
                self.assertIn(reason, reasons(result))

    def test_invalid_lag_and_unsupported_edge_do_not_enter_engine(self):
        for lag in (-1, True, 367, 1.5):
            with self.assertRaises(ValueError):
                Dependency(1, 2, "FinishToStart", lag, "CalendarDaysAfterFinish")
        with self.assertRaises(ValueError):
            Dependency(1, 2, "StartToStart", 0, "WorkingDays")

    def test_zero_missing_and_multi_crew(self):
        with self.assertRaises(ValueError):
            ConfirmedRemainingDays(0, True)
        for changes, reason in [
            ({"remaining": None}, "CONFIRMED_REMAINING_MISSING"),
            ({"required_crew_count": 2}, "MULTI_CREW_UNSUPPORTED"),
        ]:
            self.assertIn(reason, reasons(replan(change_node(fixture(), 1, **changes))))

    def test_employee_conflict_against_unrelated_saved_crew(self):
        r = fixture(2)
        extra = Arrangement(
            DailyStaffedVisit(
                "FullDayDraft", 99, 99, 99, 2, START, 1, "Draft", True, (1,)
            ),
            "Unrelated",
        )
        result = replan(replace(r, saved=(*r.saved, extra)))
        self.assert_complete(result)
        a = result.options[0].plans[0]
        self.assertEqual(a.start_date, "2026-11-24")
        self.assertTrue(
            any(
                "PersonnelConflicts" in reason
                for d in a.skipped_dates
                for reason in d.reasons
            )
        )
        self.assertIn(extra, result.protected_assignments)

    def test_rig_maintenance_skips_exact_dates(self):
        r = fixture(2)
        condition = RigCondition(1, 1, "Maintenance", START, "2026-11-24", "Active", 2)
        result = replan(
            replace(r, resources=replace(r.resources, conditions=(condition,)))
        )
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].start_date, "2026-11-25")
        self.assertTrue(
            any(
                "RigAvailability" in s
                for d in result.options[0].plans[0].skipped_dates
                for s in d.reasons
            )
        )

    def test_same_integer_legacy_occupancy_never_released(self):
        r = fixture(2)
        legacy = Arrangement(
            DailyStaffedVisit(
                "LegacyHalfDay", 1, 99, 99, 1, START, 1, "Draft", True, (1,), "AM"
            ),
            "Original AM",
        )
        result = replan(replace(r, saved=(*r.saved, legacy)))
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].start_date, "2026-11-24")
        self.assertIn(legacy, result.protected_assignments)
        with self.assertRaises(ValueError):
            Replacement("LegacyHalfDay", 1, 1)

    def test_half_day_both_slots_remain_raw_protected(self):
        r = fixture(2)
        old = tuple(
            Arrangement(
                DailyStaffedVisit(
                    "LegacyHalfDay", i, 99, 99, 1, START, 1, "Draft", False, (), slot
                ),
                slot,
            )
            for i, slot in ((1, "AM"), (2, "PM"))
        )
        result = replan(replace(r, saved=(*r.saved, *old)))
        self.assert_complete(result)
        self.assertTrue(all(a in result.protected_assignments for a in old))

    def test_known_driver_shortage_cannot_be_candidate(self):
        r = fixture()
        d = r.resources.drivers[0]
        r = replace(
            r,
            resources=replace(
                r.resources,
                drivers=(
                    replace(
                        d,
                        facts=tuple(
                            replace(f, approval_state="Suspended") for f in d.facts
                        ),
                    ),
                ),
            ),
        )
        result = replan(r)
        self.assertFalse(result.options)
        self.assertIn("RESOURCE_BLOCKED:ApprovedDriver", reasons(result))

    def test_staff_level_and_qualification_shortfalls(self):
        for kind in ("minimum", "level", "qualification"):
            r = fixture()
            caps = r.resources.capabilities
            if kind == "qualification":
                caps = replace(
                    caps,
                    qualifications=tuple(
                        replace(p, state="NotVerified", full_day_confirmed=False)
                        for p in caps.qualifications
                    ),
                )
            else:
                policies = tuple(
                    replace(
                        p,
                        requirements=replace(
                            p.requirements,
                            **(
                                {"minimum_members": 2}
                                if kind == "minimum"
                                else {"level_minimums": (0, 0, 1)}
                            ),
                        ),
                    )
                    for p in caps.requirements
                )
                caps = replace(caps, requirements=policies)
            with self.subTest(kind=kind):
                self.assertFalse(
                    replan(
                        replace(r, resources=replace(r.resources, capabilities=caps))
                    ).options
                )

    def test_unavailable_worker_never_hidden_by_minimum_count(self):
        r = fixture()
        worker = replace(
            r.resources.workers[0],
            availability=tuple((d, "Unavailable") for d in range_dates(START, END)),
        )
        driver = replace(
            r.resources.drivers[0],
            facts=tuple(
                replace(f, availability_state="Unavailable")
                for f in r.resources.drivers[0].facts
            ),
        )
        result = replan(
            replace(
                r, resources=replace(r.resources, workers=(worker,), drivers=(driver,))
            )
        )
        self.assertFalse(result.options)
        self.assertIn("RESOURCE_BLOCKED:EmployeeAvailability", reasons(result))

    def test_missing_resources_remain_pending_not_passed(self):
        r = fixture(2)
        resources = replace(
            r.resources,
            drivers=(),
            workers=(),
            capabilities=replace(
                r.resources.capabilities, requirements=(), qualifications=()
            ),
            rigs=(),
        )
        result = replan(replace(r, resources=resources))
        self.assert_complete(result)
        checks = [c for p in result.options[0].plans for _, cs in p.checks for c in cs]
        self.assertTrue(
            any(c.check == "ApprovedDriver" and c.state == "Pending" for c in checks)
        )
        self.assertTrue(
            any(c.check == "RigAvailability" and c.state == "Pending" for c in checks)
        )
        self.assertEqual(result.status, "Pending")

    def test_no_historical_staff_rig_or_approval_inheritance(self):
        r = fixture(2)
        r = replace(
            r,
            nodes=tuple(
                replace(
                    n, crews=tuple(replace(c, members=(), rigs=()) for c in n.crews)
                )
                for n in r.nodes
            ),
        )
        result = replan(r)
        self.assert_complete(result)
        self.assertTrue(
            all(
                not a.visit.staffing_configured and a.rig.actual_rig_id is None
                for p in result.options[0].plans
                for a in p.proposed
            )
        )

    def test_weekends_require_exact_actual_worker_consent(self):
        r = fixture(8, weekend=True)
        result = replan(r)
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].finish_date, "2026-12-02")
        facts = []
        for n in r.nodes:
            for day in range_dates(START, END):
                if date.fromisoformat(day).weekday() >= 5:
                    facts.append(
                        WeekendConsentFact(
                            WeekendContext(n.work_item_id, n.project_id, 1, day, (1,)),
                            1,
                            "Confirmed",
                            1,
                            1,
                            "Synthetic explicit consent",
                            "Proposed",
                        )
                    )
        result = replan(
            replace(r, resources=replace(r.resources, consent=tuple(facts)))
        )
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].finish_date, "2026-11-30")
        declined = tuple(replace(f, state="Declined") for f in facts)
        result = replan(replace(r, resources=replace(r.resources, consent=declined)))
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].finish_date, "2026-12-02")

    def test_year_boundary_leap_day_and_gaps(self):
        for start, end in [("2026-12-21", "2027-01-22"), ("2028-02-21", "2028-03-17")]:
            with self.subTest(start=start):
                r = fixture(8, start, end)
                result = replan(r)
                self.assert_complete(result)
                self.assertTrue(result.options[0].finish_date <= end)
                if start.startswith("2028"):
                    self.assertIn(
                        "2028-02-29",
                        [
                            a.visit.local_date
                            for a in result.options[0].plans[0].proposed
                        ],
                    )

    def test_calendar_closure_and_unknown_are_not_capacity(self):
        r = fixture(2)
        n = r.nodes[0]
        closed = replace(
            n.project_calendar,
            cells=tuple(
                replace(c, state="Unknown")
                if c.local_date in (START, "2026-11-24")
                else c
                for c in n.project_calendar.cells
            ),
        )
        result = replan(change_node(r, 1, project_calendar=closed))
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].start_date, "2026-11-25")

    def test_no_option_retains_dated_calendar_failure_explanations(self):
        r = fixture(2)
        crew = r.nodes[0].crews[0]
        closed = replace(
            crew,
            calendar=replace(
                crew.calendar,
                cells=tuple(
                    replace(d, state="NotWorking") for d in crew.calendar.cells
                ),
            ),
        )
        result = replan(change_node(r, 1, crews=(closed,)))
        self.assertFalse(result.options or result.calculation_complete)
        dated = [d for d in result.diagnostics if d.reason == "DATE_NOT_ALLOCATED"]
        self.assertEqual({d.local_date for d in dated}, set(range_dates(START, END)))
        self.assertTrue(all("CREW_CALENDAR_NOTWORKING" in d.details for d in dated))
        self.assertTrue(all(d.crew_id == 1 for d in dated))

    def test_revision_changes_and_fingerprints(self):
        r = fixture(2)
        first = replan(r)
        self.assert_complete(first)
        changed = replace(
            r,
            saved=(
                replace(r.saved[0], visit=replace(r.saved[0].visit, revision=2)),
                *r.saved[1:],
            ),
        )
        self.assertIn("STALE_REPLACEMENT_REVISION", reasons(replan(changed)))
        notes = replace(
            r, saved=(replace(r.saved[0], notes="Synthetic later note"), *r.saved[1:])
        )
        self.assertNotEqual(first.input_fingerprint, replan(notes).input_fingerprint)
        self.assertNotEqual(
            first.proposal_fingerprint, replan(notes).proposal_fingerprint
        )

    def test_input_order_invariance_with_explicit_traversal(self):
        r = fixture(2)
        original = replan(r)
        reverse = replace(
            r,
            nodes=r.nodes[::-1],
            edges=r.edges[::-1],
            saved=r.saved[::-1],
            replacements=r.replacements[::-1],
            resources=replace(
                r.resources,
                capabilities=replace(
                    r.resources.capabilities,
                    requirements=r.resources.capabilities.requirements[::-1],
                    qualifications=r.resources.capabilities.qualifications[::-1],
                ),
            ),
        )
        self.assertEqual(original, replan(reverse))

    def test_work_search_and_input_bounds_fail_closed(self):
        r = fixture()
        for changed in [
            replace(r, limits=Limits(work_units=1)),
            replace(r, limits=Limits(expansions=1)),
            replace(r, nodes=r.nodes * 22),
            replace(r, saved=r.saved * 60),
            replace(r, edges=r.edges * 129),
        ]:
            result = replan(changed)
            self.assertFalse(
                result.options
                or result.calculation_complete
                or result.coverage_complete
            )
            self.assertEqual(result.proposal_fingerprint, "")

    def test_horizon_overflow_not_partial_complete(self):
        r = fixture(100)
        result = replan(r)
        self.assertFalse(result.options or result.calculation_complete)
        self.assertIn("RESOURCE_OR_CAPACITY_UNFILLED", reasons(result))

    def test_missing_partial_or_foreign_replacement_scope(self):
        r = fixture()
        result = replan(replace(r, replacements=r.replacements[1:]))
        self.assertIn("REPLACEMENT_SCOPE_INCOMPLETE", reasons(result))
        self.assertIn(
            "STALE_REPLACEMENT_REVISION",
            reasons(
                replan(
                    replace(
                        r,
                        replacements=(
                            *r.replacements,
                            Replacement("FullDayDraft", 99, 1),
                        ),
                    )
                )
            ),
        )

    def test_explicit_contract_and_coverage_types_required(self):
        r = fixture()
        for changed in (
            replace(r, contract=""),
            replace(r, dependency_coverage_complete=None),
        ):
            self.assertFalse(replan(changed).options)

    def test_immutable_inputs_and_zero_external_effects(self):
        r = fixture(2)
        old = asdict(r)
        with self.assertRaises(FrozenInstanceError):
            r.nodes[0].work_item_id = 9
        with (
            patch("builtins.open", side_effect=AssertionError("file")),
            patch.object(sqlite3, "connect", side_effect=AssertionError("SQL")),
            patch.object(socket, "socket", side_effect=AssertionError("network")),
            patch.object(time, "time", side_effect=AssertionError("clock")),
            patch.object(time, "monotonic", side_effect=AssertionError("clock")),
        ):
            self.assert_complete(replan(r))
        self.assertEqual(asdict(r), old)

    def test_same_branch_proposals_share_employee_and_rig_occupancy(self):
        r = fixture(2)
        c = r.nodes[2]
        alternative = replace(
            c.crews[0], crew_id=2, calendar=replace(c.crews[0].calendar, entity_id=2)
        )
        saved = tuple(
            replace(a, visit=replace(a.visit, crew_id=2))
            if a.visit.work_item_id == 3
            else a
            for a in r.saved
        )
        r = change_node(
            replace(
                r, saved=saved, edges=(r.edges[0], replace(r.edges[1], predecessor=1))
            ),
            3,
            original_crew_id=2,
            crews=(alternative,),
        )
        caps = replace(
            r.resources.capabilities,
            crews=(*r.resources.capabilities.crews, CapabilityCrew(2, "Civil", True)),
        )
        result = replan(replace(r, resources=replace(r.resources, capabilities=caps)))
        self.assert_complete(result)
        b, c = result.options[0].plans[1:]
        self.assertEqual((b.start_date, b.finish_date), ("2026-11-25", "2026-11-26"))
        self.assertEqual(c.start_date, "2026-11-27")
        self.assertTrue(
            any(
                "PersonnelConflicts" in why
                for d in c.skipped_dates
                for why in d.reasons
            )
        )
        self.assertTrue(
            any("RigConflicts" in why for d in c.skipped_dates for why in d.reasons)
        )

    def test_two_independent_alternatives_use_existing_dual_sort(self):
        r = fixture(2)
        n = r.nodes[0]
        slow_dates = {START, "2026-11-27"}
        fast_dates = {"2026-11-24", "2026-11-25"}
        slow = replace(
            n.crews[0],
            calendar=replace(
                n.crews[0].calendar,
                cells=tuple(
                    replace(
                        d,
                        state="Working" if d.local_date in slow_dates else "NotWorking",
                    )
                    for d in n.crews[0].calendar.cells
                ),
            ),
        )
        fast = replace(
            n.crews[0],
            crew_id=2,
            calendar=DayCalendar(
                "Crew",
                2,
                tuple(
                    replace(
                        d,
                        state="Working" if d.local_date in fast_dates else "NotWorking",
                    )
                    for d in n.crews[0].calendar.cells
                ),
            ),
        )
        r = change_node(r, 1, crews=(slow, fast))
        caps = replace(
            r.resources.capabilities,
            crews=(*r.resources.capabilities.crews, CapabilityCrew(2, "Civil", True)),
        )
        r = replace(r, resources=replace(r.resources, capabilities=caps))
        finish, start = replan(r), replan(replace(r, order="EarliestStart"))
        self.assert_complete(finish)
        self.assert_complete(start)
        self.assertEqual(len(finish.options), 2)
        self.assertEqual(finish.options[0].plans[0].proposed_crew_id, 2)
        self.assertEqual(start.options[0].plans[0].proposed_crew_id, 1)
        limited = replan(replace(r, max_options=1))
        self.assertEqual((len(limited.options), limited.omitted_by_limit), (1, 1))
        self.assertEqual(
            finish,
            replan(
                replace(
                    r, nodes=(replace(r.nodes[0], crews=(fast, slow)), *r.nodes[1:])
                )
            ),
        )

    def test_selected_stale_rig_claim_is_not_implicitly_freed(self):
        r = fixture(2)
        first = r.saved[0]
        rig = RigVisit(
            first.visit,
            None,
            1,
            False,
            False,
            1,
            1,
            True,
            "2026-11-24",
            2,
            recorded_work_item_id=99,
            recorded_project_id=99,
        )
        r = replace(r, saved=(replace(first, rig=rig), *r.saved[1:]))
        result = replan(r)
        self.assert_complete(result)
        self.assertIn(rig, result.protected_rig_claims)
        self.assertNotIn(
            "2026-11-24",
            [a.visit.local_date for a in result.options[0].plans[0].proposed],
        )

    def test_actual_unrelated_rig_occupancy_is_checked(self):
        r = fixture(2)
        visit = DailyStaffedVisit(
            "FullDayDraft", 99, 99, 99, 2, START, 1, "Draft", True, (2,)
        )
        rig = RigVisit(visit, None, 1, True, True, 1, 1)
        saved = Arrangement(visit, "Synthetic actual Rig retained", rig)
        result = replan(replace(r, saved=(*r.saved, saved)))
        self.assert_complete(result)
        self.assertEqual(result.options[0].plans[0].start_date, "2026-11-24")
        self.assertIn(saved, result.protected_assignments)

    def test_full_lock_preserves_actual_rig_notes_and_cancelled_state(self):
        r = change_node(fixture(2), 2, locks=Locks(True, None, None, True))
        saved = tuple(
            replace(a, rig=RigVisit(a.visit, None, 1, True, True, 1, 1))
            if a.visit.work_item_id == 2
            else a
            for a in r.saved
        )
        cancelled = Arrangement(
            DailyStaffedVisit(
                "FullDayDraft", 99, 2, 2, 1, "2026-12-04", 2, "Cancelled", True, (1,)
            ),
            "Synthetic cancelled history retained",
        )
        result = replan(replace(r, saved=(*saved, cancelled)))
        self.assert_complete(result)
        expected = tuple(
            sorted(
                (a for a in (*saved, cancelled) if a.visit.work_item_id == 2),
                key=lambda a: a.visit.key,
            )
        )
        self.assertEqual(result.options[0].plans[1].proposed, expected)

    def test_full_lock_unknown_calendar_needs_review(self):
        r = change_node(fixture(2), 2, locks=Locks(True, None, None, True))
        cal = replace(r.nodes[1].project_calendar, cells=())
        result = replan(change_node(r, 2, project_calendar=cal))
        self.assertFalse(result.options)
        self.assertTrue(
            any(
                d.state == "Needs Review" and d.reason == "FULL_LOCK_CALENDAR_CONFLICT"
                for d in result.diagnostics
            )
        )

    def test_resource_scope_incomplete_is_not_complete_coverage(self):
        r = fixture(2)
        result = replan(
            replace(r, resources=replace(r.resources, scope_complete=False))
        )
        self.assertFalse(result.coverage_complete)
        self.assertEqual(result.status, "Needs Review")
        self.assertIn("RESOURCE_SCOPE_INCOMPLETE", reasons(result))
        self.assertFalse(result.applyable or result.publishable)

    def test_known_inactive_rig_and_inspection_out_of_service(self):
        for kind in ("Inspection", "OutOfService"):
            r = fixture(2)
            condition = RigCondition(1, 1, kind, START, END, "Active", 2)
            with self.subTest(kind=kind):
                self.assertFalse(
                    replan(
                        replace(
                            r, resources=replace(r.resources, conditions=(condition,))
                        )
                    ).options
                )
        r = fixture(2)
        self.assertFalse(
            replan(
                replace(
                    r,
                    resources=replace(
                        r.resources, rigs=(replace(r.resources.rigs[0], active=False),)
                    ),
                )
            ).options
        )

    def test_missing_node_coverage_and_traversal_fail_closed(self):
        r = fixture()
        for changed in (
            replace(r, traversal_order=(1, 2)),
            replace(r, traversal_order=(1, 1, 2, 3)),
            replace(r, changed_work_item_ids=(99,)),
            replace(r, nodes=(r.nodes[0], r.nodes[0])),
        ):
            self.assertFalse(replan(changed).options)

    def test_input_and_output_byte_limits_discard_partial_results(self):
        r = fixture(2)
        with patch("rigarus_backend.replanning.MAX_INPUT_BYTES", 32):
            result = replan(r)
            self.assertFalse(result.options or result.calculation_complete)
            self.assertIn("INPUT_BYTES_LIMIT", reasons(result))
        with patch("rigarus_backend.replanning.MAX_OUTPUT_BYTES", 2000):
            result = replan(r)
            self.assertFalse(result.options or result.calculation_complete)
            self.assertIn("OUTPUT_LIMIT", reasons(result))

    def test_large_graph_has_bounded_work_and_never_partial_success(self):
        r = fixture(2)
        nodes = (
            *r.nodes,
            *(
                replace(
                    r.nodes[0],
                    work_item_id=i,
                    project_id=i,
                    project_calendar=replace(r.nodes[0].project_calendar, entity_id=i),
                )
                for i in range(4, 65)
            ),
        )
        edges = tuple(
            Dependency(i, i + 1, "FinishToStart", 0, "CalendarDaysAfterFinish")
            for i in range(1, 64)
        )
        r = replace(r, nodes=nodes, edges=edges, traversal_order=tuple(range(1, 65)))
        result = replan(r)
        self.assertFalse(
            result.options or result.calculation_complete or result.coverage_complete
        )
        self.assertLessEqual(result.work_units, r.limits.work_units)
        self.assertIn("NODE_EVIDENCE_LIMIT", reasons(result))

    def test_parent_and_resource_identity_mismatch_fails_closed(self):
        r = fixture(2)
        bad = replace(r.saved[0], visit=replace(r.saved[0].visit, project_id=99))
        self.assertIn(
            "WRONG_PARENT_PROJECT",
            reasons(replan(replace(r, saved=(bad, *r.saved[1:])))),
        )
        caps = replace(
            r.resources.capabilities,
            work_items=(
                replace(r.resources.capabilities.work_items[0], project_id=99),
                *r.resources.capabilities.work_items[1:],
            ),
        )
        self.assertIn(
            "RESOURCE_PARENT_MISMATCH",
            reasons(
                replan(replace(r, resources=replace(r.resources, capabilities=caps)))
            ),
        )

    def test_conflicting_availability_sources_fail_instead_of_last_value_wins(self):
        r = fixture(2)
        drivers = (
            replace(
                r.resources.drivers[0],
                facts=tuple(
                    replace(f, availability_state="Unavailable")
                    for f in r.resources.drivers[0].facts
                ),
            ),
        )
        result = replan(replace(r, resources=replace(r.resources, drivers=drivers)))
        self.assertIn("INCONSISTENT_EMPLOYEE_EVIDENCE", reasons(result))
        self.assertFalse(result.options)


if __name__ == "__main__":
    unittest.main()
