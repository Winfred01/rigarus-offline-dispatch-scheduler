# C2-B FullDayCreate bounded prototype — layered qualification

## Decision and exact scope

**Ready with conditions** for bounded prototype code review, not complete C2-B,
Store attestation, migration, customer UAT or production approval.
[Owner7436062428](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7436062428)
approves B-D1–B-D6. PR188's older NOT APPROVED entries are historical.
[Pre-code checklist/plan](../design/2026-12-05-issue-169-c2b-prototype.md)
was committed as `3e29709` before implementation `f43a20b`.

Baseline/latest main rechecked: `1aa17cd9c9519252e4217d79e96e1b786bec06ab`.
Branch: `codex/issue-169-c2b-full-day-prototype`; [Draft PR189](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/189).
Product corrections `6dea161`; final runtime correction `3ec2b8f`;
`21b15e2` adds only a Rust test and its owned Python worker fixture.
3ec2b8f blocks failed terminal revalidation while retaining the known server
outcome and immutable files. Later acceptance commits do not replace the source/package qualification below.

Only existing `POST /day-editor/submit`, `action=Create`, on fresh task-owned
schema21 fixtures is dispatchable from the native-core qualification program.
Default profiles remain on their original path. No existing submit transaction,
canonical hash, GET receipt, business Schema, C0 lock interface, Draft Journal,
Apply/Restore protocol, production bootstrap/UDF, dependency lock or workflow
was changed. Renderer Create in prototype mode deliberately refuses dispatch:
physical Store/Origin binding remains Unsupported.

## Implemented contracts

- Native `day_create_intent.rs`: exact complete original Create (including field
  presence, null versus empty members, notes and staffing confirmation), Profile,
  request, native instance/session/generation/build, native payload/envelope SHA.
  No existing record ID or expected_revision is invented.
- Fixed owned scope and no-reparse/file-identity guards. Exclusive-create
  `intent.json`, `dispatch-attempt.json`, `terminal.json`; complete write,
  sync_all and strict same-handle readback. Existing/partial/unknown files are
  retained, never overwritten, deleted or adopted as successful execution.
- Registration precedes dispatch. Short state mutexes contain no file/network
  wait. Attempt persistence is followed by a final phase/session/generation/
  deadline check and irrevocable native claim. Freeze first rejects unclaimed
  work; claim first may send/commit and must reconcile. No automatic thaw/retry.
  The CLI is a single sequential transport owner; the queued-worker contract
  additionally exercises a held serialization mutex and a barrier.
- New synthetic-only fixed read-only
  `POST /day-editor/prototype/resolve-create` binds instance, owned scope and
  Profile. Existing Pydantic normalization and the unchanged Python sorted,
  compact, ASCII-escaped hash expression are used. Exact canonical bytes,
  PayloadSha, immutable ResultJson, typed identity/revision/notes/personnel and
  Pending/false flags are checked. Receipt absence is Unknown, mismatch Blocked.
  Historical Create proof does not overwrite a subsequently edited record.
- Every actual submit, even an HTTP success, needs an independent receipt proof
  before native terminalization. A terminal-file failure preserves
  `server_outcome=Committed / native_state=Blocked`; it does not imply rollback.
  Reopen reloads originals as Unknown and only resolves read-only. No new ID,
  replay, compensation, original cleanup or receipt mutation occurs.
- React uses the existing Dialog for compact status, Freeze and read-only
  Resolve. Prototype Submit/Retry remain blocked without Store proof; conflicting
  local/native originals are retained. No new page or business-writing UI.
- Two separate metrics: `dispatch_claims` is native admission accounting;
  `observed_submit_posts` counts actual server arrivals at the fixed submit
  route. Resolve POSTs are excluded. Counter resets on a sidecar restart, so
  each process's before/after values are recorded; row counts are not the oracle.

Limits: Create wire64,000 bytes; intent262,144 bytes; proof1,048,576 bytes;
strict duplicate/depth/collection limits; one active request,16 retained request
directories; native admission150s and HTTP60s. No budget extension or retry loop.
The fixture marker/test flag constrains owned tests; it is not a security claim
against arbitrary local programs or old/non-cooperating binaries.

## Actual Windows native core qualification

Six fresh fixtures; **6/6 PASS**,14 native EXE invocations and14 matching owned
Sidecars. Native exits12x0 and2x77 at deliberate interruption checkpoints;
Sidecars13x0 and1x79 (deliberate fault). All retained process handles signalled
exit; residual owned processes0. Longest invocation2,759ms. For F, only the exact
retained PID with independently queried matching image path was terminated.
No unknown process was killed, enumerated for cleanup or reused. No WebView,
installer or Runtime was started.

Windows kernel build26200.9974, DisplayVersion25H2, x64. Registry ProductName
reports Windows10 Pro (recorded as returned, not used to mislabel the kernel).
Network was not disconnected; only authenticated loopback was used. WebView2
Runtime is not applicable to this no-WebView core execution.

| Identity | Actual value |
| --- | --- |
| Artifact/source head |CI297, `3ec2b8fa39f9409f4251d2bb328f65c1879c9223` |
| PR test-merge/build |`56e8fbc5a4e06153c643b7debc54408771d79af8` |
| Actions artifact ID |15930278039 |
| ZIP SHA-256 |`5e038475377055d5216c74993960922cc69ac767d5f11d98f982af63fa1efaf3` |
| NSIS SHA-256 |`06d9b8e701958c80afa6d8c2fdb0b7836c3546a4541fba8f42d76dc1817638cc` |
| EXE SHA-256 |`ccd1b568e9e7850ececcfe7ba07ad54b8915626e18ae033e4c048194ad9658a7` |
| Sidecar SHA-256 |`fc261d0c245e5ebe0b57b96800ca8ef4f75b56349621a2b7195b68a83c991fb2` |
| EXE / sidecar version |0.1.0 /0.1.0 |
| EXE / NSIS Authenticode |NotSigned /NotSigned |

ZIP independently hashed against Actions metadata; installer independently hashed
against build.json. Only app/sidecar payload extracted using existing7-Zip; NSIS
and its bundled WebView installer were **not executed**. Sidecar embedded commit
matches build.json. Test-merge parents independently fetched: baseline main and
3ec2b8f, with empty source-tree diff against3ec2b8f. This is branch qualification,
not a new main installation or Release.

| Native case | Actual steps | Result | Actual submit arrivals per sidecar lifetime |
| --- | --- | --- | --- |
| A |Normal Create, same-ID/body repeat, changed body, Freeze and two reopens|PASS|1,0,0|
| B |Exit77 after commit/HTTP response, before native terminal settlement; two reopens|PASS|1,0,0|
| C |Freeze first, no claim or submit|PASS|0|
| D |Owned unexpected intent-directory file: Blocked, original sentinel retained|PASS|0|
| E |Exit77 after synced intent, before claim; Unknown through two reopens|PASS|0,0,0|
| F |Committed receipt, owned Sidecar exit79, failed current revalidation, two reopens|PASS|1,0,0|

B is **not a socket timeout/lost HTTP response**: it covers post-commit/pre-native-
settlement process exit. E preserves no-receipt Unknown through two actual
reopens. F verifies known server Committed/native Blocked when the current receipt
read fails; terminal bytes remain unchanged and both later reopens revalidate
read-only. It is an actual packaged-Sidecar exit **after** commit, not inside SQL.

Raw local evidence index: batch `9c586122-e4a4-4d6b-9f32-8b6a8b0b2f4a`, A-F;
per-process events, original requests/Profile/session IDs, file SHA, table hashes,
sequence high-water marks and exit handles. No raw paths/databases/logs/binaries
uploaded. Earlier CI294 batch `f9d52dd7-8b16-46a0-b21d-236b16858d58`
(five PASS cases), its binaries and original report revision remain preserved;
those passes are not substituted for this corrected build.

### SQLite accounting

All six after-snapshots: integrity_check=ok, FK violations=0. A/B/F intentionally
change exactly DayDraftAssignments, DayDraftChanges, DayDraftMembers,
DayEditorReceipts and sqlite_sequence: each first four gains one row. All other
table hashes match. No extra version/Restore receipt/pending is created.
Existing reference/Legacy/history tables and sequence high-water marks are
included in full snapshots. Reopen/resolve leaves the post-Create snapshot
unchanged; C/D/E snapshots are unchanged throughout.

| Case | Before logical SHA-256 | After logical SHA-256 |
| --- | --- | --- |
| A |`7c07eaea1c2eb49d12452fb807e9553962dc62647e63cfc3215c998de6af6a58`|`bb7cea2ae394b32c07ecccd97b2a39de8eb0e775439ffc2dfb740ef6805e7a90`|
| B |`60047e8ca13cd12bf3e18495fc0a5f0077bf5b673ec94c62631dd442a655d553`|`9e9e191f56b0fc5c78840e8353f21c430f4609dfe42a192553e3c3afb225c53b`|
| C |`8ede5d2902dc7fe478a7e7ccfa32237e8a06427c57a484fccf94411ed1d7a209`|same|
| D |`69b7645a4cd0cd05268bf9dc6e1feaf77c5c9591d7c5dfcd3728c41d65cac288`|same|
| E |`1ede7f948130e7407060b0ca3ba727e78e4f646323adcd43a683273db83a4d5d`|same|
| F |`5d3d5e69e1daf65d8e09f98ebb16d24fdd7fb4c378e7d40b6b5cc9241b0e97cd`|`cf8231faea18f290a77a74b0eed48fd83627d8d63c79b3f2d5455e5c70b8972c`|

## B01–B24 qualification matrix

Status is at the stated evidence layer, not a Windows GUI PASS. Composite cases
with a materially unexecuted fault stay NOT RUN/BLOCKED despite passed subitems.
Totals: **18 PASS,0 FAIL,4 NOT RUN,2 BLOCKED**. Historical failures below remain
visible and are not replaced by this current matrix.

| Case | Current status | Actual evidence and explicit limit |
| --- | --- | --- |
| B01 |PASS|Rust exclusive/sync/readback and native A; one observed submit |
| B02 |PASS|Rust injected sync/readback failures retain originals; native D actual filesystem conflict/count0; physical disk exhaustion NOT RUN |
| B03 |PASS|Rust and native A same-ID/body yields existing state, no new POST |
| B04 |PASS|Rust/API/native A changed body rejected; original preserved |
| B05 |PASS|Rust claim-first then FreezeRequested, exact proof settles Frozen; native A receipt; real simultaneous HTTP/freeze experiment NOT RUN |
| B06 |PASS|Rust freeze before claim/during attempt persistence; native C count0 |
| B07 |PASS|Rust barrier-held serialization-slot worker cannot claim after Freeze; live GUI sidecar-slot race NOT RUN |
| B08 |NOT RUN|Native B post-response/pre-terminal crash PASS; actual commit-and-socket-response-loss fault not injected |
| B09 |NOT RUN|Missing receipt, SQL source failure, malformed/hash/identity contracts PASS; native F Sidecar-unavailable proof PASS; real proof timeout/Busy not injected |
| B10 |PASS|Native B/E controlled exit77 and actual first reopen; not every possible flush/crash instruction tested |
| B11 |NOT RUN|Owned source-backend child exits78 inside real SQLite transaction: Rust/API test asserts POST1/in_transaction, rollback/digest, two Unknown reopens; packaged Sidecar.exe midtransaction exit NOT RUN |
| B12 |PASS|Native A/B/E second reopen, original ID/content, POST0, unchanged snapshot |
| B13 |PASS|Rust Profile/file identity/session/generation/build checks; Python exact scope |
| B14 |PASS|Finite Create-only Rust/API contract; Edit/Cancel/arbitrary operations rejected |
| B15 |PASS|Existing Python/React/Rust/.NET regressions/default route tests; ordinary full GUI CRUD not rerun for this slice |
| B16 |PASS|Existing C0/C1 regressions and all native statuses keep three flags false; no migration path |
| B17 |PASS|Rust terminal collision: server Committed/native Blocked, original unchanged; real packaged terminal-flush fault NOT RUN |
| B18 |NOT RUN|Rust duplicate/depth/size/corrupt/second-owner/unknown-file checks PASS; actual reparse-point escape injection not executed |
| B19 |BLOCKED|Native B/E interruption/reopen and stale generation contracts PASS; real renderer close/late-response flow lacks trustworthy Store binding |
| B20 |PASS|Python canonical ASCII/Chinese/emoji/escaping/null/empty + Rust exact canonical-byte hash/normalization |
| B21 |PASS|Python actual Create then Edit: immutable Create receipt remains historical, no current-row rewrite |
| B22 |BLOCKED|Prototype renderer refuses Create with Unsupported Store; real physical Store/Origin proof unavailable |
| B23 |PASS|Rust lock/barrier ordering and native14 bounded runs; no file/network wait under state lock or retry loop |
| B24 |PASS|schema21/backup-v1/C0/C1/Draft contracts rerun; schema/backup/restore implementation unchanged |

## Regression and retained failures

**1,235 unique standard tests PASS** =947 Python +181 frontend +72 Rust +35 .NET;
**39 new** =14 proof API +1 sidecar +3 frontend +21 Rust. Packaged Sidecar24 PASS
are repetitions, not24 extra unique tests; suite reruns and14 native invocations
are not added to that total. No old C2-A test count was inherited.

Local owned locked environment: Python947 PASS, frontend181 PASS, TypeScript,
Release frontend, .NET35, locked restore, Ruff/Prettier/rustfmt PASS.
Windows Tauri/NSIS and Rust72 PASS on existing authorized CI; no host toolchain
installation. The final correction changes only Rust coordinator/tests and
documents; backend/React/.NET source remains identical to the fully tested suites.

| CI/source | Actual result |
| --- | --- |
| [CI294 runtime9b263b4](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47511383856) |3/3 PASS; earlier native package only |
| [CI295 test21b15e2](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47512350875) |3/3 PASS; Rust71 |
| [CI296 acceptance f03594c](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47513247521) |3/3 PASS; before final runtime correction |
| [CI297 runtime3ec2b8f](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47513713693) |Tauri/NSIS/frontend181/Rust72 PASS; Restore/build FAIL before .NET; backend pending at report write |
| Final acceptance-only HEAD |independently reported in PR189 after push; do not inherit earlier PASS |

Retained observations:
- Source review found terminal revalidation failure could retain native
  TerminalConfirmed.3ec2b8f now blocks admission, preserves the known server
  result/original files; exact two-variant Rust regression and actual native F PASS.
- CI297 fails the unchanged pre-.NET synthetic Project harness,
  already-committed-after-text:3s total deadline,3,273ms observed timeout after
  an unexplained approximately2.95s interval. Its cause is UNCONFIRMED; not
  attributed to C2-B, product UI or host performance. No script, assertion or
  budget was changed, no failure ignored and no rerun was requested.
- One local mock-harness control returned exit0, which does not replace the CI
  failure. That command mistakenly included a process-scoped execution-policy
  option, changed no persistent setting and is excluded from qualification
  evidence. Subsequent commands use default policy.
- CI292 f43a20b Rust63 PASS/4 FAIL exposed native envelope encoding order and
  fixture import path.6dea161 canonicalizes native envelope Value and supplies
  fixture imports. Server PayloadSha, assertions, budgets and originals unchanged.
  CI293 Rust70 PASS after correction; earlier failures remain in raw logs/history.
- Preliminary frontend158 PASS/10 FAIL: missing worktree backend venv. Locked
  restore then181 PASS; original failed log retained.
- Sandboxed loopback socketpair accept stalled before API execution; own sessions
  stopped, traceback retained. Authorized loopback execution passed; this is not
  a product timeout.

No raw diagnostic/archive/database/Store content is staged. UTF-8/local links,
privacy/whitespace and unchanged forbidden-path diff checked before commit.
Original dirty root README/untracked documents preserved.

## Remaining conditions and next authorization boundary

No confirmed outstanding P0/P1 was reproduced in the executed corrected core
cases. The independent intermittent Project mock-harness CI failure remains an
unresolved engineering risk; no product-root-cause conclusion is asserted.
This is not proof that untested failures cannot exist. The four NOT RUN and two
BLOCKED compound cases above remain explicit; GUI and installation are not
substituted by CI/core tests. No screenshot or UI accessibility PASS is claimed.
Actual disk/full/permission/reparse faults, packaged midtransaction interruption,
real socket-loss/timeout/Busy proof and renderer-close races need separately
bounded qualification where their prerequisites can be met.

C2-A A04 stays FAIL, full C2-A NOT READY; no0x8000FFFF acceptance change.
C2-B is only a one-operation prototype, not all writers frozen, complete native
request authority, trusted Store lifecycle or Closed-Store Maintenance.
No PR A/175/migration development is unlocked.153 R13/R14/R19 remain NOT RUN;
qualified disconnected Windows installation/upgrade/OS-reboot remain BLOCKED.
No customer UAT, production approval, merge, Issue close or Release.

`migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false` throughout. Human review must decide whether to accept
this bounded implementation and what remaining qualification slice to authorize.
