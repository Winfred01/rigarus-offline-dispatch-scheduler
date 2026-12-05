"""Fresh synthetic proof API; no product schema or receipt mutation."""

import hashlib
import json
import sqlite3
import tempfile
from pathlib import Path
from contextlib import closing
from uuid import uuid4
from unittest.mock import patch
import unittest
from fastapi.testclient import TestClient
from rigarus_backend.api import create_app
from rigarus_backend import storage
from rigarus_backend.day_backup import logical_digest
import test_day_editor as editor_fixture


class CreateProofTests(unittest.TestCase):
    def setUp(self):
        self.fixture = editor_fixture.EditorTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        temp = tempfile.TemporaryDirectory(prefix="rigarus-c2b-proof-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "data").mkdir()
        self.database = self.root / "data/rigarus.db"
        with (
            closing(sqlite3.connect(self.fixture.database)) as source,
            closing(sqlite3.connect(self.database)) as target,
        ):
            source.backup(target)
        self.fixture.database = self.database
        self.fixture.editor = TestClient(
            create_app(self.database, enable_day_editor_test_writes=True)
        )
        self.instance = str(uuid4())
        (self.root / "c2b-scope.json").write_text(
            json.dumps(
                dict(
                    format="rigarus-c2b-scope-v1",
                    synthetic_only=True,
                    profile_id=self.fixture.profile,
                    fixture_id=str(uuid4()),
                )
            ),
            encoding="utf-8",
        )
        self.client = TestClient(
            create_app(
                self.database,
                database_initialized=True,
                enable_day_editor_test_writes=True,
                day_create_prototype=(self.root, self.instance),
            )
        )
        self.url = "/day-editor/prototype/resolve-create"
        self.headers = {"x-rigarus-c2b-instance": self.instance}

    def digest(self):
        with closing(storage.connect(self.database, read_only=True)) as c:
            return logical_digest(c)

    def resolve(self, body):
        return self.client.post(self.url, json=body, headers=self.headers)

    def test_default_unregistered_and_wrong_instance_closed(self):
        body = self.fixture.request_body()
        self.assertEqual(self.fixture.client.post(self.url, json=body).status_code, 404)
        self.assertEqual(self.client.post(self.url, json=body).status_code, 403)

    def test_not_found_is_unknown_and_read_only(self):
        before = self.digest()
        p = self.resolve(self.fixture.request_body()).json()
        self.assertEqual(p["outcome"], "Unknown")
        self.assertIsNone(p["result"])
        self.assertEqual(before, self.digest())

    def test_committed_proof_preserves_ascii_hash_and_notes(self):
        for i, notes in enumerate(
            ["Synthetic", '中文 😀 \\"\n', "e\u0301", "  retained  "]
        ):
            with self.subTest(notes=notes):
                body = self.fixture.request_body(
                    notes=notes, local_date=f"2026-12-{i + 1:02d}"
                )
                saved = self.fixture.post(body).json()
                before = self.digest()
                p = self.resolve(body).json()
                self.assertEqual(p["outcome"], "Committed", p)
                self.assertEqual(p["result"], saved)
                self.assertEqual(
                    hashlib.sha256(p["canonical_request"].encode()).hexdigest(),
                    p["receipt_payload_sha256"],
                )
                self.assertEqual(p["payload_sha256"], p["receipt_payload_sha256"])
                self.assertEqual(before, self.digest())

    def test_same_id_changed_payload_blocked(self):
        body = self.fixture.request_body()
        self.fixture.post(body)
        before = self.digest()
        self.assertEqual(
            self.resolve({**body, "notes": "Different"}).json()["outcome"], "Blocked"
        )
        self.assertEqual(before, self.digest())

    def test_profile_mismatch_blocked(self):
        self.assertEqual(
            self.resolve(self.fixture.request_body(profile_id=str(uuid4()))).json()[
                "outcome"
            ],
            "Blocked",
        )

    def test_null_empty_and_explicit_staffing_distinct(self):
        body = self.fixture.request_body(employee_ids=[], staffing_confirmed=True)
        saved = self.fixture.post(body).json()
        self.assertEqual(self.resolve(body).json()["result"], saved)
        self.assertEqual(
            self.resolve({**body, "employee_ids": None}).json()["outcome"], "Blocked"
        )

    def test_stored_rejection_is_terminal_but_read_only(self):
        body = self.fixture.request_body(expected_project_id=9_000_000)
        saved = self.fixture.post(body).json()
        self.assertEqual(saved["outcome"], "Rejected")
        before = self.digest()
        self.assertEqual(self.resolve(body).json()["result"], saved)
        self.assertEqual(before, self.digest())

    def test_read_proof_never_calls_submit(self):
        with patch(
            "rigarus_backend.day_editor_api.submit",
            side_effect=AssertionError("read must not submit"),
        ):
            self.assertEqual(
                self.resolve(self.fixture.request_body()).json()["outcome"], "Unknown"
            )

    def test_duplicate_oversized_edit_and_existing_id_refused(self):
        body = self.fixture.request_body()
        for changes in ({"action": "Edit"}, {"id": None}, {"expected_revision": None}):
            self.assertGreaterEqual(self.resolve({**body, **changes}).status_code, 400)
        self.assertEqual(
            self.client.post(
                self.url, content=b" " * 64001, headers=self.headers
            ).status_code,
            413,
        )
        raw = json.dumps(body)[:-1] + ',"notes":"duplicate"}'
        self.assertGreaterEqual(
            self.client.post(self.url, content=raw, headers=self.headers).status_code,
            400,
        )

    def test_corrupt_or_foreign_scope_refused_without_database_change(self):
        before = self.digest()
        (self.root / "c2b-scope.json").write_text("{}", encoding="utf-8")
        self.assertEqual(self.resolve(self.fixture.request_body()).status_code, 503)
        self.assertEqual(before, self.digest())

    def test_receipt_survives_later_edit_as_historical_proof(self):
        body = self.fixture.request_body()
        saved = self.fixture.post(body).json()
        self.fixture.post(
            self.fixture.request_body(
                action="Edit",
                id=saved["record"]["id"],
                expected_revision=1,
                notes="Later",
            )
        )
        self.assertEqual(self.resolve(body).json()["result"], saved)

    def test_sqlite_source_failure_is_not_success(self):
        with patch(
            "rigarus_backend.day_editor_store.receipt_in",
            side_effect=sqlite3.OperationalError("busy"),
        ):
            self.assertEqual(self.resolve(self.fixture.request_body()).status_code, 503)

    def test_actual_post_counter_and_reopen_no_automatic_submit(self):
        body = self.fixture.request_body()
        self.assertEqual(self.resolve(body).json()["observed_submit_posts"], 0)
        self.assertEqual(
            self.client.post(
                "/day-editor/submit", json=body, headers=self.headers
            ).status_code,
            200,
        )
        proof = self.resolve(body).json()
        self.assertEqual(proof["observed_submit_posts"], 1)
        for _ in range(2):
            client = TestClient(
                create_app(
                    self.database,
                    database_initialized=True,
                    day_create_prototype=(self.root, self.instance),
                )
            )
            before = self.digest()
            resolved = client.post(self.url, json=body, headers=self.headers).json()
            self.assertEqual(resolved["outcome"], "Committed")
            self.assertEqual(resolved["observed_submit_posts"], 0)
            self.assertEqual(before, self.digest())

    def test_result_corruption_cannot_become_a_valid_receipt_proof(self):
        from rigarus_backend.day_editor_store import _create_result_matches
        from rigarus_backend.day_editor_api import EditorSave

        body = self.fixture.request_body()
        result = self.fixture.post(body).json()
        for field, wrong in (
            ("crew_id", 999),
            ("revision", 2),
            ("notes", "wrong"),
            ("employee_ids", []),
            ("record_kind", "LegacyHalfDay"),
        ):
            corrupt = json.loads(json.dumps(result))
            corrupt["record"][field] = wrong
            self.assertFalse(_create_result_matches(EditorSave(**body), corrupt))
