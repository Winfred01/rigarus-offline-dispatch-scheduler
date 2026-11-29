"""Deterministic real SQLite wire, shared by frontend/native contract tests."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from test_schedule_search import SearchTests
from rigarus_backend.schedule_search import search_schedules

if __name__ == "__main__":
    fixture = SearchTests()
    try:
        fixture.setUp()
        print(json.dumps(search_schedules(fixture.database)))
    finally:
        fixture.doCleanups()
