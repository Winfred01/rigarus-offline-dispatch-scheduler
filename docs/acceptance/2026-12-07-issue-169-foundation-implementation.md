# PR A implementation: employee editor and skill validation groundwork

**Actual product code delivered; full PR A persistence remains BLOCKED.**
This is not a claim that zero-Crew employees or shared skills can already be
saved. No fake Crew, temporary alternative database or UI-only saved result is
used to evade the schema gate.

## Authority, source and scope

- [Owner priority7502892306](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7502892306)
  and current implementation task authorize independent UI/validation/tests;
 168 acceptance and D1-D5 business policies are not reopened.
- Baseline main `798d89f5fe23e0a5419249d51e50b8c4f77da894`.
- [Pre-code plan / exact remaining approval](../design/2026-12-07-issue-169-foundation-implementation.md)
  committed as3319248 before implementation.
- Product/test source `8537e4174aec13489a7e473b2595be8c3ecc89cd`;
  Rust-format-only correction `246dc1542ed0f5ff4346d7dae673a6391936bef6`.
- [Draft PR209](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/pull/209).
  Final documentation HEAD is separate from the tested product source.
- A-S1 was superseded by this explicit priority: only its design commitca995f4
  is retained in its independent branch; no successor code/record/run was made.

## What is genuinely implemented

| Capability | Code/evidence | Current operator capability |
| --- | --- | --- |
| New employee without creating a Crew first | Real React editor, nullable domain/DTO and optional Unassigned input | Editor can open with zero Crew; **saving Unassigned is blocked** by current storage |
| Existing Crew-linked scalar employees | Actual API/store and retained directory/calendar | Create, edit, search and reopen persist; no frontend fake success |
| Employee Number | Backend NFC/casefold/leading-zero validation and real form | Prepare/preview only; no number uniqueness/persistence claim |
| Skill tags | Backend versioned policy, duplicate/active checks, search/reuse plan; searchable React picker and explicit new unsaved chips | Draft selection and actual backend preview; shared catalogue persistence blocked |
| Skill presets | Typed preset revision, copied union preserving manual skills; real form handler | Pure model/selection tests pass; saved preset selector disabled with reason until storage exists |
| Unassigned search/week/calendar contracts | Nullable read types, SQL LEFT JOIN/search, Unassigned labels, strict nullable week parser | Prepared and pure-tested; end-to-end saved unassigned person is not possible until migration |
| Save feedback | Exact scalar response identity/content, duplicate-name review, saved-refresh-error separation and uncertain outcome disables re-submit | No unsupported field silently dropped; no claim of durable EmployeeSave recovery |

People retains the L17 directory/calendar structure; L20 actual dated attendance
still uses explicit workers, never Home Crew. Original image69/image72 were
visually reviewed from retained local extracts, not copied as fake app evidence.
Level remains required1-3, Foreman eligibility independent, Driver Unverified;
no tag/preset sets an actual qualification or assignment.

## Actual local verification

| Layer | Actual result / limitation |
| --- | --- |
| Python foundation rules + isolated API fixtures | **26 PASS**; pure policies plus actual query-only schema21 preview/error/legacy persistence checks |
| Existing employee lifecycle/search/invalid-edit regression | **3 PASS**, individual reviewed methods; separate old-schema migration-fault method not executed locally |
| Frontend pure regression | **141 PASS** across19 modules without backend-spawning fixture modules; includes12 new foundation and2 new nullable week cases |
| Actual TSX component SSR | **5 PASS**: optional Unassigned, correct save block/legacy action, escaped unsaved chips, unknown disables fields, source error distinct from empty |
| TypeScript/Vite | Build PASS; existing >500KiB chunk warning retained, no budget change |
| Ruff | Check PASS; all222 Python files formatting check PASS |
| Prettier | Full frontend formatting check PASS |
| .NET existing regression | Locked restore, whitespace check, Windows build PASS; **35 PASS** (16 Domain,2 Application,17 Infrastructure), no .NET source change |
| Rust local | NOT RUN: local Rust toolchain unavailable; ordinary Windows CI covers bridge/build/tests |
| Actual browser interaction/screenshots | **BLOCKED**: in-app browser failed to attach, tab inventory remained empty; no page action or screenshot obtained |
| Matching EXE/packaged-sidecar/native GUI/offline install | NOT RUN locally; no source/SSR result promoted to native or installed qualification |
| New schema/three-table migration/aggregate Save/EmployeeSaveReceipt recovery | BLOCKED / not executed; no permission inherited from these tests |

The initial sandbox API run stalled before app startup at Windows asyncio
loopback socketpair accept; it was stopped. A bounded20s traceback confirmed
that location. The same26-test suite passed in1.27s in the normal permitted
loopback environment. No timeout/production behavior/assertion was changed.
One manually selected old regression name was mistyped (loader AttributeError,
not an executed product failure); the correctly named read/search/edit tests
then passed. These attempts are not silently represented as all-green runs.

No full local Python discover, restricted Experiment A runner, ConstructDescriptor
or S3 worker was invoked. Ordinary CI is a separate existing automated pipeline;
its existing Pipe test is not an owner-authorized Experiment A run or native
qualification and its failures remain failures.

## Windows CI: exact source and independent history

- [Main CI350](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47967324439):
  **2 PASS / Python FAIL**, before this PR's product changes. Actual log:
 1192tests,1failure in existing real Full Pipe test; send cancellation0,
 close1168, I/O995, thread exit/Handle cleanup observed. No1168 whitelist or
 cancellation/assertion fix is included. This does not retrospectively classify337.
- [Product CI351](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47972072619):
  Tauri job failed rustfmt on the newly added preview closure. The exact formatting
  was corrected in246dc15 with no behavior change. Other results are reported in
  PR comments at completion; no partial job is called full PASS.
- [Corrected product CI352](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47972387591),
  source `246dc1542ed0f5ff4346d7dae673a6391936bef6`: **3/3 SUCCESS**.
  Actual logs report **1218 Python tests**, **32 packaged-sidecar tests**,
  **200 frontend tests**, **79 Rust tests**, plus35 .NET tests. These are separate
  evidence layers, not native GUI, migration or customer qualification. The
  installer and packaged build steps passed; no Release was published.
  Final documentation-only commits differ from this tested source only in the
  acceptance report; they do not inherit an exact-HEAD CI PASS.

Historical337 FAIL/unclassified,344 CANCELLED,347 FAIL and S3_IDENTITY_LOST remain
unchanged. No known historical failure is fixed by a later green run.

## SQLite and original evidence preservation

Every read-only/failure API fixture compares the complete schema21 logical dump
(all tables, schema definitions and sequences), with **integrity_check=ok and
FK violations=0**. Setup initializes only the existing schema21 before baseline.
Successful legacy create/edit fixtures separately allow expected Crew/Employee
rows and related sequence changes; these legitimate writes are not called
unchanged. No nullable-table rebuild or new foundation DDL runs.

A separate newly owned browser fixture was initialized before its baseline.
The failed browser attach produced **zero HTTP events**, zero employees and zero
Crews; its complete logical digest stayed identical, integrity=ok/FK0. Its two
owned dev-server sessions were stopped through their own session controls;
no process-name kill/unknown profile access occurred. Raw fixture/logs stay local.
Local source-test SQLite was3.50.4; this is **not S3/WAL safety qualification**,
and no runtime/DLL, dependency lock or production package was changed.

Read-only rehash: **221/221 original evidence files unchanged**. Frozen source
`962c2293783e8133e43d299ea4b97313e8c31139` remains clean. Old freeze hash:
`89013a532c1afdc862588ceee795e90a57bb64b9032393f6c8072b6c969d4fff`;
old release hash:
`26f44b1e7438b5809c98b4476194ac328b71ee1b0edf56ac08fbd31793f58f70`.
Old Guard7500593368 remains absent; successor authorization directory absent.
Old INCONCLUSIVE/Full Pipe NOT RUN and raw release_created=false flag are retained.
No pending/receipt/journal/WAL/SHM cleanup, customer data or130 D10 access.

## Remaining approval and fastest completion

No new P0/P1 product failure was demonstrated by this slice. **Full PR A is not
accepted or merge-ready**: real no-Crew/number/tag/preset persistence, atomic
EmployeeSave/audit/receipt, durable Unknown/two-reopen proof and native UI are
still missing. The preview's saved=false is an explicit boundary, not completion.

The exact proposed migration/backup/rollback/history scope is already in the
pre-code plan. Next authorize only the required S3 identity/descriptor step on a
fresh owned synthetic Profile, preserving the old failed Lab and strict rules;
freeze the resulting descriptor before qualification. Then separately approve
the reviewed additive foundation schema/EmployeeSave aggregate and its receipt
scope. Do not wait for another unrelated Pipe run or re-approve168/D3/D4 policies.
S3-B for existing user databases remains distinct; no general-profile upgrade.

After qualified storage, connect this real editor/preview/domain to the atomic
aggregate save and saved catalogue/preset endpoints, then zero-Crew save/reopen
and actual Windows UI acceptance. #175 remains after qualified merged PR A;
WorkItem skilled headcounts and real recommendation constraints are separate
next slices. Portable ZIP follows those workflows and release qualification.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
No automatic merge, Issue closure, production Apply/Publish, Runtime upgrade or
Release. UI/installed/UAT/production gates are not equated with these code tests.
