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
