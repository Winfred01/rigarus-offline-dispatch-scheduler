# S2 FreshOfflineLab — bounded implementation and qualification

## Decision and identities

**Ready for bounded S2 acceptance review**, subject to exact final PR checks and
human code review. This is Windows native **Worker/Core**, not WebView GUI,
installed-package, customer UAT, production Runtime or migration qualification.

- Current fetched main: `0736fc95e275625bf47b747c2038137a1d00b794`;
  [main CI320](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47617254402)
  SUCCESS. Human-merged195 supplies the approved isolated Runtime tool; no merge
  was performed by this task.193 authorization remains valid independently.
- Authority: [owner7449354430](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7449354430).
  [Pre-code checklist/plan](../design/2026-12-06-issue-169-s2-held-worker.md)
  committed790c1ed before product39d3ef0.
- Actual final product/build under test:
  `1e616e75832e7c7aa2dd9881d0ad4bc512a5e158`, application0.1.0.
  Subsequent dedicated test/evidence changes do not change the four runtime files.
  Launcher/control source hashes and complete read/revision ledger are local.
- [Draft PR196](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/196)
  retains final HEAD/CI ledger; it is not automatically merged.
  [Product CI326](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47622879043)
  is a separate exact-product check; final HEAD results must be read from PR checks,
  never inherited from195/319, main320 or another candidate.
- Native host Windows11 x64 `10.0.26200`, Python3.13.7/PyInstaller6.22.3;
  ordinary interactive host, no VM, browser, installed NSIS or reboot was used.

| Measured final package member | SHA-256 |
| --- | --- |
| Worker/Sidecar EXE | `e25575262de7867d1abc076e4cae7461a8cbfd88f95f8638e4bd5878d125484f` |
| Actual loaded lab sqlite3.dll | `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea` |
| Actual loaded _sqlite3.pyd | `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2` |
| Default package DLL, retained3.50.4 | `e8f3655d8abce668ff7dc3811167f1a85e08704ba03c51515cacf02d0be21e7b` |
| Pinned official archive | `f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971` |

The unchanged195 tool generated a fresh sibling lab copy, not an overwrite of
the default package. Full86-member catalogs differ only at sqlite3.dll; catalog
hashes: original `573dd427a34a722764e5374b0844bca76bd6af92de9cacc0eee5884c352191ea`,
lab `928675168db63d52be5945b05b0716b7c5b3adc766c0b6bfcf469491cd324a03`.
No dependencies, locks, workflow, normal packaging, host DLL/PATH/registry or
production Runtime policy changed. Process-scoped build/test environment only.

## What actually ships in this slice

| File | Bounded change |
| --- | --- |
| compatibility.py | Private `_capture_held`; existing Online Backup/digest/registry/Verify components; original public Capture contract retained |
| maintenance_attestation.py | Seal/check actual entered C1 Session, owner PID/thread, exact Win32 Lease handle identity, pinned DB identity, original connection/transaction, FK1/query-only1/deadline; private audit-only reopen |
| offline_lab.py | Keep existing preflight; add constructor-only paired Worker, strict finite pipe, inventory, exclusive synced/read-back records, cancellation and parent-handle checks |
| sidecar.py | Fixed early `--offline-lab-worker`, no database/path/SQL arguments or HTTP fallback |
| tests/test_offline_lab_held.py |17 new source tests; no production test hook |
| tests/offline_lab_launcher.py | Exclusive fresh container, paired handles, finite controls, normal/fault/crash/reopen audits |
| tests/offline_lab_parent_case.py | Exact-owned launcher termination; independently verify worker image/creation/handle and two audit-only reopens |
| tests/offline_lab_path_case.py | Ordinary-user new-owned junction, actual Worker-side refusal, untouched empty target |

Only the permitted four runtime files, dedicated S2 tests and Markdown changed.
No schema/migration/registry/business store, Tauri/bootstrap/IPC, C0 public API,
C1 ordinary negative-state semantics,153, dependency lock, workflow or production
packaging edit. Initial schema21 creation and fixed synthetic seed occur before
the sealed maintenance baseline. No maintenance business DML/DDL or FK-OFF.

## Continuous live authority and its limits

The constructor must create an absent profile under an exclusively created,
identity-pinned container; a fresh marker alone is insufficient. The Worker
verifies parent PID **and creation time via a retained native process handle**,
its own measured build/EXE/loaded Runtime, container/root/DB physical identity,
profile UUID, exact schema/history and sealed constructor baseline. No browser or
business API ever receives this profile. Existing/copied roots are rejected.

The first Inspect enters one actual C1 Session: C0 OS Lease plus SQLite
`BEGIN IMMEDIATE`, FK ON. `_seal_lab` preserves that transaction and sets
query-only/authorizer protection. COMMIT/ROLLBACK/SAVEPOINT, DML/DDL and setting
PRAGMAs are refused and revoke the lab observation. Only required read-only
metadata PRAGMAs with parameters are allowed. Owner thread/process and original
live handle/connection are rechecked through backup, sync, independent Verify
and final full source digest. No nested public Capture or Release/Reacquire.
No JSON report supplies this authority. Any close/loss/expiry revokes it.

Before the fresh Session opens SQLite, S2 holds real GENERIC_READ handles with
no delete sharing for the complete source path chain. New output creation keeps
its exclusive creator identity, pins the output chain with the same real read
access and retains it through sync/readback/independent Verify. A metadata-only
handle was experimentally insufficient for rename denial. These stronger handles
are private S2 additions; existing public path primitives are unchanged and this
report must not be used as their general rename/isolation qualification.

Private Held Capture has one registered source backup reader, opened1/closed1;
the constructor WAL keeper is separately held until before normal Session exit.
The independent backup Verify opens the inactive backup, not another source
reservation. The external fixed read control is launcher-owned and joined.
No permanent worker, arbitrary SQL/path/HTTP/DDL/delete/process endpoint exists.
The input queue is finite, messages<=16KiB, initial handshake5s, Session30s;
normal qualification has no checkpoint pause or extended deadline.

Scope is **RegisteredLabParticipantsOnly**. The real OS Lease coordinates
supported connectors; SQLite's writer reservation excludes the fixed owned raw
writer. This does not certify hostile same-user raw-file access, arbitrary old
GUI binaries, all processes/Stores or used-profile lifecycle. Unknown inputs,
files and identities refuse; unenumerated real-user participants are unsupported.
The paired launcher must continuously drain its output pipe; an unresponsive
live consumer/backpressure is not qualified by this matrix and remains a review
condition before expanding this private lab protocol.

## Native results, database and WAL evidence

Final package: **16/16 main scenarios + launcher interruption + junction =18
distinct native scenarios PASS**, with exact writer/reader metadata included in
the normal case. Prior candidate identity-repeat runs remain historical evidence,
not additional final independent cases. No GUI/install/migration PASS is derived.

Primary normal fixture:

- Lab `1349a2e2-8a58-4be7-bd5b-533a48e3e885`;
  original Request `92cdfffe-609c-478c-9954-544da6e27744`;
  Profile `6e0705c6-3c6e-45f8-9ba6-643fae70355f`.
- Full logical SHA before/after/backup/two reopens:
  `d08ae72caed229dfb9299bd416ed2aadb7de28f305d797a3a862432a356d593e`.
  Physical DB identity retained throughout this run. Schema SHA
  `79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af`,
 21 migration IDs,43 tables including sqlite_sequence; all table/sequence audits
  and typed complete logical content equal. Employee sequence high-water1010.
- Same integer ID1 FullDay and Legacy assignments and both nonempty member/
  history families remain distinct. Notes and IDs retained. Versions/receipts
  initially empty remain empty; no invented nonempty-receipt qualification.
- SafetyPoint524288bytes SHA
  `d6a27933258a1ff4444661f6c079101dfdce8886f9c4444884e113d1bc5eb653`;
  independent integrity/FK/schema/profile/logical/hash verification while held.
- `integrity_check=ok`, FK violations0 for all audited final fixtures. Every
  normal/fault/reopen audit matches that fixture's own baseline, not another
  fixture. Raw audits retain full tables, sequences, file IDs and runtime data.
- Supported write: actual `PROFILE_IN_USE` before SQL; raw write: actual
  `SQLITE_BUSY` code5. Query-only WAL reader succeeds and returns the exact full
  digest. Raw writer is also refused after capture/Verify, before Close.
- The constructor commits its seed with auto-checkpoint disabled, keeps a
  bounded WAL reader, and proves main-file SHA unchanged while logical query
  view changed. Online Backup matches that committed view completely. A WAL
  size/row-count comparison alone is never used as snapshot proof.
- Worker normal Close and both reopens exit0; failures/cancel/deadline exit2.
  Exact-owned forced Worker exit1 is recorded as Abandoned. Exact-owned Launcher
  termination exit1 causes Worker exit2; original observed-exit stays absent.
  Two new real audit Sessions report Blocked historical status, no Held permit.
- Read-only exact-worktree process inventory after qualification:0 matching
  Sidecar processes. All retained test Popen handles observed exit. Initial
  sandbox CIM refusal was retained; authorized read-only inventory then succeeded.

In the final normal case, supported writer PID46228, raw writer24480,
reader22172 are separately recorded with creation times, control source SHA
`4e7495e10d8e504772108f97978cb96abdadee6a1dced06a1e5428b6d812c327`
and interpreter image SHA
`200d001707ed494066ef00e31e38330e32490c2a74a450ca5d66d2179396fd0e`.
These fixed old-Python controls test exclusion/read behavior; they are not the
positive3.54.1 Worker Runtime or an arbitrary legacy-client certification.

## Fault interpretation and retained failures

BackupWrite uses an actual read-only target connection: real SQLite backup
failure, not merely an assumed query-only denial. Sync and Readback are finite
explicit injections, not a claim of a physical disk/Flush hardware failure.
Verify corrupts only this attempt's new unsealed backup, then observes actual
verification refusal. Disk-budget refusal is a source test with injected free0.
Cancel/worker interruption occurs at verified checkpoint; uncertain safety files
and original attempt/request remain. No result is promoted on failure.

Every normal/fault/crash reopen is **audit only**. It may inspect an interrupted
attempt under a new real read-only reservation, but cannot seal LabEvidenceHeld,
capture again, transfer old SafetyPoint authority, Restore, initialize a new DB,
rotate Request ID or delete files. Original public C1/ordinary admission still
refuses interrupted preparation. Original unknown records remain byte-identical.

Historical runs are not overwritten:

1.39d3ef0 first7 scenarios FAIL at Inspect: SQLite authorizer incorrectly denied
   parameterized read-only dependency PRAGMAs (`SQLITE_AUTH`23). Scoped allowlist
   fixed it; destructive pragmas/transaction boundaries still refuse.
2.058e7b5 matrix recorded4 PASS/9 FAIL; its cancel “PASS” covered preserved
   data but **not clean process termination**. Fatal buffered-stdin shutdown
   produced exit3221225477. It is not accepted as a successful cancellation.
   A raw bounded/stoppable pipe reader and three regression tests address it.
   The report's tuple/list readback mismatch was also corrected in the harness.
3.40e848a executed **13/13 PASS**. Separate Launcher
   interruption still FAILed: closed output pipe caused Worker exit1. e01e8b0
   uses raw output and preserves controlled refusal on lost pipe; final matched
   native interruption observes Worker exit2, with no fabricated exit receipt.
4.Final review found that a new backup could be renamed at flushed while Held
   (source remained unchanged). An attrs-only path handle was insufficient to
   enforce rename denial. The first metadata-only correction also failed its
   direct rename test.1e616e7 adds private **GENERIC_READ/no-delete** handles for
   the source chain before SQLite opens, and original exclusive output identity
   through independent Verify. No public C0/path API changed. The matched native
   case now refuses source/output/file/ancestor renames (five real denials), then
   permits same-file positive controls after Close. All source/backup data remain
   unchanged; old proof is not relabelled as testing the fix.
5.Final1e616e7 runs and explicit test harness hashes are separate evidence.
   No historical native, unit/tool invocation failure or intermediate package
   is presented as the final candidate's PASS or silently removed.

## M01–M18 compatibility/qualification matrix

PASS below means the **bounded case described here**. Source tests are labelled;
no source review or mock is promoted to native Windows/GUI evidence.

| ID | Status | Executed evidence and precise boundary |
| --- | --- | --- |
| M01 | PASS | Native constructor-only paired physical/profile/build/baseline identity; no HTTP/WebView |
| M02 | PASS | Native existing container and copied closed synthetic profile refused before adoption; old bytes retained |
| M03 | PASS | Native build mismatch, byte-identical replacement FileId mismatch, actual new-owned junction and live source/output rename refusal; C0 source tests exercise schema/history/dependency mismatch |
| M04 | PASS | Actual entered Session/Lease/BEGIN IMMEDIATE stays live through capture/Verify; source forged/unentered/closed/thread-mismatch cases refuse |
| M05 | PASS | Actual supported storage.connect child refuses PROFILE_IN_USE; no SQL write |
| M06 | PASS | Fixed exact-owned raw SQLite child attempts UPDATE and returns real SQLITE_BUSY5; not all old GUI clients |
| M07 | PASS | Native WAL read succeeds while raw writers are refused; reader open/close accounted. DELETE-mode experiment NOT RUN, not substituted for WAL |
| M08 | PASS | Main bytes unchanged after seed commit, query digest changed; Online Backup contains complete uncheckpointed WAL view, typed histories and high-water |
| M09 | PASS | Private adapter never calls public capture; live original handle/connection/FK/transaction checks; source commit/rollback/pragma/DML/DDL denial; no Lease handoff |
| M10 | PASS | Native unknown pending file preserved/refused; strict registered participants/pipe identity. Existing C0/C1 source pending/journal/unknown cases pass; arbitrary external-client census remains Unsupported |
| M11 | PASS | Native real target-write/Verify failures, injected Sync/Readback, cancel; source zero-space check; original source and uncertain files retained. Physical hardware faults NOT RUN |
| M12 | PASS | Native actual Close exit0, launcher observes handle exit, independent record, first new audit Session checks same request/data; no retained Held authority |
| M13 | PASS | Actual exact-owned Worker and Launcher terminations; missing original exit record stays missing; audit reopens Blocked and preserve source/proof |
| M14 | PASS | Second native audit reopen keeps same original request/profile, no auto Capture/Restore/reinit, no cleanup or replay |
| M15 | PASS | Native real30s expiry, own Lease and reservation loss all revoke/refuse; source post-release write/recheck tests remain applicable. No new write permitted during held baseline |
| M16 | PASS | Full source/table/schema/history/sequence logical equality, integrity ok/FK0 across final cases; initialization separately accounted |
| M17 | PASS | Current source C0/C1/v1 suite plus17 new adapter/protocol tests101 PASS on actual pinned DLL; matching packaged Sidecar24 PASS/default regression; complete final CI is separate PR ledger |
| M18 | PASS | Actual held Worker SQL/C API/module version3.54.1, exact Source ID/DLL/PYD/build/EXE match and pinned catalogs; lab-only WAL-reset patch recognition, no production Runtime approval |

Total **18 PASS /0 FAIL /0 NOT RUN /0 BLOCKED**, strictly for these bounded
S2 cases and labelled evidence layers. This does not erase the intermediate
FAILs or the independent NOT RUN/BLOCKED items below.

## Runtime safety and engineering checks

Actual every final Worker: SQLite3.54.1, Source ID
`2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`.
SQL version/source match C API and the actual loaded module; EXE/PYD/build and
SHA measurements are made inside each Worker, not inferred from package labels.
[Official release identity](https://www.sqlite.org/releaselog/3_54_1.html) and
[WAL-reset scope](https://www.sqlite.org/wal.html) were rechecked. The
candidate is beyond the documented affected range/fix; this is not certification
against all WAL, Windows or future SQLite defects. Normal3.50.4 retains its
separate unpatched qualification restriction. No stress coverage is invented.
[SQLite transaction semantics](https://www.sqlite.org/lang_transaction.html)
support the writer/read distinction; actual BUSY observations remain required.

- Source current code:101 tests PASS in44.170s on isolated3.54.1, including17
  new S2 tests. Repeated old R0 tests are current regressions, not new M cases.
- Matching packaged Sidecar:24 repeated regression tests PASS in45.681s.
- Native:18 distinct scenarios; report counts independent of
  source tests and CI. No unrelated full GUI repeats or installer run.
- Exact final HEAD CI, independent Python/React/Rust/.NET counts and further
  packaged repeats are recorded in PR196's live ledger after check completion.
  Never add local repeats to the independent full-suite total.
- Ruff, UTF-8/local-link/diff/index privacy checks are required before commit;
  final results appear in the PR ledger. No raw fixture, database, DLL, backup,
  original log, private path or screenshot is staged.
- CI297 timeout and309 cancellation cause remain unconfirmed. Success of any
  later run is not a causal fix. No timeout, assertion or security setting changed.

## Local evidence index and review conditions

All below are **ignored, controlled local evidence**, not GitHub attachments:

- `.local/s2-native-initial.txt`, `s2-native-corrected.txt`, `s2-native-final.txt`
  preserve earlier39d3/058e/40e outcomes.
- `.local/s2-native-pinned.txt`, `s2-parent-pinned.txt`, `s2-junction-pinned.txt`:
  final source/payload/session/process/path-denial evidence. Earlier e01/identity
  runs and `.local/s2-output-pin-review.txt` retain the prior candidate/review.
- `.local/s2-source-pinned.txt`, `s2-packaged-pinned.txt`,
  `.local/evidence/s2-source-ledger.json`: actual test outputs and22-file
  revision/read-time/mtime/SHA ledger; final dedicated helper hashes retained.
- `.local/evidence/s2-native/`: each owned raw profile/registration/session,
  immutable original request, trace, backup/proof and independently observed exit.
- `.local/evidence/package-39d3ef0`, `package-058e7b5`, `package-40e848a`, `package-e01e8b0` retain
  intermediate images; current `artifacts/sqlite-lab-runtime` is1e616e7.

No outstanding reproduced P0/P1 after the scoped corrections in the exercised
paths; this is not an exhaustive code security audit. Review strict protocol,
output backpressure/unresponsive-live-consumer limitation, metadata protection,
and fresh-constructor-only boundary before acceptance/any expansion. Unknown
external actors/used profiles cannot borrow this lab evidence.

**Always false:** migration_allowed, preparation_allowed, Verified Quiescent.
LabEvidenceHeld exists only in its current fresh live Worker; ClosedObserved
only records the past. C2-A A04 FAIL; B19/B22 GUI BLOCKED; full C2-B and existing
user-profile maintenance unqualified.153 R13/R14/R19 NOT RUN; independent offline
installation/upgrade/OS restart BLOCKED. No customer data/D10/automation/host
configuration, Issue closure, merge or Release action.

S3 still requires separate approval of exact new-schema/backup registry policy,
nullable-three-table rebuilding protocol and FK/session strategy (S2 never turns
FK OFF), rollback/interruption/old-client compatibility and synthetic qualification.
PR A additionally needs independent Employee aggregate receipt/Unknown/skills
transaction implementation authorization and acceptance;175 and ZIP remain later.
This S2 evidence neither grants production Runtime adoption nor unlocks them.
