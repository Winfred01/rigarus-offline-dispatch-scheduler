# Closed-Store Maintenance — architecture proposal only

## Design Compliance Checklist

Baseline main `5bb822b7d54a7eeaa26f464458aa26c260632a91`; PR #185 and #186 are
human-merged. [Owner decision 7434593456](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456)
formally accepts T1–T4 and permits **only** upstream-draft preparation and
architecture review. Older Proposed wording in PR #186 is historical, not a reason
to request T1–T4 approval again. A04 FAIL/full C2-A NOT READY remain binding.

Independent branch codex/issue-169-closed-store-design preserves the dirty root
and earlier worktrees. Repository is public. Only sanitized Markdown and planning
references may be submitted. No application/probe/source/test/lock/build/CI change.

Read affected sections of AGENTS 880c79b/checklist d3b9bea; plan/decisions 9d10baf,
playbook/demo 73f5813, architecture c98e6df, data b20bd30; current C0/C1/C2 and
disposition/diagnostic records. Current Rust bootstrap/sidecar/journal, day-editor
state, roster stores and C0/C1 connection/admission code were inspected. Required
sources are readable; revision/checkout/read metadata will remain in local review
evidence. Checkout mtimes are not authority. UI/DOCX figures N/A: no UI design or
implementation in this slice; a future maintenance UI needs its own review.

| Requirement | Existing evidence / design gap | Deliverable |
| --- | --- | --- |
| Upstream clarification | Raw callback boundary and two non-null free controls already measured; root cause unknown | English DRAFT/NOT SENT, no new execution or attachments |
| Closed Store versus pending work | C2-A lifecycle is partial; C1 cannot prove complete physical/window/request coverage | Explicit conjunctive gates, no promotion of absence to safety |
| Maintenance continuity | C0 has bounded live reservations and standalone capture; no complete native freeze/authority | Session/lock/handoff design and fail-closed conditions |
| Minimal local architecture | One operator still has native/renderer/sidecar processes | Reuse existing supervisor and worker; no distributed coordination service |
| Owner choices | T1–T4 accepted; C2-B/migration/PR A/175 blocked | New decisions remain Proposed and separate |
| Future qualification | No current authorization for execution | Matrix with every new product/native case NOT RUN |

## Implementation Plan — documentation only

1. Verify latest GitHub state and exact owner decision; retain all old results.
2. Review primary WebView2 lifecycle/ownership/security and SQLite backup/locking
   references, plus actual local code. No probe, Store, database or Runtime opened.
3. Prepare the English sanitized source-based repro recipe/questions, explicitly
   unsent; no upstream issue, email, PR, attachment or vendor contact.
4. Define a minimal local Closed-Store state machine, trust/coverage boundaries,
   durable-original-request requirements, continuous held maintenance scope and
   Unknown/restart rejection. Identify prerequisites that are not implemented.
5. Compare A–D, separate essential/deferred/production-only work, and propose a
   small **future** slice contingent on explicit T4 rescoping, never implied here.
6. Prepare owner decision sheet and NOT RUN acceptance matrix. Update only
   planning/decision pointers; UTF-8/link/privacy/diff checks; Docs-only Draft PR
   and #169 progress. Existing automatic CI is tracked, not manually rebuilt.

All code, native tests/builds, databases, migrations, Runtime installation,
production gates, unknown state cleanup, protected #130 D10, #153 protocols, host
settings/reboot, automation, merge, Release and external sending are excluded.
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.

## Decision summary

Closed-Store Maintenance is **conditionally plausible for a newly owned,
bounded synthetic scope, not currently proved or implemented**. It can reduce
live-renderer races; it cannot turn browser exit into proof that every Save is
resolved or every future Store access excluded. A04 remains FAIL under T1. An
app-owned guard is a complementary cooperative control, not an A04 replacement.

Recommend A now (preserve the contract and review the unsent clarification),
with B as a possible building block of C after separate approvals. Do not start
C2-B or production bootstrap changes under this document. If non-cooperative
access or complete request accounting cannot be proved, the result is Blocked.

## Actual implementation versus missing evidence

| Source reviewed | Present capability | Missing / consequence |
| --- | --- | --- |
| `src/Rigarus.Tauri/src/day-editor-state.ts` and `day-editor.tsx` | Per-profile pending key; remember/read back the original payload before send; settle only matching recognized response | Renderer observation is not complete physical Store coverage; lost response retains original request |
| `src/Rigarus.Tauri/src-tauri/src/draft_journal.rs` | Controlled native Draft pending/restore-pending, original identities and recovery semantics | Not a ledger for all master-data writes; no change to Draft Restore semantics proposed |
| `src/Rigarus.Tauri/src-tauri/src/main.rs` / `sidecar.rs` | Current-process sidecar mutex, existing whole-DB recovery guard, lazy startup and owned-process shutdown | Not a global maintenance freeze; queued commands/lazy restart need explicit admission before and inside dispatch |
| `src/Rigarus.Backend/rigarus_backend/storage.py` / `db_recovery_scope.py` | Registered synthetic admission, SQLite connection lifecycle and exclusive guard-file handle | Ordinary/unregistered profiles and old/raw clients do not acquire a universal maintenance protocol |
| `compatibility.py` / `maintenance_attestation.py` in the same backend package | Strict C0 identities/schema, live reservation, separate safety-point verification; C1 negative evidence | Standalone capture releases its lease; C1 observations do not prove physical Store/window completeness |
| Roster/project Stores and APIs | Transactions for ordinary saves | No common authoritative durable original request/terminal receipt for every Save |

The observed renderer key is `rigarus.day-editor.pending.v1.<profile_id>`.
`remember` persists and reads back before dispatch; `sendRemembered` reuses the
exact original; recognized matching settlement can clear it. Timeout, closing,
absence of a receipt or a blank key is not a terminal outcome. Existing native
Draft files are separate evidence. This review opened source, not any actual
pending, receipt, Store, database or recovery scene.

Current Tauri configuration creates a business WebView during startup; it does
not yet perform the proposed native pre-bootstrap registration. Sidecar shutdown
can ultimately terminate its owned process after a bounded wait. Termination
does not prove that an in-flight transaction did not commit. No current startup,
shutdown, IPC or recovery protocol is changed by this proposal.

### Bounded writer catalogue required before implementation

Inventory Project/WorkItem, Employee/Crew/Foreman/Rig, legacy assignment/staffing,
working calendars/availability, project-import confirmation, supported test-only
daily/Draft operations, initialization and background backup/recovery jobs.
Disabled UI is not proof that a command or API cannot run. Reads that lazily
start/initialize the backend also require admission. Classify by effects and
connection lifecycle, not HTTP verb. This is a review checklist, **not a claim
that the complete catalogue has already been instrumented**. Unknown routes or
jobs prevent positive proof. Existing production gates stay closed.

## Minimal local architecture and trust boundaries

Use one existing native Tauri supervisor, one controlled Profile/Store pair,
one business window and the existing sidecar executable. The native supervisor
survives closing business WebViews; a later explicitly designed maintenance
worker mode must not auto-initialize or upgrade a database. No extra permanent
service, cloud coordinator, broker, distributed lease or consensus is needed.

```mermaid
flowchart TD
  W[Registered business WebView: untrusted observations] --> N[Native supervisor: bound dispatch and freeze epoch]
  N --> J[Future durable original intent and terminal outcome records]
  N --> S[Owned normal sidecar: registered operations and connections]
  S --> D[Exact synthetic database]
  N --> C[Close and account for registered browser lifecycles]
  C --> H[ClosedObserved: historical fact only]
  H --> M[Future bounded maintenance worker: held C0 lease and reservation]
  M --> V[Independent schema, external-state and SafetyPoint checks]
  V --> G{All independent gates proved?}
  G -->|No or unknown| B[Blocked; preserve evidence]
  G -->|Future separately qualified scope only| P[CandidateHeld; no migration authority]
```

**Native registration, before WebView creation:** bind database/profile UUID,
exact allowed build/schema/history, Store identifier, canonical physical UDF
identity (volume/file identity and no reparse escape), intended Origin/profile/
Environment, boot generation, owned process handles and window registrations.
Random IDs or path strings alone are not physical ownership. Validate source
Origin and message scope on native receipt; do not trust renderer-supplied paths
or identities. [WebView2 security guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/security)
supports checking the source of native-facing messages; the registration and
coverage protocol here is a Rigarus proposal, not an SDK-provided guarantee.

Only fresh test-created pairs qualify for a future prototype. No adoption of
an existing default UDF, alternate partition or unknown localStorage namespace.
App preferences must be preserved. Do not parse LevelDB, clear keys, traverse
unregistered Stores or infer coverage by filesystem/process enumeration. Extra
unregistered windows, profiles, instances or Origins yield Unsupported/Mismatch.

The cooperative native guard records one live owner/session and holds an OS
handle. It cannot force old binaries, arbitrary SQLite clients or a same-user
non-cooperative browser to obey. Its protection is not inherited by directory
descendants merely because the guard file is locked. Neither an application
mutex nor exclusive sharing on that file proves exclusive UDF ownership. A04
and the old-client coverage gap remain independent blockers under current T1.

## Proposed lifecycle — no transitions implemented here

| State | Entry evidence and permitted action | Exit / refusal |
| --- | --- | --- |
| BootBlocked | Before business WebView, lazy backend start or DB initialization; inspect only registered session metadata | Unknown/abandoned session stays blocked; never create empty DB to conceal it |
| RunningScoped | Exact fresh pair and finite writer/window catalogue registered under native owner | New maintenance request increments generation and closes admission |
| Freezing | Atomically reject new mutations, queued dispatch, view creation, profile changes and lazy restart | A raced command or missing participant invalidates session |
| Draining | Account for every admitted original request and job without blocking its completion lock | Active waits are bounded; Unknown preserves original ID and blocks |
| Closing | Terminal requests proved; close owned business WebViews and normal backend connections/process | Missing/error exit evidence blocks; forced death is not terminal-write proof |
| ClosedObserved | Matched browser exit and retained process-handle evidence; no business WebView remains | Historical observation only, not permission or future exclusion |
| Reserving | Native freeze/guard still held; matching maintenance worker acquires C0 lease and reservation, rechecks identities/external state | Handoff gap or non-cooperative scope not accounted for: Blocked |
| CandidateHeld | All gates below simultaneously proved and kept live | **Unavailable in current implementation/qualification**; never grants migration here |
| ReleasedClosed / Revalidating | Release in controlled order, then new generation and startup checks before reopening | No reuse of exported proof, stale session or prior request ID for a new operation |
| Blocked / Unsupported / RecoveryReviewRequired | Incomplete coverage, unknown result, mismatched identity, lost lock or unreadable state | Preserve all originals; separately reviewed resolution, no cleanup/replay |

Cancellation before dispatch is different from cancellation after dispatch.
After dispatch, close/timeout cannot cancel a possibly committed Save. A normal
abort may release a session only after accounting for its actual outcomes; it
cannot silently roll back a business transaction with uncertain commit status.

## Request authority and freeze protocol required in a future slice

1. Persist the operation type, exact Profile/session/generation, original Request
   ID, necessary payload and revision **before dispatch**. A payload hash alone
   cannot recover the original request. Persistence failure prevents dispatch.
2. Obtain an operation-specific durable terminal outcome/receipt. Existing Draft
   receipt semantics remain authoritative for that operation only. Employee
   creation without such a receipt cannot be resolved by matching a name or row
   count. Unknown stays Unknown, with the original request retained.
3. Freeze every native dispatch path and validate the same generation at backend
   admission. Recheck inside the sidecar mutex, including already queued calls
   and lazy startup. Reject new windows, navigation/profile switching, background
   jobs and automatic restart. Do not hold a dispatch mutex while waiting for
   completions that require that mutex: draining must not deadlock settlement.
4. Drain admitted calls and actual DB connections; then close the exact owned
   normal sidecar. Observe its process handle, not a process-name search. A lost
   response or abnormal exit leaves unresolved intent and prevents continuation.
5. Register BrowserProcessExited before closing all owned Controllers/WebViews,
   release references and validate Environment/sender/PID/exit kind and retained
   process handle. A window-close event alone is insufficient.

This is **C2-B-level authority work, still blocked by T4**, not functionality
added to the C1 inspector. Complete writer coverage is required before a future
whole-Profile candidate; a one-writer prototype must report all others Unsupported.

[Environment5](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment5)
describes browser-process exit after the associated collection releases resources,
including the UDF. A matched event is useful lifecycle evidence. It does not stop
another process from opening a new Environment afterward, nor settle SQLite
requests independently. A missing callback is not replaced by a process scan.

## C0 integration and the check-then-act boundary

The native guard and freeze must remain held across normal-sidecar shutdown,
handoff and maintenance. The current normal process does **not** transfer its C0
handle/reservation automatically to a maintenance worker. Account for this gap:
old/non-cooperative participants cannot be excluded by asserting the cooperative
guard works. If their absence/exclusion is unproved, stop. Acquiring C0 after the
handoff is only one later gate; it cannot repair unknown earlier outcomes.

After acquisition, retain the **same** live C0 maintenance lease and SQLite
reservation continuously through schema/profile/external-state checks, independent
SafetyPoint verification and any separately approved future action. Count zero
business connections, one known maintenance reservation and any explicitly scoped
backup reader; do not falsely claim every SQLite connection is closed.

Current `Scope.capture()` takes its own maintenance lease/reservation and releases
them on return. It is not a composable live permit; nesting it inside another
exclusive session is not a supported handoff. A future in-session SafetyPoint
adapter/lifetime contract needs independent core-interface approval. Do not
release/reacquire between checking and acting or treat capture JSON as authority.
No C0 interface or recovery protocol is modified now.

SQLite's [online backup](https://www.sqlite.org/backup.html) produces a snapshot;
it does not attest renderer state. [WAL concurrency](https://www.sqlite.org/wal.html)
allows readers alongside a writer. A held SQLite write reservation coordinates
SQLite writers, not browser ownership, hostile file replacement or all old
readers. Never delete WAL/SHM to manufacture quiescence. Existing schema21,
backup-v1 Inspect/Verify and their limited restore meaning stay unchanged.

### Conjunctive gates, not an exported permission token

A future CandidateHeld requires all of: qualified Store ownership/exclusion;
complete registered window/instance/writer coverage; durable terminal accounting
for every original intent; no active jobs/business connections; matched browser
release; exact live C0/profile/schema/history/external-state validation; independently
verified SafetyPoint; and continuously held guard/freeze/lease/reservation.

**The Store gate is unresolved because A04 is FAIL under T1.** Avoiding an occupied
Controller call does not satisfy it. Any alternate scope/contract requires a new
explicit owner decision and evidence; none is approved here. Other gates are also
unimplemented. CandidateHeld is therefore unreachable today. Even a future
qualified candidate is only a prerequisite for a separately authorized action;
all three authority flags remain false in this design.

Any new write/window/navigation/profile or Origin change, process replacement,
control-channel loss, lock/lease failure, changed source/external state or deadline
expiry immediately revokes observations. A timestamp/nonce alone is insufficient.
Use live native ownership, generation and held resources at every transition;
serialized reports are diagnostic output, never reusable bearer capabilities.

## Crash, startup and unknown evidence

On normal reopen, start from BootBlocked and obtain a new generation; verify the
same physical identities and original request outcomes again. On abnormal exit
or abandoned guard, never infer the previous session finished. Do not auto-replay,
replace Request IDs, clear journals or restore an old snapshot over a possibly
committed database. Retain evidence and reject normal writable bootstrap when
outcomes cannot be resolved under the separately approved protocol. First and
second reopen must be idempotent and preserve all uncertain records.

An existing backup is neither a request receipt nor permission to initialize a new
database. Unsupported external recovery files or attachments remain blockers;
no discovery of protected or unknown scenes is authorized by this design.

## Avoiding excess architecture

| Category | Minimum / boundary |
| --- | --- |
| Essential before any positive claim | One local native owner/registry, exact Store/Origin binding, complete bounded writer catalogue, durable original/terminal accounting, one freeze generation, owned exit evidence, held C0 session and startup rejection |
| Defer | General replay/recovery engine, legacy Store adoption, transparent multi-window recovery, generic permission platform, multi-user/host coordination, background maintenance service |
| Separate production qualification | Installed startup/upgrade/reboot, offline VM, old-client/security/Runtime matrices, performance and privacy qualification; current results not inferred |
| Do not bundle into Employee PR A | Native bootstrap/Store lifecycle rewrite, C2-B intent authority, C0 live-session extension, full DB recovery/backup redesign |

The product remains single-operator/offline. These controls support data safety,
not a replacement product roadmap. Recommendations, version history and later
employee-calendar exports remain the product goals; formal exports still follow
the previously agreed customer-feedback priority. If the prerequisite cost is
disproportionate, pause at Blocked and obtain an owner scope decision instead of
weakening gates or building a generic coordination framework.

## Smallest future slice and approval boundary

No implementation slice is unlocked now. After architecture review and **explicit
limited rescoping of T4**, a possible first prototype is durable native
intent-before-dispatch plus freeze/Unknown accounting for **one existing
receipt-backed Full Day Create operation**, on a newly owned synthetic pair.
Reuse existing receipt rules; every other writer remains Unsupported. This is a
bounded part of C2-B, not complete Closed-Store proof, migration, PR A or #175.

Native Store/bootstrap binding and a held-session C0 SafetyPoint adapter each need
named interface/implementation approval as well. Without those approvals, the
next action is document/vendor-draft review only, not coding or another C2-A run.
See [owner decisions](2026-12-05-issue-169-next-owner-decisions.md) and
[comparison/future matrix](../acceptance/2026-12-05-issue-169-c2-alternatives-review.md).
