# PR A: employee/skill implementation without unauthorized migration

## Design Compliance Checklist

Owner's current task and [priority decision7502892306](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7502892306)
authorize independent product UI/validation/pure logic/tests now.168 stage one
was Accepted with conditions; it is not reopened. This supersedes prior PR A
implementation holds only within this task. Three-table migration remains gated.

Fetched main `798d89f5fe23e0a5419249d51e50b8c4f77da894`;206/208 merged. A-S1
only has design commitca995f4 in its isolated branch; it is not continued here.
Root README/design edits, old frozen962c229, occupied release and221 historical
evidence files are preserved. No Pipe experiment becomes a PR A dependency.

Read AGENTS, DEV-DESIGN-CHECKLIST,00 plan/09 playbook/10 decisions,02 architecture,
03 data/05 acceptance, Issues168/169/175 and latest priority comments, December3
employee design, December4 migration/owner decisions, S1 Employee Save and S3
migration/inventory/approval. Reviewed current roster API/domain/store, Employee
Week, SQLite/schema registry/backup boundaries and Rust/React transport.
Historical Pending labels in those documents are not current owner decisions.

Original L17/image69 and L20/image72 were visually re-inspected from existing
local-only extracts: employee directory plus month context, Home Crew reference
separate from actual staffing. They are interaction concepts, not current native
acceptance. Preserve existing Rigarus styles/controls and directory/calendar;
no new design system, invented data, qualification badges or false availability.
Frontend skill's app-screen rules apply to labels, density, keyboard/focus and
honest loading/empty/error states; owner's existing design overrides style draws.

| Requirement | Actual implementation at baseline | Authorized next work |
| --- | --- | --- |
| New Employee with zero Crew | Button disabled; DTO/store require positive Crew | Open editor, nullable input/validation, explicit storage refusal without DML |
| Search/edit/calendar unassigned | LEFT JOIN exists; types/labels assume int | Nullable read/display/strict parser preparation; no historical row rewriting |
| Skill tags/numbers/presets | No tables, API or UI | Real pure domain policies, searchable selection/preset union logic, honest unsaved form fields and backend read-only preview |
| Existing Crew employee Save | Real legacy scalar API/store | Preserve live persistence; no ignoring extended fields or fake success |
| New aggregate persistence | Missing approved schema/receipt/native recovery | Remains blocked; exact next approval below |

## Implementation Plan (before code)

1. Backend pure `employee_foundation.py`: approved NFC/casefold policies, optional
   business number/leading zeros, explicit new tag selection, catalogue matching,
   preset union-copy behavior and qualification independence. No SQLite/DDL.
2. Fixed read-only capability/preview operations under employee router, using
   schema21 query-only reads. Report upgrade required for nullable/number/skills;
   do not expose a fake persisted catalogue. Never ignore new fields in old Save.
3. Nullable roster domain/API input; null saves explicitly refuse before DB write
   while schema21 is supported. Add fixed Rust bridge commands; no arbitrary path,
   SQL, WebView/Store/bootstrap, Apply/Restore/Publish or maintenance change.
4. People → Employees keeps real directory/calendar. Compact form adds optional
   Crew/number, searched skills, explicit unsaved new tags and preset union logic.
   New remains available with zero Crew; upgrade-dependent save is visibly blocked.
   Existing scalar saves use actual backend result. Saved-but-refresh-failed is
   distinct from save failure; unknown transport outcomes never prompt blind Retry.
5. Pure/API/schema21 regression, TS form/selection and nullable week tests; build,
   formatting, privacy and bounded UI review. New isolated schema21 fixture setup
   is allowed; no three-table DDL, new schema registration or descriptor execution.
   Record native/GUI/installation limitations separately and request only the
   missing migration/persistence authority.

## Exact next migration/persistence approval (not executed)

The fastest complete path is **not another Pipe run**. It is a separately scoped
schema/backup slice followed by aggregate persistence, from the reviewed S3 plan:

1. Authorize a constructor-owned fresh synthetic schema21 fixture only. Resolve
   the S3 identity issue with approved stable-handle versus content checks first;
   do not weaken it here or retry descriptor construction under old authority.
2. Review/freeze a symbolic N descriptor before executing qualification. Exactly
   rebuild Employees/AssignmentStaffingMembers/DayDraftMembers HomeCrewId nullable;
   preserve every old PK/rowid/value and all original positive HomeCrew values.
   Preserve all index/PK/FK/check/unique objects, Employees sqlite_sequence high
   water, four member immutable triggers and both external WeekendConsentRoster/
   WeekendConsentSavedContext definitions. No Crew0 or historical JSON rewrite.
3. Independently approve additive foundation storage: EmployeeProfiles (optional
   number/key, aggregate revision), SkillTags, EmployeeSkills, SkillPresets,
   SkillPresetMembers, append-only profile/tag/preset snapshots and
   EmployeeSaveReceipts. Final literal definitions/constraints/ordered SQL and hash
   must be reviewed, not dynamically accepted from this list. Number/tag policies
   reuse approved D3/D4; baseline audit is explicitly a current observation.
4. Fixed migration connection: continuous constructor-owned external exclusion;
   FK policy set/read back before BEGIN IMMEDIATE, not conversion of S2's FK-ON
   transaction. Independent schema21 Online Backup/Verify before DDL under held
   exclusion. One transaction for reviewed table rebuild/objects/version history.
   Precommit failures roll back; COMMIT Unknown uses read-only descriptor/history/
   complete logical digest and original request, never automatic Restore/retry.
   All three authority flags remain false; this is lab-only, not old-profile grant.
5. Preserve frozen schema21/backup-v1 readers/Manifest hashes. Independently
   register only approved N descriptor/new backup reader after qualification;
   old clients must refuse N. Production SQLite3.50.4 stays unchanged; matched
   isolated3.54.1 lab runtime must be requalified on the actual new worker image.
6. Then authorize EmployeeSave-specific aggregate transaction/receipt and bounded
   original-request persistence/resolve, per S1. Same ID+payload returns exact
   result; mismatch blocks; employee+new tags+memberships+audit+receipt commit
   together. Exact receipt proves outcome after lost response; two reopens never
   resubmit. DayEditorReceipts cannot be reused. Preset edits never rewrite people.

Required future evidence: empty zero-Crew save/reopen, nonempty old FullDay/Legacy
history and positive Crew preservation, exact IDs/JSON/sequences, nullable member
propagation, copy/index/trigger/FK/disk/COMMIT faults, duplicate numbers/tags,
preset edit isolation, partial aggregate rollback, Unknown/two reopens and exact
request counts. Unit/API/SQLite/packaged/native/GUI/installation evidence remain
distinct. This PR will not execute that matrix or claim the full feature done.

Existing-user profiles additionally require separately approved S3-B writer and
WebView/old-client qualification. A new-profile lab success cannot grant that.
#175 waits for qualified merged PR A; WorkItem skill counts and actual scheduler
constraints are separate subsequent slices; ZIP waits for those user workflows
and real Windows end-to-end qualification, not unrelated Pipe investigation.

No schema/migration/C0/C1/backup/Runtime/153 changes, customer data,130 D10,
production Apply/Publish, automatic merge or Release in this implementation.
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
