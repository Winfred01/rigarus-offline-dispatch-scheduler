"""R0 tooling contract tests; synthetic byte fixtures are never executed."""

import hashlib
import io
import json
import os
import sqlite3
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import sqlite_lab_bundle as lab


def pe(machine=0x8664):
    image = bytearray(256)
    image[:2] = b"MZ"
    struct.pack_into("<I", image, 60, 64)
    image[64:68] = b"PE" + bytes(2)
    struct.pack_into("<H", image, 68, machine)
    return bytes(image)


def archive(members=None):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as result:
        for name, contents in members or (
            ("sqlite3.dll", pe()),
            ("sqlite3.def", b"exports"),
        ):
            result.writestr(name, contents)
    return output.getvalue()


class SqliteLabBundleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="rigarus-r0-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "source"
        (self.source / "_internal").mkdir(parents=True)
        (self.source / "Rigarus.Sidecar.exe").write_bytes(pe())
        (self.source / lab.DLL).write_bytes(b"original synthetic DLL, never executed")
        self.commit = "a" * 40
        lab.write_new(
            self.source / "_internal/rigarus-build.json",
            lab.canonical(dict(application_version="0.1.0", build_commit=self.commit)),
        )
        self.destination = self.root / "new-lab"
        self.before = lab.catalog(self.source)

    def pins(self, raw):
        stack = ExitStack()
        stack.enter_context(patch.dict(os.environ, RIGARUS_SQLITE_LAB_BUILD="1"))
        stack.enter_context(patch.object(lab, "SIZE", len(raw)))
        stack.enter_context(
            patch.object(lab, "SHA3", hashlib.sha3_256(raw).hexdigest())
        )

        def download(path):
            path.write_bytes(raw)  # Unit-only already-pinned byte fixture.
            return raw

        stack.enter_context(patch.object(lab, "download", download))
        return stack

    def build(self):
        return lab.build(self.source, self.destination, self.commit)

    def test_default_closed_before_any_source_or_destination_access(self):
        with (
            patch.dict(os.environ, RIGARUS_SQLITE_LAB_BUILD="0"),
            self.assertRaisesRegex(ValueError, "R0_TEST_SCOPE_CLOSED"),
        ):
            lab.build(self.root / "not-present", self.destination, self.commit)
        self.assertFalse(self.destination.exists())

    def test_strict_checksum_size_and_pe_architecture(self):
        good = archive()
        with self.pins(good):
            self.assertEqual(lab.archive_dll(good), pe())
            for corrupt in (good[:-1], good + b"x", good[:20] + b"x" + good[21:]):
                with self.assertRaises(ValueError):
                    lab.archive_dll(corrupt)
        for bad in (b"not a PE", pe(0x14C)):
            raw = archive((("sqlite3.dll", bad), ("sqlite3.def", b"exports")))
            with self.pins(raw), self.assertRaises(ValueError):
                lab.archive_dll(raw)

    def test_zip_crc_is_independently_checked_after_fixture_hash_matches(self):
        raw = bytearray(archive())
        raw[30 + len("sqlite3.dll") + 120] ^= 1
        raw = bytes(raw)
        with self.pins(raw), self.assertRaises(zipfile.BadZipFile):
            lab.archive_dll(raw)

    def test_duplicate_traversal_case_conflict_unknown_members_refused(self):
        for members in (
            (("sqlite3.dll", pe()), ("sqlite3.dll", pe())),
            (("../sqlite3.dll", pe()), ("sqlite3.def", b"exports")),
            (("SQLITE3.DLL", pe()), ("sqlite3.def", b"exports")),
            (("sqlite3.dll", pe()), ("sqlite3.def", b"exports"), ("extra", b"unknown")),
        ):
            with self.subTest(names=[m[0] for m in members]):
                raw = archive(members)
                with self.pins(raw), self.assertRaises(ValueError):
                    lab.archive_dll(raw)

    def test_archive_symlink_refused(self):
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w") as package:
            entry = zipfile.ZipInfo("sqlite3.dll")
            entry.create_system = 3
            entry.external_attr = (stat.S_IFLNK | 0o777) << 16
            package.writestr(entry, pe())
            package.writestr("sqlite3.def", b"exports")
        raw = output.getvalue()
        with self.pins(raw), self.assertRaisesRegex(ValueError, "R0_ARCHIVE_UNSAFE"):
            lab.archive_dll(raw)

    def test_success_copies_only_into_new_lab_and_preserves_original(self):
        with self.pins(archive()):
            record = self.build()
            self.assertEqual(
                lab.verify(self.source, self.destination, self.commit), record
            )
            self.assertEqual(lab.catalog(self.source), self.before)
            self.assertEqual(
                (self.destination / "Rigarus.Sidecar" / lab.DLL).read_bytes(), pe()
            )
            self.assertEqual(record["sqlite_version"], lab.VERSION)
            for key in (
                "lab_only",
                "migration_allowed",
                "preparation_allowed",
                "verified_quiescent",
            ):
                self.assertIs(record[key], key == "lab_only")

    def test_existing_destination_and_wrong_source_build_not_overwritten(self):
        self.destination.mkdir()
        sentinel = self.destination / "retain"
        sentinel.write_bytes(b"original")
        with self.pins(archive()), self.assertRaises(FileExistsError):
            self.build()
        self.assertEqual(sentinel.read_bytes(), b"original")
        with self.assertRaisesRegex(ValueError, "R0_BUILD_MISMATCH"):
            lab.check_source(self.source, "b" * 40)
        self.assertEqual(lab.catalog(self.source), self.before)

    def test_unexpected_data_refused_and_retained(self):
        for name in ("pending.json", "customer.db", "arbitrary.zip", "unknown"):
            path = self.source / "_internal" / name
            path.write_bytes(b"retained")
            with self.assertRaises(ValueError):
                lab.check_source(self.source, self.commit)
            self.assertEqual(path.read_bytes(), b"retained")
            path.unlink()  # Only this unit's exclusively owned synthetic fixture.

    def test_actual_owned_junction_refused_before_target_read(self):
        target = self.root / "owned-target"
        target.mkdir()
        sentinel = target / "sentinel.bin"
        sentinel.write_bytes(b"preserve owned fixture")
        junction = self.source / "_internal/owned-junction"
        process = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(junction), str(target)],
            capture_output=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if process.returncode != 0:
            self.skipTest(
                f"Owned junction creation exit {process.returncode}; no privilege/policy change attempted"
            )
        try:
            with self.assertRaisesRegex(ValueError, "R0_REPARSE"):
                lab.check_source(self.source, self.commit)
            self.assertEqual(sentinel.read_bytes(), b"preserve owned fixture")
        finally:
            junction.rmdir()  # Removes this junction only; retains its owned target.

    def test_copy_and_sync_fault_never_publish_manifest_or_change_original(self):
        for failure in ("copy", "sync"):
            with self.subTest(failure=failure), self.pins(archive()):
                destination = self.root / failure
                fault = (
                    patch.object(
                        lab, "write_new", side_effect=OSError("controlled copy fault")
                    )
                    if failure == "copy"
                    else patch.object(
                        lab.os, "fsync", side_effect=OSError("controlled sync fault")
                    )
                )
                with fault:
                    with self.assertRaises(OSError):
                        lab.build(self.source, destination, self.commit)
                self.assertFalse((destination / lab.MANIFEST).exists())
                self.assertEqual(lab.catalog(self.source), self.before)

    def test_copy_readback_mismatch_never_publishes_success(self):
        read = Path.read_bytes

        def readback(path):
            if (
                path.is_relative_to(self.destination)
                and path.name == "Rigarus.Sidecar.exe"
            ):
                return b"controlled readback mismatch"
            return read(path)

        with self.pins(archive()), patch.object(Path, "read_bytes", readback):
            with self.assertRaisesRegex(ValueError, "R0_READBACK"):
                self.build()
        self.assertFalse((self.destination / lab.MANIFEST).exists())
        self.assertEqual(lab.catalog(self.source), self.before)

    def test_source_or_lab_change_and_forged_gate_refused_without_cleanup(self):
        with self.pins(archive()):
            self.build()
            original = (self.destination / lab.MANIFEST).read_bytes()
            value = json.loads(original)
            value["migration_allowed"] = True
            (self.destination / lab.MANIFEST).write_bytes(lab.canonical(value))
            with self.assertRaisesRegex(ValueError, "R0_MANIFEST"):
                lab.verify(self.source, self.destination, self.commit)
            (self.destination / lab.MANIFEST).write_bytes(original)
            path = self.destination / "Rigarus.Sidecar" / lab.DLL
            path.write_bytes(b"corrupt but retained")
            with self.assertRaisesRegex(ValueError, "R0_LAB_CHANGED"):
                lab.verify(self.source, self.destination, self.commit)
            self.assertEqual(path.read_bytes(), b"corrupt but retained")
            self.assertEqual(lab.catalog(self.source), self.before)

    def test_strict_record_rejects_duplicate_fields_and_oversize(self):
        for raw in (b'{"format":1,"format":2}', b" " * 65537):
            path = self.root / "untrusted.json"
            path.write_bytes(raw)
            with self.assertRaises(ValueError):
                lab.read_record(path)

    def test_download_origin_and_byte_budget(self):
        class Response(io.BytesIO):
            url = lab.URL

        response = Response(archive())
        with (
            patch.object(lab, "open_archive", return_value=response),
            patch.object(lab, "SIZE", 1),
        ):
            with self.assertRaisesRegex(ValueError, "R0_DOWNLOAD_LIMIT"):
                lab.download(self.root / "partial.zip")
        self.assertTrue((self.root / "partial.zip").exists())
        response = Response(b"x")
        response.url = "https://untrusted.example/runtime.zip"
        with patch.object(lab, "open_archive", return_value=response):
            with self.assertRaisesRegex(ValueError, "R0_DOWNLOAD_ORIGIN"):
                lab.download(self.root / "must-not-write")
        self.assertFalse((self.root / "must-not-write").exists())

    def test_storage_budget_refuses_before_destination_creation(self):
        with (
            self.pins(archive()),
            patch.object(
                lab.shutil, "disk_usage", return_value=SimpleNamespace(free=0)
            ),
        ):
            with self.assertRaisesRegex(ValueError, "R0_STORAGE_BUDGET"):
                self.build()
        self.assertFalse(self.destination.exists())

    def test_redirect_cannot_change_source_host_or_scheme(self):
        for target in (
            "http://www.sqlite.org/2026/file.zip",
            "https://untrusted.example/file.zip",
        ):
            with self.assertRaisesRegex(ValueError, "R0_DOWNLOAD_ORIGIN"):
                lab.PinnedRedirect().redirect_request(None, None, 302, "", {}, target)

    def test_source_check_refuses_preloaded_process_without_switching(self):
        original = sqlite3.sqlite_version
        with self.assertRaisesRegex(ValueError, "R0_SQLITE_ALREADY_LOADED"):
            lab.check_source_runtime({})
        self.assertEqual(sqlite3.sqlite_version, original)

    def test_owned_child_imports_exact_checkout_from_outside_repository(self):
        script = (
            "import pathlib,sys; import rigarus_backend.storage as module; "
            "raise SystemExit(0 if pathlib.Path(module.__file__).samefile(sys.argv[1]) else 2)"
        )
        with patch.dict(os.environ, PYTHONPATH="untrusted-import-root"):
            lab.bind_source_children()
            child = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    script,
                    str(lab.BACKEND / "rigarus_backend/storage.py"),
                ],
                cwd=self.root,
                capture_output=True,
                timeout=3,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        self.assertEqual(child.returncode, 0, child.stderr)
