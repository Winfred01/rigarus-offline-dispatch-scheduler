"""Fresh, task-owned A/B synthetic lab with genuine nonempty version receipts."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

import test_draft_restore as fixtures
from rigarus_backend import storage
from rigarus_backend.db_recovery import metadata
from rigarus_backend.safe_backup import Budget
from rigarus_backend.foreman_store import ForemanStore
from rigarus_backend.availability_store import AvailabilityStore
from rigarus_backend.availability import AvailabilityDraft
from rigarus_backend.day_draft_store import DayDraftStore
from rigarus_backend.day_drafts import DayDraft


def lab(parent, commit="a" * 40):
    parent = Path(parent)
    parent.mkdir(parents=True, exist_ok=False)
    lab_id = str(uuid4())
    rows = []
    roots = []
    for label in ("Source", "Target"):
        root = parent / "profiles" / str(uuid4())
        db = root / "data" / "rigarus.db"
        db.parent.mkdir(parents=True)
        # Existing official Store/API synthetic fixture; never a customer profile.
        fixture = fixtures.RestoreTests()
        fixture.setUp()
        try:
            fixture.source()
            response = fixture.rpost(fixture.rrequest())
            assert (
                response.status_code == 200
                and response.json()["outcome"] == "Committed"
            )
            employee = fixture.employee("Synthetic " + label + " operator")
            ForemanStore(fixture.database).save(fixture.c1.id, employee.id, 0)
            AvailabilityStore(fixture.database).save(
                employee.id,
                AvailabilityDraft("2026-11-23", "2026-11-27", "FullDay", "Available"),
                0,
            )
            row = DayDraftStore(fixture.database).read(1)
            row = DayDraftStore(fixture.database).save(
                DayDraft(
                    row["work_item_id"],
                    row["crew_id"],
                    row["local_date"],
                    "Synthetic " + label + " retained note",
                    (employee.id,),
                ),
                1,
                row["revision"],
            )
            rig = fixture.rig("SYN-" + label.upper(), fixture.c1.id)
            fixture.allocate(row, rig)
            legacy = fixture.visit(fixture.c2.id, "2026-12-15", "AM")
            assert legacy.id == 1
            with (
                closing(storage.connect(fixture.database, read_only=True)) as source,
                closing(sqlite3.connect(db)) as target,
            ):
                source.backup(target)
        finally:
            fixture.doCleanups()
        profile = metadata(db, Budget())["profile_id"]
        row = dict(root_id=root.name, profile_id=profile, label="Synthetic " + label)
        rows.append(row)
        roots.append(root)
        (root / "synthetic-root.json").write_text(
            json.dumps(
                dict(
                    format="rigarus-synthetic-db-root-v1",
                    lab_id=lab_id,
                    root_id=root.name,
                    original_profile_id=profile,
                    synthetic_only=True,
                    fresh_fixture=True,
                )
            ),
            encoding="utf-8",
        )
        (root / "safe-backup-test.json").write_text(
            json.dumps(dict(format=1, synthetic_only=True, profile_id=profile)),
            encoding="utf-8",
        )
    (parent / "lab.json").write_text(
        json.dumps(
            dict(
                format="rigarus-synthetic-db-lab-v1",
                lab_id=lab_id,
                build_commit=commit,
                synthetic_only=True,
                roots=rows,
            )
        ),
        encoding="utf-8",
    )
    return roots
