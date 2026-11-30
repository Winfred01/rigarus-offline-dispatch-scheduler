# #153 follow-up — native faults and two-reopen qualification

## Scope and provenance

Engineering evidence only; refs #153, #34, #143. Not customer recovery permission,
complete DR, UAT or Release Ready. Latest main59d9f53d71caeae4912a92374bf42e815c5cad01;
PR156 remains merged/closed. New branch `codex/issue-153-native-faults`.
Design/build commit `1c56d6c026a19547e816d43f088f71d2c31b016e` preceded tests.
See [fresh Design Compliance Checklist/plan](../design/2026-11-29-issue-153-native-faults.md).
No product, schema, transaction, gate or backup-format change was necessary.

Actual testing: 2026-11-30 UTC / November29 Toronto; Windows11 Pro10.0.26200,
licensed status1, network connected. Owned WebView reported Edge158.0.4370.45.
No security, network, license or installed-system-component change. This is
native development-host evidence, **not** offline VM/install/upgrade/OS reboot.

Version0.1.0, schema21. EXE/sidecar were extracted from the new matching NSIS;
frozen sidecar build stamp equals1c56d6c026a19547e816d43f088f71d2c31b016e.

| Artifact | SHA-256 |
| --- | --- |
| NSIS x64 | `9d2ee0df7e2fd06268a6c35448861ccf5456b4c9604a29246a010215d2a11008` |
| Native EXE | `8f59ab0b546b04d9ce7a269249161e089b561669e013bfcd6cc5df10eae04417` |
| Sidecar EXE | `efd0934dd09baecaccf11f3080b8e9e1a0a70ade158bb4c7ee239ffa0b11daf8` |

Raw drivers, screenshots, logs, full proofs, databases and archives stay in new
local `.local/staged-restore-native-evidence`; none is uploaded. All7 labs use
fresh A/B UUIDs, root certificates and exact `data/rigarus.db` paths. Official
`tests/db_recovery_fixture.py::lab` supplies nonempty version/receipt/history
data. No old scene, customer profile or protected130 D10 material was accessed.
Root README/Chinese documents and other worktrees were preserved.

## Real native reproduction

1. Verify registry/build, root/database identities, schema/migrations, complete
   logical proofs, counts, integrity and FK. Start extracted Windows app/sidecar
   with process-only smoke-root/backup/recovery switches; faults only per case.
2. Observe actual Welcome and Skip; Data → Backups → Inspect synthetic recovery
   lab → Create eligible synthetic checkpoint. Keyboard-select checkpoint and B.
3. Test restore preview; inspect both lineages; Space-confirm exact disposable
   target. Click Restore **once**, retain the UI-created original request UUID.
4. For N01/N02 hold a task-owned read-only B handle before Confirm and release
   normally after refusal. For other cases bind the existing one-shot descriptor
   to that original UUID before the maintenance worker reaches its phase.
5. Capture actual initial GUI/disk state before restart. A worker exit's missing
   response remains uncertified, never a reason to change UUID or replay.
6. Close the exact owned native window normally. Reopen coordinator A twice and
   Inspect original status; independently verify disk/journal/proofs each time.
   N01–N06 additionally open actual target B twice and verify ready main UI/data.
7. N07 damages only its new rollback working copy after worker exit. Keep input
   and safety ZIPs. Two A opens show RecoveryBlocked; two B opens refuse ready
   business operation without initializing/touring a new empty database.

Real mouse/keyboard operated the owned native Tauri WebView. DOM/screenshots
observed results; no direct IPC/API Restore replaced confirmation. Existing
task-bound hooks inject worker exit86/OSError; they are not OS shutdown,
permission changes, real disk exhaustion or mid-kernel rename/power cuts.

## N01–N07 outcomes

PASS applies only to each named subcase and its actual reopen checks.

| Case | Stimulus / original request | Initial phase → A reopen1 / reopen2 | Result |
| --- | --- | --- | --- |
| N01 | SQLite read transaction; `81d6c3d9-34bc-40db-a83f-d3efdda5d9f2` | RolledBack → RolledBack / RolledBack; SQLITE_SIDECAR_HANDLE_REMAINS | PASS |
| N02 | Ordinary read-only file handle; `f871fb09-0b20-4c42-8277-7d8b09ffb096` | RolledBack → RolledBack / RolledBack; DATABASE_HANDLE_IN_USE | PASS |
| N03 | `staging-write` OSError; `8d456a93-a98d-4da3-b756-6c98bdfd82aa` | RolledBack → RolledBack / RolledBack; RECOVERY_IO_OR_VALIDATION_FAILED | PASS |
| N04 | Worker exit86 at `activated`; `3ab97bf1-3d91-4607-baa7-1172c1bc2a68` | ActivationInProgress → RolledBack / RolledBack | PASS |
| N05 | Worker exit86 at `before-commit`; `0b051b9d-7c7f-4524-ac3b-77c0d340aaaa` | ActivatedPendingVerification → RolledBack / RolledBack | PASS |
| N06 | Worker exit86 after `committed`; `c6b8bdb2-ba12-4674-9eab-0bc9e25e9bee` | Committed → Committed / Committed | PASS |
| N07 | Exit at `activated`, then damage new rollback working copy; `24750e8c-76fd-418b-8efe-c3c1a9c416a9` | ActivationInProgress → RecoveryBlocked / RecoveryBlocked; ROLLBACK_COPY_INVALID | PASS |

N01–N06 B opens1/2 passed. N07 B opens1/2 failed closed: incomplete-week error,
no ready-tour preference, no initialization. Full original recovery details are
shown in coordinator A; B's generic read error alone is not a journal-status
display or proof of disk contents. Independent disk checks establish the result.

N01–N06 terminal event totals remain6/7/5/11/12/10: second reopen appends no new
terminal restore. N07 retains the same original request and both current pointers.
Blocked startup checks append failure observations (10 then12 events after A
opens,16 after B checks), not another Restore or activation. No claim is made
that every external journal byte is unchanged.

No product defect was reproduced. N04's local driver initially expected different
error wording; actual UI correctly reported “no success certified”. Initial
harness FAIL and scene were preserved. Only the observation assertion was
corrected; checks resumed the same UUID, with no new Confirm, reset or API bypass.

## SQLite, archives and history

All7 source full logical/schema/migration proofs are unchanged. Every safety DB
member was independently opened and matched **old B** metadata, integrity and
FK, not merely row counts. Input ZIP SHA matches the immutable plan; safety ZIP
SHA matches its journal and remains unchanged across snapshots/reopens. No input,
safety archive, old recovery point or history was deleted.

N01–N05 final B equals old B. N06 final B equals A checkpoint, including original
A lineage. N07 active B still equals the new A snapshot but is **not Committed**:
rollback cannot be certified, business readiness is blocked and both pending
pointers survive. Old B remains in its independently verified safety ZIP. No
alternate restore from that verification-only ZIP was attempted.

Each final database retains8 FullDay rows,1 Legacy AM row,1 DraftVersion,
1 DraftRestoreVersion,1 DraftRestoreReceipt from the official nonempty fixture.
ID1 exists in both typed namespaces. Notes, actual employees/Rig, Cancelled
revisions and history are included in the complete logical proof. Exactly1
Checkpoint and1 original Restore job per lab; no extra Draft version/receipt.
All independent checks: integrity=ok, FK errors=0, no Draft pending. N07's whole
database pointers are intentionally retained, distinct from Draft recovery files.
No Legacy AM/PM conversion/merge or implicit lineage rebinding.

Native N06 reopen with **all** synthetic write/fault flags absent: Inspect says
recovery disabled, no operative Restore confirmation, recovered DB unchanged.
Production Daily/Apply/DraftRestore/Publish remain closed.

## R01–R20 layer matrix

Unit/Python process results were rerun in full870 tests. Existing Rust/frontend
contracts are not native input. There is no whole-database HTTP write API.
This build's native cells do not inherit PR156's historical passes. Incomplete
composites remain NOT RUN despite passing named subcases.

| Case | Unit / Python process | HTTP API | Rust contract | Frontend | Native Windows | Offline VM |
| --- | --- | --- | --- | --- | --- | --- |
| R01 eligible backup | PASS | NOT RUN | PASS | PASS | PASS (7 checkpoints) | BLOCKED |
| R02 invalid Manifest | PASS | NOT RUN | PASS (response) | NOT RUN | NOT RUN | BLOCKED |
| R03 bad SHA | PASS | NOT RUN | PASS | PASS | NOT RUN | BLOCKED |
| R04 schema incompatibility | PASS | NOT RUN | PASS | NOT RUN | NOT RUN | BLOCKED |
| R05 profile mismatch | PASS | NOT RUN | PASS | PASS | NOT RUN | BLOCKED |
| R06 truncated archive | PASS | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R07 safety backup failure | PASS | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R08 staging failure | PASS | NOT RUN | NOT RUN | NOT RUN | PASS (N03 OSError only) | BLOCKED |
| R09 file in use | NOT RUN (lease/image tests PASS; full unit reader matrix absent) | NOT RUN | NOT RUN | NOT RUN | PASS (N01/N02 actual readers) | BLOCKED |
| R10 activation interruption | PASS | NOT RUN | NOT RUN | NOT RUN | PASS (N04 after atomic activation, not kernel power cut) | BLOCKED |
| R11 activation validation failure | PASS | NOT RUN | NOT RUN | NOT RUN | NOT RUN (PR156 historical PASS) | BLOCKED |
| R12 failed rollback | PASS | NOT RUN | NOT RUN | NOT RUN | PASS (N07 invalid working copy, safety intact) | BLOCKED |
| R13 first crash reopen | NOT RUN (activation/commit cuts PASS; full matrix incomplete) | NOT RUN | NOT RUN | NOT RUN | NOT RUN (N04–N07 first opens PASS; other phases missing) | BLOCKED |
| R14 second crash reopen | NOT RUN (same incomplete matrix) | NOT RUN | NOT RUN | NOT RUN | NOT RUN (N04–N07 second opens PASS; other phases missing) | BLOCKED |
| R15 data/history restore | PASS | NOT RUN | PASS | PASS | PASS (N06, target ready twice) | BLOCKED |
| R16 typed same integer IDs | PASS | NOT RUN | NOT RUN | NOT RUN | PASS (DB after native operations; Locate not rerun) | BLOCKED |
| R17 input/safety copies | PASS | NOT RUN | PASS | PASS | PASS (all7 independently reopened) | BLOCKED |
| R18 external pending | PASS (fresh markers only) | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |
| R19 complete native fault integration | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN (N01–N07 PASS; remaining faults incomplete) | BLOCKED |
| R20 disconnected recovery | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | BLOCKED |

## Regression and open gates

PASS: uv locked bundle sync, npm ci offline, cargo1.95 locked offline fetch,
.NET locked restore; Ruff/Prettier/rustfmt/.NET whitespace; TypeScript/Vite,
Windows Release/NSIS and .NET build. Initial sandbox npm ci failed with npm's
“Exit handler never called”; authorized offline cache restore then passed. No
lockfile change. Supported Windows PowerShell5 acceptance/deadline harness PASS.

**1,115 independent tests PASS, zero added:** Python870 + frontend159 + Rust51
+ legacy .NET35. Packaged sidecar21 repeated validations PASS, counted separately.
Seven native scenarios/reopen observations are not added to unit totals.
Staged privacy, UTF8/local Markdown links and whitespace checks run before commit.
New exact-head CI is tracked on the Draft PR after push; main198 3/3 PASS is a
separate baseline. Later evidence-only commits do not change the tested binary.

No platform rejection occurred in these new cases; required formal execution
approvals were honored. No denied action was rerouted. No C-level production,
customer, system-security, merge, deployment or Release action was attempted.

NOT RUN: real disk-full/ACL/flush failures, interrupted journal write, all
rollback phases, mid-kernel power cut, close/double-click races, full recovered
navigation, Narrator/DPI/high-contrast/new narrow-window checks. Controlled
OSError/worker-exit/corruption is not proof for these. N07 remains blocked and
retained, not repaired or cleaned to manufacture success.

BLOCKED: no qualified disconnected VM; install, upgrade, WebView2 supplement
and OS reboot remain unqualified. #86/#154 real failures stay separate; #130
D10 untouched. Production recovery, complete DR, customer UAT and Release remain
unapproved. Remaining journal/rollback phase cuts stay tracked under #153.
Next independent task is #86 Project UIA, then #154 Foreman UIA, followed by
#143 installation/upgrade/release qualification; none is silently fixed here.
