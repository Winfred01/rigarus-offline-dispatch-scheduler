# C2-B B08/B09/B11 bounded fault qualification and PR A dependencies

## Authority, baseline and evidence boundary

[Owner7444686344](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7444686344)
authorizes only this bounded synthetic fault slice and documentation-level PR A
classification. Main `d109488d170c88e2e943f7cc0eccc39eee26035f` contains
human-merged188/189. Main CI299 was rechecked3/3 SUCCESS. Prior core6/6 and
18 PASS/4 NOT RUN/2 BLOCKED remain historical at their exact package identities.
Do not reinterpret them as this build's native qualification.

[Design-first plan](../design/2026-12-05-issue-169-c2b-faults.md) commit2eb6db3
preceded a17885a fault entry points. Manual qualifier7e7721c; repeated-proof
correction ebf8e7b. Separate branch and Draft PR190; root worktree edits, raw
failures and earlier binaries retained. No UI layout, production startup path,
submit/hash/receipt semantics, Schema, C0 or153 protocol change.

**Ready for bounded acceptance review.** Corrected matching Windows native
fault group7/7 PASS; current B01–B24 snapshot22 PASS/0 FAIL/0 NOT RUN/2 BLOCKED
by the evidence layers below. This is not full C2-B/Store/migration qualification.
GUI B19/B22 remains BLOCKED; installation/UAT/production qualification is separate.
Committed means an unconfirmed Draft was durably recorded, not approved dispatch
or Published. Validation Pending and Apply/Publish false are preserved.

## Actual pre-correction evidence retained

- First source fixture run: real socket-after-commit abort and short-client
  network timeout passed. Busy observer mistakenly reused a5s helper against the
  unchanged SQLite5s timeout; test connections were not explicitly closed; source
  venv launcher PID differed from actual base-Python server.8 corrected source
  contracts subsequently PASS. First failed log remains; not a product PASS.
- Actual matching CI300/a17885a repeat-Busy probe:
  batch94c9274e-6abd-46f4-81ae-bcf81509d437, real SQLITE_BUSY5. First read failure
  produced Blocked/Committed, second Unknown/null. Actual submit arrivals1,
  original files and post-Create complete logical digest unchanged; read-only
  recovery restored Committed. **FAIL retained**, not attributed to CI297.
- Root cause: Coordinator::unknown protected only a current TerminalConfirmed
  state; its next error while already Blocked overwrote the prior server result.
  ebf8e7b preserves a confirmed outcome through repeated errors, keeps native
  Blocked, and retains historical cached outcome without promoting reopened
  Unknown to current confirmation. No request, receipt, terminal file or SQL
  transaction is rewritten. Rust73 includes the exact regression; corrected native consecutive-Busy proves
  both failures remain Blocked/Committed with originals unchanged.
- Existing CI297 Project mock-harness3s timeout remains UNCONFIRMED and independent.
  No change to its scripts/budget/assertions, no rerun or automatic root-cause
  attribution. Main CI299 and later successful runs cannot erase it.

## Actual Windows native evidence

One corrected-build qualification batch, seven fresh independent profiles;
**7/7 PASS**.21 native invocations (18x0,2 intentional77,1 expected refusal2);
21 matched sidecars (20x0,1 intentional79). All retained process handles signalled
exit; owned residual processes0. No process-name kill or unknown process access.
The B11 checkpoint server PID equals the retained sidecar PID; exact image path
and handle verified before exit. Source venv control uses independently verified
direct-parent lineage when its launcher differs.

| Identity | Actual value |
| --- | --- |
| Baseline main |`d109488d170c88e2e943f7cc0eccc39eee26035f` |
| Runtime source |`ebf8e7b1812249f5ace01192208190bf36e131b3` |
| CI301 test-merge/build |`125e3c6af5ec22a87ae2e1f194b3237cf1f5028b` |
| Native qualifier source |`0006ecaddf360a8a8ad1f7dc2425e5a2072284ba`, test-only difference from runtime |
| Qualifier file SHA-256 |`3469878e5ed99723023be0908f39da100b32c67ece8892c204e3bfbc7154b7c5` |
| Actions artifact |15952633347 |
| Artifact ZIP SHA-256 |`2d4a4aeecd2af092c438e070a2b51c5d0a5f08f1878999caa1443dd2168ae7fc` |
| NSIS SHA-256 |`97810b22020b471cb3fed5b94e1b39dbf941e2098bd998001e965cb6b7993575` |
| EXE SHA-256 |`338155fa188a17eb16f2ba482ece278d5e2442bd4ddbbee2f7810635f6fe0a84` |
| Sidecar SHA-256 |`3654258a96a162f1a199942ecfc1b52f096dbecfe4abd54f026c78f462beb7f2` |
| Application version |0.1.0 |
| EXE / NSIS Authenticode |NotSigned /NotSigned |
| Host |Windows kernel26200.9974,25H2,x64; current test token elevated=false |

All PE digests independently calculated; no installer was executed. ZIP digest checked against Actions metadata; NSIS checked
against build.json; sidecar embedded build matches build.json. Merge parents
independently fetched (baseline main plus runtime source), source-tree diff empty.
Only existing7-Zip extracted app/sidecar, never the bundled WebView installer.
No WebView created or Store opened, no deliberate network disconnection or
installation/upgrade/OS restart. All operations used authenticated loopback.

Local raw index: `eb263163-44c4-4909-b78a-e90c33433119`, with complete requests,
Profile/session/generation, file hashes, exact receipt ResultJson/PayloadSha,
per-process events/stderr, snapshot/table/sequence records and junction creation.
Synthetic UUIDs below are not device identities. Raw paths/logs/databases/binaries
and junction contents remain local only. Earlier failing batch/binaries untouched.

| Scenario | Profile ID | Original Request ID |
| --- | --- | --- |
| B08 |`1c43bb50-a142-4967-825a-facddab184b1`|`94a76f5d-5546-43af-bfc5-9f3c96b66331`|
| B09-timeout |`5b4365be-208e-445b-a260-88b3f4860982`|`30a878a5-e2a2-4ebb-85c6-70a39254767e`|
| B09-unknown |`5f63a2ff-d198-48d4-96d9-f49d6495ae32`|`86672971-7de0-4f11-87ba-be0535b48dda`|
| B09-WAL |`c0492bac-742e-4f97-9022-9de6eb298c5f`|`4e692dcc-679b-4aab-955d-b4a1fafb3950`|
| B09-DELETE |`9f45cef6-cb26-4205-8eb8-6b82765e9f79`|`e486647a-ae1b-47fc-beb4-114d58154d9f`|
| B11 |`9553ae5a-d08b-49e5-8c5b-cff17c1cefff`|`229774b5-511d-4398-8717-72b07cc6c176`|
| B18 |`9733a500-8726-4fd6-8989-8e3eeca8fe13`|`8cff493d-8760-43f9-a06b-c64c85f6325e`|

### B08 — real post-commit socket loss: PASS

The existing submit executes once. Before forwarding the first HTTP response-start,
an independent SQLite read transaction sees the exact immutable Committed receipt,
matching payload SHA and typed result; event is synced/read back. The actual owned
h11 transport is aborted.0 response headers/body forwarded. Native send fails
after44ms with hyper IncompleteMessage, not a fabricated Timeout or post-response
process exit. Native diagnostic records Unknown with intent+attempt present and
terminal absent, then the normal read-only proof confirms Committed and terminalizes.

Actual submit arrivals by sidecar lifetime: **1,0,0**. First/second native reopen
revalidate the same original ID read-only; no replay/replacement ID/file cleanup.
No row-similarity inference.

### B09 — Timeout, Busy and recovery: PASS

| Subcase | Actual observation | Native result / recovery |
| --- | --- | --- |
| Verified commit then proof timeout |Real read transaction paused immediately before receipt lookup, no response; unchanged native HTTP deadline expires at60,000ms |Blocked/server Committed; original terminal unchanged; release and exact resolve succeeds; both reopens POST0 |
| Durable unsent intent then proof timeout |Actual60,002ms timeout; read transaction entered, no receipt; initial native intentional exit77 retained original |Unknown before/after release and first/second reopen; POST0 throughout; no attempt/terminal/new ID |
| WAL writer positive control |Another owned connection holds BEGIN IMMEDIATE; reader actually succeeds |Committed, no SQLITE_BUSY event; not called a lock-failure test |
| DELETE journal exclusive lock |Two actual SQLITE_BUSY5 errors at prototype_scope/schema-source read, native proof unavailable |Both Blocked/Committed after correction; original files unchanged; lock release permits exact resolution; both reopens POST0 |

Busy errors are observed, not inferred: sqlite_errorname=SQLITE_BUSY, code5.
Scope durations7,433ms and7,421ms include the whole source-check path; SQLite
connection timeout remains configured5s and native HTTP60s. No claim that the
entire handler lasts exactly5s or that latency itself proves Busy. The reason for
additional path time was not isolated. Timeout qualification is real HTTP wait
at a controlled point **inside an actual read transaction**, not a CPU-expensive
SQL statement, simulated exception or modified native timeout. The fault wait's
75s fail-safe and the observer75s budget do not extend the client's60s deadline.

Each committed case has submit arrivals **1,0,0**; no-receipt case **0,0,0**.
Fault completion only releases the test checkpoint; it does not clear requests
or compensate business changes.

### B11 — packaged sidecar interrupted inside transaction: PASS

Actual checkpoint after existing apply_request mutates Draft/history/members:
connection.in_transaction=true, total_changes3, matching receipt absent,
wire_submit_posts=observed_submit_posts=1. A separate concurrent WAL snapshot
still equals the pre-Create database. The exact retained Windows sidecar handle/
image is verified and terminated79 while the bounded20s checkpoint is active.

Native observes real connection reset10054 on Submit, then connection refused10061
on read-only proof; request stays Unknown, intent/attempt remain, no terminal.
Physical database after normal SQLite reopen/journal recovery equals the entire
before-snapshot: integrity=ok/FK0, all rows/history/receipts/sequences unchanged.
**Database transaction RolledBack; protocol outcome Unknown because no authoritative
receipt.** This is not automatic Rejected or permission to resubmit.

Both native reopens query the original only, observe no receipt/Unknown with
POST0; total lifetime counters **1,0,0**. No manual WAL/SHM deletion, database
replacement, Cancel, Restore, compensating rollback or new request was used.

### B18 — ordinary-permission junction: PASS

Current token verified non-elevated. New owned profile first persists one intent;
normal reopen is a positive control and successfully loads that exact Unknown
request. With all owned handles closed, only that task-owned intent directory is
renamed to another fresh owned target; its immutable contents are preserved.
Default-policy PowerShell New-Item Junction returns0, real reparse attribute
0x400 observed. Native then refuses before ready with exit2; sidecar exits0.
Exact original intent SHA unchanged:
`ef7d5851f9709af3458da43933bb123030693f28e1c70b652fbcf46a41d4532d`.
Database snapshot unchanged, no submit, no cleanup. No existing user directory,
privilege/elevation, execution-policy/ACL/security change or fallback tool used.

## SQLite and file preservation

Committed B08/B09-known/WAL/DELETE each intentionally adds exactly one
DayDraftAssignments, DayDraftChanges, DayDraftMembers and DayEditorReceipts row
plus expected sqlite_sequence changes. Every unrelated table hash unchanged.
Unknown-timeout/B11/B18 are fully unchanged. Every final snapshot integrity=ok,
FK violations0. Full schema/migration/profile/typed legacy/history rows and
sequence high-water marks are included. Reopens leave snapshots and original
intent/attempt/terminal bytes unchanged.

| Scenario | Before logical SHA-256 | After logical SHA-256 |
| --- | --- | --- |
| B08 |`d42c68164909e7e5376a458b0622f2b5bfdf20e3da8fe64290ecbbf718d2db7c`|`2d6218dbdeb42d09f29a7e0ffd1f70af8b351f9548fb1c06173d43541177892b`|
| B09-timeout |`80e3686b2a18ff3305b2ac92d90cfab29c151c3bf112c7fa1a3062f1eff9d297`|`364df6d260e4305480115cbbf6cc6c207213dc76aca84e31bedd70c76d4d8ce9`|
| B09-unknown |`f82ada1cc9edbb2589de85fdd8cd736ad61fbdad61715a92f53c06ffd11835e2`|same|
| B09-WAL |`c3a6e06b76b2b40520f1a6f489757359a06ef10d63632b01640c2360e128b21d`|`4610e1721d16cbf2fb422f1b424ac443eb2e91653ef7b6a13c6eedd44d9524b6`|
| B09-DELETE |`4f44e68af180c8d4c1f983783b89e7fee0034d386a97c0def2850817fa26b5ef`|`417696a9c1e7a2f40080ffa78a9b887188ac8f239d115bcf2d0bd33c0b336099`|
| B11 |`e6fe8276345fd7c74de5e461afb1d9c2d4af5841a04baf2050cc967b82b015c3`|same|
| B18 |`c21ffb3f7022af21093a657f7a38cebafc8083ea767dda2d90676a5e6b780e8b`|same|

## B01–B24 current layered matrix

**22 PASS /0 FAIL /0 NOT RUN /2 BLOCKED.** These are scoped evidence judgments,
not22 native GUI passes. Previous18-case evidence is preserved at its original
revision; current standard regressions re-exercise its contracts without
relabeling the old native binaries as current. New fault cases below use only
the corrected CI301 package; original pre-fix B09 FAIL remains separately above.

| Case | Status | Evidence / limit |
| --- | --- | --- |
| B01 |PASS|Current Rust durable-before-claim contracts; actual fault cases require existing synced intent before the observed Submit |
| B02 |PASS|Current Rust sync/readback/error contracts; no new physical disk-exhaustion qualification claimed |
| B03 |PASS|Current Rust/Python same-ID contract; new fault reopens prove actual POST0 |
| B04 |PASS|Current strict ID/body/file checks; unchanged original-file hashes |
| B05 |PASS|Current Rust claim-first/freeze settlement; earlier native evidence retained |
| B06 |PASS|Current Rust freeze-before-claim/during attempt; no new GUI experiment |
| B07 |PASS|Current Rust held-slot barrier contract; no all-writer freeze claim |
| B08 |PASS|This build's actual post-commit socket abort, native error, receipt and two reopens |
| B09 |PASS|This build's two real60s timeouts, actual Busy twice, WAL positive control and same-ID recovery |
| B10 |PASS|Current Rust interruption/reopen contracts; current unknown/B18 native exit77; earlier post-response crash remains its own build evidence |
| B11 |PASS|This packaged sidecar's actual open business transaction and handle-verified exit79; full physical rollback, protocol Unknown |
| B12 |PASS|Current real first/second native reopens; original IDs/files; observed POST0 |
| B13 |PASS|Current Profile/session/generation/build/path regression; exact package identities |
| B14 |PASS|Current Create-only/unsupported-op contracts; no other writer coordination |
| B15 |PASS|Current full backend/frontend/Rust/.NET defaults and legacy regressions; ordinary GUI not rerun |
| B16 |PASS|Current C0/C1 and all native flags remain false; backup not migration authority |
| B17 |PASS|Current terminal persistence/revalidation contracts; real repeated Busy preserves known server commit/native Blocked |
| B18 |PASS|Current Rust corrupt/strict JSON plus actual ordinary-token reparse refusal with valid-intent positive control |
| B19 |BLOCKED|Trusted physical Store/Origin/renderer-close and late-response GUI coverage unavailable |
| B20 |PASS|Current Python/Rust canonical hash/Unicode/null/default regression; exact live receipt proof |
| B21 |PASS|Current actual receipt-after-edit API regression; no current-row rewrite |
| B22 |BLOCKED|Physical WebView Store/Origin attestation unavailable; no positive substitute |
| B23 |PASS|Current lock/race contracts; native bounded network waits and process exits; no budget change |
| B24 |PASS|Current schema21/backup-v1/C0/C1/legacy/default gates regressions; no schema/interface changes |

## Engineering checks

[CI301 product](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47567776797)
**3/3 SUCCESS**: Python955, React181, Rust73, .NET35 = **1,244 unique tests PASS**,
**9 new** (8 source/packaged-selectable fault tests +1 Rust state-retention test).
Packaged32 are repeats (24 existing+8 fault), not extra unique tests.
Earlier source6/8-test reruns and native invocations are not added to this total.
The new manual qualifier is not unittest-discovered. Exact-head CI after the
acceptance-only push is recorded separately in PR190; do not inherit CI301 PASS
as that later commit's result.

Locked restores, Ruff/Prettier/rustfmt, frontend/Windows Release+NSIS, .NET and
staged privacy are executed by the existing CI. Local Ruff/source contracts/
rustfmt/UTF-8/link/diff/privacy checks are recorded at commit. No local Rust/MSVC,
Runtime or host component installation. CI297 remains unclassified despite main
CI299/product CI300/301 success; no timing assertion or budget changed.

## PR A dependency classification — documentation only

#168 stage one is already owner Accepted with conditions; do not request it
again. D1–D5 directions approved, D6 conditional; the older PR180 approval-sheet
PENDING labels record its design-time inspection. C0/C1 merges and bounded C2-B
do not authorize actual PR A implementation.

| Class | Required work / current boundary | What this fault slice does not grant |
| --- | --- | --- |
| A — before model migration | Reviewed nullable rebuild of Employees, AssignmentStaffingMembers, DayDraftMembers; exact PK/FK/index/trigger/sequence inventory including WeekendConsentRoster and WeekendConsentSavedContext; preserve positive old snapshots and history JSON | No three-table DDL, fake Crew/0 or rewrite of old members/history |
| A — before model migration | Independently registered future Schema/backup compatibility; retain exact schema21/backup-v1 Inspect/Verify; old-client safe refusal; no unknown version treated as empty | No activated version number, hash substitution, v1 relabelling or production Restore eligibility |
| A — before model migration | All relevant supported writers/instances/windows/Store/Origin/pending must be reliably frozen/identified; Unknown protected; legacy/non-cooperative clients excluded or refused under a separately approved contract | FullDayCreate-only freeze cannot prove global maintenance or Verified Quiescent; A04 still FAIL |
| A — before model migration | Independently verified pre-migration Online Backup/C0 SafetyPoint plus approved atomic rebuild, failure rollback, postcommit-unknown classification and restart/old-binary qualification | Backup success is not migration permission; no automatic old-backup replacement/unknown cleanup |
| A — before PR A save rollout | Employee aggregate atomic Save/history/receipt, original-ID/unknown-result boundary across restart, typed nullable propagation through stores/API/Rust/readers | DayEditor Create receipts cannot stand in for Employee Save authority; separate implementation approval/acceptance required |
| B — independently designable | Optional Employee Number/display versus internal ID; approved matching direction and leading-zero preservation; no-number suspected duplicate UX | Design is not authorization to create columns/indexes or migrate customers |
| B — independently designable | Skill Tag normalization/reuse, independent Skill Level/driver/foreman rules; Preset copies selections and versions never rewrite employee history | No Tags/Presets tables/UI, certificates or Driver Approval inference |
| B — independently designable | Compact Employee form, zero-Crew empty state/Unassigned display, search/month/week/calendar reader changes and post-save navigation | No early enablement of no-Crew Save while current schema still requires HomeCrew |
| B — independently designable, later slice | WorkItem skill/minimum-person contracts and future actual-skill matching | No scheduling-kernel rewrite or combination with PR A |
| C — no direct fault-qualification dependency |175 bulk-import UI/parser/mapping designs | PR B product implementation still waits for human-merged, qualified PR A |
| C — independent product/release gates | Formal PDF/Excel, complete skill-aware recommendations/production Apply, customer UAT, exact-package/offline installation/upgrade/reboot | Fault PASS is not export delivery, Release Ready, customer migration or production authorization |

Recommended next decision after this bounded report: independently review the
fault evidence and any remaining qualification conditions. Maintain the separate
Store/lifecycle/all-writer proof and migration safety blockers. Permit only
already-authorized design work; PR A/175 implementation still requires a new
explicit owner decision. No new approval is invented for already-confirmed
business/model directions.

## Fixed gates

`migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false`. C2-A A04 FAIL; full C2-B not qualified.
No real customer data/Store,130D10, unknown pending cleanup,153 changes, production
Daily/Apply/Restore/Publish, automation/Runtime/host policy changes, elevation,
reboot, vendor contact, merge, Issue closure or Release.153 R13/R14/R19 retain
NOT RUN; disconnected installation/upgrade/OS restart remain independent.
