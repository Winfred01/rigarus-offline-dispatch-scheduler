"""A-M1 pure models and source contracts: never create/open a SQLite database.

Run this module and the explicitly reviewed O2 Mock class, not full discovery.
"""

import ast
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch

import am1_employee_contract as employee
from am1_identity_candidate import BOUNDARIES, compare_candidate
from rigarus_backend import offline_lab_migration as lab
from rigarus_backend import schema_registry as registry
from rigarus_backend.storage import CREATE_ASSIGNMENT_STAFFING
from rigarus_backend.day_migration import CREATE_DAY_DRAFTS
from rigarus_backend.daily_weekend_migration import CREATE_DAILY_WEEKEND
import test_s3_identity_observation as o2


ROOT = Path(__file__).resolve().parents[1]


class PureOnly(unittest.TestCase):
    def setUp(self):
        for target in (
            "sqlite3.connect",
            "subprocess.Popen",
            "rigarus_backend.offline_lab_migration.api",
            "rigarus_backend.offline_lab_migration.construct",
            "rigarus_backend.offline_lab_migration.create_synthetic_profile",
            "rigarus_backend.offline_lab_migration.LabOutput",
        ):
            self.enterContext(
                patch(target, side_effect=AssertionError("A-M1 PURE ONLY"))
            )


class IdentityCandidateTests(PureOnly):
    def setUp(self):
        super().setUp()
        self.before = dict(volume=7, file_id=3, size=8192)
        self.bounds = dict.fromkeys(BOUNDARIES, True)

    def compare(self, **changes):
        return compare_candidate(self.before, self.before | changes, self.bounds)

    def test_size_only_change_is_not_object_replacement_but_legacy_refuses(self):
        result = self.compare(size=16384)
        self.assertFalse(result.legacy_full_equal)
        self.assertTrue(result.stable_equal)
        self.assertFalse(result.size_equal)
        self.assertEqual(result.model_state, "ModelOnly")
        self.assertFalse(result.execution_allowed)

    def test_same_object_and_size_never_grants_execution(self):
        result = self.compare()
        self.assertTrue(result.legacy_full_equal)
        self.assertEqual(result.model_state, "ModelOnly")
        self.assertFalse(result.execution_allowed)

    def test_file_replacement_same_size_refuses(self):
        self.assertEqual(self.compare(file_id=4).model_state, "Blocked")

    def test_volume_replacement_same_file_id_refuses(self):
        self.assertEqual(self.compare(volume=8).model_state, "Blocked")

    def test_live_handle_loss_cannot_be_replaced_by_same_metadata(self):
        self.bounds["live_original_handle"] = False
        self.assertEqual(self.compare().model_state, "Blocked")

    def test_pid_generation_or_owner_thread_session_change_refuses(self):
        for key in ("owner_process_generation", "owner_thread_session"):
            with self.subTest(key=key):
                self.bounds = dict.fromkeys(BOUNDARIES, True) | {key: False}
                self.assertEqual(self.compare().model_state, "Blocked")

    def test_parent_replacement_or_reparse_link_refuses(self):
        for key in ("path_and_all_ancestors", "no_reparse_or_links"):
            with self.subTest(key=key):
                self.bounds = dict.fromkeys(BOUNDARIES, True) | {key: False}
                self.assertEqual(self.compare().model_state, "Blocked")

    def test_unchanged_size_does_not_prove_unchanged_contents(self):
        self.bounds["phase_content_integrity"] = False
        result = self.compare()
        self.assertTrue(result.legacy_full_equal)
        self.assertEqual(result.model_state, "Blocked")

    def test_changed_size_does_not_waive_schema_or_content_checks(self):
        for key in ("schema_profile_history", "phase_content_integrity"):
            self.bounds = dict.fromkeys(BOUNDARIES, True) | {key: False}
            self.assertEqual(self.compare(size=9000).model_state, "Blocked")

    def test_unknown_external_participant_or_inventory_refuses(self):
        for key in ("registered_participants_only", "known_directory_inventory"):
            self.bounds = dict.fromkeys(BOUNDARIES, True) | {key: False}
            self.assertEqual(self.compare(size=9000).model_state, "Blocked")

    def test_all_missing_unknown_or_extra_obligations_refuse(self):
        for key in BOUNDARIES:
            for value in (False, None, "Unknown", 1):
                with self.subTest(key=key, value=value):
                    self.bounds = dict.fromkeys(BOUNDARIES, True) | {key: value}
                    self.assertEqual(self.compare().model_state, "Blocked")
            self.bounds = {k: True for k in BOUNDARIES if k != key}
            self.assertEqual(self.compare().model_state, "Blocked")
        self.bounds = dict.fromkeys(BOUNDARIES, True) | {"unexpected": True}
        self.assertEqual(self.compare().model_state, "Blocked")

    def test_metadata_missing_extra_bool_negative_and_overflow_refuse(self):
        for value in (
            {},
            self.before | {"unexpected": 1},
            self.before | {"size": True},
            self.before | {"size": -1},
            self.before | {"file_id": "3"},
            self.before | {"volume": 2**32},
            self.before | {"file_id": 2**64},
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                compare_candidate(self.before, value, self.bounds)


class OriginalPinsTests(unittest.TestCase):
    """Use the existing O2 Fake Native fixture against unchanged real pins()."""

    def setUp(self):
        o2.IdentityObservationTests.setUp(self)
        self.enterContext(patch("sqlite3.connect", side_effect=AssertionError("NO DB")))
        self.enterContext(
            patch("subprocess.Popen", side_effect=AssertionError("NO CHILD"))
        )

    def test_normal_directory_content_size_change_still_refuses_first_ancestor(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.container.metadata["size"] = 20
            self.assertFalse(held())
            result = self.observed.data
            self.assertEqual(result["first_failed"]["role"], "SourceAncestor")
            self.assertTrue(result["first_failed"]["stable_identity_match"])
            self.assertFalse(result["first_failed"]["mutable_size_match"])

    def test_database_size_change_still_refuses_and_does_not_sample_dbpath(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.db.metadata["size"] = 20
            with patch.object(
                lab, "physical", side_effect=AssertionError("short circuit")
            ):
                self.assertFalse(
                    lab._identity_matches(
                        lambda: True, held, self.db, [7, 3], self.observed
                    )
                )
            self.assertEqual(self.observed.data["conditions"]["DBPath"], "NotEvaluated")

    def test_source_file_replacement_fails_same_size(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.db.metadata["file_id"] += 1
            self.assertFalse(held())
            self.assertFalse(
                self.observed.data["first_failed"]["stable_identity_match"]
            )

    def test_closed_handle_errors_not_model_match(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            with patch.object(lab.Image, "file_id", side_effect=ValueError("closed")):
                with self.assertRaises(ValueError):
                    held()

    def test_fake_native_reparse_refusal_not_swallowed(self):
        with patch.object(lab, "ordinary", side_effect=ValueError("reparse")):
            with self.assertRaises(ValueError):
                with lab.pins(self.db):
                    self.fail("must not enter")

    def test_path_and_handle_identity_disagreement_refuses_during_pin(self):
        with patch.object(lab, "physical", return_value=[7, 999]):
            with self.assertRaises(Exception):
                with lab.pins(self.db):
                    self.fail("must not enter")


class DescriptorStaticTests(PureOnly):
    def objects(self):
        # SQL strings are source-read only. No import/init/connection of storage.
        texts = list(CREATE_ASSIGNMENT_STAFFING) + list(CREATE_DAY_DRAFTS)
        for path in (ROOT / "rigarus_backend").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
            texts.extend(
                n.value
                for n in ast.walk(tree)
                if isinstance(n, ast.Constant) and type(n.value) is str
            )
        result = []
        for name in lab.INDEXES + lab.MEMBER_GUARDS:
            kind = "index" if name in lab.INDEXES else "trigger"
            prefix = "CREATE " + kind.upper() + " " + name + " "
            sql = next(t for t in texts if t.startswith(prefix))
            result.append((kind, name, "source-owned", sql))
        for name in lab.EXTERNAL:
            sql = next(
                s
                for s in CREATE_DAILY_WEEKEND
                if s.startswith("CREATE TRIGGER " + name + " ")
            )
            result.append(("trigger", name, "WeekendConsentChanges", sql))
        return result

    def test_only_three_nullable_targets_and_explicit_rowid_copies(self):
        self.assertEqual(
            lab.TABLES, ("Employees", "AssignmentStaffingMembers", "DayDraftMembers")
        )
        steps = lab.plan(self.objects())["statements"]
        self.assertEqual(len(steps), 23)
        for table, columns, create in zip(
            lab.TABLES, lab.COLUMNS, lab.CREATES, strict=True
        ):
            self.assertIn(
                f"INSERT INTO s3_new_{table} ({columns}) SELECT {columns} FROM {table}",
                steps,
            )
            self.assertIn(
                "HomeCrewIdINTEGERREFERENCESCrews(Id)ONDELETERESTRICT",
                create.replace(" ", ""),
            )
            self.assertNotIn("HomeCrewId INTEGER NOT NULL", create)
        self.assertTrue(all(c.startswith("rowid,") for c in lab.COLUMNS[1:]))

    def test_member_pk_fk_and_employee_checks_not_removed(self):
        for ddl in lab.CREATES[1:]:
            for literal in (
                "PRIMARYKEY(ChangeId,EmployeeId)",
                "EmployeeId INTEGER NOT NULL REFERENCES Employees(Id)",
                "EmployeeName TEXT NOT NULL",
            ):
                self.assertIn(literal.replace(" ", ""), ddl.replace(" ", ""))
        employee_ddl = lab.CREATES[0]
        for literal in (
            "AUTOINCREMENT",
            "CHECK",
            "DriverStatus",
            "ForemanEligible",
            "SkillLevel",
            "Active",
        ):
            self.assertIn(literal, employee_ddl)

    def test_exact_external_and_four_member_triggers_and_three_indexes(self):
        self.assertEqual(
            lab.EXTERNAL, ("WeekendConsentRoster", "WeekendConsentSavedContext")
        )
        self.assertEqual(
            set(lab.MEMBER_GUARDS),
            {f"{t}_No{a}" for t in lab.TABLES[1:] for a in ("Update", "Delete")},
        )
        self.assertEqual(len(lab.INDEXES), 3)
        plan = lab.plan(self.objects())
        self.assertEqual(plan["statements"][-9:], [r[3] for r in self.objects()])

    def test_dependency_omission_or_external_change_refuses(self):
        rows = self.objects()
        for i in range(len(rows)):
            with self.subTest(missing=rows[i][1]), self.assertRaises(Exception):
                lab.plan(rows[:i] + rows[i + 1 :])
        rows[-1] = (*rows[-1][:3], rows[-1][3] + " -- drift")
        with self.assertRaises(Exception):
            lab.plan(rows)

    def test_unknown_object_and_changed_history_rejected_with_passing_mock_baseline(
        self,
    ):
        rows = [
            ("table", name, name, "synthetic source stub")
            for name in registry.SCHEMA21.tables
        ]
        # TEST-ONLY descriptor: establish the baseline before mutating it. No
        # patch to SCHEMA21, registry or actual file/DDL is made.
        modeled = replace(
            registry.SCHEMA21, sha256=hashlib.sha256(repr(rows).encode()).hexdigest()
        )
        history = registry.SCHEMA21.migrations

        class Cursor:
            def __init__(self, rows):
                self.rows = rows

            def fetchall(self):
                return self.rows

            def fetchone(self):
                return self.rows[0] if self.rows else None

            def __iter__(self):
                return iter(self.rows)

        class Connection:
            def execute(self, sql):
                if sql.startswith("SELECT MigrationId"):
                    return Cursor([(m,) for m in history])
                if sql in ("PRAGMA page_count", "PRAGMA page_size"):
                    return Cursor([(1,)])
                if sql == "PRAGMA integrity_check":
                    return Cursor([("ok",)])
                if sql == "PRAGMA foreign_key_check":
                    return Cursor([])
                if sql.startswith("SELECT Id,ProfileId"):
                    return Cursor([(1, "11111111-1111-4111-8111-111111111111")])
                raise AssertionError(sql)

        with patch.object(registry, "schema_rows", return_value=rows):
            self.assertEqual(
                registry._validate(Connection(), (modeled,), exact_objects=True)[0],
                modeled,
            )
        for obj in (
            ("trigger", "UnknownExternal", "Elsewhere", "unknown"),
            ("index", "UnknownIndex", "Employees", "unknown"),
        ):
            with patch.object(registry, "schema_rows", return_value=rows + [obj]):
                with self.assertRaises(registry.SchemaError):
                    registry._validate(Connection(), (modeled,), exact_objects=True)
        history = registry.SCHEMA21.migrations[:-1]
        with patch.object(registry, "schema_rows", return_value=rows):
            with self.assertRaises(registry.SchemaError):
                registry._validate(Connection(), (modeled,), exact_objects=True)

    def test_complete_table_literals_match_reviewed_inventory(self):
        document = (
            ROOT.parents[1] / "docs/design/2026-12-06-issue-169-s3-schema-inventory.md"
        ).read_text(encoding="utf-8")
        block = re.search(
            r"```sql\n(CREATE TABLE s3_new_Employees.*?)\n```", document, re.S
        ).group(1)
        self.assertEqual(
            tuple(part.strip() for part in block.split(";") if part.strip()),
            lab.CREATES,
        )

    def test_sequence_and_marker_parameterized_not_max_id_reset(self):
        plan = lab.plan(self.objects())
        self.assertEqual(
            plan["sequence_sql"],
            [
                "DELETE FROM sqlite_sequence WHERE name='Employees'",
                "INSERT INTO sqlite_sequence(name,seq) VALUES('Employees',?)",
            ],
        )
        self.assertIn("exact original", plan["sequence_restore"])
        self.assertIn("VALUES(?,?)", plan["marker_sql"])
        self.assertFalse(any("MAX(" in q.upper() for q in plan["sequence_sql"]))

    def test_never_commits_renames_old_table_or_writable_schema(self):
        for sql in lab.plan(self.objects())["statements"]:
            self.assertNotIn("COMMIT", sql.upper())
            self.assertNotIn("WRITABLE_SCHEMA", sql.upper())
            if sql.startswith("ALTER TABLE"):
                self.assertTrue(sql.startswith('ALTER TABLE "s3_new_'))

    def test_registry_v1_and_full_runtime_source_unchanged(self):
        self.assertEqual(registry.SCHEMAS, (registry.SCHEMA21,))
        self.assertEqual(
            registry.BACKUP_SCHEMAS, (("rigarus-sqlite-backup-v1", registry.SCHEMA21),)
        )
        source = (ROOT / "rigarus_backend/offline_lab_migration.py").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("am1_identity_candidate", source)
        self.assertNotIn("compare_candidate", source)

    def test_fk_policy_precedes_begin_and_finally_rollback_is_present(self):
        source = (ROOT / "rigarus_backend/offline_lab_migration.py").read_text(
            encoding="utf-8"
        )
        self.assertLess(
            source.index('("foreign_keys=OFF", 0)'),
            source.index('c.execute("BEGIN IMMEDIATE")'),
        )
        self.assertLess(
            source.index('phase = "PreBegin"'), source.index('phase = "PostBegin"')
        )
        self.assertLess(
            source.index('phase = "PostBegin"'),
            source.index('phase = "BaselineDigest"'),
        )
        tree = ast.parse(source)

        def is_rollback(node):
            return (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "execute"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and node.args[0].value == "ROLLBACK"
            )

        self.assertTrue(
            any(
                isinstance(n, ast.Try)
                and any(
                    is_rollback(x)
                    for statement in n.finalbody
                    for x in ast.walk(statement)
                )
                for n in ast.walk(tree)
            )
        )
        self.assertNotIn(".commit(", source)


class EmployeeContractTests(PureOnly):
    def setUp(self):
        super().setUp()
        self.request = dict(
            version=employee.VERSION,
            operation="EmployeeSave",
            profile_id="11111111-1111-4111-8111-111111111111",
            request_id="22222222-2222-4222-8222-222222222222",
            payload=dict(
                action="Create",
                name="Synthetic",
                home_crew_id=None,
                skill_level=2,
                foreman_eligible=False,
                active=True,
                employee_number="0001",
                tag_ids=[7],
                new_tags=[dict(name="塔工", confirmed=True)],
            ),
        )

    def receipt(self, outcome="Committed"):
        result = dict(
            outcome=outcome,
            employee_id=1 if outcome == "Committed" else None,
            revision=1 if outcome == "Committed" else None,
            normalizer=employee.NORMALIZER,
            snapshot={"synthetic": True} if outcome == "Committed" else None,
        )
        return employee.Receipt(
            self.request["profile_id"],
            self.request["request_id"],
            "EmployeeSave",
            hashlib.sha256(employee.canonical_request(self.request)).hexdigest(),
            json.dumps(result),
        )

    def test_wire_preserves_unicode_zeros_order_and_null(self):
        raw = employee.canonical_request(self.request)
        self.assertIn(b"\\u5854", raw)
        self.assertEqual(json.loads(raw), self.request)
        self.assertEqual(json.loads(raw)["payload"]["employee_number"], "0001")
        self.assertIsNone(json.loads(raw)["payload"]["home_crew_id"])

    def test_create_cannot_invent_employee_id_or_expected_revision(self):
        for key in ("employee_id", "expected_revision"):
            self.request["payload"][key] = 1
            with self.assertRaises(ValueError):
                employee.canonical_request(self.request)
            del self.request["payload"][key]

    def test_edit_requires_real_id_and_revision(self):
        self.request["payload"].update(
            action="Edit", employee_id=1, expected_revision=2
        )
        employee.canonical_request(self.request)
        self.request["payload"]["expected_revision"] = 0
        with self.assertRaises(ValueError):
            employee.canonical_request(self.request)

    def test_same_id_same_wire_returns_exact_original_receipt(self):
        receipt = self.receipt()
        state = employee.resolve_model(self.request, receipt)
        self.assertEqual(state.result_json, receipt.result_json)
        self.assertEqual(state.server_outcome, "Committed")

    def test_same_id_different_payload_blocks_not_retries(self):
        receipt = self.receipt()
        self.request["payload"]["name"] = "Changed"
        self.assertEqual(
            employee.resolve_model(self.request, receipt).native_state, "Blocked"
        )

    def test_wire_field_presence_and_order_cannot_be_silently_normalized(self):
        receipt = self.receipt()
        self.request["payload"]["tag_ids"] = [8, 7]
        self.assertEqual(
            employee.resolve_model(self.request, receipt).native_state, "Blocked"
        )
        del self.request["payload"]["employee_number"]
        self.assertEqual(
            employee.resolve_model(self.request, receipt).native_state, "Blocked"
        )

    def test_no_receipt_timeout_busy_or_physical_rollback_remains_unknown(self):
        self.assertEqual(
            employee.resolve_model(self.request, None), employee.Knowledge("Unknown")
        )

    def test_two_modeled_reopens_do_not_change_request_or_create_dispatch_port(self):
        original = employee.canonical_request(self.request)
        known = employee.Knowledge("Unknown")
        for _ in range(2):
            known = employee.resolve_model(json.loads(original), None, known)
            self.assertEqual(known.native_state, "Unknown")
        self.assertEqual(employee.canonical_request(self.request), original)
        self.assertFalse(hasattr(employee, "submit"))

    def test_first_committed_then_terminal_failure_retains_server_evidence(self):
        receipt = self.receipt()
        known = employee.resolve_model(self.request, receipt)
        blocked = employee.resolve_model(self.request, None, known)
        self.assertEqual(blocked.native_state, "Blocked")
        self.assertEqual(blocked.server_outcome, "Committed")
        self.assertEqual(blocked.result_json, receipt.result_json)

    def test_committed_then_contradictory_rejected_repeatedly_preserves_original(self):
        receipt = self.receipt()
        known = employee.resolve_model(self.request, receipt)
        for _ in range(2):
            known = employee.resolve_model(
                self.request, self.receipt("Rejected"), known
            )
            self.assertEqual(known.native_state, "Blocked")
            self.assertEqual(known.server_outcome, "Committed")
            self.assertEqual(known.result_json, receipt.result_json)

    def test_rejected_then_committed_conflict_preserves_rejection(self):
        receipt = self.receipt("Rejected")
        known = employee.resolve_model(self.request, receipt)
        state = employee.resolve_model(self.request, self.receipt(), known)
        self.assertEqual(state.native_state, "Blocked")
        self.assertEqual(state.server_outcome, "Rejected")
        self.assertEqual(state.result_json, receipt.result_json)

    def test_same_outcome_different_result_blocks(self):
        receipt = self.receipt()
        known = employee.resolve_model(self.request, receipt)
        result = json.loads(receipt.result_json) | {"revision": 2}
        conflict = replace(receipt, result_json=json.dumps(result))
        self.assertEqual(
            employee.resolve_model(self.request, conflict, known).native_state,
            "Blocked",
        )

    def test_profile_operation_request_payload_hash_mismatch_refuses(self):
        for field, value in (
            ("profile_id", "other"),
            ("request_id", "other"),
            ("operation", "FullDayCreate"),
            ("payload_sha", "0" * 64),
        ):
            with self.subTest(field=field):
                result = employee.resolve_model(
                    self.request, replace(self.receipt(), **{field: value})
                )
                self.assertEqual(result.native_state, "Blocked")

    def test_corrupt_duplicate_unknown_or_wrong_normalizer_result_refuses(self):
        for raw in (
            "{",
            '{"outcome":1,"outcome":2}',
            "{}",
            self.receipt().result_json.replace(employee.NORMALIZER, "other"),
        ):
            self.assertEqual(
                employee.resolve_model(
                    self.request, replace(self.receipt(), result_json=raw)
                ).native_state,
                "Blocked",
            )

    def test_nonfinite_nested_result_and_invalid_committed_identity_refuse(self):
        result = json.loads(self.receipt().result_json)
        for change in (
            {"employee_id": True},
            {"revision": 0},
            {"snapshot": None},
            {"snapshot": {"invalid": float("nan")}},
        ):
            receipt = replace(self.receipt(), result_json=json.dumps(result | change))
            self.assertEqual(
                employee.resolve_model(self.request, receipt).native_state, "Blocked"
            )

    def test_crew_zero_duplicate_ids_and_unconfirmed_tag_refuse(self):
        for field, value in (
            ("home_crew_id", 0),
            ("tag_ids", [7, 7]),
            ("new_tags", [dict(name="New", confirmed=False)]),
            ("tag_ids", None),
        ):
            original = self.request["payload"][field]
            self.request["payload"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                employee.canonical_request(self.request)
            self.request["payload"][field] = original

    def test_aggregate_obligations_include_receipt_and_audit_but_no_legacy_save(self):
        self.assertEqual(
            employee.AGGREGATE_WRITES,
            (
                "Employee",
                "EmployeeProfile",
                "ConfirmedNewTags",
                "EmployeeSkills",
                "EmployeeAudit",
                "SkillTagAudit",
                "EmployeeSaveReceipt",
            ),
        )
        self.assertFalse(hasattr(employee, "save"))
        # This asserts the proposal's scope, NOT a real atomic SQLite transaction.
