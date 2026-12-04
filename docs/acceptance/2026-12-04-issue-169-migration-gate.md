# #169 PR A — migration design gate and bounded evidence

## Current decision boundary

Main `1884c254c8f3bb602a9440da93164e94d4bf51d9`; branch
`codex/issue-169-migration-review`; design-first commit `172b862`.
[Owner168 decision](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/168#issuecomment-7406210865)
is **Accepted with conditions**:169 design review is unlocked. Product coding,
product migration and customer/production actions remain unapproved. PR176 is
merged;179 remains Draft despite its accepted stage scope and successful250CI.
This report does not edit the168 decision or retroactively alter historical
December3 pending records.

[Recommended architecture/protocol](../design/2026-12-04-issue-169-migration-review.md)
and [specific owner choices](../design/2026-12-04-issue-169-owner-decisions.md)
are design proposals. **Disposition: Ready with conditions.** No new schema,
normalizer, backup v2, Employee feature, API or native UI is implemented.

## Experiment scope and reproducibility

Local-only evidence index: `issue-169-migration-review-evidence` with initial
results/source, run02/run03 results, disposable SQLite images and existing-test
logs. Nothing in that index is uploaded. The final probe assembles the complete
current schema from imported existing DDL constants directly in **fresh memory**;
it does not call a product upgrader on any existing database. There are42
application tables plus sqlite_sequence, exact21 migration IDs and the current
schema digest `79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af`.

Fictional fixture: one Crew/Employee/Foreman, Project/WorkItem, typed equal ID1
FullDay/Legacy on different dates, nonempty staffing/day member observations,
and Employee sequence100 above maximum row ID1. Version/Restore/receipt tables
contain **opaque review-only JSON payloads**, not functionally valid committed
Restore contracts. Their exact bytes/FKs are preservation probes, **not**
nonempty functional Restore or153 qualification. No Apply/Restore endpoint,
HTTP listener, real app, customer database or existing profile was used by probes.

Final probe environment: dependency-restored Python3.13.7, SQLite3.50.4,
Unicode15.1.0. Direct read-only calls to the retained packaged SQLite DLL also
report3.50.4; exact DLL/EXE/sidecar/build identities are in the design. These
metadata checks did not launch or install the package. Files used for reopen
and old-source refusal were newly exclusively created disposable probe files.
No process interruption or host state change was used in those experiments.

Final probe SHA256:
`19e3488537c557262d6e9446a8ced5af2da174518ba37b2942172e78e45402d9`.
Final run03 result JSON SHA256:
`59d70bc01e81d19e18c6a7ce811ced63542cdb007c99e6ca1ba9708c63cfc333`.
The probe is a local experimental model, not a distributed migration script.
It uses a ReviewOnly future marker, never a real22 migration ID. Its regex DDL
substitution is **not** the proposed product implementation, which requires
literal reviewed DDL/object fingerprints and an atomic history marker.

## Executed design checks — 15 final assertions

| Case | Actual result | Status / evidence level |
| --- | --- | --- |
| P01 actual schema / ALTER limit |Three PRAGMA table_info rows have NOT NULL HomeCrewId; packaged/local3.50.4; unsupported ALTER COLUMN refuses without digest change|PASS — source/native-library metadata + memory probe |
| P02 three-table rebuild |All old rows and sequences equal; all other schema objects identical; three HomeCrew columns now nullable; FK definitions preserved; immutable member UPDATE still rejected|PASS — memory design model only |
| P03a table copy failure |Duplicate-row insert actually reaches UNIQUE failure; rollback restores full original digest|PASS — exact injected SQLite failure |
| P03b index reconstruction failure |Exact controlled index failure reached after replacement preparation; complete rollback|PASS — constructor/model hook, not disk I/O failure |
| P03c trigger reconstruction failure |Exact controlled trigger failure reached; complete rollback|PASS — model hook, not native migration |
| P03d mid-transaction exception |Exact planned exception before commit; full rollback|PASS — Python exception, **not process crash** |
| P03e FK verification failure |Orphan current HomeCrew introduced only in test transaction; FK check fails; full rollback and enforcement restored|PASS — memory negative control |
| P04 zero Crew / first Unassigned |Direct proposed-schema SQL accepts null HomeCrew with zero Crews; unknown nonnull Crew9999 rejected|PASS — not API/UI feature acceptance |
| P05 current versus history |Current employee becomes null; old staffing/day rows keep Crew1; new member snapshots can store null; existing Foreman row retained|PASS — SQL model; no real assignment workflow |
| P06 connection reopens |Committed disposable rebuilt image reopened twice with equal full digest/integrity/FK|PASS — SQLite connection reopen, **not application or OS restart** |
| P07 Online Backup/v1 metadata |Existing verified_copy produces equal memory snapshot; genuine21 metadata parses; changing schema to22 rejected|PASS — no archive built by this probe; ZIP coverage comes from separate existing tests |
| P08 older source refuses future marker |Current21 snapshot reader and initializer reject ReviewOnly marker; disposable DB unchanged|PASS — source functions; no frozen old EXE launched, not a complete22 schema reader |
| P09 FK pragma boundary |foreign_keys=OFF inside a transaction remainsON; explicit outside-transaction boundary required|PASS — actual3.50.4 behavior |
| P10 proposed metadata model |Text0001 retained/duplicate key rejected; normalized Tower collisions rejected; Café normalization compared; fake Employee+skill failure rolls back all rows/sequence; preset v2 changes do not change copied employee skill|PASS — minimal Review-prefixed tables, not full future production schema/history/API |
| P11 external-trigger negative control |Omitting external trigger handling reproduces WeekendConsentRoster/no Employees refusal; exact old digest after rollback|PASS — expected rejection, not migration success |

Initial-run observations are **retained**: six positive-flow cases failed on the
external trigger dependency; four generic fault labels reported PASS without
reaching their requested injection point and are excluded as fault evidence.
The corrected protocol separately captures WeekendConsentRoster and
WeekendConsentSavedContext, then asserts the exact fault exception. Run02 had
14PASS; run03 strengthened all-other-schema equality and added the explicit
negative control,15PASS. Repeated cases are not counted as new independent tests.
No failed sample was relabelled as a product PASS or deleted.

### Complete snapshot accounting

Original seeded full logical digest (schema+all rows+sequences):
`be841e080ce3f0eea0815168c85756c1b8f5303f04d532ff2c80987ec9092516`.
Each of the five exact fault cases and the dependency negative leaves this digest
unchanged, integrity_check=ok, FK=0. Successful structural probe intentionally
changes schema digest to
`db66c1b11bfc9d95e481127925385708c41cc65b14d392bdee3e9caace866ef0`
while keeping every original table row/sequence and every other schema object
equal. This is **not** a registered production schema fingerprint.
Its complete post-DDL digest for connection-reopen probe is
`f27cd313bb709955ba95f2dc66a9ecb89ee4325b13fb690dcdee7518aa753f1c`.
Do not compare pre/post full digests for equality when the schema intentionally
changes. P05's explicit new-null rows are a separately expected mutation.

## Existing regression checks actually executed

Nine existing Python cases, not new feature tests:

- Employee lifecycle/driver-status independence; literal directory name/ID/Crew
  search; invalid edits do not write —3PASS.
- Crew create/search/edit/deactivate/reopen; invalid/missing Crew no-write —2PASS.
- Backup full snapshot/typed IDs/history/sequences; strict malformed manifest;
  unknown migration refusal —3PASS. First eight combined:3.860s.
- Committed but uncheckpointed WAL capture with unchanged main file —1PASS,
  0.927s. This tests the existing backup primitive the plan proposes to reuse,
  not an N-schema backup format or new migration reservation protocol.

Each host run had a90s process bound and task-local temporary roots. The initial
sandbox run stalled in its first Employee case and was stopped only after its
exact worker/parent/command identity was checked; no passing result is counted
from it. Read-only CIM diagnostics required the ordinary tool escalation; no
approval rejection or security configuration change occurred. The bounded host
rerun passed without changing tests. Only the owned test worker was stopped;
no app/sidecar/unknown process was terminated.

Existing fixtures initialize fresh synthetic21 data; none was upgraded by new
product migration code. These tests still enforce the old required HomeCrew
contract and do not claim optional-Crew support. Their private temporary inputs
and archives were local only. Final owned test processes exited; protected130D10
and all existing unknown recovery state remained unaccessed.

## Planned product compatibility and acceptance matrix

The following remain **NOT RUN** for the future implementation even where a
design/old-product check above is positive. Proposed-schema SQL is not its API,
React, Rust, native, installed-package or customer test.

| Requirement | Current limited evidence | Required future test / status |
| --- | --- | --- |
| Empty DB, zero-Crew employee create |P04 SQL| A API/Rust/React/native/reopen — NOT RUN |
| Old Employee/Crew/Foreman |P02/P05 + existing5 roster cases| Approved real upgrader against nonempty old fixture — NOT RUN |
| Nonempty AssignmentStaffingMembers / DayDraftMembers |P02/P05 preserve values and immutable triggers| Actual new-null API/member saves, old history projections — NOT RUN |
| FullDay/Legacy equal integer IDs |P02 typed fixtures, existing backup test| New N workbench/Locate/EmployeeWeek — NOT RUN |
| Employee assign/unassign |P05 current null versus preserved snapshots| Optimistic edit/history, later Crew link/unlink UI — NOT RUN |
| FK/index/trigger/sequence |P02/P03/P09/P11| Final literal N DDL and new-table constraints — NOT RUN |
| Copy/index/trigger/transaction faults |Five exact model faults| Real migration entrypoint hooks, cancel and retry — NOT RUN |
| Application interruption / reopen twice |P06 connection reopen only| True process exit during all commit phases, first/second app start — NOT RUN |
| Old executable refusal |P08 current21 source refusal| Exact supported frozen sidecar/desktop refusal of N; historical WPF isolation — NOT RUN |
| Old v1 manifest/backup |P07 and four existing backup tests| New dual-format reader retaining immutable genuine v1 samples — NOT RUN |
| New schema/backup v2 |Current v1 rejects22, as required| v2 writer/Verify and exact registry; no silent v1 rewrite — NOT RUN |
| Pre-migration safety point / writer coordination |Existing WAL/Online Backup positive| New profile lease, pending proof, flush/space/cancel/unknown writer — NOT RUN |
| Business number duplicates/leading zeroes |P10 minimal key/type example| All aliases/case variants, update conflicts/concurrent saves — NOT RUN |
| Tag duplicates/Unicode/synonyms |P10 exact normalized examples| Approved normalizer/UCD version, alias decision, API race — NOT RUN |
| Preset version update |P10 versioned-copy example| Complete immutable preset audit, inactive references, atomic head — NOT RUN |
| Employee+skills save atomicity |P10 mid-relation rollback| New profile/tag/history/receipt failure injection at each stage — NOT RUN |
| Unknown Save / restart |Proposed receipt, no new writer| Single-request loss/reopen/freshness behavior and explicit supported limits — NOT RUN |
| Integrity/FK/full preservation |All applicable probes ok/0; expected schema deltas separate| Final migration including nonempty semantically valid versions/receipts — NOT RUN |
| Existing contracts across all consumers |Current source inventory| Full Python/React/Rust/.NET/sidecar regression, locked build/NSIS — NOT RUN locally for this docs slice |
| Qualified offline/customer migration |No qualified device/authorization in task| Offline install/upgrade/OS restart BLOCKED; customer data/UAT/production NOT APPROVED |

Pending/Journal absence cannot be inferred from an empty SQL table or this probe
directory. New synthetic tests must pair a known clean WebView and profile; an
unreadable key or unknown external state must block migration. No130D10 data is
an input to any test.153R13/R14/R19 remain NOT RUN; no recovery protocol change.

## Documentation and CI delivery

Only the migration design, this gate report and owner choices are changed.
No product, migration script, dependency lock, runtime permission or assertion
was changed. Local full locked restore/build/React/Rust/.NET/native repetition
is not applicable to Markdown-only changes. Record UTF8/link/privacy checks
and exact new-head CI in the Draft PR after execution.
Local documentation checks:184docs Markdown files decode as strict UTF8;
642relative link targets resolve with0missing. No absolute host paths in the
three changed documents. Staged diff whitespace and privacy637paths PASS;
original DOCX, probe sources/results, DB images and logs stay local.
Baseline main [CI249](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47287473789)
was freshly verified SUCCESS; it is not substituted for this branch's CI.
No automatic merge/closure/Release, host changes, customer data or production
Daily/Apply/Restore/Publish.169 implementation awaits the separate owner choices.
