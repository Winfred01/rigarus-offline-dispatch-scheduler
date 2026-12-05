import concurrent.futures
import base64
import hashlib
import http.client
import json
import os
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from test_import_preview import workbook_bytes
from migration_fixture import remove_staffing_schema
from rigarus_backend.storage import DRAFT_ASSIGNMENTS, initialize_database


def load_tests(loader, tests, pattern):
    # Preserve every existing sidecar test; extend the packaged selection only.
    if os.environ.get("RIGARUS_SIDECAR_TEST_EXE"):
        from test_day_create_faults import CreateFaultTests

        tests.addTests(loader.loadTestsFromTestCase(CreateFaultTests))
    return tests


class SidecarTests(unittest.TestCase):
    def test_c2b_exact_create_proof_and_two_read_only_reopens(self):
        from uuid import uuid4
        from rigarus_backend.day_backup import logical_digest
        from rigarus_backend.roster import CrewDraft
        from rigarus_backend.roster_store import CrewStore
        from rigarus_backend.projects import ProjectDraft, WorkItemDraft, WorkType
        from rigarus_backend.project_store import ProjectStore

        initialize_database(self.database)
        crew = CrewStore(self.database).save(CrewDraft("Synthetic C2B Crew", "Civil"))
        project = ProjectStore(self.database).save(
            ProjectDraft(
                "SYN-C2B-24",
                "0024",
                "Synthetic proof",
                [WorkItemDraft(None, WorkType.CIVIL, 1, 4)],
            )
        )
        with closing(sqlite3.connect(self.database)) as c:
            profile = c.execute("SELECT ProfileId FROM DayEditorWorkspace").fetchone()[
                0
            ]
        root = self.database.parent.parent
        (root / "c2b-scope.json").write_text(
            json.dumps(
                dict(
                    format="rigarus-c2b-scope-v1",
                    synthetic_only=True,
                    profile_id=profile,
                    fixture_id=str(uuid4()),
                )
            ),
            encoding="utf-8",
        )
        body = dict(
            profile_id=profile,
            request_id=str(uuid4()),
            action="Create",
            work_item_id=project.work_items[0].id,
            expected_project_id=project.id,
            crew_id=crew.id,
            local_date="2026-12-10",
            notes="Synthetic 中文 proof",
            employee_ids=None,
            staffing_confirmed=False,
        )
        token = secrets.token_hex(32)
        instance = str(uuid4())
        process = self.launch(token, editor_test=True, c2b_instance=instance)
        port = self.read_port(process)
        headers = {"x-rigarus-c2b-instance": instance}
        self.assertEqual(
            self.request(
                port,
                "POST",
                "/day-editor/prototype/resolve-create",
                payload=body,
                headers=headers,
            )[0],
            401,
        )
        code, saved = self.request(
            port, "POST", "/day-editor/submit", token, payload=body, headers=headers
        )
        self.assertEqual(code, 200)
        self.assertEqual(saved["outcome"], "Committed")
        code, proof = self.request(
            port,
            "POST",
            "/day-editor/prototype/resolve-create",
            token,
            payload=body,
            headers=headers,
        )
        self.assertEqual(code, 200)
        self.assertEqual(proof["observed_submit_posts"], 1)
        self.assertEqual(proof["result"], saved)
        with closing(sqlite3.connect(self.database)) as c:
            digest = logical_digest(c)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        for _ in range(2):
            instance = str(uuid4())
            process = self.launch(token, editor_test=True, c2b_instance=instance)
            port = self.read_port(process)
            code, proof = self.request(
                port,
                "POST",
                "/day-editor/prototype/resolve-create",
                token,
                payload=body,
                headers={"x-rigarus-c2b-instance": instance},
            )
            self.assertEqual(code, 200)
            self.assertEqual(proof["observed_submit_posts"], 0)
            self.assertEqual(proof["result"], saved)
            with closing(sqlite3.connect(self.database)) as c:
                self.assertEqual(logical_digest(c), digest)
                self.assertEqual(
                    c.execute("PRAGMA integrity_check").fetchall(), [("ok",)]
                )
                self.assertEqual(c.execute("PRAGMA foreign_key_check").fetchall(), [])
            process.stdin.close()
            self.assertEqual(process.wait(timeout=10), 0)

    def test_c1_partial_observation_reopens_never_grant_migration(self):
        from rigarus_backend.compatibility import create_synthetic_profile
        from rigarus_backend.day_backup import logical_digest
        from rigarus_backend.maintenance_attestation import FORMAT
        from uuid import uuid4

        root = self.database.parent.parent / "new-c1-profile"
        identity = create_synthetic_profile(root)
        db = root / "data/rigarus.db"
        with closing(sqlite3.connect(db)) as c:
            before = logical_digest(c)
        command = (
            [os.environ["RIGARUS_SIDECAR_TEST_EXE"]]
            if os.environ.get("RIGARUS_SIDECAR_TEST_EXE")
            else [sys.executable, "-m", "rigarus_backend.sidecar"]
        )
        env = os.environ | {
            "RIGARUS_C0_TEST": "1",
            "RIGARUS_C1_TEST": "1",
            "RIGARUS_SMOKE_DATA_ROOT": str(root),
        }
        observation = dict(
            format=FORMAT,
            profile_id=identity,
            claimed_store_id=str(uuid4()),
            origin="http://tauri.localhost",
            read_status="Observed",
            coverage="KnownKeysOnly",
            unknown_keys=False,
            pending=[],
        )
        sessions = []
        key = str(uuid4())
        for pending in (
            [],
            [],
            [dict(kind="DayEditor", profile_id=identity, request_id=key)],
        ):
            observation["pending"] = pending
            child = subprocess.run(
                [
                    *command,
                    "--maintenance-attestation",
                    "--database",
                    str(db),
                    "--observation-json",
                    json.dumps(observation),
                ],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            self.assertEqual(child.returncode, 2, child.stderr)
            result = json.loads(child.stdout)
            self.assertEqual(
                result["state"], "Pending/Active" if pending else "Unsupported"
            )
            self.assertEqual(result["report_lifetime"], "Expired")
            self.assertFalse(result["usable"] or result["migration_allowed"])
            if pending:
                self.assertEqual(result["pending"][0]["request_id"], key)
            sessions.append(result["session_id"])
        self.assertEqual(len(set(sessions)), 3)
        with closing(sqlite3.connect(db)) as c:
            self.assertEqual(logical_digest(c), before)

    def test_c0_packaged_cli_safety_restart_and_unknown_state_refusal(self):
        from rigarus_backend.compatibility import create_synthetic_profile
        from rigarus_backend.day_backup import logical_digest
        from uuid import uuid4

        root = self.database.parent.parent / "new-c0-profile"
        create_synthetic_profile(root)
        db = root / "data/rigarus.db"
        with closing(sqlite3.connect(db)) as c:
            before = logical_digest(c)
        command = (
            [os.environ["RIGARUS_SIDECAR_TEST_EXE"]]
            if os.environ.get("RIGARUS_SIDECAR_TEST_EXE")
            else [sys.executable, "-m", "rigarus_backend.sidecar"]
        )
        env = os.environ | {
            "RIGARUS_C0_TEST": "1",
            "RIGARUS_SMOKE_DATA_ROOT": str(root),
        }
        key = str(uuid4())

        def run(action, environment=env):
            p = subprocess.run(
                [
                    *command,
                    "--compatibility-foundation",
                    "--database",
                    str(db),
                    "--action",
                    action,
                    "--request-id",
                    key,
                ],
                env=environment,
                capture_output=True,
                text=True,
                timeout=20,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return p.returncode, json.loads(p.stdout)

        self.assertEqual(run("status")[1]["state"], "OriginalSchema")
        self.assertEqual(run("capture")[0], 0)
        self.assertEqual(run("verify")[0], 0)
        for _ in range(2):
            code, value = run("status")
            self.assertEqual(code, 0)
            self.assertEqual(value["state"], "SafetyPointVerified")
            self.assertFalse(value["migration_allowed"])
        self.assertEqual(run("status", env | {"RIGARUS_C0_TEST": "0"})[0], 2)
        result = root / "compatibility/result.json"
        value = json.loads(result.read_text())
        value["phase"] = "CommittedPendingVerification"
        result.write_text(json.dumps(value))
        for _ in range(2):
            self.assertEqual(run("status")[0], 2)
        with closing(sqlite3.connect(db)) as c:
            self.assertEqual(logical_digest(c), before)

    def test_safe_backup_auth_gated_wal_snapshot_verify_and_restart_catalog(self):
        import time
        import uuid
        from rigarus_backend.day_editor_store import profile
        from rigarus_backend.day_backup import logical_digest

        initialize_database(self.database)
        root = self.database.parent.parent
        with closing(sqlite3.connect(self.database)) as c:
            identity = profile(c)
            c.execute("PRAGMA journal_mode=WAL")
            c.execute(
                "UPDATE DemoProjects SET Note='Synthetic committed WAL backup' WHERE Id=1"
            )
            c.commit()
            before = logical_digest(c)
        (root / "safe-backup-test.json").write_text(
            json.dumps(dict(format=1, synthetic_only=True, profile_id=identity))
        )
        token = secrets.token_hex(32)
        process = self.launch(token, backup_test=True)
        port = self.read_port(process)
        self.assertEqual(self.request(port, "GET", "/backups")[0], 401)
        status, context = self.request(port, "GET", "/backups", token)
        self.assertEqual(status, 200, context)
        self.assertTrue(context["creation_enabled"])
        key = str(uuid.uuid4())
        body = dict(request_id=key, profile_id=identity, kind="Create", backup_id=None)
        self.assertEqual(
            self.request(port, "POST", "/backups/jobs", token, payload=body)[0], 200
        )
        end = time.monotonic() + 10
        while time.monotonic() < end:
            status, result = self.request(
                port, "GET", f"/backups/jobs/{key}?profile_id={identity}", token
            )
            self.assertEqual(status, 200, result)
            if result["job"]["state"] not in ("Queued", "Running"):
                break
            time.sleep(0.03)
        self.assertEqual(result["job"]["state"], "Committed", result)
        self.assertEqual(result["job"]["inspection"]["validation_status"], "Verified")
        self.assertFalse(result["coverage"]["disaster_recovery_complete"])
        self.assertEqual(
            self.request(port, "POST", "/backups/restore", token, payload={})[0], 404
        )
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        status, context = self.request(port, "GET", "/backups", token)
        self.assertEqual(status, 200, context)
        self.assertFalse(context["creation_enabled"])
        self.assertEqual([x["backup_id"] for x in context["backups"]], [key])
        status, result = self.request(
            port, "GET", f"/backups/{key}/inspect?profile_id={identity}", token
        )
        self.assertEqual(status, 200, result)
        self.assertEqual(result["inspection"]["validation_status"], "MetadataOnly")
        with closing(sqlite3.connect(self.database)) as c:
            self.assertEqual(logical_digest(c), before)
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_typed_schedule_search_authenticated_readonly_and_default_gates(self):
        initialize_database(self.database)
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        self.assertEqual(self.request(port, "GET", "/schedule-search")[0], 401)
        code, value = self.request(
            port, "GET", "/schedule-search?term=Synthetic", token
        )
        self.assertEqual(code, 200, value)
        self.assertEqual(value["records"], [])
        self.assertTrue(value["readonly"])
        self.assertFalse(value["applyable"] or value["publishable"])
        self.assertEqual(self.request(port, "POST", "/schedule-search", token)[0], 405)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)

    def test_daily_evidence_desktop_auth_readonly_identity_and_restart(self):
        initialize_database(self.database)
        from rigarus_backend.roster import CrewDraft
        from rigarus_backend.roster_store import CrewStore
        from rigarus_backend.daily_evidence import read_desktop

        crew = CrewStore(self.database).save(
            CrewDraft("Synthetic daily desktop", "Civil")
        )
        expected = read_desktop(
            self.database, "Crew", crew.id, "2026-12-31", "2027-01-02"
        )
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        path = f"/daily-calendars/desktop/Crew/{crew.id}?start_date=2026-12-31&end_date=2027-01-02"
        self.assertEqual(self.request(port, "GET", path)[0], 401)
        code, value = self.request(port, "GET", path, token)
        self.assertEqual(code, 200, value)
        self.assertEqual(value, expected)
        code, status = self.request(
            port, "GET", "/daily-calendars/desktop-profile", token
        )
        self.assertEqual(code, 200)
        self.assertEqual(status["database_identity"], value["database_identity"])
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        self.assertEqual(self.request(port, "GET", path, token)[1], expected)
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_restore_backend_separate_optin_auth_receipt_and_default_restart(self):
        from uuid import uuid4
        from rigarus_backend.project_store import ProjectStore
        from rigarus_backend.projects import ProjectDraft, WorkItemDraft, WorkType
        from rigarus_backend.roster_store import CrewStore
        from rigarus_backend.roster import CrewDraft
        from rigarus_backend.daily_calendar_store import DailyCalendarStore
        from rigarus_backend.daily_calendars import DailyInput

        initialize_database(self.database)
        crew = CrewStore(self.database).save(
            CrewDraft("Synthetic restore Crew", "Civil")
        )
        project = ProjectStore(self.database).save(
            ProjectDraft(
                "SYN-RESTORE-SIDECAR",
                "20",
                "Synthetic restore sidecar",
                [WorkItemDraft(None, WorkType.CIVIL, 1, 2)],
            )
        )
        for scope, identity in (("Crew", crew.id), ("Project", project.id)):
            store = DailyCalendarStore(self.database)
            old = store.read(scope, identity, "2026-11-23", "2026-11-24")
            store.save(
                scope,
                identity,
                DailyInput(
                    "2026-11-23",
                    "2026-11-24",
                    "Working",
                    True,
                    True,
                    "Synthetic restore calendar",
                ),
                old["revision"],
                old["review_token"],
            )
        token = secrets.token_hex(32)
        process = self.launch(
            token, draft_transaction_test=True, draft_restore_test=True
        )
        port = self.read_port(process)
        code, status = self.request(port, "GET", "/draft-restores/status", token)
        self.assertEqual(code, 200, status)
        self.assertTrue(status["test_writes_enabled"])
        self.assertFalse(status["production_writes_enabled"])
        self.assertEqual(self.request(port, "GET", "/draft-restores/status")[0], 401)
        plan = dict(
            query=dict(
                work_item_id=project.work_items[0].id,
                expected_project_id=project.id,
                crew_ids=[crew.id],
                remaining_days=2,
                remaining_confirmed=True,
                earliest_start_date="2026-11-23",
                horizon_end_date="2026-11-24",
            ),
            selected_crew_id=crew.id,
        )
        code, proof = self.request(
            port, "POST", "/draft-transactions/prepare", token, payload=plan
        )
        self.assertEqual(code, 200, proof)
        code, original = self.request(
            port,
            "POST",
            "/draft-transactions/submit",
            token,
            payload=dict(
                plan=plan,
                profile_id=proof["database_identity"],
                request_id=str(uuid4()),
                plan_fingerprint=proof["plan_fingerprint"],
                confirmed=True,
                pending_acknowledged=True,
            ),
        )
        self.assertEqual(code, 200, original)
        source = dict(
            profile_id=original["database_identity"],
            source_version_id=original["version_id"],
        )
        self.assertEqual(
            self.request(port, "POST", "/draft-restores/prepare", payload=source)[0],
            401,
        )
        code, preview = self.request(
            port, "POST", "/draft-restores/prepare", token, payload=source
        )
        self.assertEqual(code, 200, preview)
        body = source | dict(
            request_id=str(uuid4()),
            plan_fingerprint=preview["plan_fingerprint"],
            confirmed=True,
            acknowledged_warning_ids=[w["warning_id"] for w in preview["warnings"]],
        )
        code, result = self.request(
            port, "POST", "/draft-restores/submit", token, payload=body
        )
        self.assertEqual(code, 200, result)
        self.assertEqual(result["outcome"], "Committed", result)
        self.assertFalse(result["applyable"] or result["publishable"])
        self.assertTrue(all(r["status"] == "Cancelled" for r in result["after"]))
        self.assertEqual(
            self.request(port, "POST", "/draft-restores/submit", token, payload=body)[
                1
            ],
            result,
        )
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        self.assertFalse(
            self.request(port, "GET", "/draft-restores/status", token)[1][
                "test_writes_enabled"
            ]
        )
        self.assertEqual(
            self.request(
                port,
                "GET",
                f"/draft-restores/receipt/{body['profile_id']}/{body['request_id']}",
                token,
            )[1],
            result,
        )
        self.assertEqual(
            self.request(port, "POST", "/draft-restores/submit", token, payload=body)[
                0
            ],
            409,
        )
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_draft_transaction_packaged_confirmation_replay_and_restart(self):
        from uuid import uuid4
        from rigarus_backend.project_store import ProjectStore
        from rigarus_backend.projects import ProjectDraft, WorkItemDraft, WorkType
        from rigarus_backend.roster_store import CrewStore
        from rigarus_backend.roster import CrewDraft
        from rigarus_backend.daily_calendar_store import DailyCalendarStore
        from rigarus_backend.daily_calendars import DailyInput

        initialize_database(self.database)
        crew = CrewStore(self.database).save(
            CrewDraft("Synthetic transaction Crew", "Civil")
        )
        project = ProjectStore(self.database).save(
            ProjectDraft(
                "SYN-APPLY-124",
                "0124",
                "Synthetic transaction",
                [WorkItemDraft(None, WorkType.CIVIL, 1, 99)],
            )
        )
        for scope, identity in (("Crew", crew.id), ("Project", project.id)):
            store = DailyCalendarStore(self.database)
            prior = store.read(scope, identity, "2026-11-23", "2026-11-24")
            store.save(
                scope,
                identity,
                DailyInput(
                    "2026-11-23",
                    "2026-11-24",
                    "Working",
                    True,
                    True,
                    "Synthetic daily assertion",
                ),
                prior["revision"],
                prior["review_token"],
            )
        token = secrets.token_hex(32)
        process = self.launch(token, draft_transaction_test=True)
        port = self.read_port(process)
        self.assertEqual(
            self.request(port, "GET", "/draft-transactions/status")[0], 401
        )
        gate = self.request(port, "GET", "/draft-transactions/status", token)[1]
        self.assertTrue(gate["test_writes_enabled"])
        self.assertFalse(gate["production_writes_enabled"])
        plan = dict(
            query=dict(
                work_item_id=project.work_items[0].id,
                expected_project_id=project.id,
                crew_ids=[crew.id],
                remaining_days=2,
                remaining_confirmed=True,
                earliest_start_date="2026-11-23",
                horizon_end_date="2026-11-24",
            ),
            selected_crew_id=crew.id,
        )
        self.assertEqual(
            self.request(port, "POST", "/draft-transactions/prepare", payload=plan)[0],
            401,
        )
        code, prepared = self.request(
            port, "POST", "/draft-transactions/prepare", token, payload=plan
        )
        self.assertEqual(code, 200, prepared)
        body = dict(
            plan=plan,
            profile_id=prepared["database_identity"],
            request_id=str(uuid4()),
            plan_fingerprint=prepared["plan_fingerprint"],
            confirmed=True,
            pending_acknowledged=True,
        )
        code, result = self.request(
            port, "POST", "/draft-transactions/submit", token, payload=body
        )
        self.assertEqual(code, 200, result)
        self.assertEqual(len(result["after"]), 2)
        self.assertEqual(
            self.request(
                port, "POST", "/draft-transactions/submit", token, payload=body
            )[1],
            result,
        )
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        self.assertFalse(
            self.request(port, "GET", "/draft-transactions/status", token)[1][
                "test_writes_enabled"
            ]
        )
        self.assertEqual(
            self.request(
                port,
                "GET",
                f"/draft-transactions/receipt/{body['profile_id']}/{body['request_id']}",
                token,
            )[1],
            result,
        )
        self.assertEqual(
            self.request(
                port, "POST", "/draft-transactions/submit", token, payload=body
            )[0],
            409,
        )
        inverse = self.request(
            port,
            "GET",
            f"/draft-transactions/recovery-preview/{body['profile_id']}/1",
            token,
        )[1]
        self.assertEqual(inverse["status"], "Current")
        self.assertFalse(inverse["restore_enabled"] or inverse["publishable"])

    def test_editor_opt_in_receipt_restart_and_default_closed(self):
        from uuid import uuid4

        token = secrets.token_hex(32)
        process = self.launch(token, editor_test=True)
        port = self.read_port(process)

        def request(method, route, payload=None):
            code, value = self.request(port, method, route, token, payload=payload)
            self.assertIn(code, (200, 201), value)
            return value

        profile = request("GET", "/day-editor/status")
        self.assertTrue(profile["test_writes_enabled"])
        crew = request(
            "POST", "/crews", dict(name="Synthetic editor Crew", type="Civil")
        )
        project = request(
            "POST",
            "/projects",
            dict(
                job_number="SYN-EDITOR-120",
                site_id="0120",
                site_name="Synthetic editor",
                work_items=[
                    dict(type="Civil", required_crew_count=1, estimated_half_days=99)
                ],
            ),
        )
        body = dict(
            profile_id=profile["profile_id"],
            request_id=str(uuid4()),
            action="Create",
            work_item_id=project["work_items"][0]["id"],
            expected_project_id=project["id"],
            crew_id=crew["id"],
            local_date="2026-11-25",
            notes="Synthetic packaged editor",
            employee_ids=None,
            staffing_confirmed=False,
        )
        self.assertEqual(
            self.request(port, "POST", "/day-editor/submit", payload=body)[0], 401
        )
        result = request("POST", "/day-editor/submit", body)
        self.assertEqual(result["outcome"], "Committed")
        self.assertEqual(request("POST", "/day-editor/submit", body), result)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        self.assertFalse(request("GET", "/day-editor/status")["test_writes_enabled"])
        self.assertEqual(
            request(
                "GET",
                f"/day-editor/receipt/{profile['profile_id']}/{body['request_id']}",
            ),
            result,
        )
        self.assertEqual(
            self.request(port, "POST", "/day-editor/submit", token, payload=body)[0],
            409,
        )
        self.assertEqual(
            request("GET", f"/day-editor/record/{result['record']['id']}")["notes"],
            "Synthetic packaged editor",
        )
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_weekly_workbench_authenticated_namespaces_and_restart(self):
        from rigarus_backend.project_store import ProjectStore
        from rigarus_backend.projects import ProjectDraft, WorkItemDraft, WorkType
        from rigarus_backend.roster_store import CrewStore
        from rigarus_backend.roster import CrewDraft
        from rigarus_backend.day_draft_store import DayDraftStore
        from rigarus_backend.day_drafts import DayDraft
        from rigarus_backend.assignment_store import AssignmentStore
        from rigarus_backend.assignments import AssignmentDraft

        initialize_database(self.database)
        c = CrewStore(self.database).save(CrewDraft("Synthetic week Crew", "Civil"))
        p = ProjectStore(self.database).save(
            ProjectDraft(
                "SYN-WEEK-119",
                "0119",
                "Synthetic week",
                [WorkItemDraft(None, WorkType.CIVIL, 1, 99)],
            )
        )
        day = DayDraftStore(self.database).save(
            DayDraft(p.work_items[0].id, c.id, "2026-11-23", "Synthetic full note")
        )
        old = AssignmentStore(self.database).save(
            AssignmentDraft(
                p.work_items[0].id, c.id, "2026-11-24", "PM", "Synthetic half note"
            )
        )
        self.assertEqual(day["id"], old.id)
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        route = "/schedule-workbench/week?start_date=2026-11-22&end_date=2026-11-28"
        self.assertEqual(self.request(port, "GET", route)[0], 401)
        status, week = self.request(port, "GET", route, token)
        self.assertEqual(status, 200)
        self.assertEqual(
            {r["record_kind"] for r in week["records"]},
            {"FullDayDraft", "LegacyHalfDay"},
        )
        self.assertFalse(week["applyable"] or week["publishable"])
        for kind in ("FullDayDraft", "LegacyHalfDay"):
            status, result = self.request(
                port, "GET", f"/schedule-workbench/locate/{kind}/{old.id}", token
            )
            self.assertEqual(status, 200)
            self.assertEqual(result["target"]["record_kind"], kind)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        self.assertEqual(
            self.request(port, "GET", route, token)[1]["records"], week["records"]
        )
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_day_recommendation_preview_authenticated_read_only_and_restart(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        status, project = self.request(
            port,
            "POST",
            "/projects",
            token,
            payload=dict(
                job_number="SYN-PREVIEW-117",
                site_id="0117",
                site_name="Synthetic preview",
                work_items=[
                    dict(type="Civil", required_crew_count=1, estimated_half_days=99)
                ],
            ),
        )
        self.assertEqual(status, 201)
        status, crew = self.request(
            port,
            "POST",
            "/crews",
            token,
            payload=dict(name="Synthetic preview Crew", type="Civil"),
        )
        self.assertEqual(status, 201)
        body = dict(
            work_item_id=project["work_items"][0]["id"],
            expected_project_id=project["id"],
            crew_ids=[crew["id"]],
            remaining_days=2,
            remaining_confirmed=True,
            earliest_start_date="2026-11-23",
            horizon_end_date="2026-11-27",
        )
        route = "/day-recommendations/preview"
        self.assertEqual(self.request(port, "POST", route, payload=body)[0], 401)
        self.assertEqual(
            self.request(
                port,
                "POST",
                route,
                token,
                headers={"Host": "other.invalid"},
                payload=body,
            )[0],
            401,
        )
        status, preview = self.request(port, "POST", route, token, payload=body)
        self.assertEqual(status, 200)
        self.assertEqual(preview["unit"], "FullDay")
        self.assertEqual(
            preview["ranked_crew_ids"], []
        )  # No explicit daily calendars: never assume capacity.
        self.assertFalse(preview["applyable"] or preview["publishable"])
        proof = dict(query=body, input_fingerprint=preview["input_fingerprint"])
        with closing(sqlite3.connect(self.database)) as c:
            before_impact = list(c.iterdump())
        impact_route = "/day-impact/preview"
        self.assertEqual(self.request(port, "POST", impact_route, payload=body)[0], 401)
        self.assertEqual(
            self.request(
                port,
                "POST",
                impact_route,
                token,
                headers={"Host": "other.invalid"},
                payload=body,
            )[0],
            401,
        )
        status, impact = self.request(port, "POST", impact_route, token, payload=body)
        self.assertEqual(status, 200, impact)
        self.assertTrue(impact["readonly"])
        self.assertFalse(impact["applyable"] or impact["publishable"])
        self.assertEqual(impact["ranked_crew_ids"], [])
        self.assertEqual(impact["before"]["remaining_status"], "Not recorded")
        impact_proof = dict(query=body, input_fingerprint=impact["input_fingerprint"])
        with closing(sqlite3.connect(self.database)) as c:
            self.assertEqual(list(c.iterdump()), before_impact)
        # Explicit synthetic fixture setup; production HTTP writers stay closed.
        # Exercise a COMPLETE real packaged plan, not only the no-calendar branch.
        from rigarus_backend.daily_calendar_store import DailyCalendarStore
        from rigarus_backend.daily_calendars import DailyInput

        calendars = DailyCalendarStore(self.database)
        for scope, identity in (("Project", project["id"]), ("Crew", crew["id"])):
            old = calendars.read(scope, identity, "2026-11-23", "2026-11-27")
            calendars.save(
                scope,
                identity,
                DailyInput(
                    "2026-11-23",
                    "2026-11-27",
                    "Working",
                    True,
                    True,
                    "Synthetic packaged impact capacity",
                ),
                old["revision"],
                old["review_token"],
            )
        with closing(sqlite3.connect(self.database)) as c:
            complete_before = list(c.iterdump())
        status, complete = self.request(port, "POST", impact_route, token, payload=body)
        self.assertEqual(status, 200, complete)
        self.assertEqual(complete["ranked_crew_ids"], [crew["id"]])
        self.assertEqual(
            complete["candidates"][0]["proposed_finish_date"], "2026-11-24"
        )
        self.assertEqual(complete["candidates"][0]["resource_state"], "Pending")
        impact_proof = dict(query=body, input_fingerprint=complete["input_fingerprint"])
        _, refreshed = self.request(port, "POST", route, token, payload=body)
        proof = dict(query=body, input_fingerprint=refreshed["input_fingerprint"])
        with closing(sqlite3.connect(self.database)) as c:
            self.assertEqual(list(c.iterdump()), complete_before)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        status, freshness = self.request(
            port, "POST", "/day-recommendations/freshness", token, payload=proof
        )
        self.assertEqual((status, freshness["status"]), (200, "Current"))
        self.assertFalse(freshness["applyable"] or freshness["publishable"])
        status, current_impact = self.request(
            port, "POST", "/day-impact/freshness", token, payload=impact_proof
        )
        self.assertEqual((status, current_impact["status"]), (200, "Current"))
        self.assertFalse(current_impact["applyable"] or current_impact["publishable"])

    def test_daily_inputs_authenticated_slotless_and_default_write_gate_closed(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        status, crew = self.request(
            port,
            "POST",
            "/crews",
            token,
            payload=dict(name="Synthetic daily Crew", type="Civil"),
        )
        self.assertEqual(status, 201)
        route = f"/daily-calendars/Crew/{crew['id']}"
        query = "?start_date=2026-12-31&end_date=2026-12-31"
        self.assertEqual(self.request(port, "GET", route + query)[0], 401)
        status, observed = self.request(port, "GET", route + query, token)
        self.assertEqual(status, 200)
        self.assertEqual(observed["entries"][0]["state"], "Unknown")
        body = dict(
            start_date="2026-12-31",
            end_date="2026-12-31",
            state="Working",
            confirmed_by_operator=True,
            expected_revision=0,
            expected_review_token=observed["review_token"],
        )
        self.assertEqual(self.request(port, "PUT", route, payload=body)[0], 401)
        self.assertEqual(self.request(port, "PUT", route, token, payload=body)[0], 409)
        self.assertEqual(
            self.request(port, "PUT", route, token, payload=body | dict(slot="AM"))[0],
            422,
        )
        self.assertEqual(
            self.request(port, "GET", route + "/history", token), (200, [])
        )
        self.assertEqual(self.request(port, "GET", route + query, token)[1], observed)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)

    def test_day_contract_is_authenticated_and_default_writes_are_closed(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        route = "/day-draft-assignments?start_date=2026-12-31&end_date=2027-01-01"
        self.assertEqual(self.request(port, "GET", route)[0], 401)
        self.assertEqual(self.request(port, "GET", route, token), (200, []))
        body = dict(work_item_id=1, crew_id=1, local_date="2026-12-31")
        self.assertEqual(
            self.request(port, "POST", "/day-draft-assignments", token, payload=body)[
                0
            ],
            409,
        )
        self.assertEqual(
            self.request(
                port,
                "POST",
                "/day-draft-assignments",
                token,
                payload=body | dict(slot="AM"),
            )[0],
            422,
        )
        status, report = self.request(
            port,
            "GET",
            "/day-draft-assignments/legacy-compatibility?start_date=2026-12-31&end_date=2027-01-01",
            token,
        )
        self.assertEqual(status, 200)
        self.assertFalse(report["applyable"] or report["publishable"])
        self.assertEqual(report["converted_records"], 0)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.database = Path(temporary.name) / "data" / "rigarus.db"

    def launch(
        self,
        token,
        editor_test=False,
        draft_transaction_test=False,
        draft_restore_test=False,
        backup_test=False,
        c2b_instance=None,
        c2b_faults=False,
    ):
        packaged = os.environ.get("RIGARUS_SIDECAR_TEST_EXE")
        command = (
            [packaged]
            if packaged
            else [sys.executable, "-m", "rigarus_backend.sidecar"]
        )
        environment = os.environ.copy()
        extra = []
        if c2b_instance:
            environment["RIGARUS_SMOKE_DATA_ROOT"] = str(self.database.parent.parent)
            extra.extend(["--synthetic-c2b-instance", c2b_instance])
        if c2b_faults:
            extra.append("--synthetic-c2b-faults")
        if editor_test:
            environment["RIGARUS_SMOKE_DATA_ROOT"] = str(self.database.parent.parent)
            extra.append("--synthetic-day-editor")
        if backup_test:
            environment["RIGARUS_SMOKE_DATA_ROOT"] = str(self.database.parent.parent)
            extra.append("--synthetic-safe-backup")
        if draft_transaction_test:
            environment["RIGARUS_SMOKE_DATA_ROOT"] = str(self.database.parent.parent)
            extra.append("--synthetic-draft-transactions")
        if draft_restore_test:
            environment["RIGARUS_SMOKE_DATA_ROOT"] = str(self.database.parent.parent)
            extra.append("--synthetic-draft-restores")
        process = subprocess.Popen(
            [*command, "--database", str(self.database), *extra],
            env=environment,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self.addCleanup(self.cleanup_process, process)
        process.stdin.write(token + "\n")
        process.stdin.flush()
        return process

    @staticmethod
    def cleanup_process(process):
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=10)

    @staticmethod
    def read_port(process):
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            output = executor.submit(process.stdout.readline)
            try:
                line = output.result(timeout=20)
            except TimeoutError:
                process.kill()
                raise
        message = json.loads(line)
        if message["event"] != "ready":
            raise AssertionError("The sidecar did not report readiness.")
        return message["port"]

    @staticmethod
    def request(port, method, route, token=None, note=None, headers=None, payload=None):
        request_headers = dict(headers or {})
        if token is not None:
            request_headers["Authorization"] = "Bearer " + token
        body = None
        if note is not None:
            payload = {"note": note}
        if payload is not None:
            body = json.dumps(payload)
            request_headers["Content-Type"] = "application/json"
        with closing(
            http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        ) as connection:
            connection.request(method, route, body=body, headers=request_headers)
            response = connection.getresponse()
            return response.status, json.loads(response.read())

    def test_project_working_calendar_authentication_inheritance_and_restart(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        project = self.request(
            port,
            "POST",
            "/projects",
            token,
            payload={
                "job_number": "SYN-CALENDAR",
                "site_id": "0007",
                "site_name": "Synthetic calendar site",
                "work_items": [
                    {
                        "type": "Civil",
                        "required_crew_count": 1,
                        "estimated_half_days": 1,
                    },
                    {
                        "type": "Tower",
                        "required_crew_count": 1,
                        "estimated_half_days": 2,
                    },
                ],
            },
        )[1]
        crew = self.request(
            port,
            "POST",
            "/crews",
            token,
            payload={"name": "Synthetic calendar Crew", "type": "Civil"},
        )[1]
        route = f"/working-calendars/Project/{project['id']}"
        query = "?start_date=2026-12-31&end_date=2027-01-01"
        self.assertEqual(self.request(port, "GET", route + query)[0], 401)
        payload = {
            "start_date": "2026-12-31",
            "end_date": "2027-01-01",
            "slot": "FullDay",
            "state": "NotWorking",
            "expected_revision": 0,
        }
        self.assertEqual(
            self.request(port, "PUT", route, "wrong", payload=payload)[0], 401
        )
        saved = self.request(port, "PUT", route, token, payload=payload)
        self.assertEqual(saved[0], 200)
        for item in project["work_items"]:
            result = self.request(
                port,
                "GET",
                f"/working-calendars/assessment?work_item_id={item['id']}&crew_id={crew['id']}&local_date=2026-12-31&slot=AM",
                token,
            )[1]
            self.assertEqual(result["project_id"], project["id"])
            self.assertEqual(result["status"], "Blocked")
            self.assertFalse(result["publishable"])
        process.stdin.close()
        process.stdin = None
        process.wait(timeout=10)
        self.assertEqual(process.returncode, 0)
        reopened = self.launch(token)
        port = self.read_port(reopened)
        self.assertEqual(self.request(port, "GET", route + query, token), saved)
        self.assertEqual(
            len(self.request(port, "GET", route + "/history", token)[1]), 1
        )

    def test_authenticated_demo_roundtrip_across_parent_pipe_shutdown(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)

        self.assertEqual(
            self.request(port, "GET", "/health", token), (200, {"status": "ready"})
        )
        self.assertEqual(self.request(port, "GET", "/demo")[0], 401)
        self.assertEqual(
            self.request(port, "PUT", "/demo/note", "incorrect", "Forbidden")[0], 401
        )
        self.assertEqual(
            self.request(
                port, "GET", "/demo", token, headers={"Host": "outside.invalid"}
            )[0],
            401,
        )
        self.assertEqual(
            self.request(port, "GET", "/demo", token)[1]["note"],
            "Synthetic sample for M0.",
        )
        self.assertEqual(
            self.request(port, "PUT", "/demo/note", token, "Synthetic sidecar note")[0],
            200,
        )

        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        with self.assertRaises(OSError):
            self.request(port, "GET", "/health", token)

        next_token = secrets.token_hex(32)
        restarted = self.launch(next_token)
        next_port = self.read_port(restarted)
        self.assertEqual(self.request(next_port, "GET", "/demo", token)[0], 401)
        self.assertEqual(
            self.request(next_port, "GET", "/demo", next_token)[1]["note"],
            "Synthetic sidecar note",
        )
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_foreman_api_is_authenticated_and_history_survives_sidecar_restart(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        _, crew = self.request(
            port,
            "POST",
            "/crews",
            token,
            payload={"name": "Synthetic Foreman crew", "type": "Civil"},
        )
        _, person = self.request(
            port,
            "POST",
            "/employees",
            token,
            payload={
                "name": "Synthetic Foreman candidate",
                "home_crew_id": crew["id"],
                "skill_level": 1,
                "foreman_eligible": True,
            },
        )
        route = f"/crews/{crew['id']}/foreman"
        change = {"employee_id": person["id"], "expected_revision": 0}
        self.assertEqual(self.request(port, "GET", route)[0], 401)
        self.assertEqual(
            self.request(port, "PUT", route, "incorrect", payload=change)[0], 401
        )
        status, saved = self.request(port, "PUT", route, token, payload=change)
        self.assertEqual(status, 200)
        self.assertEqual(saved["employee_id"], person["id"])
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        next_port = self.read_port(restarted)
        self.assertEqual(self.request(next_port, "GET", route, token), (200, saved))
        self.assertEqual(
            self.request(next_port, "PUT", route, token, payload=change)[0], 409
        )
        status, cleared = self.request(
            next_port,
            "PUT",
            route,
            token,
            payload={"employee_id": None, "expected_revision": saved["revision"]},
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(cleared["history"]), 2)
        self.assertIsNone(cleared["employee_id"])
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_assignment_api_is_authenticated_persistent_and_not_publishable(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        _, project = self.request(
            port,
            "POST",
            "/projects",
            token,
            payload={
                "job_number": "SYN-14",
                "site_id": "0014",
                "site_name": "Synthetic assignment site",
                "work_items": [
                    {
                        "type": "Civil",
                        "required_crew_count": 1,
                        "estimated_half_days": 1,
                    }
                ],
            },
        )
        _, crew = self.request(
            port,
            "POST",
            "/crews",
            token,
            payload={"name": "Synthetic assignment crew", "type": "Civil"},
        )
        draft = {
            "work_item_id": project["work_items"][0]["id"],
            "crew_id": crew["id"],
            "local_date": "2026-12-31",
            "slot": "AM",
            "notes": "Synthetic sidecar visit",
        }
        self.assertEqual(
            self.request(port, "POST", "/draft-assignments", payload=draft)[0], 401
        )
        status, saved = self.request(
            port, "POST", "/draft-assignments", token, payload=draft
        )
        self.assertEqual(status, 201)
        self.assertFalse(saved["publishable"])
        self.assertEqual(saved["validation_status"], "Pending")
        self.assertEqual(
            self.request(port, "POST", "/draft-assignments", token, payload=draft)[0],
            409,
        )
        self.assertEqual(
            self.request(
                port,
                "POST",
                "/draft-assignments",
                token,
                payload={**draft, "slot": "PM"},
            )[0],
            201,
        )
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        next_port = self.read_port(restarted)
        route = f"/draft-assignments/{saved['id']}"
        self.assertEqual(self.request(next_port, "GET", route, token), (200, saved))
        self.assertEqual(
            len(
                self.request(
                    next_port,
                    "GET",
                    "/draft-assignments?start_date=2026-12-31&end_date=2027-01-01",
                    token,
                )[1]
            ),
            2,
        )
        status, cancelled = self.request(
            next_port,
            "POST",
            route + "/cancel",
            token,
            payload={"expected_revision": 1},
        )
        self.assertEqual(status, 200)
        self.assertEqual(cancelled["status"], "Cancelled")
        self.assertEqual(
            self.request(next_port, "POST", route + "/publish", token)[0], 404
        )
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_assignment_upgrade_from_six_migrations_preserves_existing_records(self):
        initialize_database(self.database)
        with closing(sqlite3.connect(self.database)) as connection, connection:
            remove_staffing_schema(connection)
            connection.execute("DROP TABLE DraftAssignments")
            connection.execute(
                "DELETE FROM __EFMigrationsHistory WHERE MigrationId=?",
                (DRAFT_ASSIGNMENTS,),
            )
            connection.execute(
                "UPDATE DemoProjects SET Note='Synthetic six-schema note'"
            )
            connection.execute(
                "INSERT INTO Projects VALUES (90,'SYN-OLD14','0090','Synthetic old site')"
            )
            connection.execute("INSERT INTO WorkItems VALUES (91,90,'Tower',1,3)")
            connection.execute(
                "INSERT INTO Crews VALUES (92,'Synthetic old Crew','Tower',1)"
            )
            connection.execute(
                "INSERT INTO Employees VALUES (93,'Synthetic old employee',92,2,1,1,'Unverified')"
            )
            connection.execute(
                "INSERT INTO Rigs VALUES (94,'0094','Synthetic rig','Retained synthetic rig note',92,1)"
            )
            connection.execute(
                "INSERT INTO ForemanChanges VALUES (95,92,93,'Synthetic old Crew','Synthetic old employee','2026-11-21T00:00:00+00:00')"
            )
            tables = (
                "DemoProjects",
                "Projects",
                "WorkItems",
                "Crews",
                "Employees",
                "Rigs",
                "ForemanChanges",
            )
            before = {
                table: connection.execute(f"SELECT * FROM {table}").fetchall()
                for table in tables
            }
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        self.assertEqual(
            self.request(port, "GET", "/demo", token)[1]["note"],
            "Synthetic six-schema note",
        )
        status, saved = self.request(
            port,
            "POST",
            "/draft-assignments",
            token,
            payload={
                "work_item_id": 91,
                "crew_id": 92,
                "local_date": "2026-12-31",
                "slot": "AM",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(saved["project_id"], 90)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        with closing(sqlite3.connect(self.database)) as connection:
            for table, rows in before.items():
                self.assertEqual(
                    connection.execute(f"SELECT * FROM {table}").fetchall(), rows
                )
            self.assertEqual(
                connection.execute(
                    "SELECT count(*) FROM __EFMigrationsHistory"
                ).fetchone(),
                (21,),
            )
            self.assertEqual(
                connection.execute(
                    "SELECT MigrationId FROM __EFMigrationsHistory ORDER BY MigrationId DESC LIMIT 1"
                ).fetchone(),
                ("20261127010000_AddDraftRestoreVersions",),
            )
            self.assertEqual(
                connection.execute("PRAGMA integrity_check").fetchone(), ("ok",)
            )
            self.assertEqual(
                connection.execute("PRAGMA foreign_key_check").fetchall(), []
            )

    def test_explicit_workers_authenticated_restart_and_home_crew_retention(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)

        def request(method, route, payload=None):
            status, value = self.request(port, method, route, token, payload=payload)
            self.assertIn(status, (200, 201), value)
            return value

        home = request("POST", "/crews", {"name": "Synthetic home", "type": "Civil"})
        crew = request(
            "POST", "/crews", {"name": "Synthetic borrowed Crew", "type": "Tower"}
        )
        person = request(
            "POST",
            "/employees",
            {
                "name": "Synthetic worker",
                "home_crew_id": home["id"],
                "skill_level": 1,
                "foreman_eligible": False,
            },
        )
        project = request(
            "POST",
            "/projects",
            {
                "job_number": "SYN-0022",
                "site_id": "0022",
                "site_name": "Synthetic staffing site",
                "work_items": [
                    {
                        "type": "Tower",
                        "required_crew_count": 1,
                        "estimated_half_days": 1,
                    }
                ],
            },
        )
        assignment = request(
            "POST",
            "/draft-assignments",
            {
                "work_item_id": project["work_items"][0]["id"],
                "crew_id": crew["id"],
                "local_date": "2026-12-31",
                "slot": "AM",
            },
        )
        route = f"/draft-assignments/{assignment['id']}/staffing"
        self.assertEqual(
            self.request(
                port,
                "PUT",
                route,
                "incorrect",
                payload={"employee_ids": [person["id"]], "expected_revision": 1},
            )[0],
            401,
        )
        saved = request(
            "PUT", route, {"employee_ids": [person["id"]], "expected_revision": 1}
        )
        self.assertEqual(saved["staffing"]["workers"][0]["home_crew_id"], home["id"])
        self.assertFalse(saved["publishable"])
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        process = self.launch(token)
        port = self.read_port(process)
        self.assertEqual(
            request("GET", f"/draft-assignments?employee_id={person['id']}"), [saved]
        )
        self.assertEqual(
            request("GET", f"/draft-assignments/{assignment['id']}/staffing-history")[
                0
            ]["members"][0]["employee_id"],
            person["id"],
        )
        self.assertEqual(request("GET", "/employees"), [person])
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)

    def test_availability_is_authenticated_and_survives_pipe_restart(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)

        def request(method, route, payload=None):
            status, value = self.request(port, method, route, token, payload=payload)
            self.assertIn(status, (200, 201), value)
            return value

        crew = request(
            "POST", "/crews", {"name": "Synthetic availability Crew", "type": "Civil"}
        )
        person = request(
            "POST",
            "/employees",
            {
                "name": "Synthetic availability employee",
                "home_crew_id": crew["id"],
                "skill_level": 1,
                "foreman_eligible": False,
            },
        )
        route = f"/employees/{person['id']}/availability"
        payload = {
            "start_date": "2026-12-31",
            "end_date": "2027-01-01",
            "slot": "FullDay",
            "state": "Unavailable",
            "expected_revision": 0,
        }
        self.assertEqual(
            self.request(port, "PUT", route, "incorrect", payload=payload)[0], 401
        )
        saved = request("PUT", route, payload)
        self.assertEqual(len(saved["entries"]), 4)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        process = self.launch(token)
        port = self.read_port(process)
        self.assertEqual(
            request("GET", route + "?start_date=2026-12-31&end_date=2027-01-01"), saved
        )
        self.assertEqual(
            request("GET", "/employee-availability?local_date=2026-12-31&slot=AM")[
                "employees"
            ],
            [{"employee_id": person["id"], "state": "Unavailable"}],
        )
        self.assertEqual(request("GET", route + "/history")[0]["revision"], 1)
        self.assertEqual(request("GET", "/employees"), [person])
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)

    def test_rig_api_is_authenticated_and_persists_across_sidecar_restart(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        draft = {"number": "SYN-RIG-009", "type": "Synthetic truck"}
        self.assertEqual(self.request(port, "POST", "/rigs", payload=draft)[0], 401)
        code, rig = self.request(port, "POST", "/rigs", token, payload=draft)
        self.assertEqual(code, 201)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        self.assertEqual(self.request(port, "GET", "/rigs", token), (200, [rig]))
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)

    def test_workbook_preview_is_authenticated_read_only_and_packaged(self):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        content = workbook_bytes(
            [["SYN-011", "0011", "Synthetic import yard"]],
            headers=("Job #", "Site ID", "Site Name"),
        )
        payload = {"content": base64.b64encode(content).decode("ascii")}
        digest = hashlib.sha256(self.database.read_bytes()).digest()
        self.assertEqual(
            self.request(port, "POST", "/import-preview", payload=payload)[0], 401
        )
        code, preview = self.request(
            port, "POST", "/import-preview", token, payload=payload
        )
        self.assertEqual(code, 200)
        self.assertEqual(preview["rows"][0]["status"], "Ready")
        self.assertEqual(preview["rows"][0]["source"], "'Synthetic Plan'!A2:C2")
        self.assertEqual(hashlib.sha256(self.database.read_bytes()).digest(), digest)
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)

    def test_startup_rejects_unknown_database_with_recovery_hint(self):
        self.database.parent.mkdir()
        with closing(sqlite3.connect(self.database)) as connection:
            connection.execute("CREATE TABLE Unrelated (Id INTEGER)")
        process = self.launch(secrets.token_hex(32))
        stdout, stderr = process.communicate(timeout=20)
        self.assertEqual(process.returncode, 1)
        self.assertEqual(stdout, "")
        self.assertIn("compatible version of Rigarus", stderr)
        self.assertNotIn(str(self.database), stderr)

    def test_bulk_projects_template_preview_confirm_are_authenticated_and_packaged(
        self,
    ):
        token = secrets.token_hex(32)
        process = self.launch(token)
        port = self.read_port(process)
        content = base64.b64encode(
            workbook_bytes(
                [["000045", "0002", "Packaged bulk yard"]],
                headers=("Project Number", "Site ID", "Site Name"),
            )
        ).decode("ascii")
        payload = {"kind": "xlsx", "content": content}
        for route in ("/bulk-projects/preview", "/bulk-projects/confirm"):
            self.assertEqual(self.request(port, "POST", route, payload=payload)[0], 401)
        self.assertEqual(self.request(port, "GET", "/bulk-projects/template")[0], 401)
        self.assertEqual(
            self.request(port, "GET", "/bulk-projects/template", token)[0], 200
        )
        digest = hashlib.sha256(self.database.read_bytes()).digest()
        code, checked = self.request(
            port, "POST", "/bulk-projects/preview", token, payload=payload
        )
        self.assertEqual(code, 200)
        self.assertEqual(checked["ready_count"], 1)
        self.assertEqual(hashlib.sha256(self.database.read_bytes()).digest(), digest)
        payload["preview_id"] = checked["preview_id"]
        code, result = self.request(
            port, "POST", "/bulk-projects/confirm", token, payload=payload
        )
        self.assertEqual(code, 200)
        self.assertEqual(result["created_count"], 1)
        self.assertEqual(
            self.request(
                port, "POST", "/bulk-projects/confirm", token, payload=payload
            )[0],
            409,
        )
        process.stdin.close()
        self.assertEqual(process.wait(timeout=10), 0)
        restarted = self.launch(token)
        port = self.read_port(restarted)
        projects = self.request(port, "GET", "/projects", token)[1]
        self.assertEqual(projects[0]["job_number"], "000045")
        self.assertEqual(projects[0]["site_id"], "0002")
        tsv = {
            "kind": "text",
            "content": "Project Number\tSite ID\tSite Name\r\n000046\t0003\tTSV, yard\r\n",
        }
        code, checked_tsv = self.request(
            port, "POST", "/bulk-projects/preview", token, payload=tsv
        )
        self.assertEqual(code, 200)
        self.assertEqual(checked_tsv["ready_count"], 1)
        tsv["preview_id"] = checked_tsv["preview_id"]
        code, saved_tsv = self.request(
            port, "POST", "/bulk-projects/confirm", token, payload=tsv
        )
        self.assertEqual(code, 200)
        self.assertEqual(saved_tsv["created_count"], 1)
        self.assertEqual(len(self.request(port, "GET", "/projects", token)[1]), 2)
        restarted.stdin.close()
        self.assertEqual(restarted.wait(timeout=10), 0)
