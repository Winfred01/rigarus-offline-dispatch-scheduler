# S1 — fresh synthetic offline maintenance eligibility

## Design Compliance Checklist

**Design only; Ready for owner architecture approval, not implementation.**
The owner accepted the preceding S0 deliverable and authorized continuation of
the specifically proposed S1 design. This does not approve S2 interfaces, PR A,
DDL or a different positive Store contract. Main fetched
`43de10980cadf37f756b72adf3dc28a5f08cebfd` includes human-merged PR192. Its source
HEAD24e062a/CI308 are prior S0 evidence; merge-main CI309 was in progress at first
inspection. Live169 contains no separate S2/Employee/migration implementation
grant. D1–D5 and conditional D6,168 acceptance and T1–T4 retain their latest owner
meaning; historical Pending labels do not request those decisions again.

Public repository identity and origin verified. Independent branch
`codex/issue-169-s1-offline-design`; root README/untracked work and old evidence
preserved. Three Markdown deliverables only. No product/probe/lock/workflow,
database/Store, host or automation change. UTC read date December6,2026.

| Sources actually reread | Tracked baseline / affected sections |
| --- | --- |
| AGENTS, DEV-DESIGN-CHECKLIST;00 plan,09 playbook,10 decisions | main above; scoped authorization, design-first, separate release/data gates |
|02 architecture,03 model,05 acceptance,07 security,ADR002 | main; typed history, consistent backup versus full recovery, offline qualification |
| PR180 migration/model review; C0/C1 source/design; Closed-Store design and PR191 unlock plan | main; nullable consumers, held-resource gap, no Store-proof shortcut |
| compatibility.py, db_recovery_scope.py, maintenance_attestation.py, storage.py, schema_registry.py, day_backup.py | actual lease/reservation/capture/verify lifetimes, strict21 registry and Online Backup |
| roster.py / roster_api.py / roster_store.py, native sidecar/main, existing Employee design | actual direct Save and missing Employee receipt/revision authority |
| PR192 and current169 comments | human merge confirmed; S0 does not unlock maintenance or Employee |

Per-file last-changing commits, hashes, checkout mtimes and read UTC retained
locally. Checkout time is not approval. Original UI figures are N/A: no form,
layout or interaction changes; no original image is claimed newly inspected.

### Documentation work plan

Trace actual lifetimes and writers; specify the smallest alternate eligibility
contract and fixed interfaces; design a separate Employee authority contract;
publish future NOT RUN cases and exact owner decisions. Validate UTF-8, links,
scope/diff and staged privacy, then create Docs-only Draft PR/update169. No new
runtime experiment, database read/write or manual build/CI dispatch is needed.

## 1. Scope distinction — a new proposal, not inherited qualification

**FreshOfflineLab** means a new target created by the approved lab launcher,
never adopted/copied from an existing profile and never published to a business
WebView, ordinary sidecar API or normal application bootstrap. One owned worker
and a finite named set of test controls exist. It is a development-fixture scope,
not protection against a hostile Windows user with equivalent filesystem rights.

The launcher creates an exclusively new root, strict registration and schema21
fixture; seals its expected Profile/schema/complete logical digest while retaining
creation ownership. All qualification observations are recomputed **after** the
worker has acquired the live reservation. A changed baseline, unknown file, lock,
participant or pending outcome refuses. A marker or obscure path alone cannot
prove provenance, no prior browser or exclusion of another process.

Existing/default/customer profiles, exported databases, previously used GUI
synthetic profiles and copied old roots are **ineligible**. Copying their DB does
not remove lineage, WebView pending, journals, receipts or uncertain requests.
Fresh means fixture provenance from construction, not an assertion made later.
No LevelDB scan, empty-key inference or process-name search establishes it.

Owner must separately approve this alternate **lab-only** scope. A04 remains
FAIL under the original strict0x8007139F contract. The proposal never creates
Verified Quiescent or claims exclusive UDF access. Used-profile maintenance stays
Blocked unless its separate all-writer/physical Store/Origin/close proof qualifies.

Future lab reports distinguish `scope=FreshOfflineLabOnly`,
`store_coverage=NotCreatedByLabProtocol`, `physical_store_verified=false` and
`writer_coverage=RegisteredLabParticipantsOnly`. This does **not** claim no
unrelated Store exists on the host. A backend reservation may be Held; all three
authority flags and global WebView qualification remain false/Unsupported.

## 2. Minimal process and resource design

One existing test launcher starts one matching packaged backend in a future fixed
**non-HTTP lab worker mode**. No Tauri business window, Controller, UDF, normal
sidecar service, permanent service, broker, cloud or general replay engine.
Owned process/image/build/parentage are checked through retained handles; no
unknown-process termination or host configuration changes. Test controls, if any,
must be explicitly launched/owned and bounded by the same fixture registry.

The finite worker protocol accepts only opaque lab/request identifiers and fixed
Inspect/CaptureSafetyPoint/Verify/Cancel/Close operations, over its inherited
private control channel. Paths derive inside the owned launcher/registry; no
renderer path, SQL, URL, DDL callback or arbitrary child-process command is exposed.
This mode is **not implemented/authorized now**; normal production start/IPC is
unchanged. Failure before readiness never falls back to normal initialization.

```mermaid
flowchart LR
  L[Owned launcher creates fresh schema21 fixture] --> W[Fixed lab worker; no WebView or HTTP]
  W --> H[Live backend session: pinned identity + OS lease + SQLite reservation]
  H --> P[Recheck provenance, exact source and external-state inventory]
  P --> B[Online Backup to exclusive output + independent verification]
  B --> V[LabEvidenceHeld; source unchanged; no DDL capability]
  V --> C[Record close, release in order, observe owned exit]
  P --> X[Blocked: preserve originals]
```

## 3. C0/C1 reuse and lifetime contract — proposed interfaces

Here offline means a closed business application and local non-HTTP worker, not
an assertion that Windows networking was disabled. Record actual OS/build,
architecture, NTFS volume/file identity, package/SQLite identity and network state
in future evidence; never change host networking/security to obtain a PASS.
The constructor may initialize/seed the existing schema21 fixture only. All
maintenance invariance starts after that explicit baseline; S2 cannot upgrade an
existing DB, register a new schema or execute business DML/DDL. A WAL-keeping
fixture connection must be explicitly owned, query-only after seeding and counted,
not hidden while claiming every connection is closed.

C1 `Session` already holds pinned directories, C0 maintenance Lease and a
`BEGIN IMMEDIATE` reservation until context exit. Its inspector still returns
Unsupported/negative evidence and must not be changed to assert clean WebView
state. C0 `Scope.capture()` obtains and releases its own reservation; neither its
JSON report nor nested capture supplies a live permission.

Recommend a **private, typed held-session capture adapter**, reusing this existing
backend lifecycle rather than building a second lock manager:

- Internal session identity: exact root/Profile, pinned DB file identity, build,
  schema/history hash, session/generation, owner thread/process, live lease handle,
  reservation connection, monotonic deadline and revoked/closed state.
- Adapter receives the actual live object, not serialized IDs/claimed booleans.
  Scope/Profile/file identities, connection ownership/in_transaction and live
  deadline are checked before and after each phase. Foreign keys stay ON in S2.
- Capture uses the same held lease/reservation; a narrowly counted query-only
  source connection performs Online Backup. Do **not** call public capture or
  storage.connect to acquire a nested exclusive lease. No connection escapes.
- Reuse strict schema21/history/dependency/logical-digest, unique-output,
  bounded-copy, fsync/readback and separate sealed-backup verification primitives.
  Recheck source digest against the reservation and constructor baseline. Only a
  completed inactive backup may use immutable read mode; never the live source.
- Existing public C0 capture/verify/report semantics and cleanup of this operation's
  proven-owned unsealed file remain unchanged. Verified/unknown material is
  retained. C1 observation results and153 protocols are not repurposed.
- SQLite owner thread performs all DB work. A cancel signal cannot hold a mutex
  that blocks backup/completion. Existing30s operation/connection deadlines,
  SQLite wait/size/space limits remain; no unlimited drain or budget extension.

The session remains held continuously from **before** source/external checks
through independent SafetyPoint verification and final source comparison. No
release/reacquire handoff, token exported to UI, generic continuation or migration
callback. Closing any resource revokes LabEvidenceHeld immediately.

### FK and future DDL boundary

Proposed private call boundary: `Scope._capture_held(original_request_id,
live_backend_session, cancel)`; the actual entered session owns the connection,
maintenance lease, thread identity, pins and absolute deadline. The adapter uses
the minimum of that deadline and existing primitive budgets, never resets the
session timer per phase. A JSON lookalike cannot create a session. Current public
`capture()` keeps its own context and output semantics through a reviewed shared
private implementation; C1 `inspect()` remains negative-only.

The exact future S2 touch set is compatibility.py (private held-capture reuse),
maintenance_attestation.py (minimum live binding), sidecar.py (early fixed worker
dispatch), one dedicated lab-worker module and owned tests/fixtures. No api.py
route, main.rs/bootstrap/IPC, business store, new dependency, workflow or153
change is proposed. If the existing packager cannot collect the fixed module,
stop and review that additional build change rather than expanding the grant.

Current C0 `_connection` enables foreign keys **before** beginning its transaction.
[SQLite specifies](https://www.sqlite.org/pragma.html#pragma_foreign_keys) that the
foreign_keys setting cannot change inside BEGIN/SAVEPOINT. Therefore an S2 held
FK-ON reservation is **not** a future three-table-rebuild capability. Do not
commit/rollback, switch FK mode and reacquire while calling it the same proof.
S3 must separately approve its connection policy **before transaction entry**,
continuous exclusion during admission and exact rebuild rollback protocol.

## 4. Writer, pending and old-client coverage

| Participant/state | Permitted evidence / required refusal |
| --- | --- |
| Supported storage.connect writer | Existing root Lease rejects while maintenance owns it; record actual refusal |
| Fixed owned raw SQLite/old-backend control | Test real writer reservation refusal and unchanged source after lock acquisition; exact image/version/target and exit required |
| Read-only control/backup source | Explicitly counted and closed; a reader may coexist in WAL. Do not claim zero connections |
| Normal Employee/Project/legacy/draft writers | Not launched in this fresh lab. If observed/registered unexpectedly, refuse; no claim these have gained native durable intents |
| GUI/Origin/Store | None constructed/published by the finite lab protocol; any prior/unknown association refuses. No physical Store attestation is manufactured |
| Unknown/non-cooperative process | Unsupported. An application mutex/marker cannot exclude it; discovery or inability to justify the bounded lab threat model blocks admission |
| External pending/receipt/archive/journal/attachments | Presence/unsupported layout or unreadability blocks. Do not resolve, clear, adopt or inspect unknown/protected scenes |

[SQLite transactions](https://www.sqlite.org/lang_transaction.html) reserve only
its coordinated writer access. In WAL, EXCLUSIVE is not a guarantee against
readers. OS directory/DB pins must separately protect path identity; they do not
turn a guard-file lock into subtree exclusion. No ACL change or hostile-client
security claim. Full old-application GUI tests are deferred unless an independent
safe profile/Store routing contract exists; never let a negative test open its
default user profile. Exact old-build new-schema refusal belongs to S3, not S2.

## 5. Normal close, crash and evidence expiry

Proposed lab lifecycle: Created -> Reserved -> SourceVerified -> Capturing ->
SafetyPointVerifiedHeld -> Closing -> ClosedObserved. Any mismatch, cancellation,
lost handle, deadline expiry or unknown outcome goes to Blocked/Abandoned.
None of these states permits DDL or business startup.

One bounded local registration/start record and exclusive terminal record bind
lab/Profile, original SafetyPoint request, session/generation, build/file/source
and sealed safety identity. Reuse the existing C0 attempt/result/safety artifacts
where applicable; any additional lab envelope is separate, strictly versioned
diagnostic provenance, not a153 journal or portable bearer permit. Exact file
format/lifecycle changes require the S2 grant; no such files are created here.

Proposed minimal file contract, fixed beneath the new lab root:

| Record | Purpose and bounded identity fields |
| --- | --- |
| `lab-registration.json` | Exclusive constructor record: format `rigarus-offline-lab-v1`, lab/Profile/creator UUIDs, build stamp, fixture-definition SHA, exact21 schema/history SHA and initial complete logical digest. Provenance only, not self-authenticating authority |
| `maintenance-lab/<session>/started.json` | Exclusive sync/readback of original lab/Profile/session/generation/SafetyPoint request, registration SHA, pinned file identity, owner build, start time and approved deadline budget. No serialized process handle/capability or reusable monotonic timestamp |
| `maintenance-lab/<session>/observed-exit.json` | Owner launcher writes exclusively **after** the exact worker handle signals exit: start SHA, worker final-report/safety proof identity if available, actual exit code/observed UTC and Clean/Cancelled/Blocked/Interrupted classification. A missing/mismatched worker report cannot become Clean |

Existing C0 attempt/result/safety formats remain. Strict root inventory includes
the C0 marker/guard, fixed DB and SQLite-managed WAL/SHM, these lab records and
explicit fixture metadata. Unknown siblings block. External lab records are not
silently included in backup-v1 or a complete recovery package.

On normal close, verify source unchanged and send the bound final report while
held, close auxiliary readers/reservation, release pins/lease last, then validate
exit and persist/readback the launcher's observation. The worker cannot claim its
own future exit occurred. ClosedObserved is historical, never LabEvidenceHeld or
a claim about writes after release.
Reopen is read-only revalidation under a **new live session**, retaining the same
original SafetyPoint request; it cannot auto-run capture or DDL.

After abnormal exit, a now-acquirable file lock does not prove clean completion.
Read original metadata and actual data; preserve incomplete/contradictory files,
report Abandoned/Unknown and block action. Do not initialize missing DBs, rotate
request IDs, replay, restore from backup or delete WAL/SHM. A new separately owned
fixture is a separate test, never recovery by renaming an unresolved old request.

## 6. Owner approval boundary

| Decision | Recommendation / currently only Proposed |
| --- | --- |
| S1-D1 | Accept FreshOfflineLab as a distinct finite synthetic development scope; no used-profile admission or A04 replacement |
| S1-D2 | Approve S2 private C0 held-session capture + minimum C1 live binding; preserve existing public interfaces and all negative attestation outputs |
| S1-D3 | Approve a fixed non-HTTP packaged worker/test launcher and bounded owned controls, no Tauri/Store/bootstrap or production IPC changes |
| S1-D4 | Review the separate [Employee Save authority contract](2026-12-06-issue-169-s1-employee-save.md) as conditional-D6 design; **not** Employee implementation in S2 |
| S1-D5 | Require the [future matrix/runtime gate](../acceptance/2026-12-06-issue-169-s1-gate.md); any unsupported participant/version/unknown result refuses; no blanket compatibility approval |

Approving architecture alone is not S2 implementation approval. A later precise
grant must name compatibility.py/private Session binding, fixed worker dispatcher,
owned synthetic fixtures/tests and bounded file envelope; no schema, migration,
153, employee/skills,175, production writers, system/Runtime installation or Release.
If the owner requires full Store qualification even for this no-WebView lab, S2
remains Blocked. No safety requirement is silently waived by this proposal.

`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
