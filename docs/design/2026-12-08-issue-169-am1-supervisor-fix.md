# A-M1-Supervisor-Fix — pre-code compliance and implementation

## Design Compliance Checklist

Owner's current chat instruction approves this test-driver fix and pure Mock
validation only. No new GitHub Construct grant exists. Main freshly fetched:
`1e0f6ee062657678865edc4757d5b1a7415a0b8f`. PR209–212 are merged; no open PR or
visible duplicate active task at inspection. Independent branch
`codex/issue-169-am1-supervisor-fix`; preserve root-user and frozen worktrees.
UI/figures N/A: no UI, business API, data-model or product-runtime change.

Read current sources on December 8, 2026; local ledger records SHA256, revision,
checkout modification time and actual read time (checkout time is not authority).

| Source / relevant section | Last-changing revision |
| --- | --- |
| AGENTS / human review, scope, Design-First |880c79b6 |
| DEV-DESIGN-CHECKLIST / compliance and evidence |d3b9bea7 |
|00 plan / bounded169 stages |f03594c6 |
|09 playbook / review and delivery |73f5813d |
|02 architecture / offline, recovery boundaries |c98e6df3 |
|03 data model / frozen21, employee/history compatibility |b20bd302 |
|05 acceptance / separate engineering/native/production layers |73f5813d |
|10 decisions / newer explicit scope versus historic Pending |f03594c6 |
| migration launcher / rehearse, prepare |91937de2 |
| S3 Worker / identity, policy, fixed plan, rollback |b1d2d94f |
| existing migration contracts / pure versus native tests |91937de2 |
| Construct plan + unsigned owner request / cleanup evidence gap |6cf612a2 |
| Build acceptance / source, package and HEAD binding |1623a051 |

PR211's stable/content separation and all Worker predicates remain unchanged.
PR212's Popen-to-communicate gap is confirmed from actual source, not inferred
from CI. Prior S3_IDENTITY_LOST cause remains Unknown; no historical test is rerun.

| Requirement | Authority / implementation before fix | Planned check |
| --- | --- | --- |
| All post-Popen exceptions managed | Confirmed / missing before communicate | Fake early identity/request failures |
| Exact owned process only | Confirmed / retained Popen exists | Original handle, PID/generation and no PID/name reopen for stop |
|40s transport +8s bounded cleanup | Confirmed / timeout-only cleanup | Single shared cleanup deadline, no retry/input resend |
| First failure retained | Confirmed / cleanup may replace it | Original exception plus sanitized secondary stages/types |
| Evidence truth | Confirmed / incomplete | Unknown delivery on write error, explicit collection/exit/close fields |
| One-shot Guard and strict result | Confirmed / existing | Keep exclusive Guard before verify and all old result assertions |
| Unobserved Worker internals/WAL | Confirmed / unknown | Never infer from returncode; carry NotObserved |

## Implementation Plan

1. Change only `tests/offline_lab_migration_launcher.py`, one new selected pure
   test module and this slice's design/acceptance Markdown. Reuse the reviewed
   test-only native process observer with the original Popen handle; no product
   module changes. Native adapter is replaced by Fake Native in every test.
2. Enter try/finally before Popen. Capture its returned object/handle immediately;
   include child creation query, original request factory, one communicate(input)
   and strict result validation. Record attempted versus completed operations.
3. Retain the original handle reference. Only that Popen may be stopped; refuse
   control on replaced/closed handle, PID or generation contradiction. Observe
   exit through the same handle and bounded wait. No process scan/name kill.
4. Cleanup uses one8s budget, not8s per step. On failure stop only the owned live
   Worker, collect without input (never resubmit), inspect/join launcher reader
   threads within the remaining budget. Do not close a stream underneath a live
   reader or discard a still-live/unknown process capability. Retain unresolved
   owned objects and report INCONCLUSIVE.
5. Record stream and process-handle close observations separately. Keep initial
   exception object/reason; record cleanup/persistence exceptions by stage/type
   without raw paths/handle values in report fields. Attempt exclusive evidence
   preservation even after early failure; inability to save cannot imply PASS.
6. Only a valid worker result for the original Request proves delivery. A
   communicate call/write exception alone leaves RequestSent Unknown. No second
   input, Popen, Request generation or Construct attempt is allowed.
7. Pure Fake Popen/Native/Clock/filesystem tests cover the requested25 cases,
   including time budgets, identity drift, secondary failures and existing Guard.
   Deny real Popen/SQLite before imports. No full discover/build/CI dispatch;
   commits use `[skip ci]` because normal CI includes prohibited experiments.
8. Run selected pure tests, Ruff, UTF-8/link/diff/privacy checks and read-only
  221-file hash verification. Commit/push Draft PR; update169 as engineering
   evidence, never an owner signature. No merge or downstream dispatch.

## Identity compatibility / stop boundary

Old b1d2d94 source, EXE c3aa5e51 and88-file directory5d79f57a remain immutable.
The revised launcher does **not** match that old frozen launcher identity.
Keep actual Git HEAD=embedded build stamp and all existing validators: do not
run this new launcher against the old package or cherry-pick it into the frozen
worktree. Future owner decision must choose a new exact reviewed source/build
and pinned isolated Runtime, or separately design/review a split launcher freeze
contract. The latter is not implemented here. No rebuild is authorized now.

Before any native Construct: review this fix and pure tests; approve any necessary
new matched build/freeze; then a separate real GitHub owner one-shot Construct
grant binds the final launcher/package. Actual runtime, process/reader/handle
cleanup, WAL/SHM and Worker internals remain NOT RUN/NotObserved.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
Descriptor NOT GENERATED; S3-A NOT RUN; A04 FAIL; B19/B22 BLOCKED. No Lab,
Request, Guard, SQLite, backup, DDL, Worker, Pipe, Runtime or production operation.
