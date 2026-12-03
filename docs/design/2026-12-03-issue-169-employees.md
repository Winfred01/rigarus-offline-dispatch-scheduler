# #169 — independent employees and skill foundation

## Design Compliance Checklist

Status: **design review; product implementation BLOCKED**. The December3 owner
request adds Bulk Add Employees to169, but expressly does not accept168 or
authorize production migration. Fetched main:
`42d217b6baf97f3b902d93b4030d660845f5c0d4`, human merge174. Main CI243 passed;
168 remains open, its issue comments contain no acceptance, and its current
[matrix](../acceptance/2026-12-02-issue-168-ui-parity.md#acceptance-gates) still
records owner stage-one acceptance PENDING. PR174 also retains that distinction.
No open implementation PR was found. Human merge is not stage-one signoff.

This isolated branch `codex/issue-169-employee-design` changes documentation only.
Root README and untracked owner documents are preserved. Repository is public.
No production/synthetic database, schema, runtime gate or application file changes.

### Sources read in this session

| Source | Last-changing revision / identity | Sections actually inspected |
| --- | --- | --- |
| AGENTS / DEV-DESIGN-CHECKLIST | 880c79b / d3b9bea | Complete instructions; resumed sources, decision authority, isolated slice, review and evidence |
| 00-PROJECT-PLAN / 09-DELIVERY-PLAYBOOK | 73f5813 | Current Preview order, engineering versus acceptance/production gates |
| 02-ARCHITECTURE | c98e6df | Employee Week, daily evidence, typed search, preview and recovery boundaries |
| 03-DATA-MODEL | b20bd30 | Schema21, staffing snapshots, immutable versions/receipts, migration compatibility |
| 05-DEMO-ACCEPTANCE / 10-CLIENT-DECISIONS | 73f5813 | Existing employee/Level/independent qualifications, native/offline and A/B/C limits |
| 168 matrix / PR174 / Issues168,169,25,28,99 | Current main / current GitHub | Explicit predecessor, Pending stage signoff, independent Level/driver/qualification and Full Day compatibility |
| Employee/UI/API/store, project bulk/import, staffing/history/backup sources | main42d217b | Actual constraints and reuse inventory below |

All files existed and were readable. Checkout mtimes: December3 09:31:46 UTC;
these are checkout times, not approval dates. Exact metadata retained locally.

Google Drive canonical November24 DOCX identity rechecked:14,768,876 bytes,
modified November24 23:15:38.711 UTC, SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Local bytes match. **L17/image69 and L20/image72 were freshly extracted and
visually inspected with their adjacent explanatory text**. They show concepts,
not implemented EXE evidence; pagination was not verified. Originals stay local.

L17 supplies the employee-directory/month-calendar structure, not permission to
implement its recurrence/leave concepts. Its Bulk Upload Availability is a
different workflow from the newly requested Bulk Add Employees. L20 distinguishes
Home Crew from actual dated staffing; its historical AM/PM defaults do not
override99's Full Day decision or authorize new half-day functionality.

### Requirement and authority map

| Requirement | Authority | Existing implementation / needed change |
| --- | --- | --- |
| Zero-Crew employee creation; optional Home Crew | Confirmed owner scope, product gate unresolved | New employee button requires crews; form/API/store/core table require a positive HomeCrewId. All layers must change together. |
| Reusable multi-tags and optional presets | Confirmed scope | Missing catalogue/relations/version history; separate from Crew and verified qualifications. |
| Optional business Employee Number | Confirmed separate from internal ID | Missing field; exact matching/normalization rules proposed below, not production defaults. |
| Bulk paste/CSV/TSV/XLSX/template/review/Create Only | Confirmed new scope | Separate dependent [bulk slice](2026-12-03-issue-169-bulk-employees.md), not project bulk with field names changed. |
| WorkItem tag minima and scheduler validation | Subsequent169 scope | Remains independent; do not add a second algorithm or treat tags as dispatch approval. |
| Compatible migration, no historical loss | Confirmed constraint; mechanism needs review | Three existing NOT NULL definitions plus backup/schema contracts require explicit compatibility design. |

## Actual implementation and compatibility inventory

- `employees.tsx`: New disabled when crews are empty; Home Crew/Level required;
  Level starts at0 (unselected), Foreman eligible false, Active true. There is no
  business employee number, tag picker or preset. Do not invent Level1 as default.
- `roster.py`, `roster_api.py`, `roster_store.py`: integer home crew; API rejects
  null; save verifies Crew existence in BEGIN IMMEDIATE. Search already uses a
  LEFT JOIN, but its projections/types and displays assume non-null.
- `storage.py`: Employees.HomeCrewId and AssignmentStaffingMembers.HomeCrewId
  are NOT NULL foreign keys. `day_migration.py`: DayDraftMembers.HomeCrewId is
  also NOT NULL. `staffing_persistence.py`/`day_draft_store.py` copy Home Crew
  into those historical snapshots. Merely removing the button/form requirement
  would leave later saves broken.
- `workspace-data.ts`, `workbench-state.ts`, `employee-week-data.ts`, staffing,
  day editor, calendars, search and Foreman labels assume a numeric Home Crew;
  Employee Week explicitly rejects null. Audit Python snapshot metadata,
  nullable propagation and Rust complete-response checks too. Never substitute0,
  create a fake Crew or render “Crew #null”.
- `foreman_store.py` validates active/eligible independently of Home Crew.
  Preserve that rule, appointment revisions and four-event lifecycle. An empty
  Home Crew neither appoints a Foreman nor changes company-driver evidence.
- `backup_format.py` v1 is schema21 with21 exact migrations; `db_recovery.py`
  pins an exact schema digest. A newer schema cannot silently pass those old
  compatibility contracts. Original manifests, sealed versions and payload JSON
  must not be rewritten. Protected130 D10 is never an upgrade test fixture.

## Proposed foundation contract — PR A

One focused product PR after explicit168stage acceptance and design review.
No code or migration is supplied by this design-only PR.

### Operator flow and UI states

Keep People → Employees, the existing directory/calendar and compact controls.
New Employee and Bulk Add Employees are adjacent real entries once implemented;
do not expose a working Bulk entry before PR B exists. Reuse Dialog, fields,
search, focus outline and status conventions. No separate employee-management app.

Single form: Name; optional Employee Number (business label, never database ID);
Home Crew with explicit Unassigned; required existing Level1/2/3; searchable
multi-select Skill Tags; optional preset; Foreman Eligibility; Active. Driver
Approval remains a separate observed status, initially Unverified. No blank
certificate/driver field creates a positive evidence record.

No Crew is a legitimate empty-state, not an error or disabled New button. A
failed owner/tag load is an error with Retry, not an empty catalogue. Null Home
Crew displays Unassigned throughout availability/search/week/detail. Changing
Crew does not create attendance or change dated assignments. Preserve employee
selection/month where safe; discard late search/editor responses. Dirty Cancel
and Escape write nothing and return focus. All labels, chip removal, picker and
scroll areas must support keyboard,480px and Narrator; no stacked modal traps.

### Proposed data structures

Names are design identifiers, not implemented tables or a reserved schema number.

| Entity | Proposed constraints / audit |
| --- | --- |
| Employees | Stable existing Id; nullable FK HomeCrewId; retain name/Level/eligible/active/Unverified fields and old values. No hard deletion. |
| EmployeeProfiles | EmployeeId FK/PK; optional EmployeeNumber and normalized match key; positive profile revision. Unique nonblank number key only after matching-policy review. |
| EmployeeProfileChanges | Append-only revision, scalar before/after, source and UTC timestamp. Migration baseline is labelled baseline observation, not invented historic events. |
| SkillTags / SkillTagChanges | Stable ID, display name, unique normalized key, Active and revision/history. Proposed normalization: outer trim + NFC + casefold; no alias/certification inference. |
| EmployeeSkills / EmployeeSkillChanges | Unique employee/tag membership, FK RESTRICT and employee revision-bound snapshots; removal appends a change, never erases old snapshots. |
| SkillPresets / PresetChanges / PresetMembers | Unique label and positive revision; versioned tag set. Selecting a preset copies tags into the explicit employee selection; later preset edits do not edit any employee. |

Applying a preset **adds** missing tags; it does not silently replace manual
selections. Duplicates are one ID, not multiple memberships. Unknown names may
create tags only after explicit confirmation. Inline tag creation during a new
employee save is in the same transaction as the employee, relations and history;
failure must not leave orphan tags. Independent catalogue/preset editing has its
own explicit Save. No cascade deletion, auto skill backfill, certificate creation
or migration from Skill Level/Civil/Tower/driver labels.

Proposed employee-number policy: retain original text/leading zeros, trim outside
space, use an explicitly reviewed comparison key; no reuse of internal integer ID.
Case sensitivity, maximum length and no-number name-review policy remain for
owner design review. Reject ambiguous incoming “ID” mapping until clarified.

### Migration review gate

Observed local Python SQLite **3.50.4** rejects ALTER COLUMN DROP NOT NULL in an
in-memory probe without changing its table. Newer SQLite supports that syntax
from3.53.0; do not assume the packaged runtime has it. See
[SQLite ALTER COLUMN and generalized rebuild](https://www.sqlite.org/lang_altertable.html).
An ADD COLUMN-only migration cannot remove these existing NOT NULL constraints.

Proposed existing-runtime approach: separately approve a constrained transactional
rebuild of the three affected tables, preserving every old ID/value, FK, index,
immutable trigger, sequence and historical row; new skill/profile tables are
additive. This is **not** advertised as purely additive DDL. If the owner's
“Additive Migration” boundary excludes such a rebuild, stop and review an
alternative rather than weakening constraints or adding a fake Crew. A SQLite
runtime upgrade is a different dependency/packaging decision, not assumed here.

The exact reviewed migration must coordinate maintenance/writers, use the existing
verified Online Backup before DDL, perform the documented table-rebuild ordering
on an exclusive owned connection, restore FK enforcement, verify integrity/FK and
per-table semantic preservation, and atomically roll back any copy/index/trigger/
history failure. No writable_schema edits. Rehearse retry/reopen and previous
binary refusal on fresh synthetic fixtures, including nonempty staffing/version/
receipt data. Existing old history JSON remains byte-identical; new nullable
projections need strict version-compatible readers, not0 sentinels.

Backup creation/Verify and synthetic recovery compatibility must be explicitly
versioned/reviewed before accepting a new schema. Preserve reading of genuine
schema21 v1 archives; reject unknown/newer formats or recovery plans. Do not just
replace SCHEMA_SHA to make recovery pass or qualify153R13/R14/R19 by migration.
If this cannot fit a reviewable foundation PR, split a prerequisite compatibility
slice; keep employee writes blocked until it is human-merged and qualified.

### Implementation Plan after gates clear

1. Reinspect accepted168evidence, current main, reviewed normalization/number and
   migration/backup contracts; design commit before product changes.
2. Extend domain/API/store with explicit nullable Home Crew and strict revision
   checks; create catalogue/preset/history storage. Reuse connection-scoped
   helpers so save is one BEGIN IMMEDIATE, not nested independently committed
   EmployeeStore saves. Check schema/profile/maintenance and expected revisions.
3. Update every nullable consumer listed above; only explicit dated actual workers
   participate in existing resource checks. Keep Pending/false flags and all
   production scheduling gates. Do not implement WorkItem tag minima yet.
4. Add fixed authenticated Tauri commands for employee/skill/preset operations;
   accept no DB path/SQL/URL; validate full bounded types, IDs, revisions/profile.
5. Implement the small existing-form extension; future Bulk B targets this saved
   contract only after A is human-merged. No .NET architecture restoration.
6. Run foundation cases1–6,18–20 in the [shared acceptance catalogue](2026-12-03-issue-169-bulk-employees.md#acceptance-catalogue),
   migration faults/old binaries, full cross-stack/packaged tests and true native
   synthetic GUI. Installation/offline/customer acceptance remain separate.

## Current verification and decisions needed

Source/figure/contract audit completed. Product cases NOT RUN; implementation
BLOCKED by unaccepted168 and unreviewed migration mechanism. No new GUI exists;
old screenshots/test counts are not relabelled as employee-feature passes.
Doc/privacy checks and exact-head CI are recorded in the design PR separately.

Owner review needs: (1) explicit168stage-one acceptance or an explicit sequencing
change; (2) compatibility-preserving table-rebuild/backup-version plan versus the
strict additive-DDL boundary; (3) employee-number/name matching and normalization
choices. Bulk editing of previously existing employees is not implicit in Create
Only. There is no permission request for routine synthetic tests or real data.
