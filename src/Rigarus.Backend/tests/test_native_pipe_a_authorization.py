"""Pure activation preparation contracts. No real records, Guard, child or IO."""

import ast
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import io
from pathlib import Path
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import native_pipe_a as driver
import native_pipe_a_authorization as approval


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


class ActivationTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 7, 6, tzinfo=timezone.utc)
        self.common = Path("synthetic-common")
        self.freeze = dict(
            format="rigarus-a-freeze-v1",
            plan=approval.PLAN,
            owner_freeze_comment="8800000001",
            source="a" * 40,
            files={k: "b" * 64 for k in approval.SOURCE_FILES},
            images=copy.deepcopy(approval.IMAGES),
            python_files={k: "c" * 64 for k in approval.SUPPORT_FILES},
            old_guards=copy.deepcopy(approval.OLD_HASHES),
        )
        self.release = dict(
            format="rigarus-a-run-release-v1",
            plan=approval.PLAN,
            owner_run_comment="8800000002",
            freeze_sha256="",
            not_before="2026-12-07T06:00:00Z",
            expires_at="2026-12-07T06:10:00Z",
        )
        self.facts = dict(
            source=self.freeze["source"],
            files=copy.deepcopy(self.freeze["files"]),
            images=copy.deepcopy(approval.IMAGES),
            python_files=copy.deepcopy(self.freeze["python_files"]),
            old_guards=copy.deepcopy(approval.OLD_HASHES),
            same_original_python=True,
            platform="win32",
            windows=(10, 0, 26200),
            python=(3, 13, 7),
            bits=64,
            admin=False,
            optimize=0,
            clean_python_env=True,
        )
        self.measure = Mock(side_effect=lambda: copy.deepcopy(self.facts))

    def records(self):
        frozen = encoded(self.freeze)
        release = copy.deepcopy(self.release)
        release["freeze_sha256"] = hashlib.sha256(frozen).hexdigest()
        return frozen, encoded(release)

    def authorize(self, clock=None):
        return approval.authorize(
            *self.records(), self.measure, self.common, clock or (lambda: self.now)
        )

    def refused(self):
        with self.assertRaises(approval.ReleaseRefused):
            self.authorize()

    def test_complete_separate_freeze_and_run_returns_only_original_operation(self):
        authority = self.authorize()
        self.assertEqual(
            authority["root"], self.common / ".local/experiment-a-8800000002"
        )
        self.assertEqual(authority["source"], self.freeze["source"])
        self.assertEqual(
            set(authority["manifest"]),
            {"driver", "identity", "native", "original", "product"},
        )
        self.assertNotIn("authorization", authority["manifest"])
        self.assertIn("authorization", self.freeze["files"])
        self.assertEqual(authority["old_guard_sha"], approval.OLD_HASHES["a"])
        self.assertEqual(authority["p1_guard_sha"], approval.OLD_HASHES["p1"])

    def test_missing_records_deny_before_native_guard_or_backend(self):
        with (
            patch.object(approval, "common_root", return_value=self.common),
            patch.object(
                approval,
                "records",
                side_effect=approval.ReleaseRefused("A_P2_NATIVE_NOT_AUTHORIZED"),
            ),
            patch.object(approval, "measure") as measure,
            patch.object(driver, "Native") as native,
            patch.object(driver, "_authorized_parent") as parent,
            patch.object(driver, "_authorized_child") as child,
        ):
            for entry, args in ((driver.run_once, ()), (driver.child, ("token",))):
                with self.assertRaises(approval.ReleaseRefused):
                    entry(*args)
            measure.assert_not_called()
            native.assert_not_called()
            parent.assert_not_called()
            child.assert_not_called()

    def test_stage1_or_draft_approved_boolean_cannot_grant_permission(self):
        self.release["approved"] = True
        self.refused()
        self.measure.assert_not_called()

    def test_freeze_alone_cannot_release(self):
        with self.assertRaises(approval.ReleaseRefused):
            approval.authorize(
                encoded(self.freeze), b"{}", self.measure, self.common, lambda: self.now
            )
        self.measure.assert_not_called()

    def test_same_comment_cannot_freeze_and_authorize_run(self):
        self.release["owner_run_comment"] = self.freeze["owner_freeze_comment"]
        self.refused()

    def test_both_consumed_grants_cannot_be_used_again(self):
        for field in ("owner_freeze_comment", "owner_run_comment"):
            for old in approval.OLD.values():
                with self.subTest(field=field, old=old):
                    frozen, release = (
                        copy.deepcopy(self.freeze),
                        copy.deepcopy(self.release),
                    )
                    target = frozen if field == "owner_freeze_comment" else release
                    target[field] = old
                    raw = encoded(frozen)
                    release["freeze_sha256"] = hashlib.sha256(raw).hexdigest()
                    with self.assertRaises(approval.ReleaseRefused):
                        approval.authorize(
                            raw,
                            encoded(release),
                            self.measure,
                            self.common,
                            lambda: self.now,
                        )

    def test_missing_release_field_refused(self):
        del self.release["owner_run_comment"]
        self.refused()

    def test_missing_freeze_field_refused(self):
        del self.freeze["source"]
        self.refused()

    def test_foreign_plan_refused(self):
        self.release["plan"] = "other-plan"
        self.refused()

    def test_wrong_format_refused(self):
        self.freeze["format"] = "rigarus-a-freeze-v2"
        self.refused()

    def test_paths_and_extra_operations_are_not_configuration(self):
        for key in (
            "root",
            "sql",
            "http_url",
            "retry",
            "operation",
            "migration_allowed",
        ):
            release = copy.deepcopy(self.release)
            release[key] = "synthetic"
            frozen, _ = self.records()
            release["freeze_sha256"] = hashlib.sha256(frozen).hexdigest()
            with self.subTest(key=key), self.assertRaises(approval.ReleaseRefused):
                approval.authorize(
                    frozen,
                    encoded(release),
                    self.measure,
                    self.common,
                    lambda: self.now,
                )

    def test_only_exact_freeze_bytes_match_not_equivalent_json(self):
        frozen, released = self.records()
        with self.assertRaisesRegex(approval.ReleaseRefused, "FREEZE_BYTES"):
            approval.authorize(
                frozen + b"\n", released, self.measure, self.common, lambda: self.now
            )

    def test_source_hash_syntax_strict(self):
        self.freeze["source"] = "g" * 40
        self.refused()

    def test_actual_source_drift_refused(self):
        self.facts["source"] = "d" * 40
        self.refused()

    def test_new_helper_source_is_independently_frozen(self):
        self.facts["files"]["authorization"] = "f" * 64
        self.refused()

    def test_missing_fixed_source_file_refused(self):
        del self.freeze["files"]["identity"]
        self.refused()

    def test_extra_arbitrary_source_path_refused(self):
        self.freeze["files"]["../../unknown"] = "d" * 64
        self.refused()

    def test_support_file_drift_refused(self):
        self.facts["python_files"]["Lib/threading.py"] = "f" * 64
        self.refused()

    def test_wrong_launcher_or_base_image_refused(self):
        for key in approval.IMAGES:
            images = copy.deepcopy(self.facts["images"])
            self.facts["images"][key] = "0" * 64
            self.refused()
            self.facts["images"] = images

    def test_manifest_cannot_approve_another_interpreter(self):
        self.freeze["images"]["base"] = "f" * 64
        self.refused()

    def test_original_guards_cannot_be_replaced_by_new_hashes(self):
        self.freeze["old_guards"]["a"] = "e" * 64
        self.refused()

    def test_real_original_guard_drift_refused(self):
        self.facts["old_guards"]["p1"] = "e" * 64
        self.refused()

    def test_same_hash_copied_venv_not_original_requested_path_refused(self):
        self.facts["same_original_python"] = False
        self.refused()

    def test_environment_drift_refused(self):
        changes = {
            "platform": "linux",
            "windows": (10, 0, 26100),
            "python": (3, 13, 8),
            "bits": 32,
            "admin": True,
            "optimize": 1,
            "clean_python_env": False,
        }
        for key, value in changes.items():
            with self.subTest(key=key):
                original = self.facts[key]
                self.facts[key] = value
                self.refused()
                self.facts[key] = original

    def test_missing_runtime_evidence_refused(self):
        del self.facts["admin"]
        self.refused()

    def test_not_yet_valid_release_refused(self):
        self.now -= timedelta(seconds=1)
        self.refused()
        self.measure.assert_not_called()

    def test_expired_release_refused(self):
        self.now += timedelta(minutes=10)
        self.refused()

    def test_unbounded_release_window_refused(self):
        self.release["expires_at"] = "2026-12-07T08:00:00Z"
        self.refused()

    def test_invalid_or_non_utc_time_refused(self):
        self.release["not_before"] = "2026-12-07T06:00:00"
        self.refused()

    def test_expiry_during_measurement_refused(self):
        clock = Mock(side_effect=[self.now, self.now + timedelta(minutes=10)])
        with self.assertRaisesRegex(approval.ReleaseRefused, "WINDOW_EXHAUSTED"):
            self.authorize(clock)

    def test_guard_root_is_deterministic_not_random_retry_identity(self):
        self.assertEqual(self.authorize()["root"], self.authorize()["root"])
        self.assertEqual(self.authorize()["approval"], "8800000002")

    def test_path_like_or_non_ascii_or_invalid_comment_id_refused(self):
        for value in (
            True,
            8800000002,
            "../8800000002",
            "08800000002",
            "８８０００００００２",
            "",
            "new-random-id",
        ):
            self.release["owner_run_comment"] = value
            self.refused()

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaisesRegex(approval.ReleaseRefused, "DUPLICATE"):
            approval.parse(b'{"source":1,"source":2}')

    def test_bad_utf8_or_json_or_nonfinite_number_refused(self):
        for raw in (b"\xff", b"{", b'{"a":NaN}', b'{"a":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(approval.ReleaseRefused):
                approval.parse(raw)

    def test_oversized_or_empty_json_refused(self):
        for raw in (b"", b" " * 32769):
            with self.assertRaises(approval.ReleaseRefused):
                approval.parse(raw)

    def test_json_array_cannot_be_an_authority(self):
        with self.assertRaises(approval.ReleaseRefused):
            approval.authorize(
                b"[]", b"[]", self.measure, self.common, lambda: self.now
            )

    def test_record_reader_uses_only_two_fixed_paths_and_never_writes(self):
        with patch.object(
            approval, "read_fixed", side_effect=[b"freeze", b"release"]
        ) as reader:
            self.assertEqual(approval.records(self.common), (b"freeze", b"release"))
        self.assertEqual(
            [x.args[0] for x in reader.call_args_list],
            [
                self.common / ".local/a-native-approvals" / approval.PLAN / name
                for name in ("freeze.json", "release.json")
            ],
        )

    def test_symlink_and_reparse_and_nonregular_records_refused(self):
        for link, attrs, mode, links in (
            (True, 0, stat.S_IFREG, 1),
            (False, 0x400, stat.S_IFREG, 1),
            (False, 0, stat.S_IFIFO, 1),
            (False, 0, stat.S_IFREG, 2),
        ):
            path = Mock(
                lstat=Mock(
                    return_value=SimpleNamespace(
                        st_file_attributes=attrs, st_mode=mode, st_nlink=links
                    )
                ),
                is_symlink=Mock(return_value=link),
            )
            with self.assertRaises(approval.ReleaseRefused):
                approval.ordinary(path)

    def test_reader_detects_record_replacement(self):
        path = Mock(parents=[])

        def info(ino):
            return SimpleNamespace(st_dev=1, st_ino=ino, st_size=2, st_mtime_ns=3)

        path.open.return_value.__enter__ = Mock(
            return_value=Mock(read=Mock(return_value=b"{}"))
        )
        path.open.return_value.__exit__ = Mock(return_value=False)
        with patch.object(approval, "ordinary", side_effect=[info(1), info(2)]):
            with self.assertRaisesRegex(approval.ReleaseRefused, "FILE_CHANGED"):
                approval.read_fixed(path)

    def test_reader_missing_file_does_not_create_it(self):
        path = Mock(parents=[], lstat=Mock(side_effect=FileNotFoundError))
        with self.assertRaises(approval.ReleaseRefused):
            approval.read_fixed(path)
        path.open.assert_not_called()
        path.mkdir.assert_not_called()

    def test_wrapper_can_validate_with_complete_fakes_without_dispatch(self):
        frozen, released = self.records()
        real_authorize = approval.authorize

        def with_fixed_clock(fr, rr, measure, common, clock):
            return real_authorize(fr, rr, measure, common, lambda: self.now)

        with (
            patch.object(approval, "common_root", return_value=self.common),
            patch.object(approval, "records", return_value=(frozen, released)),
            patch.object(approval, "measure", return_value=self.facts) as measured,
            patch.object(approval, "authorize", side_effect=with_fixed_clock),
        ):
            authority = driver.native_authorization()
            measured.assert_called_once()
        self.assertEqual(authority["approval"], self.release["owner_run_comment"])

    def test_authorization_helper_contains_no_launch_write_or_guard_creator(self):
        tree = ast.parse(Path(approval.__file__).read_text(encoding="utf-8"))
        calls = [ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)]
        for forbidden in (
            "subprocess.Popen",
            "Native",
            "os.pipe",
            "path.mkdir",
            "path.write_bytes",
            "path.unlink",
            "sqlite3.connect",
        ):
            self.assertNotIn(forbidden, calls)

    def test_clock_rollback_or_less_than_existing_budget_refused(self):
        for after in (
            self.now - timedelta(seconds=1),
            self.now + timedelta(minutes=10, seconds=-7),
        ):
            clock = Mock(side_effect=[self.now, after])
            with self.assertRaisesRegex(approval.ReleaseRefused, "WINDOW_EXHAUSTED"):
                self.authorize(clock)

    def test_measure_uses_fixed_files_and_reads_only(self):
        repo, common = Path("synthetic-worktree"), self.common
        exe, base = (
            Path("synthetic-venv/Scripts/python.exe"),
            Path("synthetic-python/python.exe"),
        )
        old_a = common / ".local/experiment-a-7470043735/attempt.json"
        old_p1 = common / ".local/experiment-a-p1-7470506689/attempt.json"
        expected = {
            repo / "src/Rigarus.Backend" / value
            for value in approval.SOURCE_FILES.values()
        }
        expected.update(
            exe.parent.parent / "pyvenv.cfg"
            if value == "venv/pyvenv.cfg"
            else base.parent / value
            for value in approval.SUPPORT_FILES
        )
        expected.update((exe, base, old_a, old_p1))
        seen = []

        def opened(path, mode):
            self.assertEqual(mode, "rb")
            self.assertIn(path, expected)
            seen.append(path)
            stream = io.BytesIO(b"synthetic")
            stream.name = path
            return stream

        def digested(stream, algorithm):
            self.assertEqual(algorithm, "sha256")
            value = (
                approval.OLD_HASHES["a"]
                if stream.name == old_a
                else approval.OLD_HASHES["p1"]
                if stream.name == old_p1
                else "d" * 64
            )
            return SimpleNamespace(hexdigest=lambda: value)

        runtime = Mock(
            return_value={
                k: self.facts[k]
                for k in (
                    "platform",
                    "windows",
                    "python",
                    "bits",
                    "admin",
                    "optimize",
                    "clean_python_env",
                )
            }
        )
        with (
            patch.object(Path, "open", opened),
            patch.object(Path, "resolve", lambda p: p),
            patch.object(approval.hashlib, "file_digest", digested),
            patch.object(
                approval, "read_fixed", return_value=encoded(dict(python_path=str(exe)))
            ) as old_reader,
        ):
            facts = approval.measure(repo, common, lambda: "a" * 40, exe, base, runtime)
        self.assertEqual(set(seen), expected)
        self.assertEqual(len(seen), len(expected))
        self.assertEqual(set(facts["files"]), set(approval.SOURCE_FILES))
        self.assertEqual(set(facts["python_files"]), set(approval.SUPPORT_FILES))
        self.assertTrue(facts["same_original_python"])
        old_reader.assert_called_once_with(old_a)
        runtime.assert_called_once()

    def test_common_root_standard_checkout_is_read_only(self):
        repo = Path("synthetic-repo")
        with (
            patch.object(Path, "is_dir", return_value=True),
            patch.object(approval, "ordinary") as ordinary,
        ):
            self.assertEqual(approval.common_root(repo), repo)
        ordinary.assert_called_once_with(repo / ".git", directory=True)

    def test_common_root_worktree_metadata_is_not_a_guard(self):
        repo, shared = Path("synthetic-worktree"), Path("Q:/synthetic/.git")
        with (
            patch.object(Path, "is_dir", return_value=False),
            patch.object(
                approval,
                "read_fixed",
                side_effect=[
                    b"gitdir: Q:/synthetic/.git/worktrees/probe\n",
                    b"../..\n",
                ],
            ) as reader,
            patch.object(Path, "resolve", return_value=shared),
            patch.object(approval, "ordinary") as ordinary,
        ):
            self.assertEqual(approval.common_root(repo), shared.parent)
        self.assertEqual(reader.call_count, 2)
        ordinary.assert_called_once_with(shared, directory=True)


if __name__ == "__main__":
    unittest.main()
