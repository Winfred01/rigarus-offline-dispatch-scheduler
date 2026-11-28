# Synthetic-only desktop downstream preview

Use a maintainer-approved isolated synthetic profile, never customer data. This
is an engineering review contract, not saved dependency/lock policy or authority
for dispatch. No Apply/Publish or test writer flags are needed for preview.

## Prepare matching data and explicit review

From the locked backend environment, the committed
`tests/test_replanning_snapshot.py:ReplanningSnapshotTests.setUp` creates coherent
synthetic A/B/C and unrelated legacy records through official stores. A maintainer
may create one **new empty** smoke root by consistent SQLite backup, as follows;
refuse existing paths, do not overwrite a profile or any pending recovery state:

```python
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
import json
import sqlite3
import sys

sys.path.insert(0, "tests")  # Run from src/Rigarus.Backend.
from test_replanning_snapshot import ReplanningSnapshotTests

root = Path("../../.local/chain-practice").resolve()
root.mkdir(parents=True, exist_ok=False)
fixture = ReplanningSnapshotTests()
fixture.setUp()
try:
    (root / "data").mkdir()
    with closing(sqlite3.connect(fixture.database)) as source:
        with closing(sqlite3.connect(root / "data/rigarus.db")) as target:
            source.backup(target)
    (root / "review.local.json").write_text(
        json.dumps(asdict(fixture.query), indent=2), encoding="utf-8"
    )
finally:
    fixture.doCleanups()
```

Check identity/integrity/FKs and a consistent all-table logical baseline. Launch
the matched native Release/sidecar using **only that child process's**
`RIGARUS_SMOKE_DATA_ROOT=root`; do not set global variables or any editor/Apply/
Restore flags. Use an isolated WebView user-data directory if needed. Keep the
fixture database/review file and raw diagnostics local, never commit/upload them.
The fixture's IDs/profile UUID are observations, not hardcoded production data.

## Native walkthrough

1. Project Management → synthetic first WorkItem Auto-Recommend → **Preview
   Downstream Impact**. Existing single **Preview Impact** remains separate.
2. Paste matching `review.local.json`. Inspect explicit nodes/parent/Crew, positive
   remaining confirmations, independent Before effort, inclusive local horizon,
   FS/calendar-day edges, lock observations, traversal/coverage and exact
   FullDay replacements/revisions. Per-date proposed people/Rig are explicit,
   never inherited from Home Crew or old positive evidence. Legacy replacements
   are forbidden. Missing locks stay Unknown. Profile mismatch is rejected.
3. Enter8 and independently confirm source Remaining Days. Preview: A ends
   December2, B December3–4, C December7–8 for this exact fixture. Inspect each
   table row, resource check, skipped date and protected legacy record. Result
   remains Pending and Freshness Not checked. Refresh source status may establish
   Current at that read, not approval/reservation.
4. Change to2: old review becomes Stale, confirmation resets. Reconfirm, choose
   Earliest Start and Preview: A November23–24, B25–26, C27–30. One-option fixtures
   cannot demonstrate different multiple-option ranking; both sorting contracts
   are still checked. Compare changes only local inspection.
5. In a separate explicit synthetic review, set B's Start Date Lock November30
   and root remaining8. Expect Blocked/no candidate, visible fixed B and preserved
   saved dates. This does not persist or override locks.
6. Use the official Store for an authorized synthetic note-only day1 source edit.
   Refresh must become Stale. An old replacement revision cannot be silently
   accepted: re-review and explicitly update its revision before recomputing.
7. Cancel/Close/Escape returns without schedule writes. Reopen creates an empty
   review, not a revived Current plan. Unavailable/expired/read-error sources
   cannot be Current. Never repeat a write or alter a journal to fix this flow.
8. Compare coherent SQL/history/receipts/actual journal paths after each preview,
   separately accounting for the deliberate official Store fault edits. Verify
   integrity/FKs, unrelated records and typed FullDay/Legacy IDs. No versions or
   Restore receipts should appear. Close normally and recheck.

This fixture contains saved Employee1 and no saved actual Rig, plus explicitly
proposed Rig1. Display missing saved evidence honestly. It is not offline
installation, a production calendar editor, full accessibility acceptance or a
customer-ready no-developer-tools practice package. See
[actual dated evidence and gaps](../../docs/acceptance/2026-11-28-issue-19-desktop.md).
