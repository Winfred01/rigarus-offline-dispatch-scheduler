"""Backup candidate tests use only newly created synthetic databases."""

import hashlib
import io
import json
import sqlite3
import tempfile
import unittest
import zipfile
from contextlib import closing
from dataclasses import replace
from pathlib import Path

from rigarus_backend import backup_format as v1
from rigarus_backend import employee_backup_candidate as candidate
from rigarus_backend.employee_schema_candidate import CANDIDATE_DDL
from rigarus_backend.schema_registry import SCHEMA21, Schema, SchemaError, validate
from rigarus_backend.storage import initialize_database

BACKUP = "22222222-2222-4222-8222-222222222222"
MARKER = "20990101000000_SyntheticEmployeeCandidate"
TABLES = frozenset(
    (
        "EmployeeProfiles",
        "SkillTags",
        "EmployeeSkills",
        "SkillPresets",
        "SkillPresetMembers",
        "EmployeeAudit",
        "SkillTagAudit",
        "SkillPresetAudit",
        "EmployeeSaveReceipts",
    )
)
# Fictitious test identity. This is not the S3 descriptor or a production version.
FIXTURE = Schema(
    9001,
    (*SCHEMA21.migrations, MARKER),
    SCHEMA21.tables | TABLES,
    "1ba07fd31c304533792ac1b261a100a1b8e41d1564087971d3dd198d7fcd3545",
)


class EmployeeBackupCandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.original = self.root / "original.sqlite"
        initialize_database(self.original)
        self.snapshot = self.root / "snapshot.sqlite"
        with (
            closing(sqlite3.connect(self.original)) as src,
            closing(sqlite3.connect(self.snapshot)) as dst,
        ):
            src.backup(dst)
        with closing(sqlite3.connect(self.snapshot)) as db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE")
            for statement in CANDIDATE_DDL:
                db.execute(statement)
            db.execute(
                "INSERT INTO __EFMigrationsHistory VALUES (?, 'Synthetic fixture')",
                (MARKER,),
            )
            db.commit()
            self.metadata = candidate.database_metadata(
                db, FIXTURE, deadline=None, check=lambda: None
            )
        self.profile = self.metadata.profile_id

    def archive(self, source=None, metadata=None):
        result = io.BytesIO()
        with (source or self.snapshot).open("rb") as snapshot:
            manifest = candidate.write_unverified_archive(
                snapshot,
                result,
                schema=FIXTURE,
                database=metadata or self.metadata,
                backup_id=BACKUP,
                build_commit="a" * 40,
                check=lambda: None,
            )
        result.seek(0)
        return result, manifest

    def extract(self, archive, path):
        with path.open("xb+") as output:
            return candidate.extract_archive(
                archive,
                output,
                schema=FIXTURE,
                expected_id=BACKUP,
                expected_profile=self.profile,
                check=lambda: None,
            )

    def test_round_trip_and_v1_rejection(self):
        archive, written = self.archive()
        with self.assertRaises(SchemaError):
            v1.read_metadata(archive, expected_id=BACKUP, expected_profile=self.profile)
        archive.seek(0)
        output = self.root / "extracted.sqlite"
        read = self.extract(archive, output)
        self.assertEqual(read, written)
        with closing(v1.readonly_database(output)) as db:
            actual = candidate.verify_database(
                db, read, FIXTURE, deadline=None, check=lambda: None
            )
            self.assertEqual(actual, self.metadata)
            with self.assertRaises(SchemaError):
                validate(db)

    def test_v1_remains_readable_and_candidate_rejects_it(self):
        copy = self.root / "v1-snapshot.sqlite"
        with (
            closing(sqlite3.connect(self.original)) as src,
            closing(sqlite3.connect(copy)) as dst,
        ):
            src.backup(dst)
            database = v1.database_metadata(dst, deadline=None, check=lambda: None)
        data = copy.read_bytes()
        manifest = v1.Manifest(
            backup_format="rigarus-sqlite-backup-v1",
            backup_id=BACKUP,
            created_utc=v1.utc(),
            application_version="0.1.0",
            build_commit="a" * 40,
            database=database,
            coverage=v1.Coverage(),
            encryption="NoneSyntheticOnly",
            members=[
                v1.Member(
                    path="data/rigarus.db",
                    size=len(data),
                    sha256=hashlib.sha256(data).hexdigest(),
                )
            ],
            restore_compatibility=v1.COMPATIBILITY,
        )
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as z:
            z.writestr("data/rigarus.db", data)
            z.writestr("manifest.json", manifest.model_dump_json())
        archive.seek(0)
        self.assertEqual(
            v1.read_metadata(
                archive, expected_id=BACKUP, expected_profile=database.profile_id
            ),
            manifest,
        )
        archive.seek(0)
        with self.assertRaises(ValueError):
            candidate.read_metadata(
                archive,
                schema=FIXTURE,
                expected_id=BACKUP,
                expected_profile=database.profile_id,
            )

    def test_wrong_descriptor_profile_and_version_refuse(self):
        archive, _ = self.archive()
        for schema, profile in (
            (replace(FIXTURE, sha256="0" * 64), self.profile),
            (replace(FIXTURE, version=21), self.profile),
            (FIXTURE, "33333333-3333-4333-8333-333333333333"),
        ):
            with self.subTest(schema=schema.version, profile=profile):
                archive.seek(0)
                with self.assertRaises((ValueError, SchemaError)):
                    candidate.read_metadata(
                        archive,
                        schema=schema,
                        expected_id=BACKUP,
                        expected_profile=profile,
                    )
        with closing(v1.readonly_database(self.snapshot)) as db:
            with self.assertRaises((ValueError, SchemaError)):
                candidate.database_metadata(
                    db,
                    replace(FIXTURE, sha256="0" * 64),
                    deadline=None,
                    check=lambda: None,
                )

    def test_changed_database_cannot_match_old_metadata(self):
        with closing(sqlite3.connect(self.snapshot)) as db:
            db.execute("UPDATE DemoProjects SET Note = 'Changed synthetic data'")
            db.commit()
        archive, _ = self.archive()
        output = self.root / "changed.sqlite"
        manifest = self.extract(archive, output)
        with closing(v1.readonly_database(output)) as db:
            with self.assertRaises(ValueError):
                candidate.verify_database(
                    db, manifest, FIXTURE, deadline=None, check=lambda: None
                )

    def test_member_hash_and_unsafe_archive_shapes_refuse(self):
        archive, _ = self.archive()
        with zipfile.ZipFile(archive) as z:
            data = z.read("data/rigarus.db")
            meta = z.read("manifest.json")
        cases = (
            (
                ("data/rigarus.db", data[:-1] + bytes([data[-1] ^ 1])),
                ("manifest.json", meta),
            ),
            (("../rigarus.db", data), ("manifest.json", meta)),
            (("data/rigarus.db", data), ("manifest.json", meta), ("extra", b"x")),
        )
        for i, entries in enumerate(cases):
            with self.subTest(case=i):
                raw = io.BytesIO()
                with zipfile.ZipFile(raw, "w", compression=zipfile.ZIP_STORED) as z:
                    for name, value in entries:
                        z.writestr(name, value)
                raw.seek(0)
                with self.assertRaises((ValueError, zipfile.BadZipFile)):
                    candidate.extract_archive(
                        raw,
                        io.BytesIO(),
                        schema=FIXTURE,
                        expected_id=BACKUP,
                        expected_profile=self.profile,
                        check=lambda: None,
                    )

    def test_duplicate_manifest_keys_and_compression_refuse(self):
        archive, _ = self.archive()
        with zipfile.ZipFile(archive) as z:
            data, meta = z.read("data/rigarus.db"), z.read("manifest.json")
        duplicate = b'{"backup_format":"rigarus-sqlite-backup-v2",' + meta[1:]
        for compression, body in (
            (zipfile.ZIP_STORED, duplicate),
            (zipfile.ZIP_DEFLATED, meta),
        ):
            raw = io.BytesIO()
            with zipfile.ZipFile(raw, "w", compression=compression) as z:
                z.writestr("data/rigarus.db", data)
                z.writestr("manifest.json", body)
            raw.seek(0)
            with self.assertRaises((ValueError, zipfile.BadZipFile)):
                candidate.read_metadata(
                    raw,
                    schema=FIXTURE,
                    expected_id=BACKUP,
                    expected_profile=self.profile,
                )

    def test_conflicting_local_header_is_refused(self):
        archive, _ = self.archive()
        raw = bytearray(archive.getvalue())
        raw[6] ^= 8  # Local flags disagree with the central directory.
        with self.assertRaises(ValueError):
            candidate.read_metadata(
                io.BytesIO(raw),
                schema=FIXTURE,
                expected_id=BACKUP,
                expected_profile=self.profile,
            )

    def test_interrupted_write_retains_partial_output_without_success(self):
        output = io.BytesIO()
        calls = 0

        def interrupt():
            nonlocal calls
            calls += 1
            if calls == 2:
                raise TimeoutError("synthetic interruption")

        with self.snapshot.open("rb") as snapshot, self.assertRaises(TimeoutError):
            candidate.write_unverified_archive(
                snapshot,
                output,
                schema=FIXTURE,
                database=self.metadata,
                backup_id=BACKUP,
                build_commit="a" * 40,
                check=interrupt,
            )
        self.assertGreater(len(output.getvalue()), 0)
        output.seek(0)
        with self.assertRaises(ValueError):
            candidate.read_metadata(
                output,
                schema=FIXTURE,
                expected_id=BACKUP,
                expected_profile=self.profile,
            )

    def test_nonempty_outputs_are_never_overwritten(self):
        output = io.BytesIO(b"preserve")
        with self.snapshot.open("rb") as snapshot, self.assertRaises(ValueError):
            candidate.write_unverified_archive(
                snapshot,
                output,
                schema=FIXTURE,
                database=self.metadata,
                backup_id=BACKUP,
                build_commit="a" * 40,
                check=lambda: None,
            )
        self.assertEqual(output.getvalue(), b"preserve")
        archive, _ = self.archive()
        with self.assertRaises(ValueError):
            candidate.extract_archive(
                archive,
                output,
                schema=FIXTURE,
                expected_id=BACKUP,
                expected_profile=self.profile,
                check=lambda: None,
            )
        self.assertEqual(output.getvalue(), b"preserve")

    def test_manifest_metadata_cannot_supply_its_own_descriptor(self):
        archive, _ = self.archive()
        with zipfile.ZipFile(archive) as z:
            data, meta = z.read("data/rigarus.db"), json.loads(z.read("manifest.json"))
        meta["database"]["migration_ids"][-1] = "20990101000000_Unknown"
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w", compression=zipfile.ZIP_STORED) as z:
            z.writestr("data/rigarus.db", data)
            z.writestr("manifest.json", json.dumps(meta))
        raw.seek(0)
        with self.assertRaises(ValueError):
            candidate.read_metadata(
                raw, schema=FIXTURE, expected_id=BACKUP, expected_profile=self.profile
            )


if __name__ == "__main__":
    unittest.main()
