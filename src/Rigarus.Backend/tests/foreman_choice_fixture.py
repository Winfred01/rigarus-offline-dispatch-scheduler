"""Seed the exact A-appointed choice state; never native appointment evidence."""

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient  # noqa: E402

from rigarus_backend.api import create_app  # noqa: E402
from rigarus_backend.db_recovery import metadata  # noqa: E402
from rigarus_backend.safe_backup import Budget  # noqa: E402


def seed(root):
    root = Path(root).resolve(strict=True)
    if (
        root.parent != Path(tempfile.gettempdir()).resolve()
        or not re.fullmatch(r"rigarus-tauri-smoke-[0-9a-f]{32}", root.name)
        or list(root.iterdir())
    ):
        raise ValueError("New empty owned smoke root required")
    db = root / "data" / "rigarus.db"
    db.parent.mkdir()
    with TestClient(create_app(db)) as client:

        def post(path, body):
            response = client.post(path, json=body)
            response.raise_for_status()
            return response.json()

        crews = [
            post("/crews", {"name": "Synthetic Civil 02", "type": "Civil"}),
            post("/crews", {"name": "Synthetic Tower Home", "type": "Tower"}),
        ]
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
        response = client.put(
            "/crews/1/foreman",
            json={"employee_id": 1, "expected_revision": 0},
        )
        response.raise_for_status()
        state = response.json()
        assert state["revision"] == 1 and state["employee_id"] == 1
        assert len(state["history"]) == 1
        normalized = json.loads(json.dumps(state))
        for row in normalized["history"]:
            row.pop("recorded_at")
        facts = {"crews": crews, "people": people, "foreman": normalized}
    encoded = json.dumps(facts, sort_keys=True, separators=(",", ":"))
    record = {
        "setup": "official API seeded A only; not native Save evidence",
        "facts": facts,
        "business_sha256": hashlib.sha256(encoded.encode()).hexdigest(),
        "proof": metadata(db, Budget()),
    }
    (root / "choice-fixture.local.json").write_text(json.dumps(record), encoding="utf8")
    print("PASS new A-appointed synthetic choice fixture")


if __name__ == "__main__":
    seed(sys.argv[1])
