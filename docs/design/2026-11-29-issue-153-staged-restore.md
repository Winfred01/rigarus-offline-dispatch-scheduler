# Issue153 — isolated database recovery: Design Compliance Checklist and plan

## Baseline, authority and freshly read sources

Fresh main `9f77430f5316dd6b4d4d7a8473b40db82c6f2299`; public repository.
PR155 is merged/closed, with source head26e0fc4. Main CI46324886694 was still
running at inspection; prior PR194 was3/3 PASS. Issues10/34/152/153/143 re-read
live and Open;34 retains milestone8/final acceptance.153 is a new independent
slice; root README/untracked documents are preserved in a separate worktree.
The owner's current explicit153 instruction authorizes only newly created
isolated synthetic databases, including controlled replacement/fault/recovery.
It is not customer recovery, UAT, production or distribution authority.

| Source read this run | Last-changing revision | Checkout modified UTC |
| --- | --- | --- |
| AGENTS.md |880c79b|2026-11-29T23:50:59Z|
| docs/DEV-DESIGN-CHECKLIST.md |d3b9bea|2026-11-29T23:50:59Z|
| docs/00-PROJECT-PLAN.md |a34e315|2026-11-29T23:50:59Z|
| docs/09-DELIVERY-PLAYBOOK.md |5fc4122|2026-11-29T23:50:59Z|
| docs/02-ARCHITECTURE.md |35623b4|2026-11-29T23:50:59Z|
| docs/03-DATA-MODEL.md |b20bd30|2026-11-29T23:50:59Z|
| docs/05-DEMO-ACCEPTANCE.md |f57a775|2026-11-29T23:50:59Z|
| docs/07-SECURITY-BACKUP.md |f57a775|2026-11-29T23:50:59Z|
| docs/10-CLIENT-DECISIONS.md |f57a775|2026-11-29T23:50:59Z|
| docs/adr/ADR-002-sqlite-backup-restore.md |f57a775|2026-11-29T23:50:59Z|
| docs/design/2026-11-29-issue-152-safe-backup.md |05bc3d0|2026-11-29T23:50:59Z|
| docs/acceptance/2026-11-29-issue-152-safe-backup.md |26e0fc4|2026-11-29T23:50:59Z|

Relevant sections: plan00 pre-export priority/milestones; playbook09 pilot/RC and
engineering-vs-customer gates; architecture02 sidecar/local SQLite and130/20;
model03 schema21/version and typed histories;05 safe-backup/native/offline;
07 local-data protection; ADR002 Backup, Restore/startup, Compatibility/matrix;
decisions10 backup scope/Open encryption/A-B-C;152 format/coverage/bounds and
actual B01–B21. Original Proposed ADR remains historical, not production policy.

The local November24 DOCX was reopened/extracted this run. Original image77 was
actually viewed: L25/XML129–133 Data/Backup & Restore. SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`,
mtime2026-11-24T23:15:38Z. It is a browser concept: Download JSON/Reset, not a
working restore control. Reuse Data/compact controls/list/dialog style; add only
explicit synthetic qualification/preview/recovery/status. No Reset, production
toggle or claim that its browser persistence is a SQLite recovery implementation.
Raw DOCX/figure/provenance and local source inventory stay off public GitHub.

## Source audit and preserved invariants

Read current backup_format/paths/build, safe_backup/API, day_backup, draft_restore,
sidecar.py, safe_backup.rs, sidecar.rs, safe-backup UI/state and main navigation.
Reuse strict ZIP/manifest validation, verified SQLite copy, bounded logical/schema
digests, immutable source build stamp and controlled paths. No153 HTTP write API.
Schema remains21/21 ordered migrations/43 tables including sqlite_sequence.
No formal attachment or Published snapshot model exists. No data migration,
schema normalization, lineage rewriting or scheduling recalculation is permitted.
Preserve all original tables/indexes/triggers/IDs/notes/members/Rigs/history and
database-internal DraftVersions/RestoreVersions/RestoreReceipts, including nonempty
fixtures. Whole-database recovery is not an inverse Draft transaction;20/130's
transaction/receipt code and semantics remain unchanged.

## Restore Eligibility Contract v1

Keep every152 archive unchanged: `rigarus-sqlite-backup-v1`,schema21,app0.1.0,
NoneSyntheticOnly,ExcludedUnapproved,DR-complete=false,verification-only warning.
Verify alone never grants restore. No automatic promotion of old archives.

Add independent strict `rigarus-synthetic-db-eligibility-v1` evidence, created
only by a new checkpoint workflow while a known synthetic source is quiesced.
It binds lab nonce/source root UUID/source database UUID, exact archive UUID/full
SHA256, member/schema/logical proof, app/schema/build and explicit absent external
recovery/attachment inventory. It records database-only scope/production=false;
it is neither a signature nor a complete disaster-recovery certificate.
Old v1 without this independently generated evidence remains Verify-only.
Nonempty/unknown attachments, pending/unknown external recovery files or changed
evidence reject qualification. Never read any existing130D10 path; only this
task's registered new synthetic lab roots can be inspected.

A fresh bounded lab registry uses implicit `profiles/<root UUID>/data/rigarus.db`
paths, independent immutable root IDs and original DB UUIDs, a unique nonce and
synthetic-only origin. No React path/SQL input. At most4 registered roots; targets
are one-shot new fixtures, not production paths. Source/target must be distinct,
same local NTFS volume, recognized app0.1/schema21/history and allowed current
build. The reviewed plan binds target's exact current profile/schema/logical
digest as well as source archive/evidence; any change invalidates it.

## Source / target compatibility matrix

| Input / target | Result |
| --- | --- |
| Current v1 + matching new eligibility; distinct registered unused roots; exact21/current build/app0.1 | synthetic DB-only recovery allowed after explicit plan confirmation |
| Verified v1 without eligibility, including earlier152 packages | Verify continues; Restore refused |
| Unknown format/schema/migrations/build, downgrade, malformed/hash mismatch | refused before target DB mutation |
| Source/target UUID mismatch with review/registry, source equals target | refused; no implicit relabel/rebind |
| Completed cross-profile recovery | target root UUID stays B; DB UUID becomes original source A, recorded explicitly outside DB with request/source provenance |
| Restored target reused with new request | refused in this first one-shot synthetic contract; original request/status remains queryable |
| Pending/unknown external state or attachment content | refused; never clear/acknowledge it |
| Non-NTFS/network/reparse/unregistered/customer root | refused |

## Maintenance and atomic replacement / rollback protocol

1. Current native service is normally closed before an out-of-process maintenance
   mode of the matching build-stamped sidecar is launched. Check exact
   executable/resource build and owned lifecycle; no renderer-supplied executable.
2. New qualified sidecars hold a per-root OS-exclusive admission guard for their
   lifetime, before SQLite initialization. Maintenance acquires source/target
   guards in stable root-ID order. Another registered instance refuses the operation.
   Writes via current Python storage in a registered lab require that process's
   lease. Legacy/unregistered writers are not qualified participants; any open
   incompatible SQLite/file handle or failed quiescence fails closed.
3. Validate source and review before target changes. Create/fully verify/flush a
   distinct Pre-Restore Safety Backup through152's Online Backup API. Preserve it
   and the original input forever in this slice. Failure stops before activation.
4. Under maintenance, checkpoint the target through SQLite with a complete bounded
   result, close connections, and refuse nonempty/unknown WAL/SHM leftovers. Do
   not delete live WAL/SHM to force success. No sidecar remains attached to target.
5. Acquire exclusive read/write/delete Windows data handles with delete sharing
   only, rejecting new data readers/writers. After this point the DB is closed,
   clean and guarded. Copy the closed old image to an exclusive rollback file,
   flush and verify its physical SHA and complete logical proof against the safety
   backup/review. This is not a copy of an active WAL database.

Qualification is deliberately narrower than152 Verify: exact canonical current
schema-object SHA (freshly generated from the current official schema and asserted
by tests) is required in addition to migration/table identity. Altered/missing
indexes/triggers cannot become eligible merely by updating manifest hashes.
No signature/authentication claim is made by a build stamp. Normal source/target
writers require a process admission lease in the registered lab; old/legacy
processes are not eligible lab participants, and open incompatible file/SQLite
handles independently refuse exclusive activation. No production permission or
legacy business/UI behavior is changed.
6. Verify staged source on target volume; acquire its equivalent exclusive
   handle. Record actual volume/file IDs and physical hashes. Before activation,
   persist ReplacementPrepared then ActivationInProgress. Windows11 NTFS
   SetFileInformationByHandle(FileRenameInfoEx,REPLACE_IF_EXISTS|POSIX_SEMANTICS)
   atomically switches the single DB pathname while old/new handles deny data
   access. A task-created dummy-file probe already proved exclusive reads denied
   and replacement succeeds. No generic copy/replace fallback or cross-volume move.
7. Hold the new file exclusively through activation validation. Read its bytes
   through that handle into an owned verification copy and perform full SQLite
   integrity/FK/schema/profile/logical comparison. Commit only after it matches.
8. Before Committed, any failure/cancel invokes rollback: verify the independent
   old rollback image/safety proof; stage a new rollback-activation copy, flush,
   and use the same guarded atomic activation. Preserve old rollback/input/safety
   and any failed-new evidence. Verify restored old UUID/digest before RolledBack.
   Rollback failure or unknown actual file identity becomes RecoveryBlocked.
9. File identity/hash is checked, not inferred from journal phase. Guards and
   pointers block normal writable startup. A malicious administrator/local file
   tamper is not authenticated by hashes; any observed unrecognized identity is
   blocked, never overwritten by guessed recovery. No Windows security/ACL change.

This is one-file atomic activation within a durable multi-step recovery protocol,
not an atomic transaction over SQLite, attachments and external journals. Those
excluded file sets are absent prerequisites, not silently restored content.
Windows API sources: [FILE_RENAME_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info),
[rename flags](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_rename_information).

## Recovery state machine and durable protocol

Created → PreflightVerified → SafetyBackupVerified → Staged → TargetQuiesced →
ReplacementPrepared → ActivationInProgress → ActivatedPendingVerification →
Committed. Pre-commit failure: RollingBack → RolledBack, or RecoveryBlocked.
Pre-activation refusal/cancel can terminate Rejected/Cancelled only after proving
the original target unchanged. No automatic new key/replay.

An exclusive request directory retains strict immutable request/plan hash and a
versioned journal with monotonically increasing phase sequence and actual file
proofs. Atomic flushed journal snapshots precede each destructive action. Root
current pointers bind only fixed lab/job IDs, not arbitrary paths. Corrupt/missing
or unsupported evidence blocks initialization, including creation of an empty DB.
Unknown partial journal writes stay retained. Existing Draft journals are separate.

Startup with a valid task scope can reconcile the *original* request under guards:
before commit, verify actual old/new/rollback files and roll back to the recorded
old image where provable; after commit, verify the recorded activated source
before first writable open. Unknown mixtures block. Two successive reconciliations
are idempotent. Current markers retire only after full terminal verification into
retained completed records; no external pending is cleared. Source and target
roles differ; target records original B lineage and recovered A lineage explicitly.
After that first verified open, legitimate later business changes do not turn old
history into permission to roll back a Committed operation. Historic status is
distinct from fresh Verify Recovered Database (which can report Stale).

## Implementation Plan

- Python: small separate db_recovery scope/admission, Windows I/O, eligibility,
  journal/state engine and CLI modules. Reuse152 verification/capture, no migration.
  Startup gating before initialize_database; existing Draft Restore untouched.
- Rust: managed maintenance child lifecycle, fixed action/ID-only request/response
  contracts, bounded stdin/stdout and timeout, source-sidecar stop/reopen and
  cooperative cancel. No arbitrary CLI/file/API path from React. No HTTP restore.
- React: compact synthetic section within Data → Backups: eligibility checkpoint,
  verified target selection, read-only preview of source/target/lineage/proofs,
  explicit restore confirmation, original request status/reconcile/cancel/verify.
  Separate Backup Verified, Eligible, Running, Blocked, Verified, RolledBack and
  Unknown. Default-off disabled explanation; no customer restore/delete/reset.
- UI state: loading/empty/source-invalid/busy/stale/unknown/known terminal, epoch
  guards for late responses, original ID retained, Cancel before/during write has
  different semantics; contained compact Dialog, labelled keyboard/escape/narrow.
- Lab fixture definitions: fresh A/B with genuine nonempty DraftVersion and
  DraftRestoreVersion/receipt, people/Foreman/Rigs/calendars/availability/mixed
  typed IDs/notes/history; no unsupported Published rows or attachment inventions.
- Technical bounds:152 DB256MiB/logical128MiB/1M rows/ZIP+manifest budgets retained;
  roots4,job history32, input8KiB,response128KiB, operation180s, recovery90s,
  lock5s, fixed file names, checked storage headroom for safety/stage/rollback/copies.
- Constructor-only unit faults plus separately gated process-local synthetic fault
  controls for real CLI/native tests. Never alter system permissions/disks/network.
  Forced process exit is restricted to owned test worker and exact lab/request.
- Run full locked Python/frontend/Rust/.NET, packaged sidecar, formatting/build/
  NSIS/privacy/UTF8/links/Windows CI and actual owned Windows UI; no expired VM use.
  Record API/CLI/contracts/native/offline as separate evidence, not interchangeable.

## Failure Injection Matrix / acceptance plan

| Cases | Test proof planned | Initial status |
| --- | --- | --- |
|R01–R06|strict archive/eligibility/identity/version/shape/hash before target mutation|NOT RUN|
|R07–R08|safety failure, space/write/flush/stage corruption preserves old target/input|NOT RUN|
|R09|other registered instance and independent held SQLite/file handle bounded refusal|NOT RUN|
|R10|crash before/during/after atomic activation, actual-file-based rollback or block|NOT RUN|
|R11|post-activation integrity/logical failure restores old verified target|NOT RUN|
|R12|rollback write/rename/flush failure retains copies and blocks startup|NOT RUN|
|R13–R14|first/second restart at every durable intent/activation/commit/rollback phase|NOT RUN|
|R15–R17|nonempty IDs/history/receipts/types/digests and input/safety/rollback retained|NOT RUN|
|R18|new synthetic pending/unknown external states refused, never cleared;130D10 untouched|NOT RUN|
|R19|real matching Windows Release payload UI A→B/close/reopen and keyboard/error checks|NOT RUN|
|R20|qualified disconnected install/recovery, unavailable licensed VM remains blocked|BLOCKED|

Every injected failure records before/safety/input/journal/after/digest/integrity/FK
and retained files locally. A row with incomplete native subcases stays NOT RUN;
unit/CLI/Rust/frontend evidence cannot turn it into a native PASS. Changes to this
protocol require a design update before affected product code. Encryption,
retention, complete disaster recovery, real customer authorization and UAT remain Open.

## Retained-request implementation review

The UI must match the exact original request ID before any terminal status unlocks a new operation. A prior completed checkpoint cannot certify a later uncertain Restore. Clear the old in-memory job before IPC; preserve the new original UUID on failure and require original status/reconciliation. The versioned local preference binds only source-root UUID and request UUID, with no business data or paths. Maintenance cancellation uses an unbuffered owned pipe read so normal interpreter shutdown cannot deadlock on a buffered stdin reader. These are safety implementation details within the approved synthetic-only contract.

## Native review-state defect and repair plan

The 3452181 native run created an eligible checkpoint and cancelled the restore preview without DB replacement. A prepare response correctly has no operation receipt/catalogue; replacing the entire UI context discarded the previously verified checkpoint outcome and catalogue, incorrectly treating it as unresolved. Preserve the catalogue only for non-context responses; preserve an earlier terminal job only for read-only prepare and only when it exactly matches the retained original UUID. New maintenance requests must still clear the prior job before IPC. Add state regression for cancel/reopen and for a different uncertain UUID. Requalify with a new synthetic lab and matching binary; retain the failed scene.

## Measured Windows CI budget adjustment

Windows CI196 completed all870 Python tests successfully in827.279 seconds and built the frozen sidecar, then its existing15-minute backend job budget cancelled the packaged-sidecar repeats. Keep every command, test, assertion and per-operation bound unchanged; increase only the backend job timeout to20 minutes, leaving headroom for setup, bundle and repeated loopback checks. Rerun the exact new PR head. This is engineering execution budget, not relaxed recovery safety or offline acceptance.
