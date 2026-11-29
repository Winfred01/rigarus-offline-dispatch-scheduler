# Synthetic-only desktop downstream preview

## Review input help and bounded failure qualification

The desktop's **Field guide / Synthetic Example** distinguishes current SQLite
facts from temporary synthetic assertions. Generate the complete matching fixture
below; the short A→B→C explanation is not an executable request or a universal
profile. Review scope JSON remains unsaved. Preview reports syntax line/column,
missing nodes/edges/replacements, source parent/profile mismatch and safe server
field paths. Fix the named field, re-read stale replacement revisions and explicitly
review again. Missing dated staff/Rig evidence remains Pending/Blocked diagnostics,
not automatic attendance, approval or a reason to weaken validation.

For maintainer-only native faults, use a **new** owned smoke root and process-local
`RIGARUS_CHAIN_PREVIEW_FAULT_TEST=1` in addition to its exact `RIGARUS_SMOKE_DATA_ROOT`.
No editor/Apply/Restore flag is needed or permitted for this read-only flow.
The sidecar additionally requires `data/chain-fault.json` with exactly:

```json
{
  "format": "rigarus-chain-fault-v1",
  "synthetic_only": true,
  "profile_id": "MATCH-THE-NEW-SYNTHETIC-DATABASE-UUID",
  "case_id": "NEW-CANONICAL-UUID-FOR-THIS-CASE",
  "mode": "none"
}
```

The UUID placeholders deliberately make this example non-executable. Inspect
identity and baseline first. No HTTP fault-control endpoint exists. Without the
separate process flag the manifest is ignored; wrong root/UUID/marker refuses
fault launch. Each case UUID claims one bounded fault, persists only local phase
metadata under `data/chain-fault-state`, and subsequent identical reads are normal.
Fixed modes: none, delay3/delay15, timeout65, error500, wrong_profile/wrong_work/
wrong_review/missing/input_hash/proposal_hash/date/employee/rig/validation/oversize,
cache_expired. Mutations occur after the real read handler and response seal, so
they exercise rejection. `cache_expired` corrupts an outgoing status; it is **not**
real cache expiration evidence. Real expiry must use the actual300s retained cache.
Delay65 intentionally exceeds the unchanged Rust60s/React70s deadlines; it is a
controlled response delay, not packet loss. Unit tests substitute sleep and cannot
prove a native timeout. Keep bounded raw logs/DB/screenshots local. No SQL/schema,
permissions, system settings, network policy or unrelated recovery files change.

Preview retains its physical single-read guard across input edits until bounded
completion. Editing invalidates the old epoch immediately; old replies cannot
restore a candidate. After Loading ends, explicitly confirm corrected inputs and
Preview again. Close/Escape remains available throughout; returning focuses the
parent Preview Downstream Impact entry. This does not cancel a transaction (there
is none), reserve resources or grant Current/Apply permission.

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
