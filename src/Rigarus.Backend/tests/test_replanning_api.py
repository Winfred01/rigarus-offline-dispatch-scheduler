"""Real synthetic source -> HTTP projection/freshness, coherent no-write proof."""

import copy
import json
import unittest
from contextlib import closing
from dataclasses import asdict
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
import test_replanning_snapshot as fixtures
from rigarus_backend import storage
from rigarus_backend.api import create_app
from rigarus_backend.day_backup import logical_digest
from rigarus_backend.day_draft_store import DayDraftStore
from rigarus_backend.day_drafts import DayDraft
from rigarus_backend.recommendation_adapter import SnapshotReadError
from rigarus_backend.replanning_api import Review, Freshness
from rigarus_backend.sidecar import private_api


class ChainApiTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ReplanningSnapshotTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.path = self.fixture.database
        self.body = json.loads(json.dumps(asdict(self.fixture.query)))
        self.app = create_app(self.path, database_initialized=True)
        self.client = TestClient(self.app)
        self.before = self.digest()

    def digest(self):
        with closing(storage.connect(self.path, read_only=True)) as c:
            c.execute("BEGIN")
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            return logical_digest(c)

    def preview(self, body=None):
        return self.client.post("/chain-preview/preview", json=body or self.body)

    def fresh(self, result, query=None):
        return self.client.post(
            "/chain-preview/freshness",
            json=dict(
                review_id=result["review_id"],
                input_fingerprint=result["input_fingerprint"],
                query=query or self.body,
            ),
        )

    def test_extension_and_shortening_exact_saved_projection_and_no_writes(self):
        for days, finish in [(8, "2026-12-02"), (2, "2026-11-24")]:
            b = copy.deepcopy(self.body)
            b["nodes"][0]["remaining"]["days"] = days
            r = self.preview(b)
            self.assertEqual(r.status_code, 200, r.text)
            result = r.json()
            self.assertEqual(result["options"][0]["plans"][0]["finish_date"], finish)
            self.assertEqual(len(result["options"][0]["plans"]), 3)
            self.assertEqual(result["freshness"], "Not checked")
            self.assertEqual(result["validation_status"], "Pending")
            self.assertIs(result["applyable"], False)
            self.assertIs(result["publishable"], False)
            self.assertEqual(self.fresh(result, b).json()["status"], "Current")
            self.assertEqual(self.digest(), self.before)

    def test_both_sorts_are_bound_and_unchanged(self):
        for order in ["EarliestFinish", "EarliestStart"]:
            b = self.body | dict(order=order)
            r = self.preview(b).json()
            self.assertEqual(r["order"], order)
            self.assertEqual(self.fresh(r, b).json()["status"], "Current")
        self.assertEqual(self.digest(), self.before)

    def test_context_is_current_profile_without_any_path_or_writer(self):
        r = self.client.get("/chain-preview/context").json()
        self.assertEqual(r["database_identity"], self.fixture.identity)
        self.assertEqual(
            set(r),
            {
                "format",
                "database_identity",
                "validation_status",
                "applyable",
                "publishable",
            },
        )
        self.assertEqual(self.digest(), self.before)

    def test_actual_source_edit_is_stale_not_preview_mutation(self):
        result = self.preview().json()
        row = self.fixture.days[0]
        DayDraftStore(self.path).save(
            DayDraft(
                self.fixture.works[0].id,
                self.fixture.crew.id,
                row["local_date"],
                "Synthetic subsequent edit",
                (self.fixture.worker.id,),
            ),
            row["id"],
            row["revision"],
        )
        after_edit = self.digest()
        self.assertNotEqual(after_edit, self.before)
        self.assertEqual(self.fresh(result).json()["status"], "Stale")
        self.assertEqual(self.digest(), after_edit)
        stale_plan = self.preview().json()
        self.assertFalse(stale_plan["options"])
        self.assertFalse(stale_plan["calculation_complete"])

    def test_review_edit_is_stale_even_without_sql_changes(self):
        result = self.preview().json()
        b = copy.deepcopy(self.body)
        b["edges"][0]["lag"] = 1
        self.assertEqual(self.fresh(result, b).json()["status"], "Stale")
        self.assertEqual(self.digest(), self.before)

    def test_missing_and_expired_review_do_not_become_current(self):
        r = self.preview().json()
        with patch("rigarus_backend.replanning_api.monotonic", return_value=10**20):
            self.assertEqual(self.fresh(r).json()["status"], "Stale")
        r["review_id"] = str(uuid4())
        self.assertEqual(self.fresh(r).json()["status"], "Stale")

    def test_cache_evicts_oldest_bounded_review(self):
        old = self.preview().json()
        self.preview()
        self.preview()
        self.assertEqual(self.fresh(old).json()["reason"], "REVIEW_EXPIRED_RECOMPUTE")

    def test_fingerprint_and_profile_mismatch_fail_closed(self):
        r = self.preview().json()
        r["input_fingerprint"] = "0" * 64
        self.assertEqual(self.fresh(r).status_code, 409)
        self.assertEqual(
            self.preview(
                self.body | dict(expected_database_identity=str(uuid4()))
            ).status_code,
            409,
        )

    def test_unknown_lock_and_incomplete_dependency_coverage_are_visible(self):
        b = copy.deepcopy(self.body)
        b["nodes"][1]["locks"] = None
        r = self.preview(b).json()
        self.assertFalse(r["options"])
        self.assertTrue(any(lock["observation"] is None for lock in r["locks"]))
        b["dependency_coverage_complete"] = False
        r = self.preview(b).json()
        self.assertFalse(r["coverage_complete"])
        self.assertFalse(r["options"])
        self.assertEqual(self.digest(), self.before)

    def test_fixed_successor_preserved_and_explained(self):
        b = copy.deepcopy(self.body)
        b["nodes"][1]["locks"]["start_date"] = "2026-11-30"
        r = self.preview(b).json()
        self.assertFalse(r["options"])
        self.assertTrue(r["diagnostics"])
        self.assertEqual(self.digest(), self.before)

    def test_cycle_and_missing_graph_nodes_do_not_return_complete_candidate(self):
        b = copy.deepcopy(self.body)
        b["edges"].append(b["edges"][0] | dict(predecessor=3, successor=1))
        r = self.preview(b).json()
        self.assertFalse(r["options"])
        self.assertFalse(r["calculation_complete"])
        b["edges"][-1]["predecessor"] = 999
        r = self.preview(b).json()
        self.assertFalse(r["options"])

    def test_typed_same_numeric_legacy_id_notes_staff_and_history_retained(self):
        r = self.preview().json()
        saved = r["saved_scope"]
        one = [x for x in saved if x["record_id"] == 1]
        self.assertEqual(
            {x["record_kind"] for x in one}, {"FullDayDraft", "LegacyHalfDay"}
        )
        legacy = next(x for x in one if x["record_kind"] == "LegacyHalfDay")
        self.assertEqual(legacy["legacy_slot"], "AM")
        self.assertIn("legacy note", legacy["notes"])
        self.assertEqual(self.digest(), self.before)
        self.assertNotIn("source_scope", r)
        self.assertNotIn(str(self.path), json.dumps(r))

    def test_source_errors_never_return_current_or_partial_result(self):
        r = self.preview().json()
        with patch(
            "rigarus_backend.replanning_api.build_replanning_snapshot",
            side_effect=SnapshotReadError("Synthetic read error"),
        ):
            self.assertEqual(self.preview().status_code, 503)
        with patch(
            "rigarus_backend.replanning_api.check_replanning_freshness",
            side_effect=SnapshotReadError("Synthetic busy"),
        ):
            f = self.fresh(r)
            self.assertEqual(f.status_code, 503)
            self.assertNotIn('"Current"', f.text)

    def test_strict_input_rejects_unknown_path_sql_bad_ids_types_versions(self):
        for update in [
            dict(path="ignored"),
            dict(sql="SELECT 1"),
            dict(contract="wrong"),
            dict(nodes=[]),
            dict(max_options=4),
        ]:
            self.assertEqual(self.preview(self.body | update).status_code, 422)
        b = copy.deepcopy(self.body)
        b["nodes"][0]["work_item_id"] = True
        self.assertEqual(self.preview(b).status_code, 422)
        self.assertEqual(
            self.client.post("/chain-preview/preview", content="bad").status_code, 422
        )
        self.assertEqual(self.digest(), self.before)

    def test_input_output_budgets_fail_without_retaining_a_success(self):
        with patch("rigarus_backend.replanning_api.INPUT_LIMIT", 10):
            self.assertEqual(self.preview().status_code, 413)
        with patch("rigarus_backend.replanning_api.OUTPUT_LIMIT", 10):
            self.assertEqual(self.preview().status_code, 413)
        self.assertEqual(self.digest(), self.before)

    def test_same_query_repeat_creates_no_versions_receipts_or_history(self):
        for _ in range(2):
            self.assertEqual(self.preview().status_code, 200)
        self.assertEqual(self.digest(), self.before)
        with closing(storage.connect(self.path, read_only=True)) as c:
            for name in [
                "DraftVersions",
                "DraftRestoreVersions",
                "DraftRestoreReceipts",
            ]:
                self.assertEqual(
                    c.execute("SELECT count(*) FROM " + name).fetchone()[0], 0
                )
        self.assertEqual(
            self.client.post("/chain-preview/apply", json=self.body).status_code, 404
        )

    def test_existing_single_workitem_preview_still_available(self):
        r = self.client.post(
            "/day-recommendations/preview",
            json=dict(
                work_item_id=1,
                expected_project_id=1,
                crew_ids=[self.fixture.crew.id],
                remaining_days=2,
                remaining_confirmed=True,
                earliest_start_date="2026-11-23",
                horizon_end_date="2026-12-18",
            ),
        )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(r.json()["applyable"])

    def test_same_loopback_token_required(self):
        client = TestClient(
            private_api(self.app, b"a" * 64), base_url="http://127.0.0.1:4111"
        )
        self.assertEqual(client.get("/chain-preview/context").status_code, 401)
        self.assertEqual(
            client.get(
                "/chain-preview/context",
                headers={"Authorization": "Bearer " + "a" * 64},
            ).status_code,
            200,
        )

    def test_query_roundtrip_retains_complete_resource_review(self):
        q = Review.model_validate_json(json.dumps(self.body)).query()
        self.assertEqual(q, self.fixture.query)
        self.assertEqual(
            Freshness.model_validate_json(
                json.dumps(
                    dict(
                        review_id=str(uuid4()),
                        input_fingerprint="a" * 64,
                        query=self.body,
                    )
                )
            ).query.query(),
            q,
        )
