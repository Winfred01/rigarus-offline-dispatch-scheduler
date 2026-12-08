# A-M1 — S3 identity candidate and employee persistence contract

## Design Compliance Checklist

Owner's current A-M1 instruction authorizes source review, test-only correction
candidates, static descriptor checks and pure contracts. It does **not** authorize
a build, native run, SQLite connection, DDL, new Lab/Request/Guard or migration.
Baseline fetched December7: `798d89f5fe23e0a5419249d51e50b8c4f77da894`.
PR209 is still Draft/unmerged at `08ca359c4a4b6563807cc58533007daca11e3cae`.
This independent main-based worktree does not include or modify209. Root user
edits, frozen worktrees and historical records are preserved.

Read AGENTS, DEV-DESIGN-CHECKLIST,00 plan/09 delivery/02 architecture/03 model/
05 acceptance/10 decisions, Issues168/169/175, PR198/199/200/202/209; S3
architecture, inventory, descriptor and identity diagnosis/observation reports;
S1 Employee Save and209's foundation implementation plan. Reviewed actual
migration/launcher, Image.file_id, registry, compatibility, roster Store and209's
pure employee_foundation source.168 acceptance and approved number/name rules
are not reopened. No UI change; L17/L20 comparison is N/A for this source slice.
Detailed source revision/hash/read-time ledger remains local.

| Requirement | Authority / actual baseline | This slice |
| --- | --- | --- |
| Original failure | S3_IDENTITY_LOST; exact role/phase unconfirmed | Preserve; do not infer Size caused it |
| Stable object vs content | Current pins compares volume/file_id/size dictionaries | Test-only candidate; original runtime comparison unchanged |
| Fail closed | Held handle, ownership, path/ancestors, reparse/link protection | Negative Mock tests; no substitute live attestation |
| Three-table descriptor | Fixed23-step plan, strict21 admission before plan | Static tests only, no candidate N generated |
| Employee persistence |209 normalizers/UI are unmerged; tables/receipts missing | Precise proposal and pure request/receipt contracts, no repository/SQL |
| Execution authority | All three flags false | No native/build/DDL, CI requiring these not dispatched |

## Implementation Plan — committed before code

1. Add a test-only pure identity comparison candidate. Keep original full
   equality visible alongside stable equality and Size equality. Missing/malformed
   evidence refuses; no positive execution authorization. Exercise actual existing
   pins/O2 with Fake Native/Handle metadata and unchanged short-circuit ordering.
2. Add static descriptor assertions over actual constants/plan and source AST:
   exact three tables/copies, hidden member rowids, four immutable and two external
   triggers, three indexes, sequence preservation, strict source21 admission,
   pre-BEGIN FK policy and rollback. No SQL execution or target descriptor hash.
3. Add a pure proposed EmployeeSave request/receipt checker with no storage or
   dispatch port. It preserves original payload/identity, distinguishes missing
   proof from rejection and blocks conflicting evidence. Specify tables, unique/
   FK/revision/audit transaction and API boundaries below before any future DML.
   Reuse209's approved normalizer after human integration, not a second production
   normalizer or an unmerged dependency in main. Test its existing pure rules
   separately and report209 evidence separately from A-M1 tests.
4. Run only explicitly reviewed pure test classes. Deny SQLite/native/process
   entry points in new tests. Ruff, UTF-8, relative links, staged privacy/diff and
   read-only221-file hashes. No full discover, build, manual native tests or CI
   run containing prohibited operations. Use skip-CI commits and report NOT RUN.
5. Publish one Draft PR and169 update linking209. Submit separate Build and
   Construct approval packets, without inventing package hashes or owner IDs.

## Findings and correction boundary

`Image.file_id()` returns volume, file_id and size; S3 pins uses full dictionary
equality inside ancestor-first `all()`. Object identity and mutable content are
therefore conflated. Same volume/file_id with changed size is a demonstrable
false physical-identity refusal **in the model**, not proof of the historical
Windows cause. Microsoft documents file size separately from volume/file index;
file IDs have filesystem/reuse limitations, so IDs alone are insufficient.
[Microsoft file information contract](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/ns-fileapi-by_handle_file_information).

Container is pinned before profile creation/seed; source is pinned after seed,
before registration. First check follows FK policy and precedes BEGIN; second
check follows BEGIN; baseline digest and started.json follow those checks.
Missing started.json cannot distinguish these earlier failures. Original role,
ordinal, stable/Size equality and PreBegin/PostBegin remain Unknown. O2 supplies
these fields only for a future separately authorized run.

The minimum future runtime correction would be **S3-local only**: maintain live
no-delete handles, owner PID/creation/thread/session, path and ancestor binding,
link/reparse refusal, Lease/deadline/transaction checks; use stable identity for
held-object continuity and separately verify schema/Profile/history/full logical
digest at appropriate unchanged-data boundaries. Expected constructor directory
changes need an exact allowlist, not ignored contents. Keep Size in immutable
file/readback checks and diagnostics. No shared Image/C0/S2 change is proposed.
This PR does not activate that correction. A modeled stable match never proves
content integrity, writer exclusion or permission to construct.

## Employee persistence integration contract (proposed, not installed)

Nullable three-table N is only the compatibility foundation. A **separate**
reviewed additive descriptor/storage slice must define the following before Save:

| Entity | Exact proposed keys/constraints and lifecycle |
| --- | --- |
| EmployeeProfiles | EmployeeId PK/FK Employees RESTRICT; Number/NumberKey both NULL or both text; nonnull NumberKey UNIQUE across active/inactive; Revision positive; NormalizerVersion pinned. Existing employee baseline rev1 is marked MigrationBaseline, never invented historical skills. |
| SkillTags | Id PK; Name/NameKey NOT NULL; NameKey UNIQUE across active/inactive; Revision positive; Active boolean; pinned normalizer. No hard delete of referenced tags. |
| EmployeeSkills | PK(EmployeeId,SkillTagId), both RESTRICT FKs; current selection only, append-only audit stores original names/keys/IDs and before/after membership. |
| SkillPresets | Id PK; Name/NameKey NOT NULL unique across active/inactive; Revision positive; Active boolean; same name policy. |
| SkillPresetMembers | PK(PresetId,SkillTagId), RESTRICT FKs; applying a preset copies a union of selected Tag IDs, not a live employee-to-preset relationship. |
| EmployeeAudit / SkillTagAudit / SkillPresetAudit | Append-only Id, aggregate ID/revision, original RequestId, event kind, exact before/after JSON, normalizer/version; UNIQUE(aggregate ID,revision). Baseline explicitly distinguished from operator change; no rewrites to old staffing/history. |
| EmployeeSaveReceipts | RequestId PK in one exact Profile DB; Operation/DtoVersion/ProfileId, immutable canonical original PayloadJson/PayloadSha, immutable ResultJson/Outcome/RecordedAt; operation is EmployeeSave only, not DayEditorReceipts. Rejected may have no EmployeeId; committed result has actual ID/revision/audit and complete skill snapshot. |

Names are proposed logical names, not literal DDL or a reserved Schema22. Final
SQL, collations, limits, indexes, checks, null semantics and frozen descriptor need
separate approval. Use209's `employee-skills-nfc-casefold-v1`: optional64-character
number preserves leading zeros/internal spaces; tag/preset NFC/whitespace/casefold
policy and inactive-key protection remain as approved. No translation/NFKC or
Driver/Foreman/certificate inference. Proposed engineering bounds remain50 tags,
256KiB Save/1MiB proof; define raw/canonical byte accounting before activation.

Proposed fixed routes: `POST /employees/save` and read-only
`POST /employees/resolve-save`; neither exists in this PR. Envelope is version,
operation, ProfileId, original RequestId, Create/Edit, full original Employee
payload, selected existing tag IDs, explicitly confirmed new tag names; Edit
requires real EmployeeId+expected revision, Create has neither. Preserve original
wire field presence/order/null versus empty before versioned defaults. Python
canonical sorted-key/compact/ASCII SHA binds that retained wire request, not
business-normalized text. Client must not independently guess Python casefold or
JSON bytes. Resolver validates exact profile/operation/request/canonical payload/
hash/result schema and original audited result, not today's mutable employee row.

One BEGIN IMMEDIATE transaction must: revalidate admission/Profile/revision;
look up original receipt; reject same ID/different payload; check nullable Crew,
number keys and catalogue; reuse matching tags, refuse inactive/ambiguous keys,
require new-tag confirmation; save Employee+Profile+Tags+Membership+all audits+
immutable Receipt; COMMIT once. Any fault before COMMIT rolls all of these back.
Do **not** call independently committing legacy EmployeeStore.save inside it.
Old scalar saves on new-schema aggregates must be refused or use this complete
contract, never erase skills. A definitive Rejected receipt changes no aggregate.

No receipt/timeout/Busy/physical rollback is Unknown to the client. Exact original
receipt can confirm Committed or Rejected. Previously confirmed outcome/result
is immutable: conflicting proof gives Blocked and preserves the original. No
retry/new ID/delete/Cancel/Restore follows. Across two reopens preserve complete
original request and query read-only; native Employee-specific durable intent
and lifecycle qualification are still separately missing. Preset changes do not
rewrite saved employee audit. This pure checker has no dispatch or storage port.

## Exact next approvals (not granted by this document)

**A-M1-Build:** owner review of this exact source/test diff plus the S3-local
runtime identity correction, if chosen, before activating it. Permit a matched
isolated package using unchanged reviewed195 tooling and exact3.54.1 archive/DLL;
measure EXE/PYD/DLL/source/module/catalogue and environment. No Construct, Lab,
DDL or production Runtime change. Package hashes are unavailable until authorized
build; do not use historical ones as new measurements.

**A-M1-Construct:** after approving exact source/package identity and identity
policy, one new owner grant, one new constructor-owned schema21 lab/request/guard;
preserve original failed lab/guard/221 files. Continuous external exclusion;
dedicated FK0 read back before BEGIN IMMEDIATE, independent21 Online Backup/
Verify while reserved, fixed three-table plan, exact data/rowid/sequence/trigger
checks, UNFROZEN symbolic N observation, unconditional ROLLBACK and original
digest/integrity/FK verification. First error/Unknown stops with no retry/new guard.
Only after manual descriptor freeze may complete S3-A qualification be proposed.
No Build approval alone implies Construct, S3-B or EmployeeSave activation.

`migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false`. A04 FAIL, B19/B22 BLOCKED, descriptor NOT GENERATED,
S3-A NOT RUN, S3-B BLOCKED; Pipe follow-up is not this critical path.
