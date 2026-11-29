# Safe backup: synthetic qualification only (#152)

This is database snapshot/inspection/verification, **not Restore**. Do not replace
an existing database or use customer data. Default backup creation is closed.
No production Daily/Apply/Restore/Publish flag is needed or permitted.
See the [pre-code contract](../../docs/design/2026-11-29-issue-152-safe-backup.md)
and [actual native/engineering results](../../docs/acceptance/2026-11-29-issue-152-safe-backup.md).

## Prepare a new isolated fixture

Engineering use from `src/Rigarus.Backend` with the locked test environment.
The following constructs a new synthetic fixture; it never activates a backup
or replaces a database. Pick a new unused name; do not reuse existing roots.

```python
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, "tests")
from test_safe_backup import SafeBackupTests

root = Path("../../.local/safe-backup-manual-01").absolute()
root.mkdir(exist_ok=False)
(root / "data").mkdir()
fixture = SafeBackupTests()
fixture.setUp()
try:
    with closing(sqlite3.connect(fixture.db)) as source:
        with closing(sqlite3.connect(root / "data/rigarus.db")) as target:
            source.backup(target)
    identity = fixture.profile
finally:
    fixture.doCleanups()
(root / "safe-backup-test.json").write_text(json.dumps({
    "format": 1, "synthetic_only": True, "profile_id": identity,
}), encoding="utf-8")
print(root, identity)
```

Launch only the matching qualified Tauri Release/sidecar, preferably the exact
unpacked installer payload, with a **child-process-only** environment containing
`RIGARUS_SMOKE_DATA_ROOT=<that new absolute root>`,
`RIGARUS_SAFE_BACKUP_TEST=1` and a separate
`WEBVIEW2_USER_DATA_FOLDER=<that root>/webview`. Remove inherited unrelated
`RIGARUS_*` test flags from that child environment. Never set permanent/system
variables or alter the real Windows user's WebView preferences. The backend must
confirm the exact root, schema21 and matching profile marker; no arbitrary paths
or SQL can be passed through the UI.

## Actual UI sequence

1. Wait for sidecar readiness. Skip the genuine first-run tour if present.
2. Data → Backups → Create Backup. The original operation UUID is shown before
   IPC. Wait for a known result. Success details must say Verified, show exact
   schema/build/profile, full archive SHA-256 and database member/hash/size.
3. Close details, then Acknowledge result. Inspect is **MetadataOnly**; the list
   is **Unverified** until a fresh full Verify succeeds. These are distinct.
4. Close/reopen the app with the same owned root. List, Inspect and Verify again.
5. Independently open only a verification scratch copy with SQLite read-only;
   compare schema/all table rows/IDs/history/sequences against a pinned logical
   baseline, plus integrity/FK. Never activate it as an application database.
6. On a separate copy with a new backup UUID, change the manifest UUID accordingly
   and mutate a database byte while retaining its declared hash. The original
   file stays unchanged. Actual Verify must reject the copy; no success certified.
7. Exercise cancellation, duplicate click, keyboard, narrow view and normal
   exit during verification in new synthetic roots. A cancelled/failed operation
   cannot remove an existing backup. Unknown result: check the original ID;
   never automatically issue a replacement UUID.

Jobs are bounded in-memory operations, not durable Restore requests. Closing the
app cancels work where possible; final files remain durable and re-verifiable.
An interrupted uncertain partial is excluded, never silently deleted on restart.
No backup job replays automatically. A new process may report an old job NotFound;
that does not certify its result: inspect/verify the managed final file, if present.

No attachments are implemented. Nonempty/unsafe controlled attachment content
refuses capture. External Apply/Restore recovery journals, pending and archive
files are excluded and untouched. Coverage always says disaster-recovery false.
SHA-256 is not authentication or encryption. Keep all raw packages, databases,
screenshots, logs and verification scratch files local; upload definitions and
sanitized results only. Never inspect the protected #130 D10 originals.
