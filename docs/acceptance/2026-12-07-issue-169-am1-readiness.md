# A-M1 — source candidate and pure validation results

**Ready with conditions.** Source-only review completed December7 local time
(December8 UTC). No descriptor, executable, Runtime package or migration was
created. [Design, storage contract and approval packets](../design/2026-12-07-issue-169-am1-readiness.md).

## Exact baseline and integration

- Fetched main: `798d89f5fe23e0a5419249d51e50b8c4f77da894`.
- Pre-code design commit: `d6b0060`; test/candidate source:
  `93d1b8cd2ffb3ebc9ec10e31b5f190c5955282f1`.
- [PR209](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/209)
  is Draft/unmerged, HEAD `08ca359c4a4b6563807cc58533007daca11e3cae`.
  Its CI352 success is historical209 evidence, not A-M1 validation. Read its
  implementation at that exact revision, without cherry-picking or editing it.
- This main-based branch adds only three test-side Python files and two Markdown
  documents. Production migration/pins, launcher, C0/C1/S2, registry, backup-v1,
  roster, normalizers, business API, Runtime/locks/workflows are unchanged.
- After human merges, rebase/integrate209's normalizer and DTO with this proposed
  persistence contract. No live dependency on an unmerged module is installed.

## Identity findings — what is and is not known

| Question | Evidence / conclusion |
| --- | --- |
| Is full equality Size-sensitive? | **Confirmed source/model defect in identity classification:** pins line279 compares the full dictionary; Image.file_id line107 includes Size. Same volume/file_id, changed Size refuses. Original code remains unchanged. |
| Which original condition failed? | **Unconfirmed** Container/Source/DBPath/ancestor and phase. No retrospective values can be supplied. |
| Were actual original stable IDs unchanged? | No newly observed handle evidence. Historical digest/integrity preservation is not proof of every held handle's Volume/File ID at failure. |
| Real replacement, Reparse or permission fault? | Not established by existing evidence. Mock refusals are not native replacement/permissions qualification. |
| What does the candidate change? | Test-only compare reports legacy full equality, stable equality and Size equality separately. Missing/false independent obligations remain Blocked; even ModelOnly has execution_allowed=false. It has no runtime caller. |
| Does removing Size alone suffice? | **No.** Same-size content can change; parent/path/handle/session/owner/Lease/transaction/deadline/schema/history/Profile/inventory/participant/content checks remain independent obligations. |
| Is future native observation still needed? | Yes. Exact matched package/O2 first_failed role+ordinal, stable/Size booleans and BEGIN phase; separately approved one-shot only. It may identify a cause different from Size. |

### Actual source order versus original execution

The current source, not a new execution, establishes the following order:

| Step / current line | Static order | Original failed run |
| --- | --- | --- |
| Descriptor directory then container pin371 | Before initialization | Historical original construction reached identity refusal; no new per-handle observations |
| New profile372, seed374 | After container pin | Initialization/baseline identities exist historically |
| Source/ancestor pins, registration391 | After seed, before policy/check | Individual pin comparison results Unknown |
| FK0 policy/readback465, PreBegin check483 | Before BEGIN484 | First check was reachable; failure here not confirmed |
| BEGIN484, PostBegin check | Before baseline500 | BEGIN reached or not: **Unknown** |
| BaselineDigest500, started513 | After both checks | Missing started cannot distinguish earlier branches |
| SafetyPoint523, Rebuild573 | Later | Safety/candidate NOT GENERATED; no new execution |
| Finally ROLLBACK675 and independent audit | Fixed future construction semantics | Not executed this round |

O2 still preserves outer AND and inner ancestor-first all() order. NotEvaluated
is retained for short-circuited predicates. The candidate never replaces these
running checks or converts diagnostic information into an admission decision.

## Tests actually executed

Existing Python3.13 environment, no dependency installation/update. Explicit
module/class selection only. New model tests deny sqlite3.connect, Popen,
construct, profile creation and real LabOutput/API entry points. Original pins
tests use existing O2 fake handles/API/path metadata; no Win32 call is made.

| Layer / selection | Actual result | Limits |
| --- | --- | --- |
| New test_am1_readiness | **45 PASS /0 FAIL** |12 candidate comparisons,6 actual pins with fakes,10 static descriptor contracts,17 Employee wire/receipt models |
| Existing test_s3_identity_observation | **18 PASS /0 FAIL** | Actual source with Mock Native; phase/first-failure/short-circuit/privacy regression |
| Existing test_s3_identity_diagnosis | **18 PASS /0 FAIL** | Frozen snippet/fake metadata, including reparse/link/closed/replacement refusal; no native identity proof |
|209 test_employee_foundation.FoundationRules only | **17 PASS /0 FAIL** | Read-only209 worktree; connect/Popen denied. Approved number/tag normalization, inactive collision, preset copy and before-connect refusal. No FoundationApi tests. |
| Total selected pure tests | **98 PASS /0 FAIL**, of which45 new |81 on this source plus17 on unmerged209; not98 product integration tests |
| Ruff check / format --check | PASS | Three new Python files only |
| UTF-8 / relative Markdown links / diff / staged privacy | PASS | No raw paths/logs, DB files, tokens or records staged |
| PowerShell parser | N/A | No PowerShell changes |
| Locked restore / product builds / packaged Sidecar / Windows CI | **NOT RUN** | Dependencies unchanged; existing CI discover/build invokes out-of-scope SQLite/native tests. Skip-CI commits; no workflow modification or dispatch. |
| Native S3 / Worker / Child experiment / Pipe / SQLite connection / DDL | **0 executions** | All prohibited; no new Lab/Profile/Request/Guard or candidate |

Reproduce the81 with the existing environment, backend working directory:

```text
python -c 'import sys,unittest; sys.path.insert(0,"tests"); r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(["test_am1_readiness","test_s3_identity_observation","test_s3_identity_diagnosis"])); sys.exit(not r.wasSuccessful())'
```

Run the additional17 only in the exact209 worktree, selecting FoundationRules
with sqlite3.connect/Popen patched to raise. Do not run FoundationApi or full
discover under this authorization. Initial new-fixture development encountered
wrong O2 attribute/SQL formatting assumptions; those test fixture mistakes were
corrected against actual source. Final81 passed after correction; no product
assertion, timeout or runtime comparison was changed.

### Actual SHA256 (LF source bytes, not a frozen Schema N)

| File | SHA256 |
| --- | --- |
| tests/am1_identity_candidate.py | `e6ee28d44b63a09ca2d3d12545015c2184bfba716e51e17f9186452cdd94e014` |
| tests/am1_employee_contract.py | `07f6cc96bc9353070bce1bc90ff357f3ed40991e6f4a3a367e561903e3ad84b5` |
| tests/test_am1_readiness.py | `778bc27c3d10731d912459e92ecf2363cdf81749d8c51259ba424b55aa29c35f` |
| Unchanged rigarus_backend/offline_lab_migration.py | `8095bd6b77e6b70e3aed0eb350d10398be55c093957031af631e10ef7ea3e6f2` |
| Unchanged tests/offline_lab_migration_launcher.py | `0dce0fd4053a4e8532e383069e0d453c5e94a5ebec40ac212bff5652be8d34c5` |
| Unchanged rigarus_backend/schema_registry.py | `ae082aa4026ee41f0cb3ea7f3e0f108e6065dacb85a0cc1b59833ea7adfd47f3` |

No new EXE/DLL/PYD identity exists; historical3.54.1 qualification is not inherited
by this source. Default Runtime remains unchanged. No backup-v1 Verify or SQLite
integrity check was executed now; source compatibility is unchanged and static
contracts pass, while actual database qualification remains separate.

## Descriptor and data protections

Static tests check complete literal CREATE definitions against reviewed inventory,
23-step fixed order, explicit IDs/hidden rowid copies, PK/FK/CHECK definitions,
all3 indexes,4 member immutable triggers,2 external Weekend Consent triggers,
parameterized exact Employees sequence existence/high-water restoration and
history marker. No Crew0, old-table-first rename, writable_schema or COMMIT.
Mock admission has a passing modeled baseline, then refuses unknown index/
external trigger/history drift. The real frozen registry is never replaced.
These are static contracts, not generated N, DDL execution or complete migration
qualification. Full rows/storage classes/history JSON/sequence preservation,
integrity=ok/FK0 still require authorized construction and full S3-A tests.

Read-only ordinary byte hashing: **221/221** original ledger entries match;
DB/WAL/SHM were not opened through SQLite. Old A/A-P1 Guards, freeze/release and
original S3 failure remain unchanged.209 worktree HEAD/clean state unchanged.
Root user edits are preserved. Historical CI337 FAIL/unclassified,344 CANCELLED,
347 FAIL and original A/A-P1 INCONCLUSIVE are not reclassified.

## Remaining approvals and shortest path

No new P0/P1 production defect is proven here. Size-sensitive physical identity
classification is confirmed at source/model level; historical cause and Windows
continuity remain unconfirmed. The Employee model is a wire/evidence conflict
contract, **not** an authenticated resolver, complete audited snapshot validator,
atomic storage implementation or native two-restart qualification. Those checks
must be integrated before Save; no ModelReceiptMatched result grants permissions.

1. Owner review this candidate and choose strict O2 observation or explicitly
   approve the bounded S3-local stable/content runtime correction. Then authorize
   **A-M1-Build** for that exact reviewed source and isolated pinned Runtime only.
   Ready to request this decision; build is not executed or self-authorized.
2. Review actual package/source manifest, then separately authorize exactly one
   **A-M1-Construct**. Current source/native root-cause evidence and package
   prerequisites do not yet justify executing it. Keep old failed lab/guard.
3. Manual freeze observed symbolic N; approve complete S3-A fault/data qualification.
4. Separately approve additive employee/skill/preset/audit/receipt descriptor and
   one aggregate EmployeeSave+durable Unknown/read-only proof implementation.
   Integrate209 and validate real save/reopen. S3-B/used profiles require broader
   writer/Store/old-client exclusion and installation qualification, independently.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
A04 FAIL; B19/B22 BLOCKED; descriptor NOT GENERATED; full S3-A NOT RUN. No
customer/D10/153/production Apply/Publish/Restore, Runtime/host change, merge,
Release, Pipe follow-up, bulk import, scheduling or ZIP work was performed.
