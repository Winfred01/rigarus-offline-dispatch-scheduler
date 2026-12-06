"""Pure descriptor/admission contracts only: no SQLite DDL rehearsal in CI."""

import json
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from rigarus_backend import offline_lab_migration as lab
from rigarus_backend.daily_weekend_migration import CREATE_DAILY_WEEKEND


class DescriptorTests(unittest.TestCase):
    def valid(self):
        return dict(
            format=lab.FORMAT,
            operation="ConstructDescriptor",
            lab_id=str(uuid4()),
            constructor_id=str(uuid4()),
            request_id=str(uuid4()),
            container_id=[1, 2],
            parent_pid=1,
            parent_created=2,
            build_commit="a" * 40,
            exe_sha256="b" * 64,
        )

    def test_request_retains_exact_original_ids(self):
        value = self.valid()
        self.assertEqual(lab.request(json.dumps(value).encode()), value)

    def test_no_path_sql_or_other_operation(self):
        for key in ("sql", "database", "path", "url"):
            value = self.valid() | {key: "refused"}
            with self.subTest(key=key), self.assertRaises(ValueError):
                lab.request(json.dumps(value).encode())
        value = self.valid() | {"operation": "Migrate"}
        with self.assertRaises(Exception):
            lab.request(json.dumps(value).encode())

    def test_duplicate_nonfinite_oversize_and_wrong_identity_refuse(self):
        for raw in (
            b'{"format":1,"format":2}',
            b'{"x":NaN}',
            b"x" * 16384,
            json.dumps(self.valid() | {"request_id": "new"}).encode(),
        ):
            with self.subTest(raw=raw[:50]), self.assertRaises(Exception):
                lab.request(raw)

    def objects(self):
        objects = [("index", n, "", "CREATE INDEX " + n) for n in lab.INDEXES]
        objects += [
            ("trigger", n, "", "CREATE TRIGGER " + n) for n in lab.MEMBER_GUARDS
        ]
        for name in lab.EXTERNAL:
            value = next(
                s
                for s in CREATE_DAILY_WEEKEND
                if s.startswith("CREATE TRIGGER " + name + " ")
            )
            objects.append(("trigger", name, "WeekendConsentChanges", value))
        return objects

    def test_plan_exact_copies_and_never_commits(self):
        plan = lab.plan(self.objects())
        self.assertEqual(plan["statements"][2:5], list(lab.CREATES))
        self.assertEqual(len(plan["statements"]), 23)
        self.assertEqual(plan["marker_values"], [lab.MIGRATION, "Rigarus 0.1.0"])
        for t, columns in zip(lab.TABLES, lab.COLUMNS, strict=True):
            self.assertIn(
                f"INSERT INTO s3_new_{t} ({columns}) SELECT {columns} FROM {t}",
                plan["statements"],
            )
        self.assertFalse(
            any("COMMIT" in s or "writable_schema" in s for s in plan["statements"])
        )
        self.assertEqual(lab.sha(plan), lab.sha(lab.plan(self.objects())))

    def test_plan_missing_or_changed_external_refuses(self):
        with self.assertRaises(Exception):
            lab.plan(self.objects()[:-1])
        value = self.objects()
        value[-1] = (*value[-1][:3], "CREATE TRIGGER changed")
        with self.assertRaises(Exception):
            lab.plan(value)

    def test_schema_registry_remains_21_and_candidate_has_no_numeric_version(self):
        from rigarus_backend.schema_registry import SCHEMAS, SCHEMA21, BACKUP_SCHEMAS

        self.assertEqual(SCHEMAS, (SCHEMA21,))
        self.assertEqual(BACKUP_SCHEMAS, (("rigarus-sqlite-backup-v1", SCHEMA21),))
        self.assertGreater(lab.MIGRATION, SCHEMA21.migrations[-1])

    def test_source_runtime_cannot_construct(self):
        with self.assertRaisesRegex(Exception, "S3_PACKAGED_ONLY"):
            lab.runtime()

    def test_default_closed_does_not_read_input_or_open_profile(self):
        output = bytearray()

        def capture(data):
            output.extend(data)
            return len(data)

        with (
            patch.dict(os.environ, RIGARUS_S3_DESCRIPTOR_TEST="0"),
            patch.object(lab.LabOutput, "_write", side_effect=capture),
            patch.object(
                lab, "construct", side_effect=AssertionError("must not construct")
            ),
            patch.object(
                lab.LabPipe, "line", side_effect=AssertionError("must not read")
            ),
        ):
            self.assertEqual(lab.cli(), 2)
        result = json.loads(output)
        self.assertEqual(result["reason"], "S3_DESCRIPTOR_DISABLED")
        for key in ("migration_allowed", "preparation_allowed", "verified_quiescent"):
            self.assertIs(result[key], False)
