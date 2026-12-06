# S2 bounded-output follow-up — actual qualification

**Ready for bounded S2 acceptance review**, subject to exact final HEAD CI and
human review. No migration/preparation/Verified Quiescent authority is created.
This report supplements, never rewrites, the
[human-merged196 report](2026-12-06-issue-169-s2-held-worker.md).

## Current authority and source identity

Owner [7449354430](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7449354430)
and the current S2 continuation authorize the same finite worker/owned synthetic
test slice.193 design and195 lab Runtime were human-merged.196 was human-merged
**during this resumed run**, at08:11:08UTC; the agent did not merge it. Fetched
main **73be8432e2c960bac3b929b917112da196ac6bd9** has the same tree as196 head93e5838.
Do not infer acceptance of this new fix from that merge or CI327.

New branch `codex/issue-169-s2-output-deadline`, [Draft PR197](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/197).
Pre-code plan f4028a4 (ported original f9a202f) precedes actual product
**a03cbec95759156660b10f8ea410e35711b56660** (ported24dc7d7). The earlier in-flight
branch had no new PR CI after196 closed; it is preserved, not force-rewritten.
Latest final HEAD and full CI counts/results are in PR197's live ledger.

Design checklist/implementation plan:
[resumed S2 section](../design/2026-12-06-issue-169-s2-held-worker.md#resumed-s2-bounded-output-plan-before-code).
Reread current AGENTS/checklist, plan/delivery/architecture/data/demo/decisions,
S1 authority and current code/report. No UI/figure applies: no screen, HTTP,
Tauri/bootstrap/Store/Origin or normal API change.

Native host Windows11 x64 `10.0.26200`, Python3.13.7/PyInstaller6.22.3, ordinary
interactive user context with hidden owned console children; not Session0, GUI,
VM, installer, network-disconnected or customer UAT qualification.

| Actual a03cbec matched package | Measured identity |
| --- | --- |
| EXE SHA256 | `37786bb191284792f59b436be13984ac4f40b50441a469a3ee28d8da0a61e7af` |
| Loaded sqlite3.dll SHA256 | `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea` |
| Loaded _sqlite3.pyd SHA256 | `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2` |
| SQL/C API/binding version |3.54.1 |
| SQL/C API Source ID | `2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76` |
| Pinned archive SHA256 | `f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971` |
| Original86-file catalog SHA256 | `776adc10d9c6bf945182cd45c8e2144406ff879beff97d96cb07c7004f5b6b04` |
| Lab86-file catalog SHA256 | `0855c32bd218334f4e46bc29cbcbf582d18f7d6726733f5efb91bfee2a4c05d6` |

Actual measurements occur inside each Worker. The unchanged195 tool creates a
separate copy whose sole different member is the fixed approved DLL. No host or
default DLL/Python/PATH/registry/ACL/Runtime adoption. Ordinary package retains
3.50.4; its WAL safety restriction is not waived. Patch recognition from the
[official WAL guidance](https://www.sqlite.org/wal.html) is not qualification
against every WAL/Windows fault or a production Runtime update. No floating
version search, third-party DLL or new dependency/packaging/workflow change.

## Reproduced original failure — retain FAIL

Source/build **1e616e75832e7c7aa2dd9881d0ad4bc512a5e158**, matching EXE
`e25575262de7867d1abc076e4cae7461a8cbfd88f95f8638e4bd5878d125484f`.
The fixture verifies runtime-source byte equivalence before using this frozen
original image; it does not invent a new binary build identity.

- Fresh lab `0146272e-8239-4296-9dc8-beee6dca1025`; no WebView or ordinary API.
- Read Ready, then stop stdout consumption while the same parent stays alive.
  Send one existing Inspect, not a new operation, injected timeout or fake error.
- Real PeekNamedPipe:7034 bytes awaiting consumption. Independent bounded
  `BEGIN IMMEDIATE` probe observes actual SQLITE_BUSY; a pre-reservation probe
  performs no DML and immediately rolls back if it acquires a reservation.
- After32.0608s from Inspect, worker still alive **and reservation still held**.
  Only this exact owned Popen handle is terminated (exit1). This is **FAIL**;
  an outer supervisor result cannot convert it to success.
- Complete source digest/schema/table/sequence/integrity/FK unchanged. Original
  Request/registration/start/actual exit retained; first/second audit reopens
  preserve identity and do not Capture/Restore/replay. Raw unconsumed output
  retained; no complete final success was received.

This extends M15 beyond196's **responsive-consumer** deadline PASS. Earlier18
results remain historical; they never exercised this previously NOT RUN condition.

## Minimal implementation and trust boundary

Only `offline_lab.py` changes at runtime. `LabOutput` owns one queue (capacity1,
frame<=65536bytes) and one temporary output thread. Main still owns all SQLite
connections, Session/Lease/reservation, checks and request handling. Sending
checks parent/cancel/live Session on the **main** thread under its original30s
deadline. There is no lock around SQLite plus a blocking output syscall.

The output thread uses synchronous WriteFile. Its exact native thread handle is
retained and checked against current PID/native thread ID; only that handle may
be passed to
[CancelSynchronousIo](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelsynchronousio).
The required THREAD_TERMINATE **access right is not a TerminateThread call**.
No unknown thread/process, privilege, host policy or executable endpoint exists.
Microsoft documents that cancellation does not wait and may race with normal
completion: the code separately observes its ticket/thread completion. Real
source pipe tests observe cancellation ERROR_OPERATION_ABORTED995. A closed pipe
observed232 locally, rather than the test's initial assumed109: both are failures;
no error code is whitelisted as successful delivery. Initial test5 PASS/1 FAIL
and corrected6 PASS are separate evidence; the initial assumption is not hidden.

Timeout/cancel/output failure poisons this sender. No new frame/retry is admitted;
unknown or partly written data is not promoted to success. Outer contexts revoke
Held and release resources even if a consumer remains alive but unreadable.
The input reader and output thread have bounded joins. If output cleanup cannot
be observed, exit2 overrides a clean exit. A <=1s non-authoritative error/Close
flush after resources release stays within the existing8s launcher exit budget;
it **does not extend the30s maintenance authority**.

Frames include observation time, live evidence deadline and output thread ID.
The dedicated launcher rejects stale/dead-worker Held frames. This is an internal
observation contract, never a transferable JSON permit or migration instruction.
Fixed operations remain Inspect/CaptureSafetyPoint/Verify/Cancel/Close; no new
SQL/path/HTTP/DDL/process/delete/Restore operation or business schema.

Touched tests: existing dedicated launcher, held-test output capture, new six-case
`test_offline_lab_output.py` and new fixed `offline_lab_output_case.py`. No public
C0/C1/backup-v1, C0 lock interface, production API/IPC/bootstrap, business Store,
schema/registry, dependency, CI or packaging configuration changed.

## Exact new-main package results

| Scenario | Actual result |
| --- | --- |
| Live parent, no output reads; natural deadline | PASS, exit2 after30.1753s including cleanup, no forced termination |
| Same real backpressure, then Cancel | PASS, exit2 after0.3839s; original deadline unchanged |
| Original16-case held/writer/WAL/fault/reopen/path matrix |16/16 PASS on the new image, not inherited |
| Owned Launcher crash / real Worker exit / two reopens | PASS, exact Launcher exit1 -> Worker exit2; original missing exit record remains missing |
| Ordinary-user new-owned junction rejection | PASS, target unchanged, no ACL/policy modification |
| Current source on exact pinned DLL |107 PASS in46.787s (84 existing +17 held +6 new IO) |
| Actual matching lab SidecarTests |24 repeated regressions PASS in46.804s |
| Updated six source IO tests |6/6 PASS in0.493s; cancellation control observes actual pending kernel bytes, not thread activation alone |

Thus **20 distinct packaged Windows Worker/Core scenarios PASS**, separately from
107 source tests and24 packaged repeats. No current-head full-suite test count is
inherited; final full CI is recorded in PR197. The earlier24dc intermediate image
also passed its own controls; those repeats are not additional unique cases.

### Two output-control fixtures

| Identity/result | Deadline fixture | Cancel fixture |
| --- | --- | --- |
| Lab | `0b06f15d-36c2-442d-afa9-0e06a7bbbaa2` | `f01a11fe-4d5e-498e-a729-f78a75d5ef58` |
| Profile | `0b09bb7a-3150-4a2d-b0ee-bb1c0551b8a1` | `68ca3ad4-ab16-4ca3-bec6-72e7f72e20c3` |
| Original Request | `5ba79ff7-323c-4064-afbd-f08a2cfe7fa5` | `414965bf-8b82-4e84-b0cf-165ee51fc234` |
| Before/after full digest | `59e2ba864352c93088e0d71f3c69424a6bcffdd56a6f31e704e54f7f97fbc309` | `e613ff9b0d841a4d57a1d93360f707ee39f0ad5b65aa31bed25b8c5bd00a492f` |
| Outcome | Abandoned, actual exit2; no complete output delivered | Abandoned, actual exit2; no complete output delivered |

Both: schema21/history identity and physical file/profile preserved, all43 tables
including sqlite_sequence checked, integrity=ok/FK0. Original Request remains
across both new audit-only Sessions; no Capture/Restore/retry/ID rotation or
Pending/Journal/WAL/SHM deletion. No attempt is made to turn absence of a final
frame into successful completion. Normal held captures still preserve nonempty
FullDay and Legacy staffing/history, IDs/notes and Employee sequence1010; their
complete target/source digests match independently while the original Session
is held. Source reader opens1/closes1, keeper separately accounted. Supported
writer PROFILE_IN_USE and raw writer SQLITE_BUSY5 remain actual observations;
WAL read succeeds and committed uncheckpointed data is included.

## Current M01–M18 matrix

Each PASS is restricted to the registered fresh-lab scope; evidence layers are
explicit. These are18 compound cases, not the20 independent native scenarios.

| Case | Status | Current evidence |
| --- | --- | --- |
| M01 | PASS | Native exclusive fresh constructor/profile/build/physical baseline |
| M02 | PASS | Native existing/copied root refusal before adoption; no raw old profile reuse |
| M03 | PASS | Native mismatch/replacement/junction and five held path-rename denials; source schema/history/dependency negatives |
| M04 | PASS | Same actual entered C1 Session, Lease and SQLite reservation through checks/backup/Verify |
| M05 | PASS | Real supported connector refusal PROFILE_IN_USE |
| M06 | PASS | Fixed owned raw SQLite UPDATE rejected with SQLITE_BUSY5 |
| M07 | PASS | Actual WAL reader plus blocked writers, counted/closed source reader |
| M08 | PASS | Committed uncheckpointed WAL snapshot fully included, complete logical digest |
| M09 | PASS | No public/nested capture or Lease release/reacquire; real identity/thread/deadline checks |
| M10 | PASS | Unknown pending/identity/file refusal and source C0/C1 negative regressions; no all-client census claim |
| M11 | PASS | New-image backup/Verify failures, explicit Sync/Readback injections, cancel and source budget tests; physical hardware faults NOT RUN |
| M12 | PASS | Actual normal close/owned exit and first read-only reopen, original identity |
| M13 | PASS | Actual owned Worker/Launcher interruptions; evidence remains; no false ClosedObserved |
| M14 | PASS | Second native reopen stays audit-only, same request and complete digest |
| M15 | PASS | New-image resource loss/natural expiry plus real unread-output deadline and cancellation; no extended maintenance budget |
| M16 | PASS | Full schema/history/table/sequence/source digest invariance, integrity ok/FK0 |
| M17 | PASS | Current107 source/24 actual lab packed regressions; exact full CI separate in PR ledger |
| M18 | PASS | New-image loaded3.54.1/DLL/PYD/EXE/Source ID and fixed archive identity; lab-only WAL patch scope |

**18 PASS /0 FAIL /0 NOT RUN /0 BLOCKED** for this bounded matrix. Separate
unsupported/NOT RUN gates below remain unchanged; original FAIL is not rewritten.

## Evidence, environment incident and remaining gates

Original FAIL/raw profiles/images remain in the earlier S2 worktree's ignored
evidence. New exact-main evidence is local `.local/output-deadline.txt`,
`output-cancel.txt`, `native-matrix.txt`, `native-parent.txt`, `native-junction.txt`,
`source-regression.txt`, `packaged.txt`, `output-unit-final.txt` and owned
`.local/evidence/s2-native/`. Record/code/hash/read-UTC ledger and raw full paths
remain local; no raw DB, backup, DLL, source log or screenshot is committed.

Resume initially observed C: full (1byte) and a failed write truncating only the
agent's tracked plan file. It was restored exactly from Git before editing. Only
the known18-file PyInstaller build cache (26110829bytes) was copied to a new owned
D: evidence directory, **every SHA/length verified before completing relocation**.
No DB, Profile, backup, old image or unknown files moved/deleted. Free space later
measured1424371712bytes, far exceeding that cache size; background variation's
cause is unconfirmed. No host/security/Runtime/ACL change or unsafe cleanup.
New build capacity was checked before proceeding. Native MXC sandbox-launcher
unavailability was not bypassed by host changes: ordinary operations ran only in
the platform-approved execution context. No automatic-approval rejection occurred.

Ruff/format, UTF-8/local links, diff and staged privacy checks are recorded in the
PR ledger, along with exact final CI counts and package/locked restore/NSIS build.
No unrelated GUI, install, benchmark or original HRESULT probe was rerun.
CI297 timeout/309 cancellation cause remains unknown, not fixed by green CI.

The reproduced output-bound P1 is corrected in the exercised scope; no database
damage occurred. Broader existing public metadata-only path protection remains
an independent review condition, not requalified by these private S2 handles.
Uncontrolled/old clients, used WebView Stores/Origins, arbitrary raw-file access,
OS/hardware failure and hard real-time guarantees remain outside this positive
lab claim. If IO cancellation/cleanup cannot be proved, remain Blocked/Abandoned.

**migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.**
A04 remains FAIL; B19/B22 GUI BLOCKED; full C2-B/used-profile maintenance/S3/PR A/
175/ZIP unapproved.153 R13/R14/R19 NOT RUN; offline install/upgrade/reboot BLOCKED.
No customer/D10, unknown cleanup/replay, host change, merge, Issue closure or
Release. S3 still needs independently approved schema/backup versions, FK/rebuild
protocol, old-client compatibility and rollback/interruption qualification; PR A
needs its separate Employee aggregate/receipt/skills implementation authorization.
