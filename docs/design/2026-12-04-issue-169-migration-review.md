# #169 PR A — migration and employee/skill foundation review

## Design Compliance Checklist

Review baseline: fetched main `1884c254c8f3bb602a9440da93164e94d4bf51d9`,
December4,2026. Public repository; isolated branch
`codex/issue-169-migration-review`. Unrelated root README and untracked owner
documents remain untouched. This branch is **documentation only**.

The [owner decision on168](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/168#issuecomment-7406210865)
was freshly read: **Accepted with conditions**. Only the168 sequencing gate is
cleared. Design review is authorized; product coding, real/synthetic product
schema migration, storage/recovery changes and production permissions are not.
December3 design documents accurately record their historical pending state;
they do not override this newer decision. PR176 is merged; PR179 is still Draft,
not merged. Its [review commit f9e32d8](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/blob/f9e32d8437f0d312931ba628dcad38d6bb074bda/docs/acceptance/2026-12-04-issue-168-stage-one-final-review.md)
and current acceptance comment were read separately. Do not edit168's decision.

### Current sources actually inspected

| Source | Last-changing revision / identity | Sections and relevance |
| --- | --- | --- |
| AGENTS / DEV-DESIGN-CHECKLIST |880c79b / d3b9bea| Complete safety, source authority, design-first and documentation-only checks |
| 00-PROJECT-PLAN / 10-CLIENT-DECISIONS |8ec85d2| Employee/bulk split, historical168 predecessor, qualifications and current scope |
| 09-DELIVERY-PLAYBOOK / 05-DEMO-ACCEPTANCE |73f5813| Engineering versus installation/UAT/production; migration and preservation cases |
| 02-ARCHITECTURE / 03-DATA-MODEL |c98e6df / b20bd30| Typed day/half-day identity, staffing snapshots, read-only evidence and schema21 history |
| 07-SECURITY-BACKUP / ADR-002 |Current main| Online Backup, compatibility, journals, recovery limitations, no retention/encryption policy inferred |
| [176 foundation](2026-12-03-issue-169-employees.md), [bulk contract](2026-12-03-issue-169-bulk-employees.md), [historical design gate](../acceptance/2026-12-03-issue-169-design-gate.md) |Merged176/58a7f22| Proposed entities/policies, three NOT NULL constraints, separate bulk and migration approvals |
| Issues168/169/175/25/28/99, PR176/179 and owner comment |Live December4 reads| Scope, dependencies, single-operator/offline rules; no inference of new product authorization |
| Runtime code at main1884c25 |Current checkout| storage/day_migration, roster/API/store, staffing/day_draft_store, Foreman/driver, recommendation adapters, Draft versions/Restore, backup/recovery, Rust bridge/journal, Employee/Week/daily UI |

Required docs checkout mtimes are approximatelyDecember4 08:50:12 UTC, read in
this review; these are not approval dates. Original owner DOCX local bytes again
match14,768,876 bytes and SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
**L17/image69 and L20/image72 original images and adjacent text were actually
viewed again.** Figure IDs are used; Word pagination was not rendered/verified.
L17 informs the existing directory/calendar location; its availability upload
is not Bulk Add Employees. L20 distinguishes roster from actual dated workers.
Neither mock normal-green states nor AM/PM concepts authorize new Full Day rules.
No original DOCX/image or screenshot is added to GitHub.

### Requirement / authority map

| Requirement | Authority | Actual current constraint / review response |
| --- | --- | --- |
| Zero-Crew create and Unassigned |Confirmed business scope| Three real NOT NULL columns plus API/UI/readers must change together; no fake Crew or0 |
| Multiple tags/presets, independent Level/driver/Foreman |Confirmed scope| New model required; no implicit positive safety evidence or historical backfill |
| Transactional rebuild |Proposed technical mechanism| Must be specifically approved; not described as ADD COLUMN-only migration |
| Employee number/name/tag comparison |Proposed policy choices| Present recommendations, examples and tradeoffs for owner approval |
| Existing history/backup compatibility |Confirmed preservation constraint| Separate live-schema and frozen archive readers; no old JSON/hash replacement |
| Product PR A /175 implementation |Not authorized by this review| Design probes only;175 waits human-merged and accepted A |

## Verified implementation facts

- `storage.py::CREATE_EMPLOYEES`, `CREATE_ASSIGNMENT_STAFFING` and
  `day_migration.py::CREATE_DAY_DRAFTS` declare nullable work elsewhere but
  **NOT NULL HomeCrewId** in Employees,AssignmentStaffingMembers,DayDraftMembers.
  The latter two are immutable historical snapshots with FK RESTRICT. Changing
  current employee membership must never retroactively null those old values.
- `EmployeeInput` is a strict positive integer; EmployeeStore.save verifies a
  Crew unconditionally inside BEGIN IMMEDIATE. EmployeeDraft/Employee and
  AssignedWorker annotate int; React Person/SavedVisit workers require number.
  Employee Week's complete-response guard rejects null. These are real consumers,
  not just a disabled New button.
- Existing Rust Employee operations transport generic JSON through fixed
  authenticated `/employees` routes, not a dedicated typed nullable contract.
  Future strict request/response validation must be added, not assumed present.
- ForemanStore checks active/eligible independently of HomeCrewId. Daily driver
  evidence requires explicit company/full-date assertions. Tags cannot supply
  either. Existing integer SkillLevel1/2/3 remains independent.
- `initialize_database` requires exact ordered migrations/tables and runs a
  verified pre-upgrade backup before existing supported upgrades. `connect`
  checks special recovery admission only for registered synthetic recovery labs;
  this is not a general all-profile maintenance lease. Rust Draft Journal guards
  are acquired in Draft operation calls, not all Employee writes. Do not claim
  generic concurrent-writer exclusion already exists.
- `_read_schema` and backup_format.Database bind CURRENT_HISTORY/tables;
  Manifest v1 is Literal schema21/application0.1.0. Simply changing that imported
  live constant would break old archive verification. db_recovery additionally
  pins schema SHA `79682eca418e3b7c363ceb92444ecf7e37963b8e5f9ee1afc6147869440515af`
  and synthetic build/eligibility. No production recovery permission follows.

### Actual packaged SQLite identity

Read-only `sqlite3_libversion` and `sqlite3_sourceid` calls against the retained
package DLL report **3.50.4**, source ID
`2025-07-30 19:33:53 4d8adfb30e03f9cf27f800a2c1ba3c48fb4ca1b08b0f5ed59a4d5ecbf45e20a3`.
DLL SHA256 `ef18d4493faf4c0d0674fe472dc8eec246f4dd22043d851997a3e3e5c868e9b5`.
Package stamp `d1ba42951ffcdce613b9976d586d4a1bb2cd0a23`, app0.1.0;
EXE `e81600302e0e9a34e09fdda7d9fcb40d82a0ce6c037623304a06a67d7c1c0cf9`,
sidecar `844fe5423387e9d70b80c5f1539871c28ec3d3d84924b4d9862af1123444efc3`.
Its complete src tree equals main's
`039d0aff30637b35a72cd1c8c497a327d8cc4f11`. This is the existing qualified
engineering artifact, not a newly installed build. No sidecar/app was launched.
Local Python3.13.7 also uses SQLite3.50.4; dependency-restored probe Python and
Unicode versions are recorded in the acceptance evidence separately.

## Implementation Plan — this review only

1. Commit this source/checklist/plan before executing proposed-schema probes.
2. Build schema21 in fresh memory from existing DDL constants; no existing
   profile/database or runtime initializer migration. Seed only fictional rows.
3. Exercise a review-only three-table rebuild and faults on memory/disposable
   probe copies, explicit preservation assertions, backup v1 parsing, nullable
   constraints, atomic employee/skill/preset model examples and source-version
   rejection. Mark mocked/minimal model proofs as design proofs, not product tests.
4. Finish this design with recommended migration protocol, null propagation,
   entities/API/UI, alternatives and compatibility matrix. Add owner-decision
   choices and an acceptance matrix with actual results versus future NOT RUN.
5. Strict UTF8/links/whitespace/privacy checks; commit/push documentation-only
   Draft PR and sanitized169 progress. No169/175 feature code or schema migration
   script enters this branch. No local full product rebuild for Markdown changes.

Probe limits: task-created evidence directory only, memory/owned disposable
files, bounded workload, no network/business endpoint, no production flags,
no process termination/host settings, no existing backup/journal cleanup.
No130D10 or unknown recovery-scene access. A probe failure updates the design;
it does not authorize modifying core storage/recovery. Future product/native/
installed migration, actual crash/OS recovery and175 remain NOT RUN/BLOCKED.

### Probe-driven amendment before the second design experiment

The first memory rebuild rejected the temporary missing Employees table while
parsing **WeekendConsentRoster**, a trigger attached to WeekendConsentChanges,
not to Employees. Source inventory also finds **WeekendConsentSavedContext**
referencing DayDraftMembers. Therefore capturing only `tbl_name IN (three
tables)` is insufficient. The reviewed protocol must capture and transactionally
recreate these two external dependent triggers with identical SQL, in addition
to the three explicit indexes and four attached immutable triggers. Unknown
dependent objects must block; do not disable schema error checking.

Initial probe output and source are retained locally. Four initially reported
fault PASS labels were not trustworthy because the dependency error occurred
before their requested injection point. The second run must assert each exact
injected exception, not accept any exception as proof. This is a design-probe
defect/assumption correction, not evidence of a production migration bug.

## A. Recommended compatibility approach

**Recommendation: controlled three-table rebuild, preceded by a separately
reviewed compatibility foundation (C0).** C0 prepares explicit schema registries,
old-archive readers, maintenance/admission and pending-state preflight. It must
not itself silently migrate an existing profile. PR A follows only after C0 is
human-merged/qualified and the owner explicitly authorizes implementation.
The next schema is provisionally called **N (candidate22)**; neither a migration
ID nor release version is reserved/implemented here. Use one reviewed ordered
migration identity for the final atomic change; never use PRAGMA schema_version
as the application migration version.

| Alternative | Merits | Limitations / decision |
| --- | --- | --- |
| A: rebuild three tables in one SQLite transaction |Existing3.50.4 supports it; keeps column names/IDs/FKs and ordinary readers; new metadata tables additive| Needs exact dependent-object/sequence handling and offline maintenance; recommended, conditional on approval |
| B: parallel employee/membership overlay |Could leave old table constraints intact initially| Cannot put a zero-Crew first employee into the original Employees table; shadow IDs/unions affect every FK, search, staffing and receipt consumer. More compatibility complexity than the bounded rebuild; not recommended |
| B: stop copying HomeCrew into future history or use a sentinel |Smaller apparent DDL change| Loses explicit snapshot meaning or introduces a fake Crew/0; rejected |
| B: newer SQLite ALTER COLUMN |Could change nullability with less hand-managed DDL| Retained package is3.50.4 and rejects the syntax; runtime upgrade requires separate package/VM/license/compatibility checks. Not assumed |
| B: writable_schema or rename-old-first shortcuts |Superficially short| Bypass validation or risk retargeting FK/trigger references; rejected |

The [SQLite generalized ALTER procedure](https://www.sqlite.org/lang_altertable.html#making_other_kinds_of_table_schema_changes)
supports constructing/copying a new table before dropping the original. The
[foreign-key documentation](https://www.sqlite.org/foreignkeys.html#fk_enable)
also explains that changing foreign_keys inside an active transaction has no
effect. Both statements were independently observed in these probes. No schema
error suppression or runtime upgrade is proposed.

### Exact affected schema and null propagation

| Layer / existing consumer | Required future contract |
| --- | --- |
| Employees.HomeCrewId |Nullable INTEGER FK Crews(Id), RESTRICT; positive existing ID or SQL NULL. All old stored values copied without change |
| AssignmentStaffingMembers / DayDraftMembers.HomeCrewId |Nullable snapshot FK for **new** dated membership records. Existing positive historical observations never updated when current employee becomes Unassigned |
| Python EmployeeInput/Draft/Employee, AssignedWorker and snapshot metadata |`int | None`; reject bool/0/negative/string IDs; check Crew existence only for nonnull. Assignment.CrewId remains required, not nullable |
| EmployeeStore, staffing_persistence, day_draft_store |Explicit nullable values through connection-scoped operations; no inner independently committed Employee save. Old members remain immutable; new snapshot can record null |
| Recommendation/impact/replanning adapters, schedule/search/read projections |Strict nullable Home Crew observation; unassigned people remain searchable/selectable explicitly. No HomeCrew-based attendance, eligibility or fabricated default-Crew inference |
| React employees/workspace-data/workbench-state/employee-week-data, day editor, daily evidence, details/Foreman labels |`number | null`; display Unassigned, preserve real employee ID. Complete week validator accepts explicit null but still rejects missing/malformed fields. Empty select maps to null, never Number("")/0 |
| Rust fixed roster commands and shared saved-worker contracts |Required nullable response field with strict positive-ID validation; serde Option alone must not silently accept a missing required property. No arbitrary path/SQL/URL. Current generic JSON bridge is not sufficient proof |
| Foreman/driver/Level |Active and ForemanEligible independent of Home Crew; company dated driver evidence separate; Level1/2/3 unchanged. Clearing Home Crew does not clear an appointment, certification, availability or real dated assignment |

All existing employee mutation paths must coordinate with the future aggregate
revision. Employee Week shows explicitly assigned workers even when their current
Home Crew is null. Old staffing detail shows its stored Home Crew observation,
not a join that rewrites history to today's roster. HomeCrew queries remain useful
roster filters, not the sole eligible employee universe.

### Migration preflight and transaction protocol (proposed, not executable code)

1. Admit only an explicitly registered **new synthetic test profile** for the
   first implementation qualification. Verify exact root/UUID, approved old build
   and schema21 migration/table/object fingerprint. Production migration remains
   closed; unknown custom objects/attachments or incompatible lineage block.
   Reject malformed/out-of-contract existing IDs or nonpositive HomeCrew values;
   do not repair them with null,0 or a fabricated Crew during this migration.
2. Before taking a maintenance transition, prove no unresolved application state:
   data/draft-recovery/profile/pending.json and restore-pending.json,
   db-recovery/current.json, and the **WebView** key
   `rigarus.day-editor.pending.v1.<profile>` are distinct sources. Check only
   approved owned profiles; inaccessible/unknown state blocks. Database receipts
   alone do not prove that no external request exists. Never read protected130D10.
3. Close/drain supported application writers and hold a lifecycle-wide profile
   maintenance lease before starting the new sidecar/HTTP routes. Draft operation
   guards alone do not satisfy this. Already-running older sidecars must be
   normally closed and verified; a lease unknown to them is not coordination.
   If supported writers cannot be accounted for, stop. Unknown third-party
   writers are not assumed safe because SQLite has a lock.
4. On one dedicated migration connection, outside a transaction, inspect/verify
   current foreign_keys=ON; set OFF and read back. Set synchronous=FULL for this
   connection, retain its journal mode, then BEGIN IMMEDIATE. This reserves the
   writer before rechecking input/history. Never change a global default or
   delete WAL/SHM. The FK-off connection must never enter a general connection pool.
5. Before DDL, reuse verified_upgrade_backup/verified_copy's **Online Backup**
   primitive under that reservation, using a separate pinned read connection.
   Require unique exclusive output, bounded deadline/space, integrity/FK, complete
   schema/row/sequence digest and matching profile/history; independently finalize,
   flush and verify a pre-migration schema21/v1 recovery point using frozen21
   metadata helpers. Keep it on failure/success. No unverified ZIP is a safety point.
6. Inventory the exact known CREATE SQL, column order/types/defaults/checks,
   FK definitions, indexes, triggers, views and sqlite_sequence. Capture three
   explicit indexes, four immutable member triggers, both automatic PK indexes,
   and external **WeekendConsentRoster/WeekendConsentSavedContext**. Additional
   unknown dependencies block rather than being guessed by a text-rewrite utility.
7. Within the same transaction, temporarily drop the two external dependent
   triggers, construct new tables with reviewed literal DDL and unused fixed
   temporary names, copy explicitly named columns, compare every old row/storage
   value, drop each old table and rename the corresponding new table to its final
   name. Do not rename the old table first. Recreate explicit indexes and immutable
   triggers from reviewed SQL, and recreate the external triggers after all
   dependencies exist. No interval is visible to other writers as committed data.
8. Preserve sqlite_sequence high-water marks, including a value above the largest
   current ID. Do not reset it to max(Id); implicit PK indexes come from the
   original constraints. Verify unchanged unrelated schema SQL and exact known
   target differences. The probe's observed43 tables include sqlite_sequence;
   application table count is42.
9. Create the approved new profile/skill/history/receipt tables and explicit
   migration-baseline observations. Never infer tags from Level/Crew/driver or
   invent employee business numbers. Existing employees may receive a labelled
   current baseline profile revision1, not fabricated past change events.
10. Append the actual N migration marker **in this same transaction**. Run FK and
    integrity checks, compare all old-table row digests/JSON bytes/IDs/sequences,
    validate all new constraints and expected schema fingerprint. Commit only if
    every assertion passes; any copy/index/trigger/audit/marker/check failure
    rolls the whole transaction back. Execute statements individually: Python
    executescript's implicit-commit behavior must not escape this boundary.
    Before COMMIT, flush the attempt's expected post-commit complete digest and
    expected N schema/history, in addition to the old digest, safety SHA and
    request/plan IDs. If that pre-commit status write fails, roll back SQL.
11. After commit/rollback, restore and read back foreign_keys=ON; close the
    migration connection. Reopen through the new strict registry and recheck
    integrity/FK/schema/row preservation before admitting normal application
    access. Do not enable business writes after an uncertain validation result.

Old-table row/sequence equality is expected after successful DDL, **not equality
of the complete logical_digest**, which also includes schema SQL. Successful
N must have a different schema/full digest and an explicit allowlist of changes;
failed/reverted attempts must have the exact original complete digest. New
nullable snapshots/skill rows are separate intentional changes, never hidden
in a read-only invariance claim.

### Failure, interruption and retry boundary

One SQLite transaction protects schema+copied rows+new metadata+marker; external
safety archives are independently durable. Do not copy or replace an active DB
file for a migration. Before commit, SQL failure/cancellation must roll back;
after commit, cancellation cannot imply undo. Do not automatically downgrade a
committed N database or overwrite it from the pre-migration backup. The safety
point remains available for a separately approved recovery procedure.

Future startup classification: exact21 fingerprint/history → old dataset and
failed/uncommitted migration; exactN fingerprint/history plus expected preservation
proof → committed candidate; mixed/unknown/history mismatch or unreadable status
→ **MigrationBlocked**, no blank initialization or ordinary writable startup.
Use the same migration attempt UUID and safety-backup identity on retries. A
small durable migration-attempt record should bind UUID, old profile/history,
safety SHA, proposed N and phase; it is **not** the153 replacement journal and
must not use/retire its current.json. Write status atomically/flush; a status
write failure after DB commit means verification/status repair, not rerunning DDL.
Next-start behavior must compare actual schema and digests, not just the label.
Two subsequent starts must be idempotent. New status files are excluded from
backup coverage unless explicitly versioned; no disaster-recovery-complete claim.

Post-commit verification must match that flushed expected post-commit digest
before any ordinary writer is admitted. Persist verified-ready status before
HTTP/business access. After normal writes have legitimately occurred, a terminal
attempt is historical proof, not a demand that the live full digest equal its
old activation digest. Unknown/nonterminal status still blocks. SQLite may need
its own hot-journal/WAL recovery under maintenance before classification; do not
use immutable=1 to inspect an active interrupted database or delete its journals.
Missing DB plus an active attempt must never initialize an empty workspace.

Design probes exercise exception rollback and SQLite connection reopens only.
Actual process termination, power loss, durable-flush faults and Windows old/new
binary restart qualification remain NOT RUN. [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html)
is a mechanism reference, not a guarantee against broken storage or host failures.

## B. Employee and skill aggregate model — recommended, pending approval

All proposed tables use stable IDs, explicit FK RESTRICT and bounded strict
values. Names below are design names; none exists because of this review.

| Entity | Keys, fields and history semantics |
| --- | --- |
| Employees |Existing ID and scalar fields; only HomeCrewId nullability changes. No automatic membership, attendance, Level or Driver rewrite |
| EmployeeProfiles |EmployeeId PK/FK; nullable business EmployeeNumber/NumberKey, versioned normalizer, positive aggregate Revision. Unique nonnull NumberKey across active **and inactive** employees; no reuse by deactivation |
| EmployeeProfileChanges |Append-only EmployeeId+Revision UNIQUE; eventKind MigrationBaseline/Create/Update, before/after scalar observations, source/request/timestamp and selected tag IDs. Whole aggregate revision controls concurrent saves |
| SkillTags / SkillTagChanges |Stable TagId, display name, normalized unique binary key, Active, Revision and normalization-policy version. Append-only old/new name/state snapshots. Deactivate, no destructive delete/automatic merge |
| EmployeeSkills |EmployeeId+TagId PK, FKs, bound to aggregate revision; live membership only. Removing membership appends history first/in same transaction, not destruction of old change rows |
| EmployeeSkillChanges |EmployeeId+aggregateRevision+TagId+operation, referenced profile change; Add/Remove with observed tag label/revision. Migration invents no skills. Historical names stay observable after tag rename |
| SkillPresets |Stable PresetId, unique normalized name, Active, CurrentRevision; optimistic expected revision |
| SkillPresetVersions / PresetMembers |Immutable (PresetId,Revision) and (PresetId,Revision,TagId); explicit tag set and name snapshots. Current head/version references validated atomically (deferred FK if needed). Editing creates a new version; old versions stay |
| EmployeeSaveReceipts (recommended internal contract) |Unique request UUID, profile UUID, canonical payload SHA, employee ID/revision, exact committed result/timestamp; immutable. Same ID+same payload returns original result; mismatch rejects. No new external request journal inferred |

Applying a preset **adds** its reviewed tags to the current form's explicit set;
it does not remove manually selected tags. Save records the applied preset ID,
revision and resolved tags as provenance, never as a live employee→current-preset
binding. Later preset edits do not change employees. Inactive tags already on
an employee remain visible/history-preserved; no newly added inactive tag is
silently accepted. Unknown/new tags need explicit creation confirmation.

Employee create/update, explicitly confirmed new tags, current memberships,
profile/skill changes and committed Save receipt belong to **one connection,
one BEGIN IMMEDIATE**. Revalidate profile/employee expected revision, Crew,
number/tag uniqueness, catalogue/preset revision and exact selected IDs there.
No calls to helpers that commit an Employee separately. Independent catalogue or
preset editing has a separate explicit Save. A failure in any component leaves
none of that employee operation committed. It never updates other employees.

### Proposed matching policies and alternatives

These are recommendations requiring the [owner decisions](2026-12-04-issue-169-owner-decisions.md),
not confirmed production defaults. Only Python owns canonical keys; React/Rust
validate shapes and display the returned key identity, not a second normalizer.

- Employee Number: separate optional **text** from internal integer ID. Recommend
  outer Unicode-whitespace trim, NFC display, `NFC(casefold(display))` comparison,
  preserving internal spaces and leading zeroes. Blank maps NULL; never CAST to
  number. Proposed display limit64 characters. Case-sensitive comparison is a
  viable alternative if owner identifiers distinguish A01/a01; choose once.
- Employee Name: retain current100-character contract; use a separate NFC,
  whitespace-collapsed casefold comparison only to flag **possible duplicates**.
  Names are not unique IDs. Same name without business number requires review,
  not automatic merge, update or unconditional rejection. Future175 repeats
  need their own original-file/row/receipt matching contract.
- Tag/Preset name: recommend NFC, trim and collapse Unicode whitespace runs to
  one space, casefold comparison followed by NFC; display retains case. Proposed
  limit64 characters, disallow control/bidi-format characters and pipe reserved
  for future bulk tokens. SQL BINARY uniqueness on stored keys, not SQLite's
  ASCII-oriented NOCASE as a substitute for Unicode processing.
- `Tower`, ` TOWER ` collide; decomposed/composed Café collide. `Tower`/`塔工`
  are **not automatically equivalent**; full-width A/ASCII A remain distinct
  under NFC. NFKC could merge compatibility characters but may merge intentional
  labels; not recommended implicitly. Known synonyms should be resolved by
  choosing the existing tag; optional explicit alias management is a separate
  owner choice, not an NLP/translation guess or a semantic-uniqueness guarantee.
- Pin normalization policy and Unicode data version. Probe Python3.13.7 has
  Unicode15.1.0. A future interpreter change must not silently recompute persisted
  keys; run a collision report and reviewed policy migration first.

The [Unicode normalization specification](https://www.unicode.org/reports/tr15/)
distinguishes canonical/compatibility equivalence; [Python casefold](https://docs.python.org/3/library/stdtypes.html#str.casefold)
is for caseless matching, not synonym recognition. The runtime's actual data
version is recorded separately from the current online standard.
See also [SQLite collation scope](https://www.sqlite.org/datatype3.html#collating_sequences)
and [sequence high-water behavior](https://www.sqlite.org/autoinc.html).

## C. Backup and recovery compatibility contract

| Data/format | New reader/writer recommendation | Restore authority |
| --- | --- | --- |
| Genuine schema21/v1 archive |Freeze21 migration list/object/DTO validators, retain read-only Inspect/Verify; never mutate old archive, app version or manifest| Verification-only text, NoneSyntheticOnly, ExcludedUnapproved and disaster_recovery_complete=false stay unchanged |
| Existing live schema21 |Recognize exact21; pre-migration v1 safety point under reviewed maintenance. No silent upgrade of arbitrary customer profile| Migration authorization and external-state proof independent |
| Live N / candidate22 |Explicit schema registry; new tables/null DTOs all supported before writable admission| No compatibility inferred merely from integrity=ok |
| N backup |Propose separate **rigarus-sqlite-backup-v2**, exact N migrations/schema hash and actual approved build/version; old v1 parser must reject it| Keep synthetic-only/no complete-DR claim; do not advertise excluded external state as included |
| N synthetic restore |Separate versioned eligibility/registry for N→N, same controlled fresh-lab constraints and closed production gate| Not implemented/approved here; preserve21 eligibility semantics. Do not replace the single SCHEMA_SHA to make both pass |
|21→N restore-and-migrate / N→21 downgrade |Refuse unless a later reviewed staged compatibility protocol exists| NOT RUN / outside PR A; no dropping histories or reassociating lineage |

The future v1 verifier must not import a mutable CURRENT_HISTORY for all archive
versions. Separate a fixed21 decoder and a new strict N decoder behind a
whitelisted format dispatcher. A schema/app/build mismatch fails closed before
activation. Copy every actual table/index/trigger/sequence through Online Backup;
all new internal employee/profile/skill receipts are database coverage, whereas
WebView preferences and external pending/status files remain excluded.

Important discovered boundary: single-day editor pending is in WebView local
storage, while Draft Apply/Restore pending is in profile files. A database-only
safety snapshot cannot inventory/protect every unknown WebView profile. C0 must
define a reliable absence/admission proof; for first synthetic implementation
use a newly paired isolated WebView with known state. **Production migration is
blocked when that proof cannot be made.** No real/unknown recovery state was
read during this review. No automatic resolution, deletion, archive retry or
request rekey is a migration step.

Current21 Tauri initializer/snapshot code refuses an unknown migration marker
without changing the probe DB. That is source-level evidence only. Very old
historical WPF `SqliteDemoProjectStore.Initialize` calls EF Migrate and has no
equivalent explicit exact-history guard at that call site. Do not promise every
old binary refuses safely. Never open N with that unsupported executable; exact
supported old package refusal and profile isolation need future qualification.
No .NET code or recovery protocol is modified here.

## D. Future API and compact UI contract

People → Employees → New Employee remains one existing-style Dialog. Fields:
Name; optional business Number; Home Crew with **Unassigned (optional)**; existing
explicit Level1/2/3; searchable multi-select tags; optional preset; Foreman
Eligibility; Active. Driver Approval is separately observed Unverified/dated
evidence, never a checkbox auto-filled by a tag.

Zero Crew is a legitimate state: New Employee enabled, Unassigned selected and
short “You can assign a Home Crew later” help. A failed Crew/tag load is Retry
with an error, not a fake empty catalogue. Search returns exact IDs plus optional
numbers; duplicate suggestions show distinct IDs and never replace another row.
Tag search can offer explicitly confirmed “Create skill”; keep a pending new tag
in the form until the aggregate Save so Cancel creates nothing. Preset selection
shows the added chips and its revision; no separate giant manager or new module.

Proposed fixed authenticated commands: employee context/search, catalogue/preset
search and explicit save, employee aggregate save, and original Save receipt
read. No database path, arbitrary URL/SQL, new scheduler writer or cloud request.
The backend revalidates all constraints; frontend checks only help the user.
Create may omit HomeCrew and obtain explicit null; update is a complete aggregate
requiring a present nullable HomeCrew property and expected profile revision.
Responses echo profile/request/protocol, exact employee ID/revision and bounded
typed tags/preset observations. A scalar/generic old-roster request must not
silently overwrite tags or bypass aggregate revision/history. Retain compatible
read routes; coordinate/version every write consumer before switching.

Save once, disable reentry; known rejected/no-write errors identify the field
and preserve edits. Unknown transport outcome is not Saved or definitely Failed:
retain original request in the active workflow, query its receipt, no new UUID
or blind Save. Committed+refresh failure retries reads only. Receipt is evidence
of that transaction, not an assertion that the employee is still current later.
PR A does not introduce a general external recovery journal; durable whole-batch
original-input recovery is175's separate contract. Restart/unknown-create recovery
limits must be qualified before claiming that behavior supported.

After confirmed Save, reload/search by returned EmployeeId, show the selected
employee/calendar/details and saved tag set; changing current Home Crew does not
edit old calendar/history/dated assignments. Cancel/Escape before dispatch writes
nothing and returns focus; after dispatch closing is not transaction cancellation.
Loading/error state is keyed to the current entity/review, late replies ignored.
Use compact existing controls, named chips/scroll regions, Tab/Shift+Tab/Enter/
Space/Escape and focus return. Actual480/613px/Narrator/DPI tests remain future.

Proposed engineering bounds for review: names use existing100, number/tag/preset64
characters; at most50 selected/new tags per employee; bounded100-result search
pages,256KiB save and1MiB response. These are proposed limits, not hidden customer
policy or changes to existing30s UIA choice/12s exit budgets.

## E. Remaining risks and release/development decision

The [acceptance gate](../acceptance/2026-12-04-issue-169-migration-gate.md) separates
15 final design assertions, nine existing tests, initial invalid experiments
and future product/native tests. No new migration entrypoint, employee feature,
backup v2 or recovery change is implemented. A probe schema hash is not an
approved new production fingerprint.

**Review disposition: Ready with conditions.** Recommend owner approval of this
bounded architecture and the C0-first sequence, subject to explicit choices in
the [decision sheet](2026-12-04-issue-169-owner-decisions.md). Do not approve a
monolithic PR A migration/UI release before C0 and its native/compatibility gates
are qualified.175 waits A's human merge and applicable acceptance. WorkItem skill
minima, chain Apply, production Publish, exports and customer migration remain
out of scope. No merge,Issue closure,Release,host change or130D10 operation.
