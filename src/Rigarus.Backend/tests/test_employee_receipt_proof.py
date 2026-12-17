"""Synthetic original-request proof tests; no route or native dispatch."""

import hashlib
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path

from rigarus_backend import employee_receipt_proof as proof
from rigarus_backend.employee_aggregate_store import save_employee
from test_employee_schema_candidate import PARENTS, PROFILE, install_candidate, request


def encoded(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def changed_proof(raw, change):
    value = json.loads(raw)
    change(value)
    value["result_sha256"] = hashlib.sha256(encoded(value["result"])).hexdigest()
    return encoded(value)


class EmployeeReceiptProofTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "synthetic.sqlite"
        with closing(self.connect()) as db:
            db.executescript(PARENTS)
            install_candidate(db)

    def connect(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def committed(self):
        with closing(self.connect()) as db:
            result = save_employee(db, PROFILE, request())
        with closing(self.connect()) as db:
            before = db.total_changes
            raw = proof.read_proof(db, PROFILE, request())
            self.assertEqual(db.total_changes, before)
            self.assertFalse(db.in_transaction)
        return raw, result

    def test_missing_receipt_is_unknown_without_a_write(self):
        with closing(self.connect()) as db:
            self.assertIsNone(proof.read_proof(db, PROFILE, request()))
            self.assertEqual(db.total_changes, 0)
        observed = proof.reconcile(PROFILE, request(), None, None)
        self.assertEqual(observed.state, "Unknown")
        self.assertIsNone(observed.proof)

    def test_lost_response_reopens_and_resolves_original_without_resubmit(self):
        raw, result = self.committed()
        self.assertEqual(proof.verify_proof(PROFILE, request(), raw), result)
        observed = proof.reconcile(PROFILE, request(), None, raw)
        self.assertEqual(observed.state, "Committed")
        with closing(self.connect()) as db:
            self.assertEqual(
                db.execute("SELECT count(*) FROM Employees").fetchone()[0], 1
            )
            self.assertEqual(
                db.execute("SELECT count(*) FROM EmployeeSaveReceipts").fetchone()[0], 1
            )
            self.assertEqual(proof.read_proof(db, PROFILE, request()), raw)
        self.assertEqual(proof.reconcile(PROFILE, request(), observed, raw), observed)

    def test_exact_original_request_required_even_if_normalized_values_match(self):
        raw, _ = self.committed()
        for change in ({"name": " Synthetic Person "}, {"employee_number": "0008"}):
            altered = request()
            altered["payload"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                proof.verify_proof(PROFILE, altered, raw)
        altered = request()
        altered["request_id"] = "33333333-3333-4333-8333-333333333333"
        with self.assertRaises(ValueError):
            proof.verify_proof(PROFILE, altered, raw)
        with self.assertRaises(ValueError):
            proof.verify_proof("44444444-4444-4444-8444-444444444444", request(), raw)

    def test_malformed_oversized_and_noncanonical_proofs_refuse(self):
        raw, _ = self.committed()
        duplicate = b'{"operation":"EmployeeSave",' + raw[1:]
        for invalid in (
            b"",
            b"\xff",
            b"[]",
            duplicate,
            b" " + raw,
            b"x" * (1024 * 1024 + 1),
        ):
            with self.subTest(size=len(invalid)), self.assertRaises(ValueError):
                proof.verify_proof(PROFILE, request(), invalid)
        for change in (
            lambda v: v.update(extra=True),
            lambda v: v.update(payload_sha256="0" * 64),
            lambda v: v.update(operation="Other"),
            lambda v: v["result"].update(revision=True),
            lambda v: v["result"]["snapshot"].update(name="Other"),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                proof.verify_proof(PROFILE, request(), changed_proof(raw, change))

    def test_conflict_preserves_first_proof_and_block_is_sticky(self):
        raw, _ = self.committed()
        first = proof.reconcile(PROFILE, request(), None, raw)
        conflicting = changed_proof(raw, lambda v: v["result"].update(employee_id=999))
        proof.verify_proof(PROFILE, request(), conflicting)
        blocked = proof.reconcile(PROFILE, request(), first, conflicting)
        self.assertEqual(blocked.state, "Blocked")
        self.assertEqual(blocked.proof, raw)
        self.assertEqual(proof.reconcile(PROFILE, request(), blocked, raw), blocked)
        self.assertEqual(proof.reconcile(PROFILE, request(), blocked, None), blocked)

    def test_unavailable_evidence_retains_prior_proof_without_fresh_confirmation(self):
        raw, _ = self.committed()
        first = proof.reconcile(PROFILE, request(), None, raw)
        unknown = proof.reconcile(PROFILE, request(), first, None)
        self.assertEqual(unknown.state, "Unknown")
        self.assertEqual(unknown.proof, raw)
        self.assertEqual(proof.reconcile(PROFILE, request(), unknown, raw), first)

    def test_invalid_incoming_evidence_blocks_without_erasing_original(self):
        raw, _ = self.committed()
        first = proof.reconcile(PROFILE, request(), None, raw)
        blocked = proof.reconcile(PROFILE, request(), first, b"invalid")
        self.assertEqual(blocked.state, "Blocked")
        self.assertEqual(blocked.proof, raw)
        self.assertNotIn(raw.decode("ascii"), repr(blocked))

    def test_historical_receipt_does_not_follow_later_edit(self):
        raw, result = self.committed()
        edit = deepcopy(request())
        edit["request_id"] = "33333333-3333-4333-8333-333333333333"
        edit["payload"].update(
            action="Edit",
            employee_id=result["employee_id"],
            expected_revision=1,
            name="Changed Synthetic",
            tag_ids=[result["snapshot"]["skills"][0]["id"]],
            new_tags=[],
        )
        with closing(self.connect()) as db:
            save_employee(db, PROFILE, edit)
            self.assertEqual(proof.read_proof(db, PROFILE, request()), raw)
        self.assertEqual(proof.verify_proof(PROFILE, request(), raw), result)

    def test_resolver_works_on_query_only_connection_and_refuses_reused_key(self):
        raw, _ = self.committed()
        with closing(self.connect()) as db:
            db.execute("PRAGMA query_only = ON")
            self.assertEqual(proof.read_proof(db, PROFILE, request()), raw)
            altered = request()
            altered["payload"]["name"] = "Changed Synthetic"
            with self.assertRaises(ValueError):
                proof.read_proof(db, PROFILE, altered)
            self.assertEqual(db.total_changes, 0)

    def test_corrupt_audit_cannot_produce_a_proof(self):
        self.committed()
        with closing(self.connect()) as db:
            # Deliberately damage only the disposable synthetic fixture.
            db.execute("DROP TRIGGER EmployeeAudit_NoUpdate")
            db.execute("UPDATE EmployeeAudit SET AfterJson = '{}' ")
            db.execute("PRAGMA query_only = ON")
            with self.assertRaises(ValueError):
                proof.read_proof(db, PROFILE, request())

    def test_edit_proof_binds_employee_and_revision(self):
        _, first = self.committed()
        edit = request()
        edit["request_id"] = "33333333-3333-4333-8333-333333333333"
        edit["payload"].update(
            action="Edit",
            employee_id=first["employee_id"],
            expected_revision=1,
            tag_ids=[first["snapshot"]["skills"][0]["id"]],
            new_tags=[],
        )
        with closing(self.connect()) as db:
            result = save_employee(db, PROFILE, edit)
            raw = proof.read_proof(db, PROFILE, edit)
        self.assertEqual(proof.verify_proof(PROFILE, edit, raw), result)
        for change in (
            lambda v: v["result"].update(employee_id=999),
            lambda v: v["result"].update(revision=1),
        ):
            with self.assertRaises(ValueError):
                proof.verify_proof(PROFILE, edit, changed_proof(raw, change))


if __name__ == "__main__":
    unittest.main()
