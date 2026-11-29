"""Temporary synthetic proof for native contract tests; never a customer database."""

import json
import sys
from pathlib import Path
from dataclasses import asdict
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from test_replanning_snapshot import ReplanningSnapshotTests
from rigarus_backend.replanning_api import projection, sealed
from rigarus_backend.replanning_snapshot import (
    build_replanning_snapshot,
    replan_from_snapshot,
)


def main():
    fixture = ReplanningSnapshotTests()
    fixture.setUp()
    try:
        snapshot = build_replanning_snapshot(fixture.database, fixture.query)
        print(
            json.dumps(
                dict(
                    query=asdict(fixture.query),
                    response=sealed(
                        projection(
                            snapshot, replan_from_snapshot(snapshot), str(uuid4())
                        ),
                        asdict(fixture.query),
                    ),
                )
            )
        )
    finally:
        fixture.doCleanups()


if __name__ == "__main__":
    main()
