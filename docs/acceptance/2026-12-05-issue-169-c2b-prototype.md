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
Product corrections `6dea161`; last runtime change `9b263b4`;
`21b15e2` adds only a Rust test and its owned Python worker fixture.
Later acceptance commits do not replace the source/package qualification below.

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

Five fresh fixtures; **5/5 PASS**,11 native EXE invocations and11 matching owned
Sidecars. Native exits:9×0 and2×77 at intentional interruption checkpoints;
Sidecars11×0, all retained process handles signalled exit, residual owned
processes0. Longest measured invocation1,781ms. No unknown process was killed,
enumerated for cleanup or reused. No WebView, installer or Runtime was started.

Windows kernel build26200.9974, DisplayVersion25H2, x64; registry ProductName
reports Windows10 Pro (recorded as returned, not used to mislabel the kernel).
Network was not disconnected; only authenticated loopback requests were used.
WebView2 Runtime is not applicable to this no-WebView core execution.

| Identity | Actual value |
| --- | --- |
| CI artifact/source head | CI294, `9b263b4b57293a2f920da449d11833e56c7bbd20` |
| CI PR test-merge/build commit | `176fa16e325e618a44b861f0a064ad3e7ae89217` |
| Actions artifact ID |15929450385 |
| Artifact ZIP SHA-256 | `535dfe6117c04c8745f9366367974ac25625daece7c13bef9ddf24d7adb29d79` |
| NSIS SHA-256 | `2d51e58d7a3d554d7faed81be745428b8204688f9b09a1ba9ed48a22ebe05626` |
| EXE SHA-256 | `d561950bd0b1794ff5a21d05739f270d3e9e9e039b9a6e8b9b6690f496043968` |
| Sidecar SHA-256 | `695bbd8aa44cc222b9b14727304c380dd71e6c0949ee79786bd7506c7504a4a1` |
| EXE / sidecar version |0.1.0 /0.1.0 |
| EXE / NSIS Authenticode |NotSigned /NotSigned |

Artifact ZIP digest independently calculated against Actions metadata; installer
digest independently calculated against build.json. Only app/sidecar payload
extracted with existing7-Zip; the NSIS installer and bundled WebView installer
were **not executed**. Sidecar's embedded build_commit matches build.json.
The test-merge parents were independently fetched: baseline main and `9b263b4`;
its source tree diff against `9b263b4` is empty.
The additional `21b15e2` change lies wholly in Rust cfg(test) and Python tests;
it was not silently relabelled as the EXE's build. This is branch qualification,
not a new main installation or Release.

| Native case | Actual result / submit arrivals by successive sidecar lifetime |
| --- | --- |
| A — normal Create, same-ID repeat, changed-body rejection, Freeze, two reopens |PASS;1,0,0; terminal proof reconfirmed; same original; no second submit |
| B — exit77 after commit/HTTP response, before native terminal settlement, two reopens |PASS;1,0,0; original retained; receipt confirms original committed record |
| C — Freeze first, then attempt Create |PASS;0; no business change |
| D — owned unexpected intent-directory file |PASS;0; Blocked; sentinel unchanged; no business change |
| E — exit77 after synced intent, before claim, two reopens |PASS;0,0,0; Unknown retained; no attempt/terminal/replay/new ID |

Case B is **not an actual socket timeout or lost HTTP response**. It proves the
post-commit/pre-native-settlement crash window. Case E proves the no-receipt
Unknown path across two actual process reopens. These narrow results do not
claim all crash checkpoints or packaged-Sidecar transaction interruptions.

Raw evidence local index: qualification batch
`f9d52dd7-8b16-46a0-b21d-236b16858d58`, cases A–E, per-process events, complete
request/Profile/session IDs, immutable file SHA, per-table snapshots, sequence
high-water marks and exit handles. Raw paths, databases, JSON logs and binaries
are not committed or uploaded. The source fixture defines reproducible data;
the native program accepts bounded stdin commands only in explicit test mode.

### SQLite accounting

All five after-snapshots: integrity_check=ok, FK violations=0. A/B intentionally
change exactly DayDraftAssignments, DayDraftChanges, DayDraftMembers,
DayEditorReceipts and sqlite_sequence: each first four gains one row. All other
table hashes match. No extra version/Restore receipt/pending is created.
Existing FullDay/Legacy/reference/history rows remain included in full snapshots.
Reopen/read-only proof leaves the post-Create snapshot unchanged.

| Case | Before logical SHA-256 | After logical SHA-256 |
| --- | --- | --- |
| A |`69b0a541a8f364633d1705f02163ba84244189e4b368aab38dec098a544fda63`|`3a1733b144872a1bd6fa8e66ae94d4d55d33347673484eaf65aba8eee9ad2656`|
| B |`04b35cf9a851c623078d0cdd0f2046969f97ebbc23bcf7330cc241110a099207`|`58e06173e63fe446b1984eb71216fc51e1cdec1c3476b7a118c2db918105544e`|
| C |`0a99dc57aae7ad080e12b1561ca0493c3aff0a535ec199b5f262ca601c7e5564`|same|
| D |`ec4f2f144cf90c574a87c190a6ef1de3db3e2f65442efdbd85be6b43d7fa9219`|same|
| E |`ebe12f59e35da892502d4c5f6cdfcd049e46bce5bfc6fa0516ba2ac50e837fe1`|same|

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
| B09 |NOT RUN|Missing receipt, SQL source failure, malformed/hash/identity contracts PASS; real native proof timeout/Busy injection not executed |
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
| B23 |PASS|Rust lock/barrier ordering and native11 bounded runs; no file/network wait under state lock or retry loop |
| B24 |PASS|schema21/backup-v1/C0/C1/Draft contracts rerun; schema/backup/restore implementation unchanged |

## Regression and retained failures

Test-only source `21b15e2`: [CI295](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47512350875)
Windows Tauri and .NET jobs PASS; Python job still running at this report's
initial write. Completed Tauri job confirms71/71 Rust and181/181 frontend tests,
including the real source-backend transaction-interruption test. Final HEAD CI
is recorded in PR189 after this acceptance commit; prior runs are not inherited
as exact-head qualification. [Runtime candidate CI294](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47511383856)
completed3/3 PASS.

Executed local full suites: Python947 PASS (locked owned environment),
frontend181 PASS including TypeScript/state tests, .NET35 PASS; Release frontend,
locked dependency restore, Ruff/Prettier/rustfmt PASS. Rust and Windows NSIS are
built/tested on the existing authorized Windows CI, not by installing a host
toolchain. Packaged Sidecar24 PASS are **repetitions**, not24 additional unique
tests; the local pre-final packaging run's distinct SHA is retained locally and
not used as the native EXE's matched sidecar. CI revalidates packaging per source.

Unique executed standard tests: **1,234 PASS** =947 Python +181 frontend +71 Rust
+35 .NET; **38 new** =14 proof API +1 sidecar +3 frontend +20 Rust. This combines
the explicitly identified local/CI suites, not old C2-A tests or native process
counts. Packaged24 and suite reruns are separately counted repetitions.

- CI292 `f43a20b`: Rust63 PASS/4 FAIL. Failures exposed native envelope hash
  ordering (struct bytes versus parsed sorted object) and fixture import path.
  `6dea161` canonicalizes the native envelope through Value and supplies explicit
  fixture imports. Backend PayloadSha, assertions, budgets and original files
  were not changed. CI293 Rust70/70 PASS after those fixes.
- Preliminary local frontend run158 PASS/10 FAIL: required worktree backend venv
  absent; exact locked restore then181/181 PASS. The original failed log remains.
- Sandbox loopback socketpair accept stalled before API execution; bounded own
  sessions stopped, traceback retained; authorized loopback test execution then
  passed. It is not evidence of a product timeout.
- No raw diagnostic/log/archive/fixture database is staged. UTF-8/local links,
  staged privacy scan, whitespace and unchanged forbidden-path diff are checked
  before commit. Original dirty root README/untracked documents stay untouched.

## Remaining conditions and next authorization boundary

No confirmed outstanding P0/P1 was reproduced in the executed bounded core cases.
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
