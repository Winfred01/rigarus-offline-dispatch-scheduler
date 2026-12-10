# Issue169 employee-first slice: preset validation parity

Status: **Implemented / pure Tested / not Merged / not Native Verified /
not Delivered** for this repair. Full Employee persistence remains BLOCKED.
See [source-backed gap list and pre-code plan](../design/2026-12-09-issue-169-employee-preset-parity.md).

## Exact baseline and changes

main `09330b9f71fc41d665ef93ed8a383a4aa1532273`; merged215/217/218
independently reread;219 remains Draft at12cfc24 and is paused/untouched.
Design `6d00204` → RED tests `6054e94` → actual implementation
`f81d2c4a9ea1d3c1ab21c521a8bbb28a27dad774`.
Report-only later commits keep runtime/test bytes unchanged.

Only production change is employee-foundation.ts::applySkillPreset:
7 added/3 removed lines. Raw members must be safe positive integers and present
in the active catalogue before deduplication. Invalid preset IDs/revisions,
unknown/inactive members still reject. Ordered value-copy, idempotence,50 UNIQUE
cap, error message and all false storage authority observations remain unchanged.
No UI layout, IPC/API, source catalogue, schema, SQL, store or release modification.
A malformed active catalogue previously allowed id0/negative IDs to be selected.
This is proven in pure code, not evidence of corrupted persisted employee data.

## Actual regression-first results

| Check | Actual result |
|---|---|
| Original real TS source + existing12 Node tests |12 PASS/0 FAIL, exit0 |
| New17 tests + unchanged TS source |15 PASS/2 FAIL/0 SKIP, exit1; zero/negative expected refusals missing |
| Repaired real TS source +17 tests |17 PASS/0 FAIL/0 ERROR/0 SKIP, exit0 |
| Merged217 Python pure properties |14 PASS/0 FAIL/0 ERROR, exit0 |
| Merged218 P06 pure regressions |15 PASS/0 FAIL/0 ERROR, exit0 |
| Strict pure-module TypeScript noEmit |PASS |
| Exact changed TS/MJS Prettier check |PASS |
| Staged privacy |795 before acceptance file; final796 indexed paths PASS |
| Full API/DB/component SSR/GUI/Native/CI |NOT RUN in this slice |

**46 passing methods total** across the three explicitly selected pure modules.
Five new Node methods include strict invalid type/ID matrices,1/MAX_SAFE_INTEGER
and49/50/51 boundaries,200 raw duplicate mentions with only2 unique skills, and
256 reproducible valid ordered-union/idempotence/input-invariance cases with an
independent list oracle and frozen inputs. Do not inflate seeds into test counts.
JS numeric1.0 and1 are indistinguishable; Python strict wire-value checks stay
server-authoritative. The original bool/float regression protection remains.

Node22.20.0 and existing Python3.13.7/assertions enabled. The Node test imports the
actual TS file through Node's stripTypeScriptTypes (no manual transcription).
Existing Prettier3.10.1 and TypeScript7.0.2 were read from already-installed
modules; versions match package-lock. No install/resolve/lock change.
Typecheck uses strict/noEmit on this pure module; it is not an application build.
Python actual source __file__/blob verified; local audit harness rejects
SQLite/subprocess/socket/ctypes/OS-exec and observed no forbidden attempt.

## Source identity

| File | SHA256 |
|---|---|
| Original frontend helper |78f9b269e6222f9c2226f56cd644c429ec3864db125525f2437e630786cfee4c |
| Repaired frontend helper |02098b0f3399a2654ac72b2c3abd6b5e17adeeeab0d328cc06b9b1d34c89f367 |
| Final frontend tests |e5ac64eabbc39110ae298ee10616fee05d8a5e590b20305d6ad0a385f15af9dd |
| Unchanged backend helper |feeb038673db743315c4d5ee757365c96ef40af35e1d51ed826b78a456ce97b7 |
| Unchanged frontend lock |ef9af9f63bd4ea598a9e2b962d1e9419cc2c0f3fe095ef5ac9a86969362a4601 |

## Migration blocker and next single owner decision

Latest169 receipt7539319598 remains **Phase0 external CIM observation failure**,
not a new Worker/SQLite/rollback failure. Latest unsigned request7546153856 and
merged215 contain the completed default-closed collector; no real-query approval
has appeared in the60 latest-visible169 comments at review. Prior original
CIM HRESULT/NativeErrorCode/context remain unrecoverable; cause Unknown.
The historical Construct grant7533974554 ended2026-12-09T22:58:53Z.
Unconsumed does not mean unexpired, resumed or reusable.

**Approval request, NOT AUTHORIZED:** one separate CIM-OneQuery diagnostic per
[the existing exact16-field packet](../design/2026-12-09-issue-169-cim-onequery-owner-request.md).
Bind approved source14eaf049cb93c6e0c38a82aa8d58141d043d06f3, unchanged collector
SHA25124c7b1fc9a88660378a798c3c7b897bc954756aab9eb02ccefc1fb4626ec9,
SafeEvidence057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb,
fixed private root digest and original non-admin Windows/PowerShell context.
Owner must independently provide a NEW genuine GitHub comment, valid UTC window
and reviewed scope. Existing query is exactly module-qualified
CimCmdlets/Get-CimInstance ClassWin32_Process, FilterName='Rigarus.Sidecar.exe',
OperationTimeoutSec5, ErrorActionStop; one new fixed evidence root, one attempt,
preserve actual error/context and stop. No fallback API, privilege change, retry
or Construct. Captured/count0 is not proof of formal participant exclusion.

This slice creates no diagnostic root/owner grant, and does not edit the collector,
SafeEvidence, supervisor, frozen7bfed63 or any Guard/package. Visible task listing
showed no other active Rigarus implementation task; that is app visibility only,
not formal OS participant exclusion.

## Honest overall capability state

| Capability | Current stage | Remaining requirement |
|---|---|---|
| Employee CRUD |Legacy scalar path Merged; extended aggregate Designed |Revision/audit/receipt save and recovery |
| Optional Crew |Draft/domain/read UI Merged |Nullable three-table qualification + real zero-Crew save |
| Skill Tags |Input/UI/normalizer Merged, pure Tested |Registered tables, catalogue and atomic persistence |
| Skill Presets |Application Merged; this strict-ID repair Implemented/Tested |Persistent create/edit/remove/members + qualified employee Save |
| SQLite Persistence |Schema21 legacy only Merged |Descriptor observation/freeze, S3-A, new skill/profile/receipt storage |
| Bulk Import |Designed, NOT Implemented |Qualified merged Employee foundation first |
| WorkItem Skill Requirements |Designed, NOT Implemented |Independent requirement storage/counting slice |
| Scheduler Integration |Existing base rules Merged; new skills NOT Integrated |Actual dated distinct staff/skills and other constraints |
| Windows Native Acceptance |New full business flow NOT RUN |Separate permission + qualified synthetic workflow |
| Portable ZIP |219 Draft/paused; real staging BLOCKED |Functional stages1–5, exact build/runtime/privacy and native checks |

Nothing in this table claims Delivered or qualified full Employee CRUD.
Independent safe logic/UI work can proceed, but not175 or advanced DB writes
before qualified Employee foundation. After the approval-bound CIM diagnosis,
review its outcome, formal dedup and a new precise Construct grant separately;
then UNFROZEN descriptor → human freeze → S3-A → storage/audit/receipt →
atomic EmployeeSave → synthetic close/reopen/native acceptance. Pipe diagnostics
are not a business prerequisite.

main CI361/run48448006539 completed SUCCESS (all3 jobs); CI359 CANCELLED remains
historical, cause not classified here. Neither validates this new Draft's HEAD.
Commits use [skip ci] so broad native/database/Pipe suites do not start; workflows
and requirements unchanged. Full new-head CI NOT RUN.

CIM/experimental Worker/SQLite connection/Backup/DDL/Construct/Guard/Request/Lab/
product EXE build or launch counts all0. Existing root changes and219 retained.
Old221 private evidence not rehashed here, so no fresh221/221 claim.
migration_allowed=false; preparation_allowed=false; Verified Quiescent=false.
Descriptor NOT GENERATED; S3-A NOT RUN; A04 FAIL, B19/B22 BLOCKED unchanged.
