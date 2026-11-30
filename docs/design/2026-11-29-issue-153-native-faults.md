# #153 follow-up — native recovery fault qualification

## Design Compliance Checklist

Fresh origin/main `59d9f53d71caeae4912a92374bf42e815c5cad01`; PR156 is human
merged/closed, its head98bfc89 and Windows197 3/3 PASS are historical. Current
main Windows198 run46338728980 succeeded. Issue153 remains Open. New isolated
branch `codex/issue-153-native-faults`; preserve dirty root README/Chinese/design
documents, all previous synthetic scenes and protected130 D10. No merged PR edits.

This user's follow-up authorizes bounded new synthetic native fault tests and
minimal fixes only for reproduced defects. It reprioritizes153 qualification,
then independent86/154 and143 installation/upgrade/release qualification. It
does not authorize customer databases, production writers, merge or Release.

Sources were reopened in this checkout, not inherited as read from past chats:

| Source | Last-change revision | Relevant sections |
| --- | --- | --- |
| AGENTS |880c79b|Design-First, A/B/C, privacy/human gates|
| DEV-DESIGN-CHECKLIST |d3b9bea|source/version, requirements, implementation, actual evidence|
| plan00 |a34e315|pre-export priority and milestone gates|
| playbook09 |5fc4122|native/offline candidate, safe recovery and engineering vs UAT|
| architecture02 |c98e6df|153 maintenance; Draft130 separation; sidecar|
| model03 |b20bd30|schema21, lineage, typed FullDay/Legacy and history|
| acceptance05 |8899fa5|153 database-only evidence; independent86/154|
| security07 |c98e6df|v1 verification, synthetic eligibility, absent external recovery|
| decisions10 |c98e6df|153 engineering scope and A/B/C authorization|
| 153 design / acceptance |98bfc89|durable phases, original request, R01–R20 layer matrix|

Checkout mtime was2026-11-30T02:35:57Z; it is not a policy timestamp. Full local
identity/hash/mtime inventory retained separately. Actual local November24 DOCX
reopened, L25 text129–133 and original image77 viewed: SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
The browser Download JSON/Reset concept is not a production recovery permission.
No UI redesign planned; compare actual Data→Backups status with disk evidence.

| Requirement | Existing implementation / preserved rule | New evidence |
| --- | --- | --- |
| File occupancy |admission leases, SQLite quiescence, exclusive Image; no WAL deletion|N01 SQLite reader, N02 plain file reader during actual native submit|
| Write failure |existing bounded process-scoped Faults; safety before replacement|N03 stage-write OSError, keep input/safety/old target|
| Precommit interruption |phase journal, exact file identities, startup rollback|N04 activated worker exit86, N05 before-commit exit86|
| Committed interruption |durable outcome, no blind rollback or new request|N06 committed worker exit86|
| Cannot prove rollback |RecoveryBlocked, retain copies/key, no empty DB initialization|N07 new owned rollback working-copy corruption after worker exit; safety ZIP remains untouched|
| First/second native reopen |bootstrap before normal sidecar initialization|each scene: original coordinator GUI twice, actual target digest/phase/IDs/history and safety verification; target GUI where applicable|
| GUI matches disk |context/status and retained original UUID|separate stored outcome from verified current data; never call a contract/bootstrap probe native GUI|

## Implementation Plan

1. Reuse the existing official synthetic lab fixture, native owned-window driver,
   strict backup verifier and state machine. Freeze matching app/sidecar/NSIS
   build/commit/hash. Only new roots underneath this task evidence directory;
   assert registry, UUID, synthetic markers, exact data path and process switches.
2. Exercise actual UI checkpoint/preview/confirmation. Capture its original UUID,
   then bind the existing one-shot fault descriptor to that exact request. Read
   source/target/safety/rollback/journal snapshots before any first restart.
3. For occupied files, hold only a task-owned target reader, release normally
   after refusal, never delete sidecars or kill another process. For worker crash,
   use the already gated crash hook, not OS shutdown or licensing/security changes.
4. For N07, corrupt only the new task-created rollback working copy after a known
   worker exit, preserve original safety/input packages and record the intentional
   hash difference. Do not repair/reset the scene to turn it into PASS.
5. First and second normal native startup: record readiness, GUI state, original
   UUID and disk state. Committed preserves source snapshot; RolledBack preserves
   old target; RecoveryBlocked permits no writable initialization or clearing.
   Source database and safety/input archive hashes remain unchanged throughout.
6. Initially change no product, schema, API, journal contract, gate or business
   rule. On a stable defect, retain failing evidence, add a regression and update
   this plan BEFORE the minimal affected product fix. No speculative refactor.
7. Commit reusable synthetic test definitions/sanitized evidence only. Raw DBs,
   backups, logs, screenshots and original DOCX remain local. Run applicable
   locked restores, format/privacy/docs checks and exact-head Windows CI; full
   product regression/build when product changes. One new Draft PR refs153/34/143.

## Initial qualification state

N01–N07 and all current-build native results are NOT RUN until executed. Prior
156 probes guide coverage but are not new PASS. The complete R01–R20 matrix
continues to distinguish Python, contract, native and offline layers. Legal
disconnected installation/upgrade/OS restart remains BLOCKED; native host/network
conditions, Narrator/DPI and unexecuted subcases are stated precisely. No86/154
repair,143 release action, customer UAT or production recovery in this slice.
