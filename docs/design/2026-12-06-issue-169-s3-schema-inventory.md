# S3 frozen source inventory and proposed rebuild order

**Source review only; no DDL executed.** Baseline
`1b66e307401395a2810a4b567a38c5302837319d`; normative companion to the
[architecture](2026-12-06-issue-169-s3-migration.md). The literals below are a
review candidate, not installed migration SQL. New N/M_N and stored schema hash
remain unregistered. Only three HomeCrew NOT NULL clauses may be removed; no
other business constraint relaxation/addition or history rewrite is bundled.

## 1. Exact tables, columns and constraints

| Table | Copy columns in source order | Keys/constraints to preserve |
| --- | --- | --- |
| Employees |Id,Name,HomeCrewId,SkillLevel,ForemanEligible,Active,DriverStatus|Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT (rowid alias); Name NOT NULL/trim length1–100; Level integer1–3; ForemanEligible/Active integer0/1 checks as currently declared; DriverStatus NOT NULL DEFAULT Unverified and only Unverified; HomeCrew FK Crews(Id) RESTRICT |
| AssignmentStaffingMembers |ChangeId,EmployeeId,EmployeeName,HomeCrewId|All except new nullable HomeCrew remain NOT NULL; composite PK(ChangeId,EmployeeId); FKs AssignmentStaffingChanges(Id), Employees(Id), Crews(Id), all ON DELETE RESTRICT |
| DayDraftMembers |ChangeId,EmployeeId,EmployeeName,HomeCrewId|Same composite PK; FKs DayDraftChanges(Id), Employees(Id), Crews(Id), all ON DELETE RESTRICT; name NOT NULL |

No extra declared UNIQUE/CHECK on either member table, no member integer Id and
no AUTOINCREMENT there. Their hidden rowid is not the business key; explicitly
preserve it as an additional compatibility safeguard. No WITHOUT ROWID/STRICT
conversion, column reorder, new default/foreign action/collation or identifier
renumbering. Preserve exact source values and storage classes; no COALESCE,
CAST, current-roster join, new employee number or inferred qualifications.

### Reviewed candidate table literals (documentation, not executable entry)

Fixed scratch names must be absent before BEGIN admission. References below
use **final** parent names, not scratch names. Temporary names are reviewed
constants, never interpolated from a request. Runtime-specific resulting stored
SQL/autoindex spelling still needs an approved N descriptor.

```sql
CREATE TABLE s3_new_Employees (
    Id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL CHECK (length(trim(Name)) BETWEEN 1 AND 100),
    HomeCrewId INTEGER REFERENCES Crews (Id) ON DELETE RESTRICT,
    SkillLevel INTEGER NOT NULL CHECK (typeof(SkillLevel) = 'integer' AND SkillLevel BETWEEN 1 AND 3),
    ForemanEligible INTEGER NOT NULL CHECK (ForemanEligible IN (0, 1)),
    Active INTEGER NOT NULL CHECK (Active IN (0, 1)),
    DriverStatus TEXT NOT NULL DEFAULT 'Unverified' CHECK (DriverStatus = 'Unverified')
);
CREATE TABLE s3_new_AssignmentStaffingMembers (
    ChangeId INTEGER NOT NULL REFERENCES AssignmentStaffingChanges(Id) ON DELETE RESTRICT,
    EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
    EmployeeName TEXT NOT NULL,
    HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
    PRIMARY KEY (ChangeId, EmployeeId)
);
CREATE TABLE s3_new_DayDraftMembers (
    ChangeId INTEGER NOT NULL REFERENCES DayDraftChanges(Id) ON DELETE RESTRICT,
    EmployeeId INTEGER NOT NULL REFERENCES Employees(Id) ON DELETE RESTRICT,
    EmployeeName TEXT NOT NULL,
    HomeCrewId INTEGER REFERENCES Crews(Id) ON DELETE RESTRICT,
    PRIMARY KEY(ChangeId,EmployeeId)
);
```

This is literal SQL authored from the inspected current table definitions, not
an arbitrary transformation of sqlite_schema text. The future fixed runner must
execute each separately inside its already-entered S3 transaction. Do not use
these as a script against any database in this documentation task.

The exact proposed column-copy statements, after those tables exist, are:

```sql
INSERT INTO s3_new_Employees
    (Id,Name,HomeCrewId,SkillLevel,ForemanEligible,Active,DriverStatus)
SELECT Id,Name,HomeCrewId,SkillLevel,ForemanEligible,Active,DriverStatus FROM Employees;
INSERT INTO s3_new_AssignmentStaffingMembers
    (rowid,ChangeId,EmployeeId,EmployeeName,HomeCrewId)
SELECT rowid,ChangeId,EmployeeId,EmployeeName,HomeCrewId FROM AssignmentStaffingMembers;
INSERT INTO s3_new_DayDraftMembers
    (rowid,ChangeId,EmployeeId,EmployeeName,HomeCrewId)
SELECT rowid,ChangeId,EmployeeId,EmployeeName,HomeCrewId FROM DayDraftMembers;
```

After exact per-key comparisons, the fixed drop/rename ordering is
AssignmentStaffingMembers, DayDraftMembers, Employees (each old DROP followed by
only its replacement RENAME). The complete executable plan must bind those
ordered literals, the baseline-exact index/trigger definitions listed below,
checked sequence restoration and the approved M_N insert. This review does not
invent a final executable plan/hash from an unexecuted candidate. Reusing a
captured object SQL string is allowed only after equality to the frozen reviewed
source; no unknown SQL is executed from input or from a modified database.

## 2. Index, trigger and sequence inventory

| Object | Exact dependency / preservation |
| --- | --- |
| IX_Employees_HomeCrewId |nonunique Employees(HomeCrewId), ascending default collation |
| IX_AssignmentStaffingMembers_EmployeeId |nonunique AssignmentStaffingMembers(EmployeeId,ChangeId) |
| IX_DayDraftMembers_Employee |nonunique DayDraftMembers(EmployeeId,ChangeId) |
| sqlite_autoindex_AssignmentStaffingMembers_1 |Implicit composite PK index, generated from original PK constraint, not CREATE INDEX manually |
| sqlite_autoindex_DayDraftMembers_1 |Same rule; exact resulting inventory must match approved descriptor |
| AssignmentStaffingMembers_NoUpdate /_NoDelete |BEFORE UPDATE/DELETE; RAISE ABORT, `Staffing history is append-only.` |
| DayDraftMembers_NoUpdate /_NoDelete |BEFORE UPDATE/DELETE; RAISE ABORT, `Day Draft history is immutable.` |
| WeekendConsentRoster |External BEFORE INSERT on WeekendConsentChanges; validates JSON integer/unique roster, Employees existence and scope employee |
| WeekendConsentSavedContext |External BEFORE INSERT on WeekendConsentChanges; validates FullDayDraft context, DayDraftChanges and exact DayDraftMembers membership |
| sqlite_sequence entry Employees |Original existence/value including high-water above MAX(Id) retained; all unrelated sequence rows identical |

Employees has no attached application trigger and its INTEGER PK has no separate
autoindex. Both member tables have no sqlite_sequence entry: never invent one.
All four attached member guards must be recreated. The two external trigger SQL
definitions must be restored **exactly from the reviewed frozen baseline** in
daily_weekend_migration.py, including error literals and all predicates. They
are not attached to Employees/DayDraftMembers; `tbl_name IN (targets)` misses them.

Do not drop all immutable history triggers indiscriminately. The guards on
AssignmentStaffingChanges, DayDraftChanges, WeekendConsentScopes/Changes,
ForemanChanges, DraftVersions/Restore and other tables stay intact throughout.
None authorizes changing immutable past history; replacing table storage only
copies the original values.

### Incoming foreign keys and other dependencies

Full baseline inventory must include FK lists of **every** application table,
not just the three. Current source names12 tables referencing Employees:

| Source tables | Employee FK scope |
| --- | --- |
| ForemanChanges |nullable EmployeeId, existing appointment history |
| AssignmentStaffingMembers /DayDraftMembers |non-null EmployeeId in typed immutable membership |
| EmployeeAvailabilityChanges /EmployeeAvailability |history and current availability |
| DriverApprovalChanges /DriverApprovalCells |legacy independent driver evidence |
| DailyDriverApprovalChanges /DailyDriverApprovalCells |full-day independent driver evidence |
| CapabilityEvidenceOwners |nullable EmployeeId, separate qualification ownership |
| DailyCalendarOwners |unique nullable EmployeeId, one-owner context check |
| WeekendConsentScopes |non-null EmployeeId and dated actual-worker consent |

No declared incoming FK to either member table was found in the current source;
WeekendConsentSavedContext is an external SQL dependency instead. Crews does
not hold the current Foreman employee FK: ForemanChanges supplies appointment
history. Do not invent/update a Crews.ForemanId during this work.

Freeze global `(type,name,tbl_name,sql)` plus table_xinfo/FK/index_xinfo inventories
and row/storage/sequence summaries. SCHEMA21's **global** object hash is the
first barrier against unknown indexes, views, triggers, virtual/extra tables or
changed SQL. `dependencies()` is a useful projection **after** strict validate,
not a general dependency-discovery/parser algorithm. New objects cannot be
accepted because a regex fails to find a target name. Any unexpected object,
missing listed dependency, scratch-table collision or extra sqlite_sequence
entry blocks. The present descriptor contains no approved views; none is rebuilt
by guessing. Approved future schema objects require a separately reviewed plan.

## 3. Ordered operations inside the one future transaction

1. After BEGIN, verify frozen21/history/Profile/runtime and seal full baseline,
   including member rowids, typed rows, all original sequence entries, per-table
   digests and raw JSON strings. Validate actual row/reference constraints, not
   merely declared SQL; unsafe/nonconforming synthetic input blocks, no repair.
2. Complete fresh Online Backup/independent safety verification before any DDL,
   while the same original reservation is held. Close/count every safety reader.
3. Drop **only** WeekendConsentRoster and WeekendConsentSavedContext, after
   checking their exact original definitions. Build the three scratch tables
   using the literals above, within main, FK policy already OFF before BEGIN.
4. Copy with explicit column lists. Employees copies its seven columns. Each
   member copy additionally lists `rowid` and its four named columns in both
   source and destination. Compare every key/value/storage type and rowid before
   any original table is dropped. Preserve null versus text/number distinction.
5. Drop original AssignmentStaffingMembers; rename only its new replacement to
   AssignmentStaffingMembers. Repeat for DayDraftMembers, then Employees. No
   original table is renamed to a backup name, and no public name is reused for
   an unrelated table. Only original attached indexes/member guards disappear
   with those old tables. Missing parse dependencies abort, never writable_schema.
6. Recreate the three literal indexes and four member guards. Then recreate the
   two exact external triggers only after every final dependency exists. Check
   generated PK autoindexes, complete FK definitions and unchanged other objects.
7. Restore the Employees sequence existence/value from baseline, not MAX(Id).
   If absent and table empty it stays absent; if high-water exists even after
   all employees were deleted, retain it. Remove only transaction-created scratch
   sequence names, with exact expected ownership checked. All other sequences
   must match. No blanket sequence reset or VACUUM. SQLite's
   [AUTOINCREMENT rules](https://www.sqlite.org/autoinc.html) explain why deleted
   IDs and high-water marks matter; exact rename bookkeeping is future-tested.
8. Append the approved fixed M_N row/ProductVersion in __EFMigrationsHistory
   **within this same transaction**, preserving all21 prior rows byte-for-byte.
   No manual change to PRAGMA schema_version; it is an engine counter, not the
   app's migration version. No skills or Employee receipt tables in this slice.
9. Require all scratch objects gone, exact approved N schema/history/constraints,
   every old row/value/JSON/ID/rowid, final sequences and unrelated objects equal;
   full integrity_check=ok and zero foreign_key_check rows. Store complete expected
   N digest in durable prepared evidence before COMMIT. Row counts alone fail.
10. Stop/join raw controls and finalize all statement/read handles; commit once
    only if original live guards/deadline still hold. Then FK ON readback and
    independent N read verification under the still-held external barrier. On
    failure before commit rollback the entire rebuild; uncertainty after commit
    follows the architecture's original-request audit, never backup replacement.

Foreign key enforcement OFF does not itself validate references; the mandatory
full FK check occurs after final names/dependencies exist, before COMMIT and
again independently with FK ON afterwards. Keep CHECK/NOT NULL/UNIQUE validation
enabled. Do not use deferral toggles to discard violations. If a reader prevents
a step, preserve the bound deadline and fail/rollback rather than extending it.

## 4. Exact data and history invariance

All42 existing application tables and sqlite_sequence are included, not only
Employees. In particular: DraftAssignments and AssignmentStaffingChanges/Members
retain LegacyHalfDay IDs/Slot; DayDraftAssignments/Changes/Members retain separate
FullDayDraft IDs/revisions/dates/notes/personnel. Same integer assignment IDs never
alias. Home Crew is a snapshot, not attendance or actual Crew.

Preserve **nonempty** DraftVersions.ResultJson, DraftRestoreVersions.ResultJson,
DraftRestoreReceipts.ResultJson, DayEditorReceipts.ResultJson/PayloadSha/RequestId,
WeekendConsentChanges.RosterSnapshot/fingerprint and all other history text
exactly; do not decode/re-encode, change key order, normalize Unicode or replace
old HomeCrew fields. Profile UUID and DayEditorWorkspace row stay identical.
Source S2 fixtures had empty versions/receipts: those old PASS cannot establish
this stronger S3 nonempty-history case. Future initialization must create valid
synthetic nonempty histories **before** the formal migration baseline, or block
that case; do not fabricate historical records inside the migration.

Source21 digest and safety-copy digest must equal. Postmigration old business-row
digests remain equal, while complete N digest/schema/history differ only by the
approved transformation. Rollback/two read-only reopens must recover the exact
old complete digest or the exact precommit-prepared N digest respectively.
Normal nullable write tests intentionally change data on separate disposable
fixtures, with their expected deltas recorded separately from migration safety.
