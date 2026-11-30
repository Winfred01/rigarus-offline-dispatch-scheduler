"""Explicit seeded setup, not evidence of native A/B appointment operations."""

import json
import hashlib
import re
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient  # noqa: E402

from rigarus_backend.api import create_app  # noqa: E402
from rigarus_backend.db_recovery import metadata  # noqa: E402
from rigarus_backend.safe_backup import Budget  # noqa: E402


def table_hashes(db):
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as connection:
        connection.execute("BEGIN")
        names = [
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name"
            )
        ]
        result = {}
        for name in names:
            quoted = '"' + name.replace('"', '""') + '"'
            rows = connection.execute("SELECT * FROM " + quoted).fetchall()
            encoded = [
                json.dumps(row, ensure_ascii=True, default=lambda b: b.hex())
                for row in rows
            ]
            result[name] = hashlib.sha256(
                "\n".join(sorted(encoded)).encode()
            ).hexdigest()
        return result


def seed(root):
    root = Path(root).resolve(strict=True)
    if (
        root.parent != Path(tempfile.gettempdir()).resolve()
        or not re.fullmatch(r"rigarus-tauri-smoke-[0-9a-f]{32}", root.name)
        or list(root.iterdir())
    ):
        raise ValueError("Fixture requires a new empty owned smoke root")
    db = root / "data" / "rigarus.db"
    db.parent.mkdir()
    with TestClient(create_app(db)) as client:

        def post(path, body):
            response = client.post(path, json=body)
            response.raise_for_status()
            return response.json()

        post("/crews", {"name": "Synthetic Civil 02", "type": "Civil"})
        post("/crews", {"name": "Synthetic Tower Home", "type": "Tower"})
        people = [
            post(
                "/employees",
                {
                    "name": "Synthetic Foreman " + name,
                    "home_crew_id": 2,
                    "skill_level": 1,
                    "foreman_eligible": True,
                },
            )
            for name in ("A", "B")
        ]
        for revision, employee in enumerate(people):
            response = client.put(
                "/crews/1/foreman",
                json={"employee_id": employee["id"], "expected_revision": revision},
            )
            response.raise_for_status()
        person = {
            key: value
            for key, value in people[1].items()
            if key not in {"id", "driver_status"}
        }
        response = client.put(
            "/employees/2",
            json={
                **person,
                "name": "Synthetic Foreman B renamed",
                "active": False,
                "foreman_eligible": False,
            },
        )
        response.raise_for_status()
        state = client.get("/crews/1/foreman").json()
        assert state["revision"] == 2 and state["employee_id"] == 2
        assert state["employee_active"] is False and state["employee_eligible"] is False
    proof = {
        "setup": "official API seeded A/B then invalid B; not native appointments",
        "proof": metadata(db, Budget()),
        "foreman": state,
        "table_hashes": table_hashes(db),
    }
    (root / "foreman-fixture.local.json").write_text(
        json.dumps(proof), encoding="utf-8"
    )
    print("PASS new synthetic Foreman fixture")


if __name__ == "__main__":
    seed(sys.argv[1])
