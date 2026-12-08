"""Pure A-M1-Build source contracts. No SQLite, Worker, native API or child.

Uses real S3 functions with Fake Native and an in-memory filesystem, never a lab.
"""

import ast
from contextlib import ExitStack, nullcontext
import inspect
import json
from pathlib import PurePosixPath
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock

from rigarus_backend import offline_lab_migration as lab
from test_am1_readiness import PureOnly
from rigarus_backend.compatibility import CompatibilityError
import test_s3_identity_observation as o2

REFUSED = (ValueError, CompatibilityError)
CONSTRUCT_SOURCE = inspect.getsource(lab.construct)


class ContinuityPins(unittest.TestCase):
    def setUp(self):
        o2.IdentityObservationTests.setUp(self)
        for target in ("sqlite3.connect", "subprocess.Popen"):
            self.enterContext(patch(target, side_effect=AssertionError("PURE ONLY")))
        self.observed = lab._IdentityObservation(continuity=True)
        self.observed.start("PreBegin", False, False)

    def held(self, path=None):
        return lab.pins(
            path or self.db, observation=self.observed, role="Source", continuity=True
        )

    def test_size_change_preserves_continuity_and_observes_legacy_refusal(self):
        with self.held() as held:
            self.db.metadata["size"] = 8192
            self.assertTrue(held())
        sample = self.observed.data["pin_samples"][-1]
        self.assertTrue(sample["stable_identity_match"])
        self.assertFalse(sample["mutable_size_match"])
        self.assertFalse(sample["legacy_full_equal"])
        self.assertFalse(self.observed.data["comparison_includes_size"])
        self.assertEqual(self.observed.data["native_state"], "Blocked")

    def test_directory_size_change_is_observed_not_permission(self):
        with self.held() as held:
            self.container.metadata["size"] = 4096
            self.assertTrue(held())
        self.assertIsNone(self.observed.data["first_failed"])
        self.assertNotIn("migration_allowed", self.observed.data)

    def test_same_size_file_or_volume_change_refuses_first_role(self):
        for field in ("file_id", "volume"):
            original = self.db.metadata.copy()
            self.observed.start("PostBegin", True, True)
            with self.held() as held:
                self.db.metadata[field] += 1
                self.assertFalse(held())
                self.assertEqual(self.observed.data["first_failed"]["role"], "Database")
                self.assertFalse(
                    self.observed.data["first_failed"]["stable_identity_match"]
                )
            self.db.metadata = original

    def test_parent_replacement_stops_before_leaf(self):
        with self.held() as held:
            self.container.metadata["file_id"] += 1
            self.reads.clear()
            self.assertFalse(held())
            self.assertEqual(len(self.reads), 2)
            self.assertEqual(
                self.observed.data["first_failed"]["role"], "SourceAncestor"
            )

    def test_detached_handle_same_identity_path_replacement_refuses(self):
        with self.held() as held:
            with patch.object(
                lab,
                "physical",
                side_effect=lambda p, **_: (
                    [7, 99] if p is self.db else [7, p.metadata["file_id"]]
                ),
            ):
                self.assertFalse(held())
        self.assertFalse(self.observed.data["pin_samples"][-1]["path_binding_match"])

    def test_invalid_handle_reparse_link_error_still_refuses(self):
        with self.held() as held:
            with patch.object(
                lab.Image, "file_id", side_effect=ValueError("PATH_UNSAFE")
            ):
                with self.assertRaisesRegex(REFUSED, "PATH_UNSAFE"):
                    held()

    def test_path_symlink_or_multiple_links_refuses(self):
        with self.held() as held:
            with patch.object(lab, "physical", side_effect=ValueError("S2_FILE_LINKS")):
                with self.assertRaises(REFUSED):
                    held()

    def test_all_malformed_metadata_refuses(self):
        for value in (
            {},
            {"volume": 7, "file_id": 3, "size": True},
            {"volume": 7, "file_id": -1, "size": 0},
            {"volume": "7", "file_id": 3, "size": 0},
            {"volume": 7, "file_id": 3, "size": 2**64},
        ):
            with (
                self.subTest(value=value),
                patch.object(lab.Image, "file_id", return_value=value),
            ):
                with self.assertRaises(REFUSED):
                    with self.held():
                        self.fail("malformed metadata entered")

    def test_closed_scope_cannot_reuse_saved_checker(self):
        with self.held() as held:
            self.assertTrue(held())
        with self.assertRaisesRegex(REFUSED, "S3_PIN_OWNER_OR_CLOSED"):
            held()

    def test_pid_or_thread_drift_refuses(self):
        with self.held() as held:
            for target in ("os.getpid", "threading.get_ident"):
                with patch(target, return_value=-1), self.assertRaises(REFUSED):
                    held()

    def test_unknown_mode_and_observation_loss_refuse(self):
        with self.assertRaises(REFUSED):
            with lab.pins(self.db, continuity="yes"):
                self.fail("unknown mode")
        with self.held() as held:
            self.observed.data = None
            with self.assertRaises(TypeError):
                held()

    def test_phase_markers_and_first_failure_short_circuit_still_independent(self):
        for phase, began in (
            ("PreBegin", False),
            ("PostBegin", True),
            ("BaselineDigest", True),
        ):
            self.observed.start(phase, began, began)
            self.assertFalse(
                lab._identity_matches(
                    lambda: False,
                    lambda: self.fail("source evaluated"),
                    self.db,
                    [7, 3],
                    self.observed,
                )
            )
            self.assertEqual(self.observed.data["phase"], phase)
            self.assertEqual(self.observed.data["conditions"]["Source"], "NotEvaluated")


class MemoryPath(PurePosixPath):
    __slots__ = ()
    inventory = {}

    def iterdir(self):
        return iter(self / name for name in self.inventory[self])


class ContentContracts(PureOnly):
    def setUp(self):
        super().setUp()
        self.container = MemoryPath("/owned")
        self.root, self.folder = (
            self.container / "profile",
            self.container / "descriptor",
        )
        self.inventory = {
            self.container: {"profile", "descriptor", "lab-registration.json"},
            self.root: {"data", "c0-synthetic-profile.json", "database-access.guard"},
            self.root / "data": {"rigarus.db", "rigarus.db-wal", "rigarus.db-shm"},
            self.folder: set(),
        }
        self.enterContext(patch.object(MemoryPath, "inventory", self.inventory))
        self.identities = {}
        self.enterContext(patch.object(lab, "physical", return_value=[7, 3]))
        self.enterContext(
            patch.object(
                lab, "image_identity", side_effect=lambda p: self.identities[p]
            )
        )
        self.pins = self.enterContext(
            patch.object(
                lab, "immutable_pin", side_effect=lambda *_a, **_k: nullcontext()
            )
        )
        self.holds = self.enterContext(ExitStack())
        self.content = lab._Content(self.container, self.root, self.folder, self.holds)

    def issue(self, name, phase, *, seal=True):
        self.inventory[self.folder].add(name)
        self.content.issue(name, phase)
        if seal:
            path = self.folder / name
            self.identities[path] = dict(name=name, size=10, sha256="a" * 64)
            self.content.seal(path, expected_sha="a" * 64)

    def safety(self):
        self.issue("started.json", "BaselineDigest")
        self.issue("safety.sqlite", "SafetyPoint")
        self.issue("safety.json", "SafetyPoint")

    def test_pre_and_post_begin_empty_descriptor_is_known_inventory(self):
        for phase in ("PreBegin", "PostBegin", "BaselineDigest"):
            self.content.check(phase)

    def test_exact_expected_constructor_outputs_and_growing_safety(self):
        self.issue("started.json", "BaselineDigest")
        self.content.check("BaselineDigest")
        self.issue("safety.sqlite", "SafetyPoint", seal=False)
        self.content.check("SafetyPoint")
        self.issue("safety.json", "SafetyPoint")
        with self.assertRaisesRegex(REFUSED, "S3_SAFETY_CONTENT_UNSEALED"):
            self.content.check("Rebuild")

    def test_sealed_backup_and_records_allow_fixed_phase_transition(self):
        self.safety()
        for phase in (
            "Rebuild",
            "CandidateVerify",
            "RollbackVerify",
            "PostRollbackRead",
            "FinalObservation",
        ):
            self.content.check(phase)
        self.issue("candidate.json", "CandidateVerify")
        self.content.check("CandidateVerify")
        self.issue("result.json", "FinalObservation")
        self.content.check("FinalObservation")

    def test_unknown_or_missing_phase_refuses(self):
        for phase in (None, "", "Ready", "Unknown"):
            with self.subTest(phase=phase), self.assertRaises(REFUSED):
                self.content.check(phase)

    def test_unknown_output_with_missing_phase_cannot_be_issued(self):
        for phase in (None, "PreBegin", "Unknown"):
            with self.subTest(phase=phase), self.assertRaises(REFUSED):
                self.content.issue("Unknown.pending", phase)
        self.assertEqual(self.content.outputs, set())

    def test_future_output_wrong_stage_or_duplicate_refuses(self):
        with self.assertRaises(REFUSED):
            self.content.issue("candidate.json", "PreBegin")
        self.issue("started.json", "BaselineDigest")
        with self.assertRaises(REFUSED):
            self.content.issue("started.json", "BaselineDigest")
        with self.assertRaises(REFUSED):
            self.content.check("PreBegin")

    def test_unknown_directory_or_pending_file_refuses(self):
        for path in self.inventory:
            self.inventory[path].add("Unknown.pending")
            with (
                self.subTest(path=str(path)),
                self.assertRaisesRegex(REFUSED, "S3_UNKNOWN_FILE"),
            ):
                self.content.check("PreBegin")
            self.inventory[path].remove("Unknown.pending")

    def test_known_but_not_issued_output_refuses(self):
        self.inventory[self.folder].add("candidate.json")
        with self.assertRaisesRegex(REFUSED, "S3_UNKNOWN_FILE"):
            self.content.check("PreBegin")

    def test_record_size_or_same_size_hash_change_refuses(self):
        self.issue("started.json", "BaselineDigest")
        path = self.folder / "started.json"
        for field, value in (("size", 11), ("sha256", "b" * 64)):
            original = self.identities[path]
            self.identities[path] = original | {field: value}
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(REFUSED, "S3_CONTENT_CHANGED"),
            ):
                self.content.check("BaselineDigest")
            self.identities[path] = original

    def test_seal_exact_readback_and_no_reseal(self):
        self.issue("started.json", "BaselineDigest")
        with self.assertRaisesRegex(REFUSED, "S3_CONTENT_ALREADY_SEALED"):
            self.content.seal(self.folder / "started.json")
        path = self.folder / "safety.json"
        self.identities[path] = dict(name=path.name, size=10, sha256="b" * 64)
        with self.assertRaisesRegex(REFUSED, "S3_CONTENT_READBACK"):
            self.content.seal(path, expected_sha="a" * 64)
        self.assertTrue(
            all(call.kwargs["immutable"] for call in self.pins.call_args_list)
        )

    def test_reparse_or_hardlink_known_wal_refuses(self):
        with patch.object(lab, "physical", side_effect=ValueError("PATH_UNSAFE")):
            with self.assertRaises(REFUSED):
                self.content.check("PreBegin")

    def test_safety_or_start_cannot_be_skipped(self):
        for phase in ("SafetyPoint", "Rebuild"):
            with self.subTest(phase=phase), self.assertRaises(REFUSED):
                self.content.check(phase)


class OwnerContracts(PureOnly):
    def setUp(self):
        super().setUp()
        self.created, self.alive, self.pid = 123, 258, lab.os.getpid()
        self.api = SimpleNamespace(
            OpenProcess=Mock(return_value=9),
            GetProcessId=Mock(side_effect=lambda _h: self.pid),
            WaitForSingleObject=Mock(side_effect=lambda *_: self.alive),
            GetProcessTimes=Mock(side_effect=self.times),
            CloseHandle=Mock(return_value=1),
        )
        self.enterContext(patch.object(lab, "api", return_value=self.api))
        self.session = "11111111-1111-4111-8111-111111111111"
        self.original = {"fixed": "original synthetic request"}

    def times(self, _handle, created, *_rest):
        created._obj.dwLowDateTime = self.created
        return 1

    def test_live_exact_owner_generation_and_original_request(self):
        with lab._owner(self.session, self.original) as check:
            check(self.session, self.original.copy())
        self.api.CloseHandle.assert_called_once_with(9)
        with self.assertRaises(REFUSED):
            check(self.session, self.original)

    def test_pid_reuse_creation_time_change_or_process_exit_refuses(self):
        for field, value in (("created", 124), ("pid", -1), ("alive", 0)):
            with lab._owner(self.session, self.original) as check:
                original = getattr(self, field)
                setattr(self, field, value)
                with self.subTest(field=field), self.assertRaises(REFUSED):
                    check(self.session, self.original)
                setattr(self, field, original)

    def test_thread_session_or_request_drift_refuses(self):
        with lab._owner(self.session, self.original) as check:
            with (
                patch.object(lab.threading, "get_ident", return_value=-1),
                self.assertRaises(REFUSED),
            ):
                check(self.session, self.original)
            for session, request in (
                ("other", self.original),
                (self.session, {"fixed": "changed"}),
            ):
                with self.assertRaises(REFUSED):
                    check(session, request)

    def test_unreadable_or_closed_handle_refuses(self):
        self.api.OpenProcess.return_value = 0
        with self.assertRaises(REFUSED):
            with lab._owner(self.session, self.original):
                self.fail("invalid owner")
        self.api.OpenProcess.return_value = 9
        self.api.GetProcessTimes.return_value = 0
        self.api.GetProcessTimes.side_effect = None
        with self.assertRaises(REFUSED):
            with lab._owner(self.session, self.original):
                self.fail("unreadable generation")

    def test_close_failure_is_not_success(self):
        self.api.CloseHandle.return_value = 0
        with self.assertRaisesRegex(REFUSED, "S3_OWNER_CLOSE_UNKNOWN"):
            with lab._owner(self.session, self.original):
                pass


class SourceAndWiring(PureOnly):
    def source(
        self, schema=lab.SCHEMA21, profile="synthetic-profile", digest="baseline", now=1
    ):
        self.enterContext(patch.object(lab, "validate", return_value=(schema, profile)))
        self.enterContext(patch.object(lab, "logical_digest", return_value=digest))
        self.enterContext(patch.object(lab, "monotonic", return_value=now))
        return lab._source_unchanged(
            object(), "synthetic-profile", "baseline", 30, lambda: None
        )

    def test_unchanged_full_source_and_schema_profile_match(self):
        self.source()

    def test_schema_profile_history_or_logical_digest_drift_refuses(self):
        for kwargs in (
            {"schema": object()},
            {"profile": "other"},
            {"digest": "modified"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(REFUSED):
                self.source(**kwargs)
        with patch.object(lab, "validate", side_effect=ValueError("HISTORY_MISMATCH")):
            with self.assertRaises(REFUSED):
                lab._source_unchanged(
                    object(), "synthetic-profile", "baseline", 30, lambda: None
                )

    def test_deadline_or_lease_check_failure_refuses(self):
        with self.assertRaisesRegex(REFUSED, "S3_SESSION_EXPIRED"):
            self.source(now=30)
        with self.assertRaisesRegex(REFUSED, "LEASE_LOST"):
            lab._source_unchanged(
                object(),
                "synthetic-profile",
                "baseline",
                30,
                lambda: (_ for _ in ()).throw(ValueError("LEASE_LOST")),
            )

    def test_only_two_constructor_pins_opt_in_and_pre_rebuild_digest_is_wired(self):
        source = CONSTRUCT_SOURCE
        tree = ast.parse(source)
        pins = [
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id == "pins"
            and any(
                k.arg == "continuity"
                and isinstance(k.value, ast.Constant)
                and k.value.value is True
                for k in n.keywords
            )
        ]
        self.assertEqual(len(pins), 2)
        self.assertLess(
            source.index("_source_unchanged("), source.index('phase = "Rebuild"')
        )
        for text in (
            "parent.check()",
            "owner_check(session, init)",
            "content.check(phase)",
            "S3_LEASE_LOST",
            "S3_RESERVATION_LOST",
            "S3_SESSION_EXPIRED",
            'c.execute("ROLLBACK")',
        ):
            self.assertIn(text, source)
        self.assertNotIn(".commit(", source)

    def test_default_closed_cli_without_io_and_all_global_flags_false(self):
        output = Mock()
        with (
            patch.dict(lab.os.environ, RIGARUS_S3_DESCRIPTOR_TEST="0"),
            patch.object(lab, "LabOutput", return_value=output),
            patch.object(lab, "LabPipe", side_effect=AssertionError("NO PIPE")),
        ):
            self.assertEqual(lab.cli(), 2)
        result = output.send.call_args.args[0]
        if type(result) is bytes:
            result = json.loads(result)
        for key in ("migration_allowed", "preparation_allowed", "verified_quiescent"):
            self.assertIs(result[key], False)
