# C2-B single-operation intent prototype — design only

## Design Compliance Checklist

Reviewed main `bfd4349713872d2d9df0f9a53f6db7e5e697bc9f`, the human merge
of PR #187. PR #182–#187 are merged; their partial implementation/native evidence
and design-only boundaries remain separate. #169 is Open. The latest explicit
[T1–T4 owner record](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456)
does **not** release C2-B. The current task authorizes this design and approval
sheet only; PR merge is not implementation authorization. PR #187 has no additional
review comment granting that release at inspection. Do not infer approval from
the shared repository account or an engineering progress comment.

Branch `codex/issue-169-c2b-full-day-intent-design` uses a separate worktree;
dirty root README/untracked documents and all earlier evidence are preserved.
Only Markdown and minimal planning references may change. No application,
probe, lockfile, build/workflow, database, Store or host configuration change.

Read current AGENTS, Design-First checklist, plan/playbook/decisions, affected
architecture/data-model/acceptance sections; C0/C1/C2 source/evidence; #187's
Closed-Store/next-decisions/alternatives; actual day-editor React/Rust/Python
request, receipt and transaction paths. Source revision/checkout-mtime/read-UTC
metadata is retained locally; affected-section review, not a full security audit.
UI original figures N/A: no layout or implemented UI change in this slice.

| Requirement | Authority / actual state | Design deliverable |
| --- | --- | --- |
| One FullDayCreate, original ID/payload before dispatch | Confirmed target; not implemented natively on this path | Exact operation/file/dispatch contract |
| One fresh synthetic Profile / paired test instance | Confirmed scope; physical Store attestation incomplete | Native scope binding, no Store-proof substitution |
| Freeze and Unknown preservation | Confirmed requirement; current sidecar serialization is not this protocol | Separate session/operation states and linearization |
| Receipt authority | Existing transactional receipts; GET omits stored payload hash | Bounded read-only proof proposal requiring explicit approval |
| T4 / A04 / C0 boundaries | Confirmed restrictions | No C2-B implementation, migration or positive quiescence claim |

## Implementation Plan — this documentation slice

1. Fetch current main; inspect #169 authority and #182–#187 state; stop before
   any product work unless a separately explicit bounded release exists.
2. Trace current renderer journal, native dispatch, authenticated local API,
   canonical payload hashing, SQL transaction/receipt and reopen behavior.
3. Specify one-operation native intent files, request/receipt matching, queue/
   freeze ordering, restart and refusal rules; list exact future code touchpoints.
4. Publish a future NOT RUN fault matrix and explicit implementation approval
   sheet. Leave uncertain Store/API requirements visible, not silently relaxed.
5. Check UTF-8/local links/diff/privacy, commit/push Docs-only Draft PR and update
   #169. No native/product tests/builds are requested by this design slice.

Preserve `migration_allowed=false`, `preparation_allowed=false`,
`Verified Quiescent=false`. No C2-A rerun, vendor contact, Runtime changes,
production gates, C2-B implementation, three-table migration, PR A, #175,
#130 D10 access, #153 changes, unknown-state cleanup, merge or Release.

## 1. Existing lifecycle and exact operation

The prototype means **`day_editor` submit with action `Create`**, routed to
`POST /day-editor/submit`. It does not mean the older non-receipted
`POST /day-draft-assignments` CRUD path, Draft Apply or Draft Restore.

```mermaid
sequenceDiagram
  participant R as React day editor
  participant L as WebView localStorage
  participant N as Rust day_editor / with_sidecar
  participant S as Authenticated local Sidecar
  participant D as SQLite schema21
  R->>L: remember original request; read back
  R->>N: submit same request
  N->>S: POST /day-editor/submit
  S->>D: BEGIN IMMEDIATE; profile/hash/id check
  S->>D: savepoint; Draft + history; receipt; transaction commit
  S-->>N: result after transaction context exits
  N-->>R: result, or transport error
  R->>L: settle only recognized matching result
  Note over L,D: Lost response retains original; existing user-driven retry exists, but this prototype must not use it
```

`day_editor_store.submit` hashes `request.model_dump(mode="json")` using Python
`json.dumps(sort_keys=True,separators=(",", ":"))` and SHA-256 of UTF-8 bytes.
Default Python ASCII escaping is part of the **existing** calculation. Do not
replace it with another serializer, NFC normalization or sorted employee input.
Identical UUID/body returns the stored receipt; changed body gives REQUEST_REUSED.
The database context commits before a normal return is delivered to FastAPI.
Receipt insertion failure rolls back the transaction. WRONG_PROFILE and
REQUEST_REUSED responses are not proof of a new, matching terminal receipt.

`DayEditorWorkspace` binds the immutable database ProfileId. `DayEditorReceipts`
holds RequestId, PayloadSha, ResultJson, RecordedAt, with update/delete guards.
The GET receipt route checks ProfileId in a read transaction and returns the
stored result, or NotFound. **It omits PayloadSha**. Current Rust `day_editor`
uses generic authenticated HTTP and no native Full Day intent journal. Existing
`draft_journal.rs` instead has Apply/Restore-shaped request/reviewed files; do
not relabel a Create as Apply or write to those pending filenames.

### Original Create payload — no invented expected revision

| Field | Preserved rule |
| --- | --- |
| profile_id / request_id | Exact canonical lowercase UUIDs, original immutable pair |
| action | Exactly Create; native envelope operation is FullDayCreate |
| work_item_id / expected_project_id / crew_id | Saved positive safe-integer identities; parent checked by backend |
| local_date / notes | Existing valid local date, exact notes including whitespace; existing2000-character/NUL restrictions |
| employee_ids | Exact null versus explicit array, including explicit empty; unique IDs, current1000 bound; do not infer Home Crew attendance |
| staffing_confirmed | Actual explicit boolean; do not invent confirmation |
| id / expected_revision | **Absent for Create** in the retained wire request. Backend model defaults become null for its own fingerprint. No request revision1 is manufactured |

The committed receipt's record must be `FullDayDraft`, revision1, Draft, matching
parent/WorkItem/Crew/date/notes/actual-member semantics. A later Edit may change the
live record; the immutable Create receipt is historical evidence, not a requirement
that the current row remain revision1 forever. Resource observations in it are
historical/Pending, never a renewed dispatch approval. No Rig/driver approval is
inferred from fields that this request does not contain.

## 2. Proposed bounded native lifecycle and trust boundary

```mermaid
sequenceDiagram
  participant R as Untrusted renderer input
  participant N as Scoped native coordinator
  participant F as Owned durable intent directory
  participant S as Existing authenticated Sidecar
  participant D as SQLite existing receipt transaction
  R->>N: Create with original Request ID
  N->>N: validate exact test scope and operation
  N->>F: create-new intent; sync; strict readback
  N->>N: wait for sidecar slot; final freeze/generation check
  N->>F: persist dispatch-attempt; sync/readback
  N->>N: recheck freeze; claim single dispatch
  N->>S: one POST, original body only
  S->>D: existing transaction and receipt
  S-->>N: result or lost response
  N->>S: read-only matching receipt proof
  N->>F: persist terminal proof or retain Unknown
  N-->>R: exact native state; never migration authority
```

Native owns fixture-root selection, scope marker, instance/session/generation,
file operations and request dispatch. React cannot supply absolute paths, a
database connection, SQL, a fake Store-ready flag or a new generation. Sidecar
authentication stays loopback/token/owned-process based; tokens are not journalled.
The authoritative commit decision is the SQLite receipt transaction, not React,
native attempt markers, transport status, a hash alone or a matching schedule row.

One active request per Profile; one new fixture Profile and native instance per
run. Native checks the exact controlled DB path/physical identity, schema21 and
live status ProfileId against a test-created marker. A marker alone is not proof
of exclusivity. Native handle guard coordinates only this prototype's cooperative
instances. Additional instances, unexpected files or identity change block it.

Physical WebView Store/Origin enumeration and A04 exclusion are still unqualified.
Do not write a fake paired-Store attestation into the marker. Native-only fixture
tests can exercise the coordinator without claiming renderer identity. A real GUI
case requiring an independently fresh paired Store stays **Blocked** if that
identity cannot be supplied under a separately approved existing test mechanism.
No production WebView bootstrap, permissions or UDF architecture is changed.

## 3. Native file contract — Proposed v1, not created by this PR

Owned fixture-relative directory: `c2b-full-day/<profile_id>/<request_id>/`.
Its permanent guard/session marker and exact root are native-selected. This is
outside existing `data/draft-recovery` Apply/Restore namespaces. No existing root
or pending request is adopted. Never scan AppData or actual browser storage.

| Member | Required content / meaning |
| --- | --- |
| intent.json | format `rigarus-c2b-full-day-intent-v1`; operation FullDayCreate; exact original wire request; normalized field-presence metadata; profile/schema/build/DB identity; originating native instance/session/generation; created UTC; envelope payload SHA-256 |
| dispatch-attempt.json | Original request/envelope digest and originating session; single attempt number1; attempt time; indicates **may have been sent**, never committed |
| terminal.json | Same identities/digests; type-specific authenticated server receipt proof; Committed or stored Rejected; native validation version; recorded UTC |

Session identity is not a new business Request ID. Reopen creates a new native
session but retains the original request's originating identity. Its only allowed
operation is read-only reconciliation; it cannot dispatch using the old generation.
Do not rewrite the request with the new session or use a new Request ID to resume.

Use exclusive creation and retained handles, reject reparse/path escape and
duplicate/unknown fields, bounded strict JSON and deterministic envelope hashing.
SHA-256 is content-integrity evidence, not encryption, a signature or authorization.
Write all bytes, `sync_all`, read back and compare **before** acknowledging durable
registration or dispatch eligibility. Keep partial/invalid files after failure and
return Blocked. A file merely existing or parsing is not proof its original write
was flushed. After restart, never dispatch from a recovered file automatically.
No overwriting/removing intent, attempt, terminal, partial file or old recovery point.

Do not modify the existing Draft Journal's public format/retirement semantics.
Reuse its reviewed create-new/sync/guard patterns in a narrowly scoped module;
do not build a generic persistence platform. This design does not claim qualified
power-loss durability, parent-directory flush semantics or installed-disk behavior;
future crash tests must prove the specified process-interruption boundary.

Proposed resource bounds: original wire UTF-8 and existing backend canonical
encoded body each <=64000 bytes; intent <=256KiB; terminal/HTTP proof <=1MiB;
JSON depth<=16; one active request, <=16 retained request directories per run.
Reject overflow, never truncate payload/proof or auto-delete to free capacity.
No timeout increase: keep current HTTP60s, editor150s and backend30s limits.
Filesystem stalls cannot be made safe by merely timing out the caller: retain the
original worker ownership and forbid any late dispatch after a freeze/cancel.
Precise bounds are proposed for review, not new production policy.

Use a native monotonic absolute admission deadline no greater than the existing
150s editor budget, including queue/registration time; recheck before the claim.
No unbounded retry/wait is added. If a blocked OS call outlives the caller, it
still cannot dispatch when it resumes after that deadline. Already claimed work
remains potentially executed and must settle; UI timeout does not release it.

## 4. Freeze and dispatch ordering

Use two orthogonal state dimensions, rather than pretending a successful Freeze
means every operation is finished:

| Session admission | Meaning |
| --- | --- |
| Running | New scoped Create may register and compete for one dispatch slot |
| FreezeRequested | Native latch set; reject new and queued-but-unclaimed Create; settle only previously claimed work |
| Frozen | Latch retained; no active/queued dispatch claim and no unresolved scoped request; **FullDayCreate scope only** |
| Blocked | Unknown, identity mismatch, corrupt state or lock loss; no new dispatch |

| Request state | Meaning |
| --- | --- |
| Registering / DurableQueued | Complete intent being persisted / retained but no dispatch claim |
| InFlight | Irrevocable single native handoff claimed; request may reach/commit at backend |
| TerminalConfirmed | Matching stored Committed/Rejected receipt independently checked and terminal file durably read back |
| Unknown | May have executed; no reliable matching terminal proof |
| Blocked | Conflicting/corrupt identity or storage; originals preserved |

Reuse the existing sidecar serialization slot for the actual blocking HTTP call.
Add a small **separate** coordinator lock for phase/generation/one-request state;
Freeze latches under that lock and does not wait while holding it. Status must not
block on the network-held sidecar slot. No main-thread network/file work.

Dispatch sequence: persist intent; wait for sidecar slot **without** the
coordinator lock; acquire coordinator lock; recheck exact phase/session/generation;
release coordinator lock; persist/read back the attempt outside that lock;
reacquire it, recheck phase/session/generation/deadline and claim InFlight; release it;
invoke the one fixed transport synchronously on that same owned worker while
retaining its sidecar slot. No detached executor/requeue after this handoff.
No automatic restart/retry of that request, HTTP redirect or generic endpoint.
No file I/O or network wait holds the coordinator lock. An attempt file written
before a winning Freeze is retained as conservative evidence, not permission to send.

**Linearization:** the final native InFlight claim is the irrevocable handoff,
not proof of an OS packet or SQLite execution. Freeze before that claim prevents
dispatch, including work queued on the sidecar mutex. A claim that wins first is
admitted work and may produce network bytes after FreezeRequested; its real
outcome must be reconciled. It is never silently classified as an unsent queue.
Frozen is reported only after these claims finish and terminal accounting succeeds.
If the owner instead requires preventing every post-latch network byte, this
blocking-client design does not prove it; stop and review that different contract.

Freeze invalidates queued/new admission, not the identity of already claimed
work. Completion may settle only its captured original request/dispatch token,
even after the session freezes; it cannot clear another request, reopen admission
or overwrite a new session's state. A generation mismatch on new dispatch rejects;
an old authoritative receipt remains eligible for read-only reconciliation.

Receipt production/HTTP completion must not acquire the coordinator lock, call
back into `with_sidecar` or require renderer acknowledgement. Return transport
data and release the sidecar slot before read-only proof lookup; settlement then
persists terminal evidence under the scoped ownership. Never wait for a receipt
while holding a lock that its producer needs. Existing global slot serializes
HTTP; do not add a second network-held admission mutex or inverse lock order.

A freeze/cancel during registration or durable queue leaves the original intact,
no POST. Native may report NotDispatched only if its live worker can prove no
claim occurred; that is **not** a server Rejected receipt. Restart never promotes
absence of an attempt file to definite failure. Unsettled work keeps the session
Blocked/FreezeRequested, not clean Frozen. No automatic thaw/resubmit is in scope.

## 5. Read-only receipt proof needed for exact recovery

**Existing receipts support the transactional basis, not the complete prototype
contract as currently exposed.** Propose one synthetic-only fixed route:
`POST /day-editor/prototype/resolve-create`, read-only despite POST. It receives
the exact retained Create body, uses the existing Pydantic/canonical hash rules,
checks the current Profile and reads the existing receipt in one read transaction.
It never calls submit, writes a receipt or replays an operation.

Proposed response: proof format/version, FullDayCreate operation, current database
identity, original request_id, exact backend canonical-request JSON string, its
SHA-256, stored receipt PayloadSha (if found), and immutable ResultJson. Native
parses the canonical request and compares **every normalized field** with the
retained original, allowing only existing absent-id/revision -> null defaults;
checks SHA of exact canonical bytes and equality to stored PayloadSha; then
strictly validates typed result, IDs, revision, full notes/members and flags.
Keep native envelope SHA and backend PayloadSha separately named: they hash
different encodings. No cross-language serializer equivalence is assumed.

No row -> NotFound -> Unknown. Hash/profile mismatch -> Blocked, original retained.
Only a matching stored receipt can terminalize Committed or one of the existing
definitive Rejected codes. WRONG_PROFILE/REQUEST_REUSED, generic409/422/500,
timeout, malformed/oversized reply or inability to query -> no terminalization.
Reject duplicate fields, illegal states and truncated proof. Do not change the old
receipt GET response or submit/hash/transaction semantics. The new route is gated
to the exact approved fixture/instance; fixed allowlisted paths and existing
loopback authentication; no arbitrary file/SQL/URL input.

The future dedicated synthetic opt-in must be forwarded through the existing
owned sidecar launch into API construction, binding the native instance marker
to the exact fixture database/Profile. Renderer-supplied session labels cannot
enable the route. Ordinary startup keeps it unregistered/disabled. The token
continues to protect HTTP, but possession of an instance UUID alone is not an
authorization mechanism or proof against arbitrary local clients.

Even the first successful POST is followed by read-only proof before native
TerminalConfirmed. If receipt confirms Committed but terminal persistence fails,
report `server_outcome=Committed / native_state=Blocked`, keep originals and tell
the user not to Save again. Do not relabel a known commit as rolled back. On next
open, re-read the authoritative receipt; no replay or backup replacement.

## 6. Restart, UI and coverage boundary

Before enabling prototype Create, validate the exact fixture/session marker,
schema/profile identity and all owned intent files; reconcile retained originals
using only read-only proof. NotFound/unavailable/invalid stays Unknown/Blocked
across both first and second reopen. A new process ID, empty current renderer key
or lack of a receipt does not authorize a fresh Save. No automatic submit, cleanup,
new Request ID, compensating Cancel or Restore. Unexpected legacy/native pending
blocks prototype admission; do not open protected or unowned state to diagnose it.

Prototype React may show original request, native state, Freeze and read-only
Resolve. After dispatch, Close is not transaction cancellation. Disable the existing
Retry-submit path **only in prototype mode**; no user-driven duplicate submit in
this prototype. Its retained renderer journal remains secondary; conflicts with
native state block rather than clearing either. Edit/Cancel remain the existing
non-prototype contract and cannot enter FullDayCreate admission. Default UI,
ordinary profiles and test_writes/production gates are unchanged.

The coordinator covers **only this instance's guarded FullDayCreate path**.
Employee/Project/Crew/Rig/Legacy/Edit/Cancel/Apply/Restore/import are Unsupported
for this protocol, not frozen. Direct backend/old-client paths are not captured
by a native wrapper. Do not expose a generic operation selector or claim all
writers stopped; a test trying an unsupported operation returns Unsupported without
dispatch. Other existing product paths remain outside the prototype's authority.

C0/C1 code and held-lock interfaces are unchanged. Never suppress observation of
these new pending files to gain admission, add migration eligibility or treat C0
SafetyPoint as request proof. backup-v1 is not expanded to contain this ledger or
claim disaster recovery; independent future compatibility review remains necessary.
C0's current external-state checks do not enumerate this new directory; no C0
success value is interpreted as coverage of it. Existing false authority flags
must remain false rather than changing C0 to whitelist the prototype ledger.

## 7. Minimal future code and interface change list — approval required

| File / narrow component | Proposed future change |
| --- | --- |
| `src/Rigarus.Tauri/src-tauri/src/day_create_intent.rs` (new) | One-operation strict DTO/files/ownership/session/freeze/proof validator; no generic coordinator |
| `src/Rigarus.Tauri/src-tauri/src/main.rs` | Explicit synthetic-only command/handler; capture native caller/instance; final gated Create dispatch; ordinary bootstrap/commands unchanged |
| `src/Rigarus.Tauri/src-tauri/src/sidecar.rs` | Fixed Create/proof helpers, request/response bounds, no retries; no changes to generic master writer semantics |
| `src/Rigarus.Tauri/src/day-editor-state.ts`, `day-editor.tsx` | Optional explicitly gated prototype transport/state display, retain original Create, no prototype Retry; existing default flow unchanged |
| `src/Rigarus.Backend/rigarus_backend/day_editor_api.py` | Synthetic-only read-only resolve-create route with exact fixture/instance validation |
| `src/Rigarus.Backend/rigarus_backend/day_editor_store.py` | Small read-only proof helper; reuse/extract exact current hash calculation without output/SQL semantics change |
| `src/Rigarus.Backend/rigarus_backend/sidecar.py`, `api.py` only if needed | Forward the narrow synthetic opt-in and owned-instance binding; default off, no generic fault or write endpoint |
| Corresponding Rust unit/contract, day-editor React tests, Python day-editor/sidecar tests | Matrix cases; test-only controlled faults in owned fixtures, never production injection |

No changes to schema/migration/backup formats, Cargo.lock, production UDF/bootstrap,
IPC capabilities, `draft_journal.rs`, Draft Apply/Restore or C0 live-session APIs.
If implementation needs those changes, stop for a new scope instead of expanding
this list. Native-only core evidence is distinct from blocked GUI Store evidence.

## 8. Approval readiness and stop conditions

**Ready with conditions for bounded implementation approval; not authorized to
implement.** Owner must explicitly release T4 for the named files/operation and
approve the exact read-only proof extension, freeze handoff meaning, new external
ledger retention and native-versus-GUI qualification boundary. See
[approval sheet](2026-12-05-issue-169-c2b-implementation-approval.md) and
[future matrix/evidence](../acceptance/2026-12-05-issue-169-c2b-full-day-gate.md).

Stop if canonical/receipt identity cannot be proven, a write path can bypass the
scoped gate while claimed covered, unknown original state would require adoption,
cross-process/store identity is unprovable for the intended test, or any new schema,
core recovery/C0/production bootstrap change is required. Do not expand into a
universal ledger, distributed system or complete Closed-Store Maintenance.
