# S3 descriptor rehearsal — stopped at early identity admission

**Not ready for descriptor freeze. One attempted construction, no retry.**
The fixed worker safely refused; this is not a successfully generated descriptor
or S3-A qualification. Source/core implementation is incomplete at this gate.

## Authority and exact source identity

The owner explicitly approved S3-D1–D6 in the current conversation and chose
**descriptor construction first, human freeze before full S3-A qualification**.
This is newer than the historical design-only169 comment7462328351. Merged198
and its [approval sheet](../design/2026-12-06-issue-169-s3-owner-approval.md)
define the one-construction/stop-on-unexpected-result boundary. No repeat of the
earlier168/D1–D5/S1/S2 approval was requested.

- Fresh fetched main `89b96be9c33a56ee7b9f6f3172c676929e584c1b`, human-merged198;
  baseline [CI334](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47700970399)
  SUCCESS. Not inherited as this branch's CI.
- Branch `codex/issue-169-s3-descriptor`; pre-code checklist/plan32d859b precedes
  actual tested code/build **91937de2fd325bfdcb7a644baa35334802655044**. Later
  evidence-only HEAD and automatic CI are recorded in the Draft PR ledger.
- [Implementation plan](../design/2026-12-06-issue-169-s3-descriptor.md), original
  [S3 architecture](../design/2026-12-06-issue-169-s3-migration.md) and
  [literal inventory](../design/2026-12-06-issue-169-s3-schema-inventory.md).
  No UI change, no original UI figures newly claimed inspected.
- Windows11 x64 host, ordinary user token (effective Administrator=false);
  Python3.13.7, PyInstaller6.22.3. No VM/GUI/installed/offline qualification.

## What was implemented and what remains closed

Only the proposed new offline_lab_migration.py, fixed early sidecar flag, new
dedicated unit/launcher files and Markdown changed. The worker has only
ConstructDescriptor, default-disabled and packaged/pinned-Runtime-only. No
caller-supplied SQL/URL/DB path, production bootstrap, C0/C1/S2 contract, schema
registry/initializer, backup-v1,153, business store, dependency/lock, workflow or
normal packaging configuration change. Original root edits preserved.

The proposed path creates its own fresh21 profile and seed, retains original
OS Lease/real path handles, chooses FK0 before BEGIN, creates independent safety,
observes a candidate in the one transaction and **always ROLLBACKs rather than
COMMIT N**. Implementation text is not execution proof: the actual attempt did
not reach safety or rebuild. No general migration executor/Employee feature exists.
The launcher seals a single-rehearsal guard before starting its child; that guard
remains present and no new lab/request was substituted after failure.

## Actual matching package and Runtime

| Identity | Actual measurement |
| --- | --- |
| Tested frozen Sidecar EXE SHA256 | `ced5d7c68c1be80621bc6e87e6590c10fc230b63d23583bcbbdd7b40fd048acb` |
| Build commit | `91937de2fd325bfdcb7a644baa35334802655044` |
| Actual loaded SQLite / SQL binding |3.54.1 |
| Loaded DLL SHA256 | `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea` |
| Loaded PYD SHA256 | `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2` |
| SQL/C API Source ID | `2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76` |
| Existing approved archive SHA256 | `f436f53ad8f965af43f3817b42c99c0689e6787f6b7ace208fe38dab7ffc4971` |
| New lab bundle catalog SHA256 | `c410dbd01b14245bd2dc3ec5040e9ea141a13997aadf55e8f5ff2532a737afd0` |

No Runtime was downloaded. An already verified fixed archive was copied to this
task's new ignored cache, source/destination hashes checked, then unchanged195
archive/catalog/build/verify helpers validated the new separate bundle. Only
sqlite3.dll differs from the current default catalog; verify ran before/after
the independent packaged regressions. Default/host remain3.50.4. No claim of
production adoption or positive S3 qualification from Runtime identity alone.

uv was not on the execution PATH. The same fixed CI tool version0.10.12 was
prepared **inside this task's ignored directory** from cached package bytes;
`uv sync --locked --group bundle` completed. No system install/PATH/registry/lock
change. Existing unchanged Build-RigarusSidecar.ps1 built the exact product SHA;
only command-scoped tool discovery was supplied.

## Sole actual construction — FAIL / safely Blocked

| Field | Actual evidence |
| --- | --- |
| Lab | `c5978c77-81b9-403e-a349-ef3ce569a7a5` |
| Original request | `b4ebaad5-8766-4a8f-b8a3-63dde964d658` |
| Constructed Profile | `8bdd52a8-f2ce-436a-ba08-ce35fadb340a` |
| Worker outcome | Blocked, `S3_IDENTITY_LOST` |
| Worker / launcher exit |2 /1 (launcher rejects absent successful construction) |
| Forced termination |false; real owned worker exit observed |
| Worker stderr |empty; stdout is the bounded refusal JSON |
| Candidate / safety / started record |none; descriptor directory empty |
| Rerun / new request |none; original one-use guard and records retained |
| N target schema hash / descriptor SHA |**not generated; nothing to freeze** |

The refusal code comes from the grouped container-held/source-held/DB physical
identity predicate in check(). Records establish failure **before started.json,
safety and the rebuild loop**. They do not distinguish every grouped predicate
or prove whether the first BEGIN had already occurred: do not invent that detail
from a missing file. The initial schema21 constructor/seed writes were allowed
and preceded the formal baseline; they are not three-table migration DDL.

Root cause remains **Unconfirmed**. The native pin comparator includes
volume/file_id/**size** returned by Image.file_id for files/ancestors; whether
mutable size, an actual identity transition or another subcondition explains
this run was not instrumented independently. No branch-specific field history
was recorded, so none is asserted as proven. Do not weaken identity checks,
whitelist this refusal or declare a fixed root cause from source suspicion.

The original EXE, source commit, one-use guard, registration, raw stdout/stderr,
owned-process observation and failed launcher traceback are preserved locally.
No second rehearsal, new directory to hide failure, fault matrix, COMMIT test,
new Native probe or unsafe process cleanup was attempted after this result.

## Independent read-only postfailure audit

A new **source Python read-only audit**, not a second worker/rehearsal or a
packaged migration test, used the unchanged195 process-only DLL loading pattern.
It first checked exact container/DB physical IDs and registration, then independently
measured binding/C API/module3.54.1 and read only mode=ro/query_only/FK1. No initializer,
business DML/DDL, Restore, write-mode reopen or retry occurred.

- Actual canonical21 schema SHA:
  `79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af`.
- Before formal baseline / after failure complete logical SHA both:
  `d3cf2d658cd53962032873539952daabf0846492573dfc9a0ba5ec936020e1f3`.
- Profile/original request/file identity match;21 original migration rows,
  Employee sequence1010 and all other sequence values preserved.
- integrity_check=ok; foreign_key_check0. Same-integer FullDay/Legacy seeded
  rows/notes/members remain included in the full digest; no N marker.
- Main-file SHA unchanged **during the read-only audit**. This is not a claim
  that raw main-file bytes must equal the earlier uncheckpointed-WAL main image;
  SQLite's own ordinary connection-close/checkpoint behavior is separate.
- Exact-worktree Sidecar residual count0. No WAL/SHM/request/record was deleted
  by the application/test. The observed state is **OriginalSchemaObserved**,
  not proof that a migration transaction had reached and completed ROLLBACK.

## Actual automation and validation

| Layer | Actual result |
| --- | --- |
| New pure request/plan/default-closed tests |8 PASS, no SQLite rebuild performed |
| Current applicable C0/C1/backup plus new source suite |81 PASS in41.190s; includes the8, do not add them twice; ordinary source engine3.50.4, not new S3 Runtime qualification |
| Matching3.54.1 packaged Sidecar repeats |24 PASS in43.971s, unchanged R0 contract; no S3 construction enabled |
| Actual descriptor rehearsal |1 FAIL /0 PASS, safe refusal and no descriptor |
| Independent stopped-fixture read-only audit |PASS at its source/read-only layer; not migration success |
| Ruff /format |All checks passed,208 Python files formatted |
| Locked restore /matching packaged build |Completed; dependency and production build configuration unchanged |
| Full S3-01–42 qualification |All **NOT RUN**, explicitly awaits successful descriptor construction and human freeze |
| WebView GUI /offline install /upgrade /OS reboot |NOT RUN /independent Blocked gates unchanged |

Initial developer command-path mistakes/unused-import lint failure were corrected
before the native build; no native run or assertion was silently repeated to gain
PASS. No test budget or strict error condition was changed. Full current-HEAD
Windows CI and final document/privacy results are in the Draft PR ledger,
separate from baseline334 and the failed native result.

## Review disposition and next bounded decision

**Not ready for descriptor freeze or full S3-A acceptance.** Keep this Draft
unmerged for source/identity-guard review. No new database corruption or production
business defect was observed; the descriptor path is functionally blocked and
has no positive migration qualification. Source-path diagnosis cannot substitute
for an actual corrected native result.

Next: review the exact pin predicates and add sufficiently specific identity
observations/appropriate regression coverage; separately approve a bounded
corrected construction attempt under the original constraints if continuing.
No automatic retry is made by this PR. Human descriptor freeze still precedes
the full S3-A matrix; do not accept a static proposed migration label as a
measured descriptor. S3-B/Employee PR A/#175/ZIP remain separate/unapproved.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
A04 FAIL, B19/B22 blocked; full C2-B not qualified.153 R13/R14/R19 NOT RUN and
offline qualification unchanged. CI297 timeout/309 cancellation causes unknown.
No customer/D10, unknown pending cleanup/replay, C0/C1/153/production gate change,
host/security/runtime/automation change, auto-merge, Issue closure or Release.
