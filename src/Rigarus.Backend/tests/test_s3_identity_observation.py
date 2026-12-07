"""Pure fake identity/phase contracts; no DB, worker, pipe or Win32 calls."""

import json
import ast
import inspect
from itertools import product
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from rigarus_backend import offline_lab_migration as lab


class FakePath:
    def __init__(self, name, number, parent=None, directory=True):
        self.name = name
        self.parents = () if parent is None else (parent, *parent.parents)
        self.directory = directory
        self.metadata = dict(volume=7, file_id=number, size=0)

    def __str__(self):
        return self.name

    def is_dir(self):
        return self.directory


class IdentityObservationTests(unittest.TestCase):
    def setUp(self):
        self.observed = lab._IdentityObservation()
        self.observed.start("PreBegin", False, False)
        self.root = FakePath("private-root", 1)
        self.container = FakePath("private-container", 2, self.root)
        self.db = FakePath("private-db", 3, self.container, False)
        paths = {p.name: p for p in (self.root, self.container, self.db)}
        self.opens, self.reads, self.closes = [], [], []
        self.handles = {}

        def create(name, access, share, security, creation, flags, template):
            handle = len(self.opens) + 1
            self.opens.append((name, access, share, creation, flags))
            self.handles[handle] = paths[name]
            return handle

        def identity(image):
            self.reads.append(image.handle)
            return dict(self.handles[image.handle].metadata)

        self.kernel = SimpleNamespace(
            CreateFileW=create, CloseHandle=self.closes.append
        )
        self.enterContext(patch.object(lab, "api", return_value=self.kernel))
        self.enterContext(patch.object(lab.os, "name", "nt"))
        self.enterContext(patch.object(lab.Image, "file_id", identity))
        self.enterContext(
            patch.object(
                lab,
                "ordinary",
                side_effect=lambda p, d: SimpleNamespace(
                    st_dev=7, st_ino=p.metadata["file_id"]
                ),
            )
        )
        self.physical = self.enterContext(
            patch.object(
                lab, "physical", side_effect=lambda p, **_: [7, p.metadata["file_id"]]
            )
        )

    def run_predicates(self, a, b, c):
        calls = []

        def condition(role, value):
            calls.append(role)
            return value

        with patch.object(
            lab,
            "physical",
            side_effect=lambda _: condition("DBPath", [7, 3] if c else [7, 9]),
        ):
            result = lab._identity_matches(
                lambda: condition("Container", a),
                lambda: condition("Source", b),
                self.db,
                [7, 3],
                self.observed,
            )
        return result, calls

    def test_container_false_does_not_sample_source_or_path(self):
        result, calls = self.run_predicates(False, True, True)
        self.assertFalse(result)
        self.assertEqual(calls, ["Container"])
        self.assertEqual(
            self.observed.data["conditions"],
            dict(Container=False, Source="NotEvaluated", DBPath="NotEvaluated"),
        )

    def test_source_false_does_not_sample_path(self):
        result, calls = self.run_predicates(True, False, True)
        self.assertFalse(result)
        self.assertEqual(calls, ["Container", "Source"])
        self.assertEqual(self.observed.data["first_failed"]["role"], "Source")

    def test_database_path_false_is_distinct(self):
        result, calls = self.run_predicates(True, True, False)
        self.assertFalse(result)
        self.assertEqual(calls, ["Container", "Source", "DBPath"])
        self.assertEqual(self.observed.data["first_failed"]["role"], "DBPath")

    def test_success_evaluates_each_once_without_safety_authority(self):
        result, calls = self.run_predicates(True, True, True)
        self.assertTrue(result)
        self.assertEqual(len(calls), 3)
        self.assertIsNone(self.observed.data["first_failed"])
        self.assertEqual(self.observed.data["native_state"], "Blocked")

    def test_all_boolean_interleavings_keep_original_and_order(self):
        for a, b, c in product((False, True), repeat=3):
            self.observed.start("PreBegin", False, False)
            result, calls = self.run_predicates(a, b, c)
            self.assertEqual(result, a and b and c)
            self.assertEqual(
                calls,
                ["Container"]
                + (["Source"] if a else [])
                + (["DBPath"] if a and b else []),
            )

    def test_directory_size_still_refuses_with_stable_identity(self):
        with lab.pins(
            self.container, observation=self.observed, role="Container"
        ) as held:
            self.container.metadata["size"] = 4096
            self.assertFalse(
                lab._identity_matches(
                    held,
                    lambda: self.fail("source sampled"),
                    self.db,
                    [7, 3],
                    self.observed,
                )
            )
        failed = self.observed.data["first_failed"]
        self.assertEqual(failed["role"], "Container")
        self.assertTrue(failed["stable_identity_match"])
        self.assertFalse(failed["mutable_size_match"])

    def test_database_size_still_refuses_and_role_is_database(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.db.metadata["size"] = 8192
            self.assertFalse(
                lab._identity_matches(
                    lambda: True, held, self.db, [7, 3], self.observed
                )
            )
        self.assertEqual(self.observed.data["first_failed"]["role"], "Database")

    def test_ancestor_failure_short_circuits_leaf_sampling(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.root.metadata["file_id"] = 99
            self.reads.clear()
            self.assertFalse(
                lab._identity_matches(
                    lambda: True, held, self.db, [7, 3], self.observed
                )
            )
            self.assertEqual(self.reads, [1])
        failed = self.observed.data["first_failed"]
        self.assertEqual(
            (failed["role"], failed["ancestor_ordinal"]), ("SourceAncestor", 0)
        )
        self.assertFalse(failed["stable_identity_match"])

    def test_volume_change_still_refuses(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.db.metadata["volume"] = 8
            self.assertFalse(held())

    def test_unobserved_pin_keeps_original_comparison(self):
        with lab.pins(self.db) as held:
            self.assertTrue(held())
            self.db.metadata["size"] = 8192
            self.assertFalse(held())

    def test_original_open_flags_order_and_read_counts(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.assertTrue(held())
        self.assertEqual(
            [p[0] for p in self.opens],
            ["private-root", "private-container", "private-db"],
        )
        self.assertEqual([p[1:4] for p in self.opens], [(0x80000000, 3, 3)] * 3)
        self.assertEqual([p[4] for p in self.opens], [0x2200000, 0x2200000, 0x200000])
        self.assertEqual(self.reads, [1, 2, 3, 1, 2, 3])
        self.assertEqual(self.physical.call_count, 3)
        self.assertEqual(self.closes, [3, 2, 1])

    def test_original_exception_propagates_with_unread_branches(self):
        error = ValueError("FILE_ID_UNAVAILABLE")
        with self.assertRaises(ValueError) as caught:
            lab._identity_matches(
                lambda: (_ for _ in ()).throw(error),
                lambda: self.fail("source"),
                self.db,
                [7, 3],
                self.observed,
            )
        self.assertIs(caught.exception, error)
        self.assertEqual(str(error), "FILE_ID_UNAVAILABLE")
        self.assertEqual(
            error.s3_identity_observation["conditions"]["Container"], "Error"
        )
        self.assertEqual(self.physical.call_count, 0)

    def test_pin_metadata_error_preserves_exception_and_first_role(self):
        error = ValueError("FILE_ID_UNAVAILABLE")
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            with patch.object(lab.Image, "file_id", side_effect=error):
                with self.assertRaises(ValueError) as caught:
                    lab._identity_matches(
                        lambda: True, held, self.db, [7, 3], self.observed
                    )
        self.assertIs(caught.exception, error)
        self.assertEqual(self.observed.data["first_failed"]["role"], "SourceAncestor")
        self.assertEqual(self.observed.data["conditions"]["DBPath"], "NotEvaluated")

    def test_path_reparse_error_preserved(self):
        with patch.object(lab, "physical", side_effect=ValueError("PATH_UNSAFE")):
            with self.assertRaisesRegex(ValueError, "^PATH_UNSAFE$"):
                lab._identity_matches(
                    lambda: True, lambda: True, self.db, [7, 3], self.observed
                )
        self.assertEqual(self.observed.data["first_failed"]["role"], "DBPath")

    def test_phase_and_begin_observations_are_explicit(self):
        for phase, began, reserved in [
            ("PreBegin", False, False),
            ("PostBegin", True, True),
            ("BaselineDigest", True, True),
            ("RollbackVerify", True, False),
        ]:
            self.observed.start(phase, began, reserved)
            self.run_predicates(False, True, True)
            self.assertEqual(self.observed.data["phase"], phase)
            self.assertEqual(self.observed.data["begin_observed"], began)
            self.assertEqual(
                self.observed.data["transaction"],
                "ConfirmedActive" if reserved else "NotEvaluated",
            )

    def test_source_phase_markers_surround_existing_begin(self):
        # Inspect wiring, never execute construct or its SQL/initializer.
        tree = ast.parse(inspect.getsource(lab.construct))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        begin = next(
            n.lineno
            for n in calls
            if isinstance(n.func, ast.Attribute)
            and n.func.attr == "execute"
            and n.args
            and isinstance(n.args[0], ast.Constant)
            and n.args[0].value == "BEGIN IMMEDIATE"
        )
        markers = {
            n.value.value: n.lineno
            for n in ast.walk(tree)
            if isinstance(n, ast.Assign)
            and isinstance(n.value, ast.Constant)
            and any(isinstance(t, ast.Name) and t.id == "phase" for t in n.targets)
        }
        self.assertLess(markers["PreBegin"], begin)
        self.assertGreater(markers["PostBegin"], begin)
        self.assertGreater(markers["BaselineDigest"], markers["PostBegin"])
        self.assertGreater(markers["Rebuild"], markers["SafetyPoint"])
        self.assertGreater(markers["RollbackVerify"], markers["Rebuild"])

    def test_records_bounded_sanitized_and_do_not_retain_metadata(self):
        with lab.pins(self.db, observation=self.observed, role="Source") as held:
            self.db.metadata["size"] = 8192
            self.assertFalse(held())
        for _ in range(100):
            self.observed.failed("DBPath")
        text = json.dumps(self.observed.data)
        for forbidden in ("private-", "8192", "file_id", "volume", "handle", "profile"):
            self.assertNotIn(forbidden, text)
        self.assertLess(len(text), 800)
        self.assertEqual(self.observed.data["first_failed"]["role"], "Database")

    def test_diagnostic_loss_cannot_admit_or_mask_original_error(self):
        self.observed.data = None
        self.assertFalse(self.run_predicates(False, True, True)[0])
        with self.assertRaisesRegex(ValueError, "PATH_UNSAFE"):
            lab._identity_matches(
                lambda: (_ for _ in ()).throw(ValueError("PATH_UNSAFE")),
                lambda: True,
                self.db,
                [7, 3],
                self.observed,
            )


if __name__ == "__main__":
    unittest.main()
