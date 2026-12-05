"""Owned synthetic fixture/ASGI wire oracle for the native Create core tests.

Not a product endpoint, recovery tool, migration or GUI Store attestation.
Raw fixture data remains only in its newly created caller-owned test directory.
"""

import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from uuid import UUID, uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from rigarus_backend.api import create_app
from rigarus_backend.day_backup import logical_digest
import test_day_editor as fixtures


def snapshot(database):
    with closing(sqlite3.connect(database)) as c:
        tables = [
            r[0]
            for r in c.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
        ]
        return dict(
            logical_sha256=logical_digest(c),
            integrity=c.execute("PRAGMA integrity_check").fetchall(),
            foreign_keys=c.execute("PRAGMA foreign_key_check").fetchall(),
            tables={
                t: hashlib.sha256(
                    json.dumps(
                        sorted(
                            c.execute(
                                'SELECT * FROM "' + t.replace('"', '""') + '"'
                            ).fetchall(),
                            key=repr,
                        ),
                        ensure_ascii=True,
                    ).encode()
                ).hexdigest()
                for t in tables
            },
            sequences=c.execute(
                "SELECT * FROM sqlite_sequence ORDER BY name"
            ).fetchall(),
            counts={
                t: c.execute(
                    'SELECT count(*) FROM "' + t.replace('"', '""') + '"'
                ).fetchone()[0]
                for t in tables
            },
        )


def main():
    action, root_text, instance = sys.argv[1:4]
    root = Path(root_text)
    assert root.is_absolute() and str(UUID(instance)) == instance
    database = root / "data/rigarus.db"
    if action == "setup":
        assert not root.exists(), "Only a newly owned root may be initialized"
        root.mkdir()
        (root / "data").mkdir()
        f = fixtures.EditorTests()
        try:
            f.setUp()
            worker = f.employee(home=f.c2.id)
            body = f.request_body(
                notes='Synthetic 中文 😀\n" exact',
                employee_ids=[worker.id],
                staffing_confirmed=True,
            )
            with (
                closing(sqlite3.connect(f.database)) as source,
                closing(sqlite3.connect(database)) as target,
            ):
                source.backup(target)
            marker = dict(
                format="rigarus-c2b-scope-v1",
                synthetic_only=True,
                profile_id=f.profile,
                fixture_id=str(uuid4()),
            )
            (root / "c2b-scope.json").write_text(json.dumps(marker), encoding="utf-8")
            (root / "fixture.json").write_text(
                json.dumps(dict(request=body, before=snapshot(database))),
                encoding="utf-8",
            )
            print(
                json.dumps(
                    dict(profile_id=f.profile, request=body, before=snapshot(database))
                )
            )
        finally:
            f.doCleanups()
        return
    fixture = json.loads((root / "fixture.json").read_text(encoding="utf-8"))
    body = fixture["request"]
    assert str(UUID(body["request_id"])) == body["request_id"]
    intent = (
        root / "c2b-full-day" / body["profile_id"] / body["request_id"] / "intent.json"
    )
    assert json.loads(intent.read_text(encoding="utf-8"))["request"] == body
    before = snapshot(database)
    client = TestClient(
        create_app(
            database,
            database_initialized=True,
            enable_day_editor_test_writes=True,
            day_create_prototype=(root, instance),
        )
    )
    headers = {"x-rigarus-c2b-instance": instance}
    if action == "post":
        result = client.post("/day-editor/submit", json=body, headers=headers)
        assert result.status_code == 200, "Create failed"
    else:
        assert action == "resolve", "No arbitrary operation"
    proof = client.post(
        "/day-editor/prototype/resolve-create", json=body, headers=headers
    )
    assert proof.status_code == 200, "Proof failed"
    after = snapshot(database)
    changed = [t for t, h in before["tables"].items() if after["tables"].get(t) != h]
    expected = {
        "DayDraftAssignments",
        "DayDraftChanges",
        "DayDraftMembers",
        "DayEditorReceipts",
        "sqlite_sequence",
    }
    assert set(changed) <= expected if action == "post" else not changed
    assert after["integrity"] == [("ok",)] and after["foreign_keys"] == []
    print(
        json.dumps(
            dict(proof=proof.json(), before=before, after=after, changed_tables=changed)
        )
    )


if __name__ == "__main__":
    main()
