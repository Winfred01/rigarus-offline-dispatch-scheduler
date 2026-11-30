"""Seed only a NEW empty task-owned UIA profile; not native save evidence."""

import json
import re
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rigarus_backend.api import create_app  # noqa: E402
from rigarus_backend.db_recovery import metadata  # noqa: E402
from rigarus_backend.safe_backup import Budget  # noqa: E402


def seed(root):
    root = Path(root).resolve(strict=True)
    if (
        root.parent != Path(tempfile.gettempdir()).resolve()
        or not re.fullmatch(r"rigarus-tauri-smoke-[a-f0-9]{32}", root.name)
        or any(root.iterdir())
        or root.is_symlink()
    ):
        raise ValueError("Only a new empty owned synthetic UIA root is allowed.")
    database = root / "data" / "rigarus.db"
    with TestClient(create_app(database)) as client:
        crew = client.post(
            "/crews", json={"name": "Synthetic Probe Crew", "type": "Civil"}
        )
        assert crew.status_code == 201
        person = client.post(
            "/employees",
            json={
                "name": "Synthetic Probe Employee",
                "home_crew_id": crew.json()["id"],
                "skill_level": 1,
            },
        )
        assert person.status_code == 201
        for n in range(1, 101):
            response = client.post(
                "/projects",
                json={
                    "job_number": f"SYN-WEEK-{n:03}",
                    "site_id": f"{n:04}",
                    "site_name": f"Synthetic scale {n}",
                    "work_items": [],
                },
            )
            assert response.status_code == 201
        project = client.post(
            "/projects",
            json={
                "job_number": "SYN-14-UI",
                "site_id": "0014",
                "site_name": "Synthetic scheduling site",
                "work_items": [
                    {
                        "id": None,
                        "type": "Civil",
                        "required_crew_count": 1,
                        "estimated_half_days": 1,
                    }
                ],
            },
        )
        assert project.status_code == 201
        result = client.put(
            f"/working-calendars/Project/{project.json()['id']}",
            json={
                "start_date": "2026-12-31",
                "end_date": "2027-01-01",
                "slot": "FullDay",
                "state": "Working",
                "expected_revision": 0,
            },
        )
        assert result.status_code == 200 and result.json()["revision"] == 1
    proof = metadata(database, Budget())
    (root / "seeded-fixture.local.json").write_text(
        json.dumps({"synthetic_only": True, "proof": proof}), encoding="utf-8"
    )


if __name__ == "__main__":
    seed(sys.argv[1])
