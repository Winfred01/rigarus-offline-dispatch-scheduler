# #153 bounded native fault fixtures

Use only freshly generated disposable labs from
`src/Rigarus.Backend/tests/db_recovery_fixture.py::lab`, following
[existing recovery setup](staged-database-recovery.md). Never use an arbitrary
database, old uncertain scene or protected130 D10. Source and target build,
registered root UUIDs, synthetic certificates and exact data path must agree.
Reproduction evidence is in the [native follow-up report](../../docs/acceptance/2026-11-29-issue-153-native-faults.md).

## Common native flow

Use a matching Release EXE/sidecar from the same NSIS. In its child environment
only set `RIGARUS_SMOKE_DATA_ROOT`, `RIGARUS_SAFE_BACKUP_TEST=1` and
`RIGARUS_DATABASE_RECOVERY_TEST=1`. Never persist system environment switches.
Observe and Skip the actual first-run tour. Data → Backups → Inspect lab → Create
eligible synthetic checkpoint → select checkpoint/registered target → Test restore
preview → review both UUIDs → confirm scope → click Restore once.

The app creates the original UUID and saves it before dispatch. Preserve it and
the full immutable request/journal. No second Confirm/new request is permitted
to work around an uncertain response. Take consistent read-only SQLite proofs,
not live DB/WAL file copies or WAL hashes as a logical-data substitute.

## Actual file occupation (N01/N02)

Before native Confirm, a separate task-owned helper may hold only the freshly
verified target `data/rigarus.db`. N01 uses SQLite read-only URI, `BEGIN`, then
reads Projects to retain a real read transaction. N02 holds an ordinary `rb`
file handle. After refusal, close that helper normally; do not delete WAL/SHM,
change share permissions, kill unrelated processes or remove guards.

Expect RolledBack and intact old target/safety proof. Reopen coordinator twice
to Inspect the exact original status, and target twice to check real readiness.

## Existing one-shot worker faults (N03–N07)

Additionally set `RIGARUS_DATABASE_RECOVERY_FAULT_TEST=1` in that owned process.
After native dispatch exposes its UUID, exclusively create the existing strict
descriptor under the registered source root before its named phase executes:

```json
{
  "format": 1,
  "lab_id": "<exact-new-lab-uuid>",
  "source_root_id": "<exact-source-root-uuid>",
  "request_id": "<original-ui-created-uuid>",
  "phase": "activated",
  "mode": "crash"
}
```

Placeholders above are not executable defaults. The existing worker validates
all identities/build, writes a one-shot marker and either raises controlled
OSError or exits itself with86. Verify the exact marker/phase; if injection did
not bind in time, retain the scene and record NOT RUN/FAIL instead of replaying.

| Case | Phase / mode | Expected after first and second real reopen |
| --- | --- | --- |
| N03 | staging-write / raise | RolledBack, old target proof |
| N04 | activated / crash | RolledBack, old target proof |
| N05 | before-commit / crash | RolledBack, old target proof |
| N06 | committed / crash | Committed, source checkpoint proof |
| N07 | activated / crash, then damage only its new rollback working copy | RecoveryBlocked, same original UUID and both pending pointers |

For N07 first prove worker exit and exact new rollback path/ownership. Preserve
input and safety ZIPs, then alter only that disposable working copy. Record its
intentional hash difference separately. Do not repair or clean the blocked lab.
The active source-shaped DB is not a certified commit. The old target remains
available in its verified safety archive; do not invoke an alternate restore.

For every scene compare full schema/migrations/logical proofs, typed IDs, notes,
employees/Rig, histories/receipts, archive hashes, pointers and SQLite integrity/FK.
Inspect coordinator GUI status and actual target readiness separately. A
failure observation appended during blocked startup is not a new Restore job.

Finally reopen a terminal scene without **any** write/fault flags and confirm
recovery is disabled with no business-data change. These scenarios do not qualify
actual disk-full/ACL/flush failures, every interrupted journal/rollback phase,
OS power loss, offline installation or customer/production disaster recovery.
