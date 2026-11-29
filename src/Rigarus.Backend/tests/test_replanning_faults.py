"""Fault infrastructure is synthetic-only and cannot mutate a coherent database."""

import asyncio
import json
import sqlite3
import unittest
from contextlib import closing
from dataclasses import asdict
from uuid import uuid4

from fastapi.testclient import TestClient
import test_replanning_snapshot as fixtures
from rigarus_backend.api import create_app
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.replanning_api import wire_hash
from rigarus_backend.replanning_faults import ChainFaults, MODES
from rigarus_backend.sidecar import private_api


class ChainFaultTests(unittest.TestCase):
    def setUp(self):
        f = self.fixture = fixtures.ReplanningSnapshotTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.root = f.root / "isolated"
        (self.root / "data").mkdir(parents=True)
        self.db = self.root / "data/rigarus.db"
        with (
            closing(sqlite3.connect(f.database)) as source,
            closing(sqlite3.connect(self.db)) as target,
        ):
            source.backup(target)
        self.body = json.loads(json.dumps(asdict(f.query)))
        self.before = self.digest()
        self.delays = []

    def digest(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("PRAGMA query_only=ON")
            c.execute("BEGIN")
            self.assertEqual(c.execute("pragma integrity_check").fetchall(), [("ok",)])
            self.assertFalse(c.execute("pragma foreign_key_check").fetchall())
            return logical_digest(c)

    def plan(self, selected_mode, **patch):
        p = (
            dict(
                format="rigarus-chain-fault-v1",
                synthetic_only=True,
                profile_id=self.fixture.identity,
                case_id=str(uuid4()),
                mode=selected_mode,
            )
            | patch
        )
        (self.root / "data/chain-fault.json").write_text(json.dumps(p))
        return p

    def client(self):
        async def sleep(seconds):
            self.delays.append(seconds)
            await asyncio.sleep(0)

        return TestClient(
            ChainFaults(
                create_app(self.db, database_initialized=True),
                self.db,
                self.root,
                sleep=sleep,
            )
        )

    def test_no_fault_flag_means_manifest_has_no_effect(self):
        self.plan("error500")
        r = TestClient(create_app(self.db, database_initialized=True)).post(
            "/chain-preview/preview", json=self.body
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.digest(), self.before)

    def test_wrong_root_identity_marker_and_mode_refuse_launch(self):
        for patch in [
            dict(profile_id=str(uuid4())),
            dict(synthetic_only=False),
            dict(mode="arbitrary"),
            dict(case_id="bad"),
        ]:
            self.plan("none", **patch)
            with self.assertRaises(ValueError):
                self.client()
        self.plan("none")
        with self.assertRaises(ValueError):
            ChainFaults(None, self.fixture.database, self.root)
        with self.assertRaises(ValueError):
            ChainFaults(None, self.db, None)

    def test_delay_modes_are_bounded_one_shot_with_real_handler(self):
        for mode, seconds in [("delay3", 3), ("delay15", 15), ("timeout65", 65)]:
            self.plan(mode)
            client = self.client()
            for _ in range(2):
                r = client.post("/chain-preview/preview", json=self.body)
                self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(self.delays[-1], seconds)
        self.assertEqual(self.delays, [3, 15, 65])
        self.assertEqual(self.digest(), self.before)

    def test_corruptions_happen_after_seal_and_do_not_change_sql(self):
        for mode in sorted(
            MODES - {"none", "delay3", "delay15", "timeout65", "error500"}
        ):
            self.plan(mode)
            r = self.client().post("/chain-preview/preview", json=self.body)
            self.assertEqual(r.status_code, 200, (mode, r.text[:200]))
            value = r.json()
            old = value.pop("response_fingerprint")
            self.assertNotEqual(wire_hash(value), old, mode)
        self.assertEqual(self.digest(), self.before)

    def test_500_is_one_shot_and_authentication_is_outside_fault(self):
        self.plan("error500")
        wrapper = ChainFaults(
            create_app(self.db, database_initialized=True), self.db, self.root
        )
        client = TestClient(private_api(wrapper, b"a" * 64))
        self.assertEqual(
            client.post("/chain-preview/preview", json=self.body).status_code, 401
        )
        self.assertFalse(list(wrapper.folder.glob("*.claim")))
        client = TestClient(wrapper)
        self.assertEqual(
            client.post("/chain-preview/preview", json=self.body).status_code, 500
        )
        self.assertEqual(
            client.post("/chain-preview/preview", json=self.body).status_code, 200
        )
        self.assertEqual(self.digest(), self.before)

    def test_replaced_manifest_identity_fails_closed_without_handler(self):
        self.plan("none")
        client = self.client()
        self.plan("none", profile_id=str(uuid4()))
        self.assertEqual(
            client.post("/chain-preview/preview", json=self.body).status_code, 503
        )
        self.assertEqual(self.digest(), self.before)

    def test_seal_binds_exact_request_and_unicode_response(self):
        self.plan("none")
        r = self.client().post("/chain-preview/preview", json=self.body).json()
        self.assertEqual(r["request_fingerprint"], wire_hash(self.body))
        digest = r.pop("response_fingerprint")
        self.assertEqual(digest, wire_hash(r))
        self.assertEqual(self.digest(), self.before)

    def test_validation_reports_only_field_locations_not_input_values(self):
        self.plan("none")
        body = self.body | dict(nodes=[dict(secret="do-not-echo")])
        r = self.client().post("/chain-preview/preview", json=body)
        self.assertEqual(r.status_code, 422)
        self.assertIn("nodes.0", r.text)
        self.assertNotIn("do-not-echo", r.text)
