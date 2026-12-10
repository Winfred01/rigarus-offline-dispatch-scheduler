# Issue 169: employee-first status and preset ID parity repair

## Design Compliance Checklist

User's current priority: Employee foundation first, then175, WorkItem requirements,
scheduler/native qualification, portable ZIP and separate Release decision.
This slice only repairs the existing pure Employee preset selection contract.
No visual/layout/interaction redesign: L17/L20 images are not re-rendered here and
no new GUI acceptance is claimed. Reuse merged209 UI and217/218 validation.

Live base `09330b9f71fc41d665ef93ed8a383a4aa1532273`;215/217/218 merged,
219 Draft and paused. Issues168/169/175/167 remain open. Only219 was open;
no duplicate visible employee-fix worktree/task found. Isolated employee branch;
root edits, old CIM/S3 directories, frozen7bfed63 and219 are not changed.

Read current sources and relevant sections at 2026-12-10 UTC (December9 owner
timezone). Checkout mtimes are around03:09:24Z and are not approval timestamps.

| Required source | Last-changing commit | Relevant requirement |
|---|---|---|
| AGENTS | 880c79b64f058d3f68dd164c84a337e22113392f | one approved slice, no native bypass |
| DEV-DESIGN-CHECKLIST | d3b9bea778529c47bb502e59914cbdd0100697a0 | plan before product edit, exact-source checks |
| 00-PROJECT-PLAN | f03594c6b0eed646826c5dbd410b7e38f4852ca3 | employee/storage and independent authority |
| 09-DELIVERY-PLAYBOOK | 73f5813d37335164dfba9592c3c5171c9fe7bebe | qualified delivery vs engineering |
| 02-ARCHITECTURE | c98e6df34025cdd85500093853a265eb265abc4d | typed read-only history and source identity |
| 03-DATA-MODEL | b20bd30256334c1284dac3753fbb275b24104ebf | frozen schema21 and source snapshots |
| 05-DEMO-ACCEPTANCE | 73f5813d37335164dfba9592c3c5171c9fe7bebe | native/UAT/installation are separate |
| 10-CLIENT-DECISIONS | f03594c6b0eed646826c5dbd410b7e38f4852ca3 | preserve existing business defaults |

Also inspected merged209 foundation implementation plan, S1 Employee Save,
S3 descriptor/schema inventory, schema_registry, roster domain/API/store,
employee form/foundation/week-data and their pure tests, backup/version contracts,
CIM215 source delivery and its unsigned owner-request, latest issue comments.
168 Accepted with conditions7406210865 and priority7502895686 supersede its old
body's Pending text. Do not restart stage-one acceptance as a new prerequisite.

## Actual employee gaps at this baseline

| Capability | Implemented evidence | Remaining gap |
|---|---|---|
| Employee scalar CRUD | roster_store.EmployeeStore.save and existing employees.tsx legacy route | only existing Crew scalar fields; no aggregate revision/skills/receipt |
| Optional Crew | roster.EmployeeDraft accepts None; employee-foundation.emptyEmployee/labels and week-data accept null; LEFT JOIN/unassigned search prepared | EmployeeStore.save refuses None before connect; Employees plus2 historical tables still NOT NULL |
| Tags | employee_foundation skill_name/prepare_skills and employee-form chips/new names | foundation_status returns empty catalogue; no registered SkillTags/EmployeeSkills tables or saved tag mutation |
| Presets | pure apply_preset/applySkillPreset value-copy union and selector UI | no persistent preset authoring/edit/deactivation or member store; no real catalogue |
| Employee number | pure normalization and preview fields preserve leading zeroes | no EmployeeProfiles or number uniqueness persistence |
| Atomic EmployeeSave | S1 design and test-only am1_employee_contract model | no production EmployeeSaveReceipt/aggregate audit transaction or native recovery path |
| Availability/search | existing ID-based daily controls and nullable readers | unassigned real rows cannot yet be created by schema21 writer; no new native proof |
|175 / WorkItem / scheduler | reviewed plans and existing base scheduling rules | dependent new storage, parsers, distinct-skill counts and integration not implemented |

Registry only SCHEMA21 at schema_registry.py:21/96; backup-v1 maps separately at97.
storage.py Employees:114–117 and AssignmentStaffingMembers:203–207, plus
day_migration.py DayDraftMembers:33–37 retain HomeCrewId NOT NULL. No DDL or
registry/version/backup/Restore change is allowed in this slice.

## First migration blocker, existing repair and authorization

Phase0 receipt7539319598 stops at external CIM participant observation, before
Guard/Worker/Request/Lab. Lost original HRESULT/context cannot be reconstructed.
Merged215 implements the default-closed one-query collector and pure83 history;
latest169 comments contain its unsigned request7546153856, not a new run grant.
No additional approved collector behavior change is needed/proposed here.

Construct7533974554 expired at **2026-12-09T22:58:53Z**. Its historical unconsumed
state does not renew it. At live review2026-12-10T03:07:03Z it is unusable.
A fresh separately verified CIM-OneQuery owner comment is required first; even
Captured/empty results cannot automatically prove formal participant exclusion
or resume Construct. Any later Construct needs a new specific grant.

The existing precise approval packet remains
[the merged unsigned request](2026-12-09-issue-169-cim-onequery-owner-request.md):
source14eaf049cb93c6e0c38a82aa8d58141d043d06f3; collector25124c7b… and
SafeEvidence057cc74c…; fixed private source-root digest and original non-admin
PowerShell7.6.9 context; one module-qualified Win32_Process/Sidecar-name query,
OperationTimeoutSec5, no fallback/retry, fixed fresh evidence root, then stop.
No ID/time grant is fabricated, no diagnostic directory/Guard is created.

## Independent safe defect and implementation plan

Existing frontend applySkillPreset validates safe-integer membership but omits
strict positivity. With malformed active catalogue entry id0 or a negative id,
it returns those IDs. Backend positive_id/apply_preset reject them. This is a
validation mismatch, **not evidence of a bad saved row**; saved catalogue loading
is currently closed. User allows ordinary pure validation repairs independently
of the blocked database path.

1. Run original employee-foundation.test.mjs only, using existing Node.
2. Add actual-source RED zero/negative raw-member regressions and a bounded
   generated-input parity oracle. No database/HTTP/component rendering.
3. Validate all raw selected/preset members against existing safe positive ID and
   active membership before deduplication. Retain preset identity/revision,
   ordered union,50 UNIQUE cap, copy independence and error text. JS cannot
   distinguish numeric1.0 from1; do not fake Python-type semantics for JS numbers.
4. Use exact pure Node tests plus existing pure Python217/218 regressions only;
   no general suite, build, Worker, CIM or SQLite. Existing locked Prettier/
   TypeScript if available; no install/update. AST/strictUTF8/diff/privacy checks.
5. Commit/push one Draft employee fix; update169 with this source-backed gap list,
   real results and one pending CIM approval. Keep219 untouched and paused.
6. Stop at human review; no175/storage activation or dependent native task.

All three global flags remain false. Descriptor NOT GENERATED; S3-A NOT RUN.
No customer data,130D10, S3-B, Restore, production Apply/Publish, merge or Release.
