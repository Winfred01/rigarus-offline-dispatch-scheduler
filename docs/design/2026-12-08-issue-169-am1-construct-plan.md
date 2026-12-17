# A-M1-Construct — one-shot execution plan and evidence contract

**DRAFT / NOT AUTHORIZED TO EXECUTE. Ready with conditions for owner review.**
This document does not freeze a descriptor or approve S3-A, S3-B or migration.
The companion [owner request](2026-12-08-issue-169-am1-construct-owner-request.md)
requires a **new real GitHub owner decision**, never Build comment 7506863376.

Forward-looking approval-channel note, December 17, 2026. The owner now permits
explicit scoped human approvals in the current conversation. See the
[decision register](../10-CLIENT-DECISIONS.md#conversation-based-owner-approvals-december-17-2026).
This may satisfy human approval collection for a future request. It does not
create a GitHub comment or grant execution. Preserve the original records and all
other plan conditions. If the frozen executor requires an authenticated GitHub
comment, that check remains closed until its actual requirements are met or a
separately approved and reviewed change is made.

## Design Compliance Checklist and documentation implementation plan

Reviewed December 8, 2026: fresh main
`30bb8d01f7774cacdea5930be8425f65bd92d47f`;211 human-merged from
`1623a051e426c9d78b89ecf271e83e6103ac7071`; no open PR/visible duplicate active
task at initial check. CI355, push run48002423602 on that main, attempt1,
completed SUCCESS in all three jobs (Python 147260514806, .NET 147260515031,
Tauri 147260515053). [Actual workflow run](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/48002423602).
This is main CI, not native qualification of the lab DLL.

Read AGENTS, DEV-DESIGN-CHECKLIST,00 plan/09 delivery/10 decisions and affected
architecture/model/acceptance sections;169 latest owner/progress records; actual
195/199/200/202/209/210/211 patches/evidence; S3 inventory/descriptor/build plans,
build acceptance/catalogue; actual frozen migration/launcher/runtime, registry,
C0 and immutable-file/backup functions. Revisions:195 source db747ab,199 tested
91937de/final b657654,200 dce1804,202 bdd2d01,209 08ca359,210 b70a4af,
211 build b1d2d94/docs1623a05. Older Pending labels are not reopened decisions.
No UI change; UI reference figures N/A. Source review/hash ledger remains local.

| Requirement | Authority / actual status | This delivery |
| --- | --- | --- |
| Plan and approval application | Current user instruction only | Documentation/static review, no experimental execution |
| Source/package | Build and UTF-8 preflight complete | Rechecked88 files/114 code modules/221 historical hashes read-only |
| New native authorization | **Missing** new GitHub owner Construct decision | Draft wording only; no assigned owner ID, signature or valid authorization file |
| Descriptor/DDL/backup | Not authorized this round | Phase0–5 future plan, actual native cases NOT RUN |
| Historical refusal | S3_IDENTITY_LOST, exact original role/phase Unknown | Preserve, not attributed retrospectively to Size |
| Worker/cleanup evidence | Actual runtime still untested; harness fields finite | Explicit evidence gaps and INCONCLUSIVE rules below |

Implementation for this documentation PR: separate main-based short branch;
write this plan and approval sheet; check UTF-8/links/diff/privacy; Draft PR and169
comment clearly marked **approval request, no execution authority**. No source,
test assertion, workflow, Runtime, artifact, native guard or database changes.
Do not invoke full CI/tests/build for Markdown; use skip-CI commits.

## A. Exact immutable inputs and current read-only result

The only future execution source is
**b1d2d94feaaa8a79058dbea3e9ee39f6fa56b05a**, clean detached worktree.
Main, this documentation branch and211's docs HEAD are not substitutes. The
unchanged launcher/R0 validator requires actual HEAD=embedded build stamp.

| Input | SHA256 |
| --- | --- |
| offline_lab_migration.py | `68f03ca21c829e330e3661b446fce855573a1f262cea04a570d46d8b930d8fdb` |
| Sidecar EXE,7703050 bytes | `c3aa5e5109c2a38591f28f5269d8a523ea5799c2096f921e9f3c2794b160daef` |
| sqlite3.dll | `4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea` |
| _sqlite3.pyd | `1f79bc24e1736dcbe487e711ae04b19fbd19498818be46010d862912d83df1c2` |
|86-file Sidecar catalogue,35805715 bytes | `4f25d32c1efc556d0e9683b2f2a7aef9019505d9e453122656de86d30f9d6f01` |
|88-file entire directory,37279791 bytes | `5d79f57a9569e53b8559dbdccf1dad58a8383ef1484478cfc034cc2143e7f1f5` |
| runtime-manifest.json | `ca75ac8db1a74f675df0f868d46affbcdcb707e68627db8656cde98be1d3ce85` |
| Launcher script | `0dce0fd4053a4e8532e383069e0d453c5e94a5ebec40ac212bff5652be8d34c5` |
| R0 bundle tool | `d30670e3023bd837c5cf900155ea513b9f22c63632c334178d5e8517a6704cb4` |
| Python3.13.7 venv Launcher | `200d001707ed494066ef00e31e38330e32490c2a74a450ca5d66d2179396fd0e` |
| Python Base Interpreter | `d932e5e2f324d57f392e8fd063dcf6d0185be8a664c57c6d24e7762ed02c28ca` |

SQLite static version3.54.1; expected Source ID:
`2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`.
Actual loaded DLL/PYD/SQL/C API: **NOT RUN**. Complete file paths/sizes/hashes:
[existing catalogue](../acceptance/2026-12-08-issue-169-am1-build-catalog.md).
No new catalogue or build is generated by this plan.

Fresh read-only recheck: **88/88 size+SHA256 match**, R0 manifest/archive/source
copy verification matches b1d2d94; **114/114** embedded code objects match the
clean source, without executing extracted code; **221/221** historical hashes
match. All text inputs use explicit UTF-8 strict decoding, no ignore/replacement.
The earlier GBK preflight refusal remains a historical refusal; its Worker,
Request and Guard counts remain0. This round also has zero native/SQL/DDL runs.

CI 353/354 retain their historical Pipe failures; the observed send cancel 0,
later close cancel 1168 and I/O error 995 are not the original S3 identity
failure. CI 355 success neither resolves those failures nor qualifies this
experimental Runtime. They do not independently block asking for Construct.
CI 337 remains FAIL/unclassified, 344 CANCELLED and 347 FAIL. The exact first
failed identity role/stage in the original S3 run remains Unknown.

## B. Fixed participant, path, time and evidence boundaries

Proposed execution tag: **AM1-CONSTRUCT-b1d2d94-ONCE**. Previous zero-run preflight
does not turn this document into approval. A new owner comment must explicitly
approve this tag/source/package. Proposed validity: from that comment's real
GitHub UTC creation time until24h later, or an earlier deadline named by owner.
Check author/authority, scope, time and subsequent revocations before Guard and
before Popen. No guessed ID, local JSON self-approval, renewal or reused Build ID.
This is an executor gate; the frozen Worker does not implement a GitHub verifier.

Use the existing clean relative worktree
`.local/issue-169-am1-construct-b1d2d94-once`. It currently has no artifacts or
S3 evidence directory. After a real new grant only, stage byte-identical copies
of the existing **intermediate** and isolated package to its fixed artifact paths;
verify both source and destination, no rebuild/overwrite/relabel. Do not run
`prepare`, which would create a new bundle, or any independent runtime probe.

The unchanged launcher owns:

- Evidence base: `<execution-root>/.local/evidence/s3-descriptor`.
- Sole Guard: `single-rehearsal.json`, exclusive sealed write/readback; fields
  format, generated lab_id, original request_id and exact source_commit.
- It generates lab_id/request_id once using its fixed UUID4 calls. Container is
  exactly `<evidence-base>/<lab_id>`, created absent/empty; constructor_id is also
  generated once. Worker creates Profile UUID using the unchanged fresh schema21
  initializer. Never copy/adopt a prior DB/Profile or substitute Crew0.
- One original Request binds fixed operation, IDs, physical container identity,
  parent PID/creation time, source commit and EXE SHA. No path/SQL/URL/DDL callback
  comes from a renderer. Preserve the exact request in observed-exit and worker
  registration; do not manufacture missing fields after a crash.
- One launcher and at most **one Worker Popen call**. A failed Popen also consumes
  this grant/Guard; no second configuration, runtime probe, negative control or
  retry. Existing original S3 Guard in its old worktree is untouched.

**Important ordering:** launcher writes Guard before its internal r0.verify.
Therefore independent external static verification must finish **before calling
rehearse**. Existing Guard/evidence, unknown content, prior dispatch or ambiguity
means BLOCKED; never remove a Guard to repair preparation.

| Budget | Existing source behavior; do not extend |
| --- | --- |
| Worker initial input |5s bounded line read; request bytes strictly below16384 |
| S3 held section |30s deadline, owner-thread progress checks; starts after fixture initialization, not at Popen |
| Launcher supervision |communicate40s; only on its TimeoutExpired, terminate its exact retained owned Worker and collect for8s; then stop, forced=true cannot PASS |
| Output |Worker LabOutput send1s, close join1s; raw send at most65536 bytes; no cancellation change/1168 success whitelist |
| Captured output |Launcher checks stdout/stderr each<=65536 **after collection**; not a streaming memory-limit guarantee |
| Logical scan |Existing1,000,000-row/128MiB serialization limits, schema limits and deadline; no budget relaxation |
| Immutable image hashing |Existing64MiB per image cap; exact fresh fixture only, not arbitrary customer DB capacity |

Initializer/seed, Reader/copy/verify and shutdown must all fit existing outer
supervision. No successful deadline claim may be inferred from pure tests.

## C. Phase0 — preflight, no native launch

**Inputs:** new real owner comment, exact source/package/catalogues, approved
Windows11 x64/Python3.13.7 environment; preserved221-file ledger. Read latest
main/PR/CI/revocations and visible tasks; unrelated Pipe failures are not silently
promoted to a migration prerequisite.

**Actions after grant:** verify clean b1d2d94/unchanged scripts+locks; strict UTF-8
catalogue,88 files and114 embedded modules; cached archive/DLL/PYD/static Source
ID and stamp; Python images, assertions on, no unapproved PYTHONHOME/PYTHONPATH/
PYTHONOPTIMIZE/RIGARUS overrides, non-admin, ordinary NTFS paths/no reparse/link
escape. Check sufficient disk for both existing package copies, source, backup
and retained evidence before initialization; use existing R0 storage limits and
fixed seed, no cleanup for space. Verify originals and whole absence of new
evidence/Guard, not merely absence of a successful result.

**Success:** every comparison exact; real grant valid/unrevoked; no duplicate;
staged copies identical and still no Lab/Request/Guard. Native count remains0.
**Failure:** BLOCKED and stop before Guard/Popen. A preflight refusal is not a
native attempt or permission to automatically repair/retry. Retain diagnostics.
**Evidence:** sanitized outer checklist with actual times, source/catalogue hashes,
owner-comment URL/author/scope/window, absent-Guard result and old-ledger digest;
raw local paths stay private. It is an observation, not a transferable permit.

## D. Phase1 — sole Worker, actual Runtime and process admission

Actual frozen order is **Guard → package verify → empty container → Popen →
send original request → in-memory Runtime check → parent admission → construct**.
Phase labels here describe evidence responsibilities, not reordered source.
Do not launch an extra Runtime/identity probe to make this phase look complete.

**Actions:** exact reviewed EXE/argument, inherited controlled local pipes and
existing supervision. Retain original Popen ownership. Match actual PID/creation
time, direct parent native handle+creation, own-process live handle/PID/generation,
thread/session/request binding. Runtime checks SQL3.54.1/Source ID against binding
and actual loaded DLL C API, file hashes and EXE/build metadata. Default host
SQLite is not a control to run separately.

**Success:** actual identities equal approved inputs; no unknown participant,
path/ancestor replacement or invalid handle. **Failure:** refuse before source
DDL, retain Guard/original request and all available raw errors, no retry/probe.
**Evidence:** original request and observed-exit process identities; runtime
dictionary in registration/result/candidate when reached; bounded O2 failure
role/ordinal/stable/Size/path comparisons and phase if produced. Static strings
are never reported as actual loaded-module or successful identity evidence.

## E. Phase2 — constructor-owned fresh schema21

**Actions:** one new empty owned container only. Initializer creates schema21 and
new Profile, then fixed synthetic seed (including history/full-day/legacy and
sequence witness as implemented), **before** formal baseline. Record these as
fixture initialization, not maintenance writes. Container/Source handles remain
live; Profile/database/ancestor identities are fixed. Acquire the existing real
C0 Lease and S3-only owner session. Inventory only known issued files/participants.

**Success:** strict schema21/history/Profile and exact construction identities;
no WebView/HTTP/business API use. **Failure:** old/copied/used/unknown Profile,
extra Pending/Journal/file/writer, schema/hash mismatch or unclear ownership stops.
**Evidence:** Guard, lab-registration.json (original init/runtime/witness),
profile marker, process identities and bounded identity observations. These prove
finite constructor-owned scope, not control of all old/raw clients or Stores.

## F. Phase3 — transaction policy, baseline and independent safety

**Actions:** new S3 connection, FK OFF set/read back **before** BEGIN IMMEDIATE;
query_only0, ignore_check_constraints0, writable_schema0, synchronousFULL and WAL
read back. Keep external Lease/pins throughout; check PreBegin/PostBegin and the
actual active reservation. Never convert an entered FK-ON S2 Session or release/
reacquire protection to fake continuity.

Validate frozen21/Profile/history; complete logical digest plus all tables and
sqlite_sequence, explicit member hidden rowids, original schema/PRAGMA metadata
and exact original Employees sequence existence/value. Require the seed witness
digest. Seal started.json with original IDs/session/baseline/plan fingerprint.
Create safety.sqlite exclusively; counted read-only source snapshot and bounded
Online Backup, sync, independent immutable read-only verifier, strict21/Profile,
integrity/FK and complete logical equivalence. Seal safety.json and immutable
backup identity. Recheck full source baseline immediately before Rebuild.

**Success:** all checks complete in held session with exact original baseline.
Backup PASS alone is **not** DDL permission; the separate owner grant plus all
other admission predicates must still hold. **Failure:** any Busy/error/deadline,
Unknown content, incomplete backup/readback/verify or lost Lease/reservation stops;
rollback an active transaction through existing finally, keep partial files.
**Evidence:** started.json, safety.sqlite, safety.json, original registration,
actual runtime, source/backup/plan/digest identities and phase failures.

## G. Phase4 — exactly one candidate, never COMMIT

Execute the **fixed23 rebuild statements**, plus the reviewed separate sequence
restore statements and single private migration-history marker already in plan():
two external trigger drops; three fixed scratch creates; three explicit copies;
member tables then Employees drop/rename; exact3 indexes+4 immutable member
triggers+2 external Weekend Consent trigger definitions restored. Preserve hidden
member rowid, every original Employee/value/positive HomeCrew, composite PK/FK/
CHECK and all unrelated objects. Explicitly restore original Employees sequence
existence/high-water; never reset to MAX(Id). No arbitrary SQL/text substitution,
writable_schema, fake Crew, new skill tables or NULL employee business insert.

Required named dependencies are `IX_Employees_HomeCrewId`,
`IX_AssignmentStaffingMembers_EmployeeId`, `IX_DayDraftMembers_Employee`;
`AssignmentStaffingMembers_NoUpdate`, `AssignmentStaffingMembers_NoDelete`,
`DayDraftMembers_NoUpdate`, `DayDraftMembers_NoDelete`; and the two external
triggers `WeekendConsentRoster`, `WeekendConsentSavedContext`. Frozen schema21
validation rejects unknown or changed objects before constructing the plan.
The [reviewed inventory](2026-12-06-issue-169-s3-schema-inventory.md) remains the
constraint/dependency reference; no new registry version is activated here.

Require copy-by-value/rowid equality before drops, complete post-plan business
snapshot equality except exactly one temporary history marker, exact object set,
only intended three nullability differences, FK/index metadata, integrity=ok and
FK0. Candidate is **UNFROZEN / N-unfrozen**, private migration
20261206020000_LabNullableHomeCrew and existing capability; no numeric22 or
production registry. Persist exact SQL/ordered-plan hash, target schema hash,
objects/metadata/history/runtime and candidate SHA256. No second candidate pass.

Failure/Unknown stops; retain original IDs and outputs. **Finally ROLLBACK** the
active transaction regardless of candidate creation; never COMMIT. Missing
candidate means NOT GENERATED, not ready for freeze. Partial/unproven candidate
is quarantined evidence, not a descriptor accepted by its filename.

## H. Phase5 — rollback, independent audit and observed shutdown

After ROLLBACK, reservation ends as designed; external Lease/pins/owner remain
held through audit. FK ON read back. Strict21/Profile/history, full original
logical digest and snapshot (IDs, hidden rowids, sequence high-water, JSON/text
values) must match. Then an independent query-only source connection validates
again with integrity/FK. No post-baseline business DML or new Request.

Capture result.json with source_digest=final_digest, commit_count0, all false
flags, candidate/safety/plan/runtime identities. Close readers/connections and
owned resources, observe Worker/Launcher exit with original process ownership,
keep raw stdout/stderr and observed-exit record. Read-only filesystem observation
records actual WAL/SHM existence/sizes/identity before/after where available;
do not delete them or infer rollback merely from their absence.

**PASS requires** original-data verification **and** reliable owned process/exit,
thread/handle/stream retirement and no unresolved owned resource. Process-name
enumeration/absence alone is insufficient. Do not touch unknown processes. Only
the exact retained Popen handle may be terminated on the existing supervision
failure path. No termination by guessed/reused PID/name, Restore or cleanup.

**Current harness evidence limits:** it persists Worker PID/creation/returncode,
forced flag, original request and output hashes after communicate. It does not
persist every Join/CloseHandle result, launcher-generation exit observation or
WAL/SHM terminal inventory. Early exceptions between Popen and communicate are
outside its TimeoutExpired handler. A future executor must not invent those
fields: use only already-owned handle observations available in the approved
execution environment; no extra native probe or source/driver modification is
authorized by this plan. If ownership/exit/cleanup cannot be established, record
**INCONCLUSIVE**, preserve everything and stop. If the execution environment
cannot safely supervise that early-exception case, Phase0 is **BLOCKED**; seek a
separately reviewed minimal test-driver observation change before any attempt.
This is a concrete condition, not a request for a general recovery framework.

## I. Classification and evidence retention

| Result | Required meaning |
| --- | --- |
| PASS | All phase checks and mandatory rollback/audit/owned cleanup actually observed; valid UNFROZEN candidate; no committed N; all flags false |
| FAIL | Actually observed identity/content/constraint/backup/rollback/budget or contract violation; retain actual stage/error and available evidence |
| INCONCLUSIVE | Event occurred but Runtime, cause, data outcome, ownership/exit or cleanup evidence incomplete; no inferred success/rollback |
| BLOCKED | Invalid/missing owner grant, duplicate/Guard, preflight mismatch or unsatisfied safe supervision before execution; zero Worker calls |

Any Guard creation/Popen request consumes the one-shot grant even if no DDL
occurs. Natural failures are not fault-injection qualification. No automatic
second launch, new Lab/ID/Guard, retry, Restore, WAL/SHM/unknown-file deletion,
timeout increase or security/Runtime change. Preserve original221 files, old
GBK refusal, original S3_IDENTITY_LOST and Pipe history. Raw local evidence stays
private; public reports contain sanitized hashes/counts/stages only.

Stop after this single attempt for owner review. A successful candidate is not
automatically frozen, registered, restored or used for S3-A. Failure consumes
the attempt and requires another explicit owner decision, not a third plan.

## J. Shortest PR A dependency path

One approved Construct → human freezes observed symbolic N → independently
approved S3-A three-table/backup/old-reader/fault qualification → separately
reviewed additive EmployeeProfiles/SkillTags/EmployeeSkills/SkillPresets/
SkillPresetMembers/audits/EmployeeSaveReceipts descriptor+storage → one atomic
EmployeeSave/durable original intent/read-only proof/Unknown/reopen qualification
→ real no-Crew employee+selected skills Save, close/reopen and historical
invariance acceptance. No DayEditorReceipt substitution or independently
committing legacy scalar Save inside the aggregate transaction.

While waiting: already-authorized209 pure normalizer/tag/preset union-copy and
UI/DTO preparation can be refined independently; proposed fixed Save/resolver
wire contracts, revision/uniqueness/idempotency/Unknown tests and static reader
inventory can be prepared without DB activation. This plan does not itself
authorize a new product slice. Table creation/new DML/null persistence/old-save
activation require the reviewed descriptor/storage authority and compatibility
qualification. #175, WorkItem skill counts/scheduler and ZIP remain independent
later slices; unrelated Pipe work is not a prerequisite to request Construct.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
A04 FAIL; B19/B22 BLOCKED; descriptor NOT GENERATED; S3-A NOT RUN. No customer/
D10/153/production/Runtime/workflow/host changes, merge or Release authority.

## K. This documentation delivery's verification

- Existing package/source/history read-only verification: 88/88, 114/114 and
  221/221 match. No new manifest, package or native evidence is fabricated.
- Both new Markdown files: strict UTF-8 without replacement/BOM/NUL, whitespace,
  five link targets and scoped private-path/credential checks PASS. Tracked-source
  revision/hash/read-time ledger covers 17 inputs and stays local.
- Staged diff and repository privacy scan are required before commit; only these
  two documents may be staged. No product, dependency or workflow file change.
- Product/unit/native/SQLite/backup/DDL/Construct tests and new CI dispatch:
  **NOT RUN**. There is no code change requiring a new pure Mock regression;
  full suites are intentionally not invoked under this round's scope.
- Worker/Popen experiment, Lab/Profile/Request/Guard and effective authorization
  creation: **0**. The normal interpreter used for static file checks is not a
  Sidecar/Worker/controlled native experiment.

Final engineering status: **Ready with conditions** for the owner's approval
review. This is not permission to execute before the new GitHub decision and
safe-supervision condition are independently satisfied.
