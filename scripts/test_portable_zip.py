"""#167 isolated synthetic file-only ZIP packaging checks, never execute EXEs.

Uses tiny fake PE headers; not evidence that Rigarus works on Windows.
Run explicitly: python -m unittest discover -s scripts -p test_portable_zip.py -v
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

import new_rigarus_portable_zip as portable


COMMIT = "a" * 40
FORBIDDEN_ATTEMPTS = []


def no_runtime_actions(event, args):
    if event.startswith(("subprocess.", "socket.", "os.exec", "os.spawn")) or event in {
        "sqlite3.connect",
        "os.system",
        "os.startfile",
    }:
        FORBIDDEN_ATTEMPTS.append(event)
        raise AssertionError(f"Synthetic packaging forbids runtime action: {event}")


sys.addaudithook(no_runtime_actions)


def tearDownModule():
    if FORBIDDEN_ATTEMPTS:
        raise AssertionError(f"Forbidden runtime attempts: {FORBIDDEN_ATTEMPTS}")


def fake_pe(path: Path, machine: int = 0x8664) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = bytearray(512)
    image[:2] = b"MZ"
    image[60:64] = (128).to_bytes(4, "little")
    image[128:132] = b"PE\x00\x00"
    image[132:134] = machine.to_bytes(2, "little")
    path.write_bytes(image)


class PortableZipSynthetic(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        (self.repo / ".git").mkdir(parents=True)
        config = self.repo / "src/Rigarus.Tauri/src-tauri/tauri.conf.json"
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "version": "0.1.0",
                    "bundle": {
                        "resources": {
                            "../../../artifacts/sidecar/Rigarus.Sidecar/": "sidecar/"
                        },
                        "windows": {"webviewInstallMode": {"type": "offlineInstaller"}},
                    },
                }
            ),
            encoding="utf-8",
        )
        self.app = (
            self.repo
            / "src/Rigarus.Tauri/src-tauri/target/release/rigarus-dispatch.exe"
        )
        self.sidecar = self.repo / "artifacts/sidecar/Rigarus.Sidecar"
        self.sideexe = self.sidecar / "Rigarus.Sidecar.exe"
        fake_pe(self.app)
        fake_pe(self.sideexe)
        self.app_sha = portable.digest(self.app)
        self.side_sha = portable.digest(self.sideexe)
        self.internal = self.sidecar / "_internal"
        self.internal.mkdir()
        (self.internal / "rigarus-build.json").write_text(
            json.dumps({"application_version": "0.1.0", "build_commit": COMMIT}),
            encoding="utf-8",
        )
        (self.internal / "python313.dll").write_bytes(b"SYNTHETIC_DLL_NOT_REAL")
        self.out = self.repo / "artifacts/portable/candidate-1"

    def run_packager(self, out: Path | None = None) -> dict:
        return portable.assemble(
            self.repo,
            out or self.out,
            COMMIT,
            self.app_sha,
            self.side_sha,
        )

    def test_valid_synthetic_package_layout_hash_and_labels(self):
        result = self.run_packager()
        self.assertEqual(result["status"], "STATIC_PACKAGE_ONLY")
        self.assertFalse(result["public_release"])
        self.assertEqual(result["runtime_acceptance"], "NOT_RUN")
        zippath = self.out / result["zip"]
        self.assertEqual(portable.digest(zippath), result["zip_sha256"])
        self.assertEqual(
            (self.out / "SHA256SUMS.txt").read_text(encoding="ascii"),
            f"{result['zip_sha256']}  {result['zip']}\n",
        )
        with zipfile.ZipFile(zippath) as zipped:
            files = set(zipped.namelist())
            self.assertIn("Rigarus Dispatch/Rigarus Dispatch.exe", files)
            self.assertIn("Rigarus Dispatch/sidecar/Rigarus.Sidecar.exe", files)
            self.assertIn(
                "Rigarus Dispatch/sidecar/_internal/rigarus-build.json", files
            )
            self.assertIn("Rigarus Dispatch/START-HERE.zh-CN.txt", files)
            self.assertIn("Rigarus Dispatch/START-HERE.en.txt", files)
            manifest = json.loads(
                zipped.read("Rigarus Dispatch/portable-manifest.json")
            )
            self.assertFalse(manifest["release_authorized"])
            self.assertFalse(manifest["runtime_webview2_bundled"])
            self.assertEqual(
                manifest["desktop_binary_source_provenance"],
                "NotCryptographicallyEstablished",
            )
            self.assertNotIn("SYNTHETIC_DLL_NOT_REAL", str(manifest))
            self.assertIn(
                "WebView2 Runtime",
                zipped.read("Rigarus Dispatch/START-HERE.en.txt").decode("utf-8"),
            )
        self.assertEqual(result["files_verified"], len(files))

    def test_default_entry_is_opt_in_only(self):
        argv = [
            "new_rigarus_portable_zip.py",
            "--output",
            str(self.out),
            "--source-commit",
            COMMIT,
            "--desktop-sha256",
            self.app_sha,
            "--sidecar-sha256",
            self.side_sha,
        ]
        with (
            patch.object(portable.sys, "argv", argv),
            patch.object(portable, "assemble") as call,
        ):
            with self.assertRaises(SystemExit) as refusal:
                portable.main()
            self.assertEqual(refusal.exception.code, 2)
            call.assert_not_called()
        self.assertFalse((self.repo / "artifacts/portable").exists())

    def test_env_journal_and_diagnostic_artifacts_refused(self):
        for number, relative in enumerate(
            (
                "_internal/.env.production",
                "_internal/customer.db-journal",
                "diagnostics/trace.json",
                "_internal/credentials.json",
                "_internal/id_rsa",
                "recovery/pending.json",
            )
        ):
            path = self.sidecar / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"SYNTHETIC_PRIVATE_ONLY")
            output = self.out.with_name(f"privacy-{number}")
            try:
                with (
                    self.subTest(relative=relative),
                    self.assertRaisesRegex(ValueError, "FORBIDDEN_PAYLOAD_PATH"),
                ):
                    self.run_packager(output)
                self.assertFalse(output.exists())
            finally:
                path.unlink()

    def test_windows_ambiguous_components_refused(self):
        for value in (
            "CON.txt",
            "nul",
            "COM1.dll",
            "LPT1",
            "file.",
            "file ",
            "unsafe|name",
            "unsafe\x01name",
        ):
            with (
                self.subTest(value=repr(value)),
                self.assertRaisesRegex(ValueError, "FORBIDDEN_PAYLOAD_PATH"),
            ):
                portable.safe_component(Path(value))

    def test_directory_case_aliases_and_file_directory_conflict_refused(self):
        for names in (["A/first.dll", "a/second.dll"], ["a", "a/nested.dll"]):
            with (
                self.subTest(names=names),
                self.assertRaisesRegex(ValueError, "CASE_COLLISION"),
            ):
                portable.no_case_collisions(names)

    def test_raw_archive_component_aliases_refused(self):
        for name in ("A//file.dll", "A/./file.dll", "A/../file.dll", "A\\file.dll"):
            with (
                self.subTest(name=name),
                self.assertRaisesRegex(ValueError, "FORBIDDEN_PAYLOAD_PATH"),
            ):
                portable.no_case_collisions([name])

    def test_build_stamp_drift_before_snapshot_refused(self):
        original = portable.digest

        def change_stamp(path):
            if Path(path).name == "rigarus-build.json":
                Path(path).write_text(
                    json.dumps(
                        {"application_version": "0.1.0", "build_commit": "b" * 40}
                    ),
                    encoding="utf-8",
                )
            return original(path)

        with patch.object(portable, "digest", side_effect=change_stamp):
            with self.assertRaisesRegex(ValueError, "INPUT_CONTENT_CHANGED"):
                self.run_packager()
        self.assertFalse(self.out.exists())

    def test_zip_readback_refuses_even_extra_directory_entries(self):
        result = self.run_packager()
        archive = self.out / result["zip"]
        with zipfile.ZipFile(archive) as zipped:
            expected = {
                info.filename: (
                    info.file_size,
                    hashlib.sha256(zipped.read(info)).hexdigest(),
                )
                for info in zipped.infolist()
            }
        with zipfile.ZipFile(archive, "a") as zipped:
            zipped.writestr("../SYNTHETIC_ESCAPE/", "")
        with self.assertRaisesRegex(ValueError, "ZIP_UNEXPECTED_DIRECTORY"):
            portable.verify_archive(archive, expected)

    def test_copy_cannot_silently_change_pinned_desktop_bytes(self):
        original = portable.shutil.copy2

        def tamper(source, target, *args, **kwargs):
            result = original(source, target, *args, **kwargs)
            if Path(target).name == portable.APP_NAME:
                Path(target).write_bytes(b"SYNTHETIC_TAMPER")
            return result

        with patch.object(portable.shutil, "copy2", side_effect=tamper):
            with self.assertRaisesRegex(ValueError, "STAGED_INPUT_MISMATCH"):
                self.run_packager()
        self.assertTrue(self.out.exists())  # Failed evidence must remain.
        self.assertEqual(list(self.out.glob("*.zip")), [])

    def test_walk_permission_error_cannot_omit_input_files(self):
        def denied_walk(_root, *, followlinks, onerror=None):
            if onerror is not None:
                onerror(PermissionError("SYNTHETIC_DENIED"))
            return iter(())

        with patch.object(portable.os, "walk", side_effect=denied_walk):
            with self.assertRaisesRegex(PermissionError, "SYNTHETIC_DENIED"):
                portable.files_in(self.sidecar)

    def test_real_synthetic_extract_and_manifest_match_every_file(self):
        source_pins = {
            self.app: portable.digest(self.app),
            self.sideexe: portable.digest(self.sideexe),
        }
        result = self.run_packager()
        destination = self.repo / "fresh-synthetic-extraction"
        destination.mkdir(exist_ok=False)
        with zipfile.ZipFile(self.out / result["zip"]) as zipped:
            zipped.extractall(destination)
            expected = {
                i.filename: hashlib.sha256(zipped.read(i)).hexdigest()
                for i in zipped.infolist()
            }
        actual = {
            p.relative_to(destination).as_posix(): portable.digest(p)
            for p in destination.rglob("*")
            if p.is_file()
        }
        self.assertEqual(actual, expected)
        manifest = json.loads(
            (destination / portable.PAYLOAD_NAME / "portable-manifest.json").read_text(
                encoding="utf-8", errors="strict"
            )
        )
        self.assertEqual(len(manifest["files"]) + 1, result["files_verified"])
        for item in manifest["files"]:
            extracted = destination / portable.PAYLOAD_NAME / item["path"]
            self.assertEqual(
                (extracted.stat().st_size, portable.digest(extracted)),
                (item["size"], item["sha256"]),
            )
        self.assertEqual({p: portable.digest(p) for p in source_pins}, source_pins)
        self.assertEqual(
            manifest["user_data"], "LocalAppData/RigarusDispatch/data/rigarus.db"
        )
        self.assertFalse((destination / "data").exists())

    def test_reparse_source_and_ancestor_metadata_refused(self):
        original = Path.lstat
        for forbidden in (self.sidecar, self.repo.parent):

            def observed(path, *args, **kwargs):
                if path == forbidden:
                    return SimpleNamespace(
                        st_mode=stat.S_IFDIR,
                        st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
                    )
                return original(path, *args, **kwargs)

            with self.subTest(
                role="source" if forbidden == self.sidecar else "ancestor"
            ):
                with patch.object(Path, "lstat", observed):
                    with self.assertRaisesRegex(
                        ValueError, "REPARSE_OR_LINK_NOT_ALLOWED"
                    ):
                        portable.guard_path(self.sidecar)

    def test_dangling_reparse_metadata_not_skipped_as_missing(self):
        record = SimpleNamespace(
            st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT
        )
        with (
            patch.object(Path, "lstat", return_value=record),
            patch.object(Path, "exists", return_value=False),
            patch.object(Path, "is_symlink", return_value=False),
        ):
            with self.assertRaisesRegex(ValueError, "REPARSE_OR_LINK_NOT_ALLOWED"):
                portable.guard_path(self.sidecar)

    def test_hardlink_metadata_refused(self):
        record = SimpleNamespace(st_mode=stat.S_IFREG, st_nlink=2)
        with patch.object(Path, "stat", return_value=record):
            with self.assertRaisesRegex(ValueError, "HARDLINK_NOT_ALLOWED"):
                portable.regular(self.app)

    def test_copied_sidecar_resource_drift_preserves_failure(self):
        original = portable.shutil.copy2

        def altered(source, target, *args, **kwargs):
            result = original(source, target, *args, **kwargs)
            if Path(target).name == "python313.dll":
                Path(target).write_bytes(b"SYNTHETIC_CHANGED_RESOURCE")
            return result

        with patch.object(portable.shutil, "copy2", side_effect=altered):
            with self.assertRaisesRegex(ValueError, "STAGED_INPUT_MISMATCH"):
                self.run_packager()
        self.assertTrue(self.out.exists())
        self.assertEqual(list(self.out.glob("*.zip")), [])

    def test_certificates_remain_blocked_pending_review(self):
        (self.internal / "cacert.pem").write_text("SYNTHETIC_CERT", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "FORBIDDEN_PAYLOAD_PATH"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_runtime_archive_remains_blocked_pending_resource_review(self):
        with zipfile.ZipFile(self.internal / "base_library.zip", "x") as archive:
            archive.writestr("synthetic.pyc", b"SYNTHETIC_NOT_PYTHON_BYTECODE")
        with self.assertRaisesRegex(ValueError, "FORBIDDEN_PAYLOAD_PATH"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_sidecar_exe_hash_drift_refused(self):
        with self.assertRaisesRegex(ValueError, "SIDECAR_EXE_SHA_MISMATCH"):
            portable.assemble(self.repo, self.out, COMMIT, self.app_sha, "0" * 64)
        self.assertFalse(self.out.exists())

    def test_missing_internal_resources_refused(self):
        for item in self.internal.iterdir():
            item.unlink()
        self.internal.rmdir()
        with self.assertRaisesRegex(ValueError, "INCOMPLETE_ONEDIR_SIDECAR"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_bounded_inventory_refused_without_output(self):
        for limit in ("MAX_FILES", "MAX_BYTES"):
            with self.subTest(limit=limit), patch.object(portable, limit, 1):
                with self.assertRaisesRegex(ValueError, "PACKAGE_INVENTORY_LIMIT"):
                    self.run_packager()
        self.assertFalse(self.out.exists())

    def test_zip_readback_refuses_changed_bytes_with_same_length(self):
        archive = self.repo / "synthetic-tamper.zip"
        name = "Rigarus Dispatch/sidecar/module.dll"
        with zipfile.ZipFile(archive, "x") as zipped:
            zipped.writestr(name, b"BAD")
        expected = {name: (3, hashlib.sha256(b"OLD").hexdigest())}
        with self.assertRaisesRegex(ValueError, "ZIP_READBACK_MISMATCH"):
            portable.verify_archive(archive, expected)

    def test_missing_compiled_app_rejected_without_output(self):
        self.app.unlink()
        with self.assertRaises(ValueError):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_exe_hash_drift_rejected_without_output(self):
        with self.assertRaisesRegex(ValueError, "DESKTOP_EXE_SHA_MISMATCH"):
            portable.assemble(
                self.repo, self.out, COMMIT, "0" * 64, portable.digest(self.sideexe)
            )
        self.assertFalse(self.out.exists())

    def test_sidecar_stamp_mismatch_rejected_without_output(self):
        stamp = self.internal / "rigarus-build.json"
        stamp.write_text(
            json.dumps({"application_version": "0.1.0", "build_commit": "b" * 40}),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "SIDECAR_SOURCE_MISMATCH"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_sidecar_wrong_arch_rejected_without_output(self):
        fake_pe(self.sideexe, machine=0x14C)
        with self.assertRaisesRegex(ValueError, "EXPECTED_PE_AMD64"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_database_or_backup_artifact_rejected(self):
        for relative in (
            "data/customer.db",
            "backups/source.bak",
            "_internal/profile.db-shm",
            "exports/report.xlsx",
        ):
            path = self.sidecar / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"SENSITIVE_SYNTHETIC_ONLY")
            with (
                self.subTest(relative=relative),
                self.assertRaisesRegex(ValueError, "FORBIDDEN_PAYLOAD_PATH"),
            ):
                self.run_packager()
            self.assertFalse(self.out.exists())
            path.unlink()

    def test_existing_output_rejected_without_overwrite(self):
        self.out.mkdir(parents=True)
        witness = self.out / "witness.txt"
        witness.write_text("UNCHANGED", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "NEW_IGNORED_OUTPUT_REQUIRED"):
            self.run_packager()
        self.assertEqual(witness.read_text(encoding="utf-8"), "UNCHANGED")

    def test_destination_outside_ignored_root_rejected(self):
        with self.assertRaisesRegex(ValueError, "NEW_IGNORED_OUTPUT_REQUIRED"):
            self.run_packager(self.repo / "release-public")
        self.assertFalse((self.repo / "release-public").exists())

    def test_case_collision_rejected(self):
        a = self.internal / "TOOLS.DLL"
        b = self.internal / "tools.dll"
        a.write_bytes(b"A")
        b.write_bytes(b"B")
        if a.samefile(b):
            self.skipTest("Host filesystem cannot represent case-colliding files")
        with self.assertRaisesRegex(ValueError, "CASE_COLLISION"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_source_config_drift_rejected(self):
        conf = self.repo / "src/Rigarus.Tauri/src-tauri/tauri.conf.json"
        value = json.loads(conf.read_text(encoding="utf-8"))
        value["bundle"]["resources"] = {}
        conf.write_text(json.dumps(value), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "TAURI_PORTABLE_CONTRACT_CHANGED"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_existing_symlink_in_sidecar_rejected(self):
        other = self.repo / "private.txt"
        other.write_text("SYNTHETIC_PRIVATE", encoding="utf-8")
        link = self.sidecar / "linked.dll"
        try:
            link.symlink_to(other)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable on this host")
        with self.assertRaisesRegex(ValueError, "REPARSE_OR_LINK_NOT_ALLOWED"):
            self.run_packager()
        self.assertFalse(self.out.exists())

    def test_zip_readback_detects_extra_member(self):
        result = self.run_packager()
        zippath = self.out / result["zip"]
        with zipfile.ZipFile(zippath) as zipped:
            expected = {
                info.filename: (
                    info.file_size,
                    hashlib.sha256(zipped.read(info)).hexdigest(),
                )
                for info in zipped.infolist()
            }
        with zipfile.ZipFile(zippath, "a") as zipped:
            zipped.writestr("../SYNTHETIC_ESCAPE.txt", "NO")
        with self.assertRaises(ValueError):
            portable.verify_archive(zippath, expected)

    def test_duplicate_case_insensitive_members_rejected(self):
        with self.assertRaisesRegex(ValueError, "CASE_COLLISION"):
            portable.no_case_collisions(["A/file.txt", "a/FILE.txt"])


if __name__ == "__main__":
    unittest.main()
