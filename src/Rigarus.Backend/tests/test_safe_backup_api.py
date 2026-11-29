"""Bounded controlled-profile API and maintenance coordination, synthetic only."""

import threading
import time
import unittest
import uuid
from fastapi.testclient import TestClient
from rigarus_backend.api import create_app
import test_safe_backup as fixtures


class BackupApiTests(unittest.TestCase):
    setUp = fixtures.SafeBackupTests.setUp
    make_manager = fixtures.SafeBackupTests.make_manager
    digest = fixtures.SafeBackupTests.digest

    def client(self, enabled=True):
        app = create_app(
            self.db,
            database_initialized=True,
            enable_safe_backup_test=enabled,
            safe_backup_test_root=self.root,
        )
        app.state.backups.commit = "a" * 40
        self.addCleanup(app.state.backups.close)
        return app, TestClient(app)

    def payload(self, **fields):
        return dict(
            profile_id=self.profile,
            request_id=str(uuid.uuid4()),
            kind="Create",
            backup_id=None,
            **fields,
        )

    def test_strict_request_budget_ids_paths_and_no_restore(self):
        _, c = self.client()
        for changes in (
            {"path": "../../customer.db"},
            {"kind": "Restore"},
            {"request_id": "not-uuid"},
            {"profile_id": False},
            {"backup_id": str(uuid.uuid4())},
        ):
            body = self.payload()
            body.update(changes)
            self.assertEqual(c.post("/backups/jobs", json=body).status_code, 422)
        self.assertEqual(c.post("/backups/jobs", content="x" * 2049).status_code, 413)
        self.assertEqual(
            c.get(
                "/backups/invalid/inspect", params={"profile_id": self.profile}
            ).status_code,
            409,
        )
        self.assertEqual(c.post("/backups/restore", json={}).status_code, 404)
        self.assertEqual(self.digest(), self.before)

    def test_async_create_inspect_verify_status_profile_binding(self):
        _, c = self.client()
        response = c.get("/backups")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["creation_enabled"])
        body = self.payload()
        response = c.post("/backups/jobs", json=body)
        self.assertEqual(response.status_code, 200, response.text)
        path = "/backups/jobs/" + body["request_id"]
        stop = time.monotonic() + 8
        while time.monotonic() < stop:
            result = c.get(path, params={"profile_id": self.profile}).json()["job"]
            if result["state"] not in ("Queued", "Running"):
                break
            time.sleep(0.01)
        self.assertEqual(result["state"], "Committed", result)
        self.assertEqual(
            c.get(path, params={"profile_id": str(uuid.uuid4())}).status_code, 409
        )
        self.assertEqual(
            c.post("/backups/jobs", json=body).json()["job"]["request_id"],
            body["request_id"],
        )
        self.assertEqual(
            c.get(
                "/backups/" + body["request_id"] + "/inspect",
                params={"profile_id": self.profile},
            ).json()["inspection"]["validation_status"],
            "MetadataOnly",
        )
        self.assertEqual(self.digest(), self.before)

    def test_maintenance_rejects_new_business_writes_and_shutdown_cancels_owned_job(
        self,
    ):
        app, c = self.client()
        entered = threading.Event()
        release = threading.Event()
        self.addCleanup(release.set)

        def hook(phase):
            if phase == "reserved":
                entered.set()
                release.wait(3)

        app.state.backups.hook = hook
        body = self.payload()
        self.assertEqual(c.post("/backups/jobs", json=body).status_code, 200)
        self.assertTrue(entered.wait(2))
        self.assertEqual(
            c.post("/demo/note", json={"note": "synthetic"}).status_code, 423
        )
        self.assertEqual(
            c.post(
                "/backups/jobs/" + body["request_id"] + "/cancel",
                json={"profile_id": self.profile},
            ).status_code,
            200,
        )
        release.set()
        app.state.backups.close()
        self.assertEqual(self.digest(), self.before)

    def test_default_gate_is_closed_and_unknown_status_does_not_create(self):
        _, c = self.client(False)
        self.assertFalse(c.get("/backups").json()["creation_enabled"])
        self.assertEqual(c.post("/backups/jobs", json=self.payload()).status_code, 409)
        self.assertEqual(
            c.get(
                "/backups/jobs/" + str(uuid.uuid4()),
                params={"profile_id": self.profile},
            ).status_code,
            404,
        )
        self.assertFalse((self.root / "backups").exists())
