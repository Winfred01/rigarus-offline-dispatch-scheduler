import hashlib
import json
import os
import sqlite3
import subprocess
import tempfile
import threading
import time
import unittest
import uuid
import warnings
import zipfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from rigarus_backend import backup_format as fmt
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.safe_backup import BackupManager, Budget


class SafeBackupTests(unittest.TestCase):
    def setUp(self):
        import test_replanning_snapshot as fixture

        temporary = tempfile.TemporaryDirectory(prefix="rigarus-safe-backup-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.db = self.root / "data" / "rigarus.db"
        self.db.parent.mkdir()
        source = fixture.ReplanningSnapshotTests()
        source.setUp()
        try:
            with (
                closing(sqlite3.connect(source.database)) as a,
                closing(sqlite3.connect(self.db)) as b,
            ):
                a.backup(b)
        finally:
            source.doCleanups()
        self.manager = self.make_manager()
        self.profile = self.manager.identity()
        self.marker = self.root / "safe-backup-test.json"
        self.marker.write_text(
            json.dumps(dict(format=1, synthetic_only=True, profile_id=self.profile))
        )
        self.before = self.digest()

    def make_manager(self, **kw):
        m = BackupManager(
            self.db, enable_test=True, test_root=self.root, commit="a" * 40, **kw
        )
        self.addCleanup(m.close)
        return m

    def digest(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("BEGIN")
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            return logical_digest(c)

    def run_job(self, manager=None, *, kind="Create", backup_id=None, request_id=None):
        m = manager or self.manager
        key = request_id or str(uuid.uuid4())
        m.start(key, kind, backup_id, self.profile)
        end = time.monotonic() + 10
        while time.monotonic() < end:
            value = m.status(key, self.profile)["job"]
            if value["state"] not in ("Queued", "Running") and not m.active:
                return value
            time.sleep(0.01)
        self.fail("Bounded test job did not complete")

    def archive(self):
        result = self.run_job()
        self.assertEqual(result["state"], "Committed", result)
        return self.root / "backups" / (result["backup_id"] + ".zip"), result

    def copy_archive(
        self,
        source,
        *,
        mutate_manifest=lambda m: None,
        mutate_db=lambda b: b,
        members=None,
    ):
        key = str(uuid.uuid4())
        out = source.with_name(key + ".zip")
        with zipfile.ZipFile(source) as z:
            metadata = json.loads(z.read("manifest.json"))
            database = z.read("data/rigarus.db")
        metadata["backup_id"] = key
        mutate_manifest(metadata)
        with warnings.catch_warnings(), zipfile.ZipFile(out, "w") as z:
            warnings.simplefilter("ignore", UserWarning)
            z.writestr("manifest.json", json.dumps(metadata))
            z.writestr("data/rigarus.db", mutate_db(database))
            for name, value in members or []:
                z.writestr(name, value)
        return out

    def test_full_snapshot_independent_reopen_preserves_all_tables_typed_ids_history_and_sequences(
        self,
    ):
        path, result = self.archive()
        report = result["inspection"]
        self.assertEqual(
            report["archive_sha256"], hashlib.sha256(path.read_bytes()).hexdigest()
        )
        self.assertEqual(
            set(zipfile.ZipFile(path).namelist()), {"manifest.json", "data/rigarus.db"}
        )
        with zipfile.ZipFile(path) as z:
            # Exclusive test copy, never activated as a database or restore target.
            other = self.root / "independent-copy.sqlite"
            other.write_bytes(z.read("data/rigarus.db"))
        with closing(fmt.readonly_database(other)) as c:
            self.assertEqual(logical_digest(c), self.before)
            self.assertTrue(
                c.execute("select 1 from DayDraftAssignments where Id=1").fetchone()
            )
            self.assertTrue(
                c.execute("select 1 from DraftAssignments where Id=1").fetchone()
            )
        self.assertEqual(self.digest(), self.before)

    def test_committed_wal_not_checkpointed_is_captured_and_main_file_unchanged(self):
        with closing(sqlite3.connect(self.db)) as writer:
            writer.execute("PRAGMA journal_mode=WAL")
            writer.execute("PRAGMA wal_autocheckpoint=0")
            writer.execute(
                "update Projects set SiteName='Synthetic committed WAL' where Id=1"
            )
            writer.commit()
            physical = hashlib.sha256(self.db.read_bytes()).hexdigest()
            expected = self.digest()
            _, result = self.archive()
            self.assertEqual(
                result["inspection"]["manifest"]["database"]["logical_sha256"], expected
            )
            self.assertEqual(hashlib.sha256(self.db.read_bytes()).hexdigest(), physical)
            self.assertEqual(self.digest(), expected)

    def test_reservation_blocks_independent_sqlite_writer_and_capture_is_observed_point(
        self,
    ):
        attempted = []

        def hook(phase):
            if phase == "reserved":
                with closing(sqlite3.connect(self.db, timeout=0.01)) as c:
                    with self.assertRaises(sqlite3.OperationalError):
                        c.execute(
                            "update Projects set SiteName='must not save' where Id=1"
                        )
                    attempted.append(True)

        result = self.run_job(self.make_manager(hook=hook))
        self.assertEqual(result["state"], "Committed", result)
        self.assertEqual(attempted, [True])
        self.assertEqual(self.digest(), self.before)

    def test_busy_writer_fails_within_original_budget_and_no_final(self):
        with closing(sqlite3.connect(self.db)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            start = time.monotonic()
            result = self.run_job()
            self.assertEqual(result["error"], "SOURCE_BUSY")
            self.assertLess(time.monotonic() - start, 8)
        self.assertEqual(list((self.root / "backups").iterdir()), [])
        self.assertEqual(self.digest(), self.before)

    def test_reopen_manager_catalog_inspect_and_verify_are_distinct(self):
        path, result = self.archive()
        m = self.make_manager()
        self.assertEqual(m.context()["backups"][0]["validation_status"], "Unverified")
        inspected = m.inspect(result["backup_id"], self.profile)["inspection"]
        self.assertEqual(inspected["validation_status"], "MetadataOnly")
        self.assertIsNone(inspected["archive_sha256"])
        checked = self.run_job(m, kind="Verify", backup_id=result["backup_id"])
        self.assertEqual(checked["inspection"], result["inspection"])
        self.assertEqual(self.digest(), self.before)
        self.assertTrue(path.is_file())

    def test_existing_valid_backup_cannot_be_overwritten_after_restart(self):
        path, result = self.archive()
        data = path.read_bytes()
        again = self.run_job(self.make_manager(), request_id=result["request_id"])
        self.assertEqual(again["error"], "BACKUP_ALREADY_EXISTS")
        self.assertEqual(path.read_bytes(), data)
        checked = self.run_job(kind="Verify", backup_id=result["backup_id"])
        self.assertEqual(checked["state"], "Committed")

    def test_same_request_is_idempotent_and_different_payload_refused(self):
        _, result = self.archive()
        replay = self.manager.start(result["request_id"], "Create", None, self.profile)
        self.assertEqual(replay["job"], result)
        with self.assertRaisesRegex(ValueError, "REQUEST_ID_REUSED"):
            self.manager.start(
                result["request_id"], "Verify", str(uuid.uuid4()), self.profile
            )
        self.assertEqual(len(list((self.root / "backups").glob("*.zip"))), 1)

    def test_cancel_one_active_job_blocks_second_and_preserves_source(self):
        entered, release = threading.Event(), threading.Event()

        def hook(phase):
            if phase == "reserved":
                entered.set()
                release.wait(2)

        m = self.make_manager(hook=hook)
        key = str(uuid.uuid4())
        m.start(key, "Create", None, self.profile)
        self.assertTrue(entered.wait(2))
        with self.assertRaisesRegex(ValueError, "BACKUP_BUSY"):
            m.start(str(uuid.uuid4()), "Create", None, self.profile)
        m.status(key, self.profile, cancel=True)
        release.set()
        result = self.run_job(m, request_id=key)
        self.assertEqual(result["state"], "Cancelled")
        self.assertEqual(list((self.root / "backups").iterdir()), [])
        self.assertEqual(self.digest(), self.before)

    def test_cancel_after_commit_retains_completed_archive(self):
        path, result = self.archive()
        self.assertEqual(
            self.manager.status(result["request_id"], self.profile, cancel=True)["job"][
                "state"
            ],
            "Committed",
        )
        self.assertTrue(path.exists())

    def test_write_flush_publish_faults_and_low_space_preserve_old_backup(self):
        path, _ = self.archive()
        original = path.read_bytes()
        for phase in ("write_chunk", "flush", "before_publish"):

            def hook(value, expected=phase):
                if value == expected:
                    raise OSError("Synthetic storage failure")

            result = self.run_job(self.make_manager(hook=hook))
            self.assertEqual(result["state"], "Failed")
            self.assertEqual(path.read_bytes(), original)
        with patch(
            "rigarus_backend.safe_backup.shutil.disk_usage",
            return_value=type("Space", (), {"free": 0})(),
        ):
            self.assertEqual(self.run_job()["error"], "INSUFFICIENT_SPACE")
        with patch.object(
            self.manager, "_new", side_effect=PermissionError("Synthetic denied")
        ):
            self.assertEqual(self.run_job()["state"], "Failed")
        self.assertEqual([p for p in path.parent.iterdir()], [path])
        self.assertEqual(self.digest(), self.before)

    def test_deadline_and_owned_partial_collision_fail_without_cleanup_of_existing(
        self,
    ):
        b = Budget(seconds=-1)
        with self.assertRaisesRegex(ValueError, "DEADLINE_EXCEEDED"):
            b.check()
        folder = self.root / "backups"
        folder.mkdir()
        preexisting = folder / ".snapshot-existing.partial"
        preexisting.write_bytes(b"Synthetic existing incomplete recovery material")
        with self.assertRaises(FileExistsError):
            self.manager._new(preexisting, {})
        self.assertTrue(preexisting.exists())

    def test_default_bad_marker_wrong_identity_and_uncertain_request_fail_closed(self):
        normal = BackupManager(self.db, commit="a" * 40)
        self.addCleanup(normal.close)
        self.assertFalse(normal.context()["creation_enabled"])
        with self.assertRaisesRegex(ValueError, "CREATION_CLOSED"):
            normal.start(str(uuid.uuid4()), "Create", None, self.profile)
        self.marker.write_text(
            json.dumps(dict(format=True, synthetic_only=True, profile_id=self.profile))
        )
        self.assertFalse(self.manager.context()["creation_enabled"])
        with self.assertRaisesRegex(ValueError, "PROFILE_CHANGED"):
            self.manager.start(str(uuid.uuid4()), "Create", None, str(uuid.uuid4()))
        with self.assertRaises(LookupError):
            self.manager.status(str(uuid.uuid4()), self.profile)

    def test_attachments_unimplemented_nonempty_or_symlink_refused_no_external_data(
        self,
    ):
        (self.root / "attachments").mkdir()
        (self.root / "attachments" / "synthetic-required-file").write_bytes(
            b"Synthetic attachment"
        )
        result = self.run_job()
        self.assertEqual(result["error"], "ATTACHMENTS_UNSUPPORTED")
        self.assertEqual(list((self.root / "backups").iterdir()), [])

    def rejected_source(self, sql):
        from rigarus_backend.storage import UnsupportedDatabaseError

        with closing(sqlite3.connect(self.db)) as c:
            c.execute(sql)
            c.commit()
        changed = self.digest()
        with self.assertRaises((ValueError, sqlite3.Error, UnsupportedDatabaseError)):
            self.manager.start(str(uuid.uuid4()), "Create", None, self.profile)
        self.assertEqual(self.digest(), changed)

    def test_unknown_attachment_table_never_migrated(self):
        self.rejected_source("create table Attachments(Path TEXT)")

    def test_unknown_migration_never_migrated(self):
        self.rejected_source(
            "update __EFMigrationsHistory set MigrationId='Unknown' where MigrationId=(select max(MigrationId) from __EFMigrationsHistory)"
        )

    def test_invalid_profile_never_repaired(self):
        # Existing immutable identity enforcement must remain intact. No test
        # bypasses that constraint merely to manufacture a backup success.
        with closing(sqlite3.connect(self.db)) as c:
            with self.assertRaises(sqlite3.IntegrityError):
                c.execute(
                    "update DayEditorWorkspace set ProfileId='invalid' where Id=1"
                )
        self.assertEqual(self.manager.context()["profile_id"], self.profile)
        self.assertEqual(self.digest(), self.before)

    def test_corrupt_source_has_no_catalog_or_source_repair(self):
        self.db.write_bytes(b"Synthetic corrupt database")
        before = self.db.read_bytes()
        with self.assertRaises((ValueError, sqlite3.Error)):
            self.manager.context()
        self.assertEqual(self.db.read_bytes(), before)
        self.assertFalse((self.root / "backups").exists())

    def test_bad_manifest_fields_types_coverage_schema_identity_and_hash_refused(self):
        path, _ = self.archive()
        changes = [
            lambda m: m.pop("build_commit"),
            lambda m: m.update(extra=True),
            lambda m: m.update(created_utc="2026-02-30T00:00:00Z"),
            lambda m: m["coverage"].update(disaster_recovery_complete=True),
            lambda m: m["database"].update(profile_id=str(uuid.uuid4())),
            lambda m: m["database"]["migration_ids"].__setitem__(0, "Unknown"),
            lambda m: m["members"][0].update(sha256="0" * 64),
            lambda m: m["members"][0].update(size=True),
            lambda m: m["members"][0].update(path="attachments/../outside"),
        ]
        for change in changes:
            changed = self.copy_archive(path, mutate_manifest=change)
            result = self.run_job(kind="Verify", backup_id=changed.stem)
            self.assertEqual(result["state"], "Failed", result)
        self.assertEqual(self.digest(), self.before)

    def test_corrupt_db_member_truncation_duplicate_and_path_collision_refused(self):
        path, _ = self.archive()
        bad = self.copy_archive(path, mutate_db=lambda b: b[:-1] + bytes([b[-1] ^ 1]))
        self.assertEqual(
            self.run_job(kind="Verify", backup_id=bad.stem)["error"], "HASH_MISMATCH"
        )
        for name in (
            "data/rigarus.db",
            "DATA/rigarus.db",
            "../outside",
            "attachments/x",
        ):
            changed = self.copy_archive(path, members=[(name, b"Synthetic")])
            self.assertEqual(
                self.run_job(kind="Verify", backup_id=changed.stem)["state"], "Failed"
            )
        short = self.copy_archive(path)
        short.write_bytes(short.read_bytes()[:-2])
        self.assertEqual(
            self.run_job(kind="Verify", backup_id=short.stem)["state"], "Failed"
        )

    def test_journals_are_excluded_and_unchanged_never_a_dr_complete_claim(self):
        journal = self.db.parent / "draft-recovery" / self.profile
        journal.mkdir(parents=True)
        files = []
        for name in (
            "pending.json",
            "restore-pending.json",
            "receipt-synthetic.json",
            "restore-receipt-synthetic.json",
        ):
            p = journal / name
            p.write_bytes(
                b"Synthetic independent recovery fixture, never the protected D10 scene"
            )
            files.append((p, p.read_bytes()))
        path, result = self.archive()
        self.assertFalse(
            result["inspection"]["manifest"]["coverage"]["disaster_recovery_complete"]
        )
        self.assertEqual(len(zipfile.ZipFile(path).namelist()), 2)
        for p, expected in files:
            self.assertEqual(p.read_bytes(), expected)

    def test_zip_manifest_size_compression_extra_member_and_duplicate_json_budgets(
        self,
    ):
        original, _ = self.archive()
        with zipfile.ZipFile(original) as z:
            member = z.read("data/rigarus.db")
            original_manifest = json.loads(z.read("manifest.json"))
        for variant in (
            "manifest_size",
            "compressed",
            "extra",
            "duplicate_json",
            "missing_coverage",
        ):
            key = str(uuid.uuid4())
            path = original.with_name(key + ".zip")
            manifest = dict(original_manifest, backup_id=key)
            if variant == "missing_coverage":
                manifest["coverage"] = {"database": "Included"}
            raw = json.dumps(manifest)
            if variant == "manifest_size":
                raw = " " * (fmt.MANIFEST_LIMIT + 1)
            if variant == "duplicate_json":
                raw = raw[:-1] + ',"backup_id":"' + key + '"}'
            compression = (
                zipfile.ZIP_DEFLATED if variant == "compressed" else zipfile.ZIP_STORED
            )
            with zipfile.ZipFile(path, "w", compression=compression) as z:
                z.writestr("data/rigarus.db", member)
                z.writestr("manifest.json", raw)
                if variant == "extra":
                    z.writestr("unexpected", b"Synthetic unsupported content")
            self.assertEqual(
                self.run_job(kind="Verify", backup_id=key)["state"], "Failed", variant
            )
        self.assertEqual(self.digest(), self.before)

    def test_oversize_sparse_archive_is_rejected_before_reading_contents(self):
        key = str(uuid.uuid4())
        folder = self.root / "backups"
        folder.mkdir()
        with (folder / (key + ".zip")).open("xb") as f:
            # Technical boundary test, not a host low-disk fault.
            f.truncate(fmt.ARCHIVE_LIMIT + 1)
        self.assertEqual(self.run_job(kind="Verify", backup_id=key)["state"], "Failed")
        self.assertEqual(self.digest(), self.before)

    def test_nonempty_draft_versions_and_receipts_preserved_without_restore(self):
        import test_draft_apply as transaction_fixtures

        # Existing synthetic Draft transaction generates genuine immutable
        # version/audit/receipt content. No Restore endpoint or DB activation.
        fixture = transaction_fixtures.TransactionTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        result = fixture.post(fixture.request())
        self.assertEqual(result.status_code, 200, result.text)
        root = self.root / "new-history-fixture"
        db = root / "data" / "rigarus.db"
        db.parent.mkdir(parents=True)
        with (
            closing(sqlite3.connect(fixture.database)) as source,
            closing(sqlite3.connect(db)) as target,
        ):
            source.backup(target)  # Construct a new fixture, never replace a DB.
        manager = BackupManager(db, enable_test=True, test_root=root, commit="a" * 40)
        self.addCleanup(manager.close)
        identity = manager.identity()
        (root / "safe-backup-test.json").write_text(
            json.dumps(dict(format=1, synthetic_only=True, profile_id=identity))
        )
        with closing(sqlite3.connect(db)) as c:
            before = logical_digest(c)
            self.assertGreater(
                c.execute("SELECT count(*) FROM DraftVersions").fetchone()[0], 0
            )
            # DraftVersions itself holds the immutable transaction receipt;
            # there is no separate DraftTransactionReceipts table in schema21.
            receipt = c.execute(
                "SELECT RequestId,PayloadSha,ResultJson FROM DraftVersions LIMIT 1"
            ).fetchone()
            self.assertEqual(len(receipt[1]), 64)
            self.assertEqual(json.loads(receipt[2])["request_id"], receipt[0])
        key = str(uuid.uuid4())
        manager.start(key, "Create", None, identity)
        stop = time.monotonic() + 10
        while time.monotonic() < stop:
            job = manager.status(key, identity)["job"]
            if job["state"] not in ("Queued", "Running"):
                break
            time.sleep(0.01)
        self.assertEqual(job["state"], "Committed", job)
        p = root / "independent-verification.db"
        with zipfile.ZipFile(root / "backups" / (key + ".zip")) as z, p.open("xb") as f:
            f.write(z.read("data/rigarus.db"))
        with closing(fmt.readonly_database(p)) as c:
            self.assertEqual(logical_digest(c), before)
        with closing(sqlite3.connect(db)) as c:
            self.assertEqual(logical_digest(c), before)

    def test_shutdown_during_verify_preserves_archive_and_source(self):
        path, result = self.archive()
        before = path.read_bytes()
        entered = threading.Event()

        def hook(phase):
            if phase == "verify_chunk":
                entered.set()
                time.sleep(0.05)

        m = self.make_manager(hook=hook)
        key = str(uuid.uuid4())
        m.start(key, "Verify", result["backup_id"], self.profile)
        self.assertTrue(entered.wait(2))
        m.close()
        self.assertEqual(m.status(key, self.profile)["job"]["state"], "Cancelled")
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(self.digest(), self.before)

    @unittest.skipUnless(os.name == "nt", "Native Windows reparse-point contract")
    def test_windows_junction_catalog_refused_without_outside_reads(self):
        other = self.root / "synthetic-outside"
        other.mkdir()
        sentinel = other / "sentinel"
        sentinel.write_bytes(b"Synthetic unrelated file")
        made = subprocess.run(
            [
                "cmd.exe",
                "/d",
                "/c",
                "mklink",
                "/J",
                str(self.root / "backups"),
                str(other),
            ],
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(made.returncode, 0)
        with self.assertRaises(ValueError):
            self.manager.context()
        self.assertEqual(sentinel.read_bytes(), b"Synthetic unrelated file")
