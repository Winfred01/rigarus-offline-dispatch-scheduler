"""Real synthetic SQLite -> one coherent detached chain, never customer data."""

import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from dataclasses import FrozenInstanceError, asdict, replace
from datetime import date
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from migration_fixture import remove_draft_restore_schema
from rigarus_backend import storage, replanning_snapshot as adapter
from rigarus_backend.assignment_store import AssignmentStore
from rigarus_backend.assignments import AssignmentDraft
from rigarus_backend.availability import range_dates
from rigarus_backend.capability_validation import CapabilityRequirements
from rigarus_backend.daily_calendar_store import DailyCalendarStore
from rigarus_backend.daily_calendars import DailyInput
from rigarus_backend.daily_capability_store import (
    DailyCapabilityStore,
    DailyCapabilityInput,
)
from rigarus_backend.daily_driver_store import (
    DailyDriverApprovalStore,
    DailyDriverApprovalDraft,
)
from rigarus_backend.daily_rig_store import (
    DailyRigStore,
    RigAllocationInput,
    RigPeriodInput,
)
from rigarus_backend.daily_weekend_consent import WeekendContext
from rigarus_backend.daily_weekend_store import WeekendConsentStore, WeekendDecision
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.day_draft_store import DayDraftStore
from rigarus_backend.day_drafts import DayDraft, ConfirmedRemainingDays
from rigarus_backend.day_personnel_validation import ProposedDayMembers
from rigarus_backend.day_rig_proposal import ProposedDayRig
from rigarus_backend.project_store import ProjectStore
from rigarus_backend.projects import ProjectDraft, WorkItemDraft, WorkType
from rigarus_backend.recommendation_adapter import (
    SnapshotReadError,
    SnapshotContextError,
    SnapshotNotFound,
)
from rigarus_backend.replanning import CONTRACT, Dependency, Locks, Replacement
from rigarus_backend.replanning_snapshot import (
    CrewChoice,
    NodeInput,
    ReplanningQuery,
    build_replanning_snapshot,
    check_replanning_freshness,
    replan_from_snapshot,
)
from rigarus_backend.rig_store import RigStore
from rigarus_backend.rigs import RigDraft
from rigarus_backend.roster import CrewDraft, EmployeeDraft
from rigarus_backend.roster_store import CrewStore, EmployeeStore

START, END = "2026-11-23", "2026-12-18"


class ReplanningSnapshotTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="synthetic-chain-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.database = self.root / "synthetic # chain.db"
        storage.initialize_database(self.database)
        with closing(storage.connect(self.database)) as c:
            self.identity = c.execute(
                "SELECT ProfileId FROM DayEditorWorkspace WHERE Id=1"
            ).fetchone()[0]
        self.crew = CrewStore(self.database).save(
            CrewDraft("Synthetic chain Crew", "Civil")
        )
        self.other_crew = CrewStore(self.database).save(
            CrewDraft("Synthetic unrelated Crew", "Civil")
        )
        self.worker = EmployeeStore(self.database).save(
            EmployeeDraft("Synthetic chain worker", self.crew.id, 2, True)
        )
        self.rig = RigStore(self.database).save(
            RigDraft(
                "SYN-CHAIN-R1", "Synthetic vehicle", "Synthetic note", self.crew.id
            )
        )
        self.projects = [
            ProjectStore(self.database).save(
                ProjectDraft(
                    f"SYN-CHAIN-{i}",
                    f"000{i}",
                    f"Synthetic site {i}",
                    [WorkItemDraft(None, WorkType.CIVIL, 1, 99)],
                )
            )
            for i in range(1, 5)
        ]
        self.works = [p.work_items[0] for p in self.projects]
        for scope, identity in [
            ("Crew", self.crew.id),
            *(("Project", p.id) for p in self.projects[:3]),
        ]:
            self.daily(scope, identity, START, END, "Working")
            for start, end in (
                ("2026-11-28", "2026-11-29"),
                ("2026-12-05", "2026-12-06"),
                ("2026-12-12", "2026-12-13"),
            ):
                self.daily(scope, identity, start, end, "NotWorking")
        self.daily("Employee", self.worker.id, START, END, "Available")
        self.driver("Active")
        for work in self.works[:3]:
            self.capability(
                "WorkItem",
                work.id,
                CapabilityRequirements(1, (0, 1, 0), "Exact", (("SYN-Q", 1),)),
            )
        self.capability("Employee", self.worker.id, "Verified", "SYN-Q")
        working = [
            d for d in range_dates(START, END) if date.fromisoformat(d).weekday() < 5
        ]
        self.days = []
        for work, dates in zip(self.works, (working[:5], working[5:7], working[7:9])):
            for day in dates:
                self.days.append(
                    DayDraftStore(self.database).save(
                        DayDraft(
                            work.id,
                            self.crew.id,
                            day,
                            f"Synthetic saved {work.id}/{day}",
                            (self.worker.id,),
                        )
                    )
                )
        self.legacy = AssignmentStore(self.database).save(
            AssignmentDraft(
                self.works[3].id,
                self.other_crew.id,
                "2026-11-24",
                "AM",
                "Synthetic legacy note preserved",
            )
        )
        choice = CrewChoice(
            self.crew.id,
            tuple(
                ProposedDayMembers(d, (self.worker.id,))
                for d in range_dates(START, END)
            ),
            tuple(
                ProposedDayRig(
                    d, self.rig.id, True, "Explicit synthetic dated proposal"
                )
                for d in range_dates(START, END)
            ),
        )
        self.query = ReplanningQuery(
            CONTRACT,
            self.identity,
            START,
            END,
            tuple(
                NodeInput(
                    w.id,
                    p.id,
                    self.crew.id,
                    ConfirmedRemainingDays(8 if i == 0 else 2, True),
                    START,
                    (choice,),
                    Locks(True, None, None, False),
                    ConfirmedRemainingDays(5 if i == 0 else 2, True),
                )
                for i, (w, p) in enumerate(zip(self.works[:3], self.projects[:3]))
            ),
            tuple(
                Dependency(
                    self.works[i].id,
                    self.works[i + 1].id,
                    "FinishToStart",
                    0,
                    "CalendarDaysAfterFinish",
                )
                for i in (0, 1)
            ),
            (self.works[0].id,),
            tuple(w.id for w in self.works[:3]),
            True,
            tuple(
                Replacement("FullDayDraft", d["id"], d["revision"]) for d in self.days
            ),
        )

    def daily(self, scope, identity, start, end, state):
        store = DailyCalendarStore(self.database)
        old = store.read(scope, identity, start, end)
        return store.save(
            scope,
            identity,
            DailyInput(start, end, state, True, True, "Synthetic source input"),
            old["revision"],
            old["review_token"],
        )

    def driver(self, state):
        store = DailyDriverApprovalStore(self.database)
        old = store.read(self.worker.id, START, END)
        return store.save(
            self.worker.id,
            DailyDriverApprovalDraft(
                START, END, state, True, True, "Synthetic company assertion", True
            ),
            old["revision"],
            old["review_token"],
        )

    def capability(self, scope, identity, value, code=""):
        store = DailyCapabilityStore(self.database)
        old = store.read(scope, identity, code, START, END)
        return store.save(
            scope,
            identity,
            code,
            value,
            DailyCapabilityInput(
                START, END, True, True, "Synthetic source requirement", True
            ),
            old["revision"],
            old["review_token"],
        )

    def snapshot(self, **changes):
        return build_replanning_snapshot(self.database, replace(self.query, **changes))

    def dump(self):
        with closing(storage.connect(self.database, read_only=True)) as c:
            return logical_digest(c)

    def edit_first(self):
        row = self.days[0]
        return DayDraftStore(self.database).save(
            DayDraft(
                row["work_item_id"],
                row["crew_id"],
                row["local_date"],
                "Synthetic later note",
                (self.worker.id,),
            ),
            row["id"],
            row["revision"],
        )

    def assert_stale(self, before):
        self.assertEqual(
            check_replanning_freshness(self.database, before).status, "Stale"
        )

    def test_real_delay_and_advance_use_persisted_calendars_and_raw_resources(self):
        for days, expected in (
            (
                8,
                [
                    (START, "2026-12-02"),
                    ("2026-12-03", "2026-12-04"),
                    ("2026-12-07", "2026-12-08"),
                ],
            ),
            (
                2,
                [
                    (START, "2026-11-24"),
                    ("2026-11-25", "2026-11-26"),
                    ("2026-11-27", "2026-11-30"),
                ],
            ),
        ):
            nodes = tuple(
                replace(n, remaining=ConfirmedRemainingDays(days, True))
                if n.work_item_id == self.works[0].id
                else n
                for n in self.query.nodes
            )
            snap = self.snapshot(nodes=nodes)
            result = replan_from_snapshot(snap)
            self.assertTrue(result.calculation_complete, result.diagnostics)
            self.assertEqual(
                [(p.start_date, p.finish_date) for p in result.options[0].plans],
                expected,
            )
            self.assertTrue(
                snap.request.resources.drivers[0].facts[0].company_confirmed
            )
            self.assertEqual(result.validation_status, "Pending")
            self.assertFalse(
                result.applyable
                or result.publishable
                or snap.applyable
                or snap.publishable
            )
            self.assertEqual(result.freshness, "Not checked")
            self.assertEqual(snap.work_info[0].estimated_half_days, 99)
            self.assertEqual(
                result.options[0].plans[0].previous_confirmed_remaining_days, 5
            )

    def test_exact_typed_notes_same_integer_id_and_unrelated_records_preserved(self):
        before = self.dump()
        snap = self.snapshot()
        result = replan_from_snapshot(snap)
        typed = {
            (a.visit.record_kind, a.visit.record_id): a for a in snap.request.saved
        }
        self.assertEqual(self.days[0]["id"], self.legacy.id)
        self.assertEqual(
            typed["LegacyHalfDay", self.legacy.id].notes,
            "Synthetic legacy note preserved",
        )
        self.assertEqual(
            typed["FullDayDraft", self.days[0]["id"]].notes, self.days[0]["notes"]
        )
        self.assertIn(
            typed["LegacyHalfDay", self.legacy.id], result.protected_assignments
        )
        self.assertEqual(before, self.dump())

    def test_one_query_only_connection_and_no_business_or_history_writes(self):
        before = self.dump()
        connect = storage.connect
        calls, writes = [], []
        denied = {
            sqlite3.SQLITE_INSERT,
            sqlite3.SQLITE_UPDATE,
            sqlite3.SQLITE_DELETE,
            sqlite3.SQLITE_CREATE_TABLE,
            sqlite3.SQLITE_DROP_TABLE,
            sqlite3.SQLITE_ALTER_TABLE,
        }

        def observed(path, *, read_only=False):
            calls.append((path, read_only))
            c = connect(path, read_only=read_only)
            self.assertEqual(c.execute("PRAGMA query_only").fetchone(), (1,))

            def authorize(action, a, b, database, source):
                if action in denied:
                    writes.append((action, a, b))
                    return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK

            c.set_authorizer(authorize)
            return c

        with patch.object(adapter.storage, "connect", side_effect=observed):
            snap = self.snapshot()
        self.assertEqual(calls, [(self.database, True)])
        self.assertFalse(writes)
        replan_from_snapshot(snap)
        self.assertEqual(before, self.dump())
        with closing(connect(self.database, read_only=True)) as c:
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_current_reopen_and_checkpoint_are_logical_not_wal_byte_checks(self):
        before = self.snapshot()
        self.assertEqual(
            check_replanning_freshness(self.database, before).status, "Current"
        )
        with closing(storage.connect(self.database)) as c:
            c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        self.assertEqual(
            check_replanning_freshness(self.database, before).status, "Current"
        )
        self.assertEqual(before, self.snapshot())
        with self.assertRaises(FrozenInstanceError):
            before.database_identity = "changed"

    def test_note_and_revision_edit_stales_and_old_replacement_is_not_accepted(self):
        before = self.snapshot()
        self.edit_first()
        self.assert_stale(before)
        result = replan_from_snapshot(self.snapshot())
        self.assertFalse(result.options)
        self.assertIn(
            "STALE_REPLACEMENT_REVISION", [d.reason for d in result.diagnostics]
        )

    def test_legacy_note_edit_is_observed_even_without_staffing_or_revision_change(
        self,
    ):
        before = self.snapshot()
        with closing(storage.connect(self.database)) as c, c:
            c.execute(
                "UPDATE DraftAssignments SET Notes=? WHERE Id=?",
                ("Synthetic legacy note edit", self.legacy.id),
            )
        self.assert_stale(before)

    def test_site_labels_and_actual_person_metadata_stale(self):
        for table, column, identity in (
            ("Projects", "SiteName", self.projects[0].id),
            ("Employees", "Name", self.worker.id),
        ):
            before = self.snapshot()
            with closing(storage.connect(self.database)) as c, c:
                c.execute(
                    f"UPDATE {table} SET {column}=? WHERE Id=?",
                    ("Synthetic changed label", identity),
                )
            self.assert_stale(before)

    def test_daily_calendars_availability_driver_capability_and_rig_stale(self):
        changes = [
            lambda: self.daily(
                "Project", self.projects[0].id, START, START, "NotWorking"
            ),
            lambda: self.daily(
                "Crew", self.crew.id, "2026-11-24", "2026-11-24", "NotWorking"
            ),
            lambda: self.daily("Employee", self.worker.id, START, START, "Unavailable"),
            lambda: self.driver("Suspended"),
            lambda: self.capability(
                "WorkItem",
                self.works[0].id,
                CapabilityRequirements(2, (0, 1, 0), "Exact", (("SYN-Q", 1),)),
            ),
            lambda: self.capability("Employee", self.worker.id, "NotVerified", "SYN-Q"),
            lambda: DailyRigStore(self.database).save_period(
                self.rig.id,
                "Maintenance",
                RigPeriodInput(START, START, "Active", True, "Synthetic maintenance"),
            ),
        ]
        for change in changes:
            before = self.snapshot()
            change()
            self.assert_stale(before)

    def test_weekend_consent_is_observed_not_inherited(self):
        before = self.snapshot()
        context = WeekendContext(
            self.works[0].id,
            self.projects[0].id,
            self.crew.id,
            "2026-11-28",
            (self.worker.id,),
        )
        WeekendConsentStore(self.database).save_planned(
            context,
            self.worker.id,
            WeekendDecision("Declined", True, True, "Synthetic decision"),
            0,
        )
        self.assert_stale(before)
        self.assertEqual(self.snapshot().request.resources.consent[0].state, "Declined")

    def test_known_driver_conflict_excludes_complete_options(self):
        self.driver("Suspended")
        result = replan_from_snapshot(self.snapshot())
        self.assertFalse(result.options)
        self.assertTrue(any("ApprovedDriver" in d.reason for d in result.diagnostics))

    def test_supplied_graph_locks_and_days_are_not_persisted_policy(self):
        before = self.snapshot()
        self.assertIn("not stored", before.dependency_source)
        changed = self.snapshot(
            edges=(replace(self.query.edges[0], lag=1), self.query.edges[1])
        )
        self.assertNotEqual(before.input_fingerprint, changed.input_fingerprint)
        nodes = tuple(
            replace(n, locks=None, previous_remaining=None)
            if n.work_item_id == self.works[0].id
            else n
            for n in self.query.nodes
        )
        missing = self.snapshot(nodes=nodes)
        self.assertNotEqual(before.input_fingerprint, missing.input_fingerprint)
        result = replan_from_snapshot(missing)
        self.assertFalse(result.options)
        self.assertIn("LOCK_EVIDENCE_UNKNOWN", [d.reason for d in result.diagnostics])
        # Current compares exactly the retained supplied query, not external graph truth.
        self.assertEqual(
            check_replanning_freshness(self.database, before).status, "Current"
        )

    def test_input_order_deterministic_and_no_query_mutation(self):
        old = asdict(self.query)
        before = self.snapshot()
        reverse = self.snapshot(
            nodes=tuple(reversed(self.query.nodes)),
            edges=tuple(reversed(self.query.edges)),
            replacements=tuple(reversed(self.query.replacements)),
        )
        self.assertEqual(before, reverse)
        self.assertEqual(replan_from_snapshot(before), replan_from_snapshot(reverse))
        self.assertEqual(old, asdict(self.query))

    def test_missing_actual_choices_never_inherit_saved_staff_or_rig(self):
        nodes = tuple(
            replace(
                n, choices=tuple(replace(c, members=(), rigs=()) for c in n.choices)
            )
            for n in self.query.nodes
        )
        result = replan_from_snapshot(self.snapshot(nodes=nodes))
        self.assertTrue(result.calculation_complete, result.diagnostics)
        for plan in result.options[0].plans:
            for a in plan.proposed:
                self.assertFalse(a.visit.staffing_configured)
                self.assertEqual(a.visit.employee_ids, ())
                self.assertIsNone(a.rig.actual_rig_id)
            self.assertTrue(
                any(c.state == "Pending" for _, checks in plan.checks for c in checks)
            )

    def test_missing_availability_stays_pending_and_missing_coverage_is_not_empty_graph(
        self,
    ):
        self.daily("Employee", self.worker.id, START, END, "Unknown")
        result = replan_from_snapshot(self.snapshot())
        self.assertTrue(result.calculation_complete, result.diagnostics)
        self.assertTrue(
            all(
                c.state == "Pending"
                for p in result.options[0].plans
                for _, checks in p.checks
                for c in checks
                if c.check == "EmployeeAvailability"
            )
        )
        incomplete = replan_from_snapshot(
            self.snapshot(dependency_coverage_complete=False)
        )
        self.assertFalse(incomplete.options or incomplete.coverage_complete)
        self.assertIn(
            "UNSUPPORTED_DEPENDENCY_COVERAGE",
            [d.reason for d in incomplete.diagnostics],
        )

    def test_identity_wrong_parent_and_missing_nominee_fail_without_false_current(self):
        with self.assertRaises(SnapshotContextError):
            self.snapshot(expected_database_identity=str(uuid4()))
        bad = replace(self.query.nodes[0], expected_project_id=self.projects[3].id)
        with self.assertRaises(SnapshotContextError):
            self.snapshot(nodes=(bad, *self.query.nodes[1:]))
        choice = replace(
            self.query.nodes[0].choices[0],
            members=(ProposedDayMembers(START, (9999,)),),
        )
        with self.assertRaises(SnapshotNotFound):
            self.snapshot(
                nodes=(
                    replace(self.query.nodes[0], choices=(choice,)),
                    *self.query.nodes[1:],
                )
            )

    def test_active_target_outside_horizon_rejects_instead_of_truncating(self):
        before = self.snapshot()
        DayDraftStore(self.database).save(
            DayDraft(
                self.works[1].id,
                self.crew.id,
                "2027-01-04",
                "Synthetic outside target",
                (self.worker.id,),
            )
        )
        with self.assertRaisesRegex(
            SnapshotContextError, "TARGET_FULL_DAY_SCOPE_OUTSIDE_HORIZON"
        ):
            self.snapshot()
        self.assert_stale(before)

    def test_outside_horizon_stale_rig_claim_fails_closed(self):
        row = DayDraftStore(self.database).save(
            DayDraft(
                self.works[3].id,
                self.other_crew.id,
                "2026-11-25",
                "Synthetic unrelated Rig claim",
                None,
            )
        )
        DailyRigStore(self.database).save_allocation(
            "FullDayDraft",
            row["id"],
            RigAllocationInput(
                self.rig.id,
                self.rig.id,
                False,
                True,
                True,
                "Synthetic recorded claim",
                0,
            ),
            1,
            0,
        )
        DayDraftStore(self.database).save(
            DayDraft(
                self.works[3].id,
                self.other_crew.id,
                "2027-01-04",
                "Synthetic moved outside",
                None,
            ),
            row["id"],
            1,
        )
        with self.assertRaisesRegex(
            SnapshotContextError, "OUTSIDE_HORIZON_RIG_CLAIM_UNSUPPORTED"
        ):
            self.snapshot()

    def test_concurrent_wal_edit_cannot_mix_per_node_sources(self):
        before = self.snapshot()
        reached, completed = threading.Event(), threading.Event()
        errors = []

        def writer():
            try:
                if not reached.wait(10):
                    raise AssertionError("Reader did not pin")
                self.edit_first()
            except Exception as e:
                errors.append(e)
            finally:
                completed.set()

        thread = threading.Thread(target=writer)
        thread.start()
        self.addCleanup(thread.join, 15)
        reader = adapter._read_day_sources
        called = []

        def intercept(*args):
            value = reader(*args)
            if not called:
                called.append(True)
                reached.set()
                self.assertTrue(completed.wait(10))
            return value

        with patch.object(adapter, "_read_day_sources", side_effect=intercept):
            pinned = self.snapshot()
        thread.join(15)
        self.assertFalse(errors or thread.is_alive(), errors)
        self.assertEqual(before, pinned)
        self.assert_stale(pinned)

    def test_path_copy_same_uuid_stales_without_a_global_version(self):
        before = self.snapshot()
        copied = self.root / "synthetic copied.db"
        with (
            closing(storage.connect(self.database, read_only=True)) as source,
            closing(sqlite3.connect(copied)) as target,
        ):
            source.backup(target)
        self.assertEqual(check_replanning_freshness(copied, before).status, "Stale")

    def test_unobserved_owner_is_not_global_stale_but_native_revision_is(self):
        before = self.snapshot()
        EmployeeStore(self.database).save(
            EmployeeDraft("Synthetic unobserved employee", self.other_crew.id, 1, False)
        )
        self.assertEqual(
            check_replanning_freshness(self.database, before).status, "Current"
        )
        self.daily("Employee", self.worker.id, "2027-01-04", "2027-01-04", "Available")
        self.assert_stale(before)

    def test_missing_file_corrupt_old_future_schema_are_errors_and_never_initialize(
        self,
    ):
        before = self.snapshot()
        missing = self.root / "not-created.db"
        with self.assertRaises(SnapshotReadError):
            check_replanning_freshness(missing, before)
        self.assertFalse(missing.exists())
        corrupt = self.root / "synthetic-corrupt.db"
        corrupt.write_text("Synthetic invalid database", encoding="utf-8")
        with self.assertRaises(SnapshotReadError):
            build_replanning_snapshot(corrupt, self.query)
        with closing(storage.connect(self.database)) as c, c:
            c.execute("CREATE TABLE SyntheticFuture(Id INTEGER)")
        with self.assertRaisesRegex(SnapshotReadError, "DATABASE_SCHEMA_UNSUPPORTED"):
            self.snapshot()
        with closing(storage.connect(self.database)) as c, c:
            c.execute("DROP TABLE SyntheticFuture")
            remove_draft_restore_schema(c)
        with self.assertRaisesRegex(SnapshotReadError, "DATABASE_SCHEMA_UNSUPPORTED"):
            check_replanning_freshness(self.database, before)

    def test_source_limits_deadline_and_unknown_read_errors_fail_closed(self):
        before = self.snapshot()
        with patch.object(adapter, "MAX_SOURCE_BYTES", 100):
            with self.assertRaisesRegex(SnapshotReadError, "READ_LIMIT_EXCEEDED"):
                self.snapshot()
        with patch.object(adapter, "READ_SECONDS", -1):
            with self.assertRaisesRegex(SnapshotReadError, "READ_DEADLINE_EXCEEDED"):
                self.snapshot()
        with patch.object(
            adapter,
            "_read_day_sources",
            side_effect=sqlite3.OperationalError("Synthetic unexpected failure"),
        ):
            with self.assertRaisesRegex(SnapshotReadError, "DATABASE_READ_FAILED"):
                check_replanning_freshness(self.database, before)

    def test_shared_read_budget_does_not_reset_between_workitems(self):
        original = adapter.ReadBudget
        budgets = []

        class SmallBudget(original):
            def __init__(self, connection):
                super().__init__(connection)
                self.remaining = 1000
                budgets.append(self)

        with patch.object(adapter, "ReadBudget", SmallBudget):
            with self.assertRaisesRegex(SnapshotReadError, "READ_LIMIT_EXCEEDED"):
                self.snapshot()
        self.assertEqual(len(budgets), 1)

    def test_nested_review_bound_precedes_normalization_and_database_open(self):
        heavy = replace(
            self.query.nodes[0].choices[0],
            members=tuple(
                ProposedDayMembers(d, tuple(range(1, 401)))
                for d in range_dates(START, END)
            ),
        )
        node = replace(self.query.nodes[0], choices=(heavy,))
        with patch.object(
            adapter.storage, "connect", side_effect=AssertionError("Must not open")
        ):
            with self.assertRaisesRegex(ValueError, "REVIEW_INPUT_LIMIT"):
                self.snapshot(nodes=(node, *self.query.nodes[1:]))

    def test_current_review_changes_stale_before_read_not_external_policy_truth(self):
        before = self.snapshot()
        node = replace(
            self.query.nodes[0], locks=Locks(True, START, self.crew.id, False)
        )
        variants = [
            replace(
                self.query,
                edges=(replace(self.query.edges[0], lag=1), self.query.edges[1]),
            ),
            replace(self.query, nodes=(node, *self.query.nodes[1:])),
            replace(self.query, order="EarliestStart"),
            replace(self.query, max_options=1),
            replace(self.query, dependency_coverage_complete=False),
            replace(self.query, replacements=()),
            replace(
                self.query,
                nodes=(
                    replace(
                        self.query.nodes[0], remaining=ConfirmedRemainingDays(2, True)
                    ),
                    *self.query.nodes[1:],
                ),
            ),
        ]
        with patch.object(
            adapter.storage, "connect", side_effect=AssertionError("No read needed")
        ):
            for query in variants:
                changed = check_replanning_freshness(self.database, before, query=query)
                self.assertEqual(
                    (changed.status, changed.reason), ("Stale", "REVIEW_INPUTS_CHANGED")
                )
            with self.assertRaises(ValueError):
                check_replanning_freshness(self.database, before, query={})
        self.assertEqual(
            check_replanning_freshness(self.database, before, query=self.query).status,
            "Current",
        )

    def test_busy_read_reports_error_without_current(self):
        before = self.snapshot()
        with closing(sqlite3.connect(self.database)) as locker:
            locker.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            self.assertEqual(
                locker.execute("PRAGMA journal_mode=DELETE").fetchone(), ("delete",)
            )
            locker.execute("BEGIN EXCLUSIVE")
            try:
                with self.assertRaisesRegex(SnapshotReadError, "DATABASE_BUSY"):
                    check_replanning_freshness(self.database, before)
            finally:
                locker.rollback()

    def test_actual_saved_rig_cancelled_notes_and_history_are_retained(self):
        first = self.days[0]
        DailyRigStore(self.database).save_allocation(
            "FullDayDraft",
            first["id"],
            RigAllocationInput(
                self.rig.id, self.rig.id, True, True, True, "Synthetic saved Rig", 0
            ),
            1,
            0,
        )
        last = self.days[-1]
        DayDraftStore(self.database).cancel(last["id"], 1)
        query = replace(
            self.query,
            replacements=tuple(
                x for x in self.query.replacements if x.record_id != last["id"]
            ),
        )
        before = self.dump()
        snap = build_replanning_snapshot(self.database, query)
        typed = {
            (a.visit.record_kind, a.visit.record_id): a for a in snap.request.saved
        }
        self.assertEqual(
            typed["FullDayDraft", first["id"]].rig.actual_rig_id, self.rig.id
        )
        cancelled = typed["FullDayDraft", last["id"]]
        self.assertEqual(cancelled.visit.status, "Cancelled")
        self.assertEqual(cancelled.notes, last["notes"])
        result = replan_from_snapshot(snap)
        self.assertTrue(result.calculation_complete, result.diagnostics)
        self.assertIn(cancelled, result.protected_assignments)
        self.assertEqual(before, self.dump())

    def test_invalid_contract_and_untyped_inputs_do_not_read(self):
        with patch.object(
            adapter.storage, "connect", side_effect=AssertionError("No read")
        ):
            for changes in (
                dict(contract="production-default"),
                dict(expected_database_identity="invalid"),
                dict(dependency_coverage_complete=1),
                dict(start_date="2026-02-30"),
                dict(nodes=list(self.query.nodes)),
            ):
                with self.assertRaises(ValueError):
                    self.snapshot(**changes)
            with self.assertRaises(ValueError):
                build_replanning_snapshot(str(self.database), self.query)


if __name__ == "__main__":
    unittest.main()
