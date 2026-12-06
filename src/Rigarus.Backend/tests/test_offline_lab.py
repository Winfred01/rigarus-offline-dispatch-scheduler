"""S2 preflight product tests; not a held-session/native qualification."""

import io
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from rigarus_backend import offline_lab, sidecar


class OfflineLabPreflightTests(unittest.TestCase):
    def invoke(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = offline_lab.cli()
        return code, json.loads(output.getvalue())

    def test_gate_default_closed_before_runtime_or_database_probe(self):
        with (
            patch.dict(os.environ, RIGARUS_S2_TEST="0"),
            patch("rigarus_backend.offline_lab.loaded_sqlite") as loaded,
        ):
            code, report = self.invoke()
        self.assertEqual(code, 2)
        loaded.assert_not_called()
        self.assertFalse(report["migration_allowed"])
        self.assertFalse(report["preparation_allowed"])
        self.assertFalse(report["verified_quiescent"])

    def test_official_patch_ranges_are_not_a_generic_version_whitelist(self):
        for version in ("3.44.6", "3.44.9", "3.50.7", "3.50.8", "3.51.3", "3.52.0"):
            self.assertTrue(offline_lab.patched_wal_runtime(version), version)
        for version in ("3.44.5", "3.45.0", "3.49.9", "3.50.4", "3.50.6", "3.51.2"):
            self.assertFalse(offline_lab.patched_wal_runtime(version), version)

    def test_unknown_version_never_gets_patch_recognition(self):
        for version in (None, 3500700, "", "3.50", "3.50.7-custom", "3.51.3\n"):
            with self.subTest(version=version), self.assertRaises(Exception):
                offline_lab.patched_wal_runtime(version)

    def test_actual_process_identity_matches_memory_sqlite_and_images(self):
        with patch.dict(os.environ, RIGARUS_S2_TEST="1"):
            report = offline_lab.runtime_report()
            code, repeated = self.invoke()
        self.assertEqual(report["sqlite_version"], sqlite3.sqlite_version)
        self.assertEqual(
            code, 0 if offline_lab.patched_wal_runtime(sqlite3.sqlite_version) else 2
        )
        self.assertEqual(report["sqlite_module"], repeated["sqlite_module"])
        self.assertEqual(report["sqlite_module"]["name"].lower(), "sqlite3.dll")
        self.assertEqual(len(report["sqlite_module"]["sha256"]), 64)
        self.assertEqual(len(report["build_commit"]), 40)
        self.assertEqual(report["database_opened"], "MemoryOnly")
        self.assertEqual(report["evidence_layer"], "SourcePython")
        for name in (
            "profile_created",
            "held_session_created",
            "lab_evidence_held",
            "physical_store_verified",
            "preparation_allowed",
            "migration_allowed",
            "verified_quiescent",
        ):
            self.assertIs(report[name], False)

    def test_loaded_dll_and_sql_binding_mismatch_blocks(self):
        with (
            patch.dict(os.environ, RIGARUS_S2_TEST="1"),
            patch(
                "rigarus_backend.offline_lab.loaded_sqlite",
                return_value=("0.0.0", "bad", {}),
            ),
        ):
            code, report = self.invoke()
        self.assertEqual(code, 2)
        self.assertEqual(report["runtime_gate"], "Blocked")
        self.assertNotIn("sqlite_module", report)

    def test_recognized_patch_still_cannot_produce_a_held_or_migration_permit(self):
        source = "2026-03-13 00:00:00 " + "a" * 64
        with (
            patch.dict(os.environ, RIGARUS_S2_TEST="1"),
            patch("rigarus_backend.offline_lab.sqlite3.connect") as connect,
            patch("rigarus_backend.offline_lab.sqlite3.sqlite_version", "3.51.3"),
            patch(
                "rigarus_backend.offline_lab.loaded_sqlite",
                return_value=("3.51.3", source, {}),
            ),
        ):
            connect.return_value.execute.return_value.fetchone.return_value = (
                "3.51.3",
                source,
            )
            code, report = self.invoke()
        connect.assert_called_once_with(":memory:")
        connect.return_value.close.assert_called_once()
        self.assertEqual(code, 0)
        self.assertEqual(report["runtime_gate"], "PatchRecognizedOnly")
        for name in (
            "lab_evidence_held",
            "preparation_allowed",
            "migration_allowed",
            "verified_quiescent",
            "physical_store_verified",
        ):
            self.assertIs(report[name], False)

    def test_module_read_failure_is_sanitized_without_path_or_traceback(self):
        with (
            patch.dict(os.environ, RIGARUS_S2_TEST="1"),
            patch(
                "rigarus_backend.offline_lab.loaded_sqlite",
                side_effect=OSError("private synthetic diagnostic path"),
            ),
        ):
            code, report = self.invoke()
        self.assertEqual(code, 2)
        self.assertNotIn("private", json.dumps(report))
        self.assertFalse(report["lab_evidence_held"])

    def test_environment_root_is_not_opened_or_created(self):
        with tempfile.TemporaryDirectory(prefix="rigarus-s2-runtime-") as temporary:
            root = Path(temporary) / "must-not-create"
            with patch.dict(
                os.environ,
                RIGARUS_S2_TEST="1",
                RIGARUS_SMOKE_DATA_ROOT=str(root),
                RIGARUS_DATA_ROOT=str(root),
            ):
                self.invoke()
            self.assertFalse(root.exists())

    def test_image_limit_and_exact_readback_identity(self):
        with tempfile.TemporaryDirectory(prefix="rigarus-s2-image-") as temporary:
            image = Path(temporary) / "synthetic-image"
            image.write_bytes(b"synthetic runtime identity")
            value = offline_lab.image_identity(image)
            self.assertEqual(value["name"], image.name)
            self.assertEqual(value["size"], image.stat().st_size)
            self.assertNotIn(str(image.parent), json.dumps(value))
            image.write_bytes(b"")
            with self.assertRaises(Exception):
                offline_lab.image_identity(image)

    def test_early_sidecar_entry_never_enters_normal_initialization(self):
        with (
            patch.dict(os.environ, RIGARUS_S2_TEST="0"),
            patch("sys.argv", ["sidecar", "--offline-lab-runtime"]),
            patch("rigarus_backend.sidecar._ordinary_main") as normal,
        ):
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(sidecar.main(), 2)
            normal.assert_not_called()
        self.assertEqual(json.loads(output.getvalue())["runtime_gate"], "Blocked")

    def test_entry_rejects_path_sql_and_control_commands(self):
        for arguments in (
            ["--database", "synthetic.db"],
            ["--sql", "SELECT 1"],
            ["--action", "CaptureSafetyPoint"],
            ["--action", "Close"],
        ):
            with (
                self.subTest(arguments=arguments),
                patch("sys.argv", ["sidecar", "--offline-lab-runtime", *arguments]),
                patch("rigarus_backend.sidecar._ordinary_main") as normal,
            ):
                with redirect_stdout(io.StringIO()), patch("sys.stderr", io.StringIO()):
                    with self.assertRaises(SystemExit):
                        sidecar.main()
                normal.assert_not_called()
