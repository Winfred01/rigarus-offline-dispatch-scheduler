# #169 C2 — native request authority and owned WebView lifecycle (Proposed)

## Design Compliance Checklist and scope

December4,2026; main freshly fetched as
`d2df3b082b7ad86e8bcc98483bd91c9f2a4cab1a`, human merge182. C1 remains partial;
its merge does not accept complete attestation or authorize PR A. CI260's single
unchanged failed-job rerun succeeded, while its original45s timeout remains a
failure with **unconfirmed cause**. No more retries are proposed.

This task is **source review, architecture and bounded design validation only**.
No C2 runtime code/format is registered, no existing database/store is opened,
no schema, ledger, WebView environment or permission is changed. Isolated branch
`codex/issue-169-c2-native-authority-design`; original dirty root preserved.

Sources reread at current main: AGENTS880c79b; Design-Firstd3b9bea;
plan8ec85d2 employee/bulk sequencing; playbook/demo73f5813 qualification/UAT;
architecturec98e6df153 maintenance; datab20bd30 typed history;
decisions04b9621 C1 partial boundary; security/ADR current backup/recovery limits;
C0 and [C1 design](2026-12-04-issue-169-c1-attestation.md)/evidence. File checkout
mtimes approximately20:14 UTC are not approval times. Actual C1 Python session,
TS observer/editor, Rust IPC/sidecar/journal and API/store transaction code were
inspected. No UI layout change: original design images are not claimed viewed.
Runtime lock pins Tauri2.12.5, tauri-runtime-wry2.12.3, wry0.57.2; no upgrade.

## Implementation Plan — this design task only

1. Commit this checklist and protocol before any abstract design probe.
2. Review C1's bounded guarantees and CI260 attempts from real logs, retaining
   original failure and separating branch/merge/installed evidence.
3. Enumerate writer/store authority, specify ordering, crash uncertainty,
   maintenance handoff and incompatible/unknown-client behavior.
4. Check a finite abstract model of admission versus freeze/crash; show unsafe
   variants produce counterexamples. This is not product or Windows proof.
5. Submit documentation-only Draft PR and review results. Future C2 runtime,
   all-store adoption, PR A,175, schema/recovery changes require separate approval.
   Do not modify merged182, automation, host settings, protected130D10 or153.

## Recommendation and alternatives

**Propose a native coordinator with durable write intents before dispatch and an
explicitly owned WebView environment.** Keep C1 as negative evidence; no renderer
message is authoritative clean-state proof. This is not a universal recovery
engine and adds no automatic Resolve/Replay/Archive/Restore.

| Alternative | Decision / limitation |
| --- | --- |
| Continue polling localStorage | Reject as positive proof: cannot establish every origin/store or close the new-Save race |
| Treat database backup/zero connections as clean | Reject: neither accounts for browser pending or lost responses |
| Use an outside native intent ledger | Recommended for the next **approved synthetic** slice; conservative Unknown across non-atomic commit boundaries |
| Add generic operation receipts inside the business DB now | Defer: schema/transaction and D6 scope expansion requiring independent design; not silently folded into C2 |

## Real source inventory and authority

| Surface | Current fact | Required C2 treatment (not implemented) |
| --- | --- | --- |
| Day editor Create/Edit/Cancel | localStorage original request retained before invoke, matching definitive receipt may clear it | Native intent durably retained first; same original ID/payload; read-only browser observation cannot clear native intent |
| Employee/Crew/Project/WorkItem/Rig/Foreman | Normal HTTP writes through Rust; no common durable operation ID/receipt | Wrap every entry before dispatch; ambiguous response remains Unknown, never create retry/ID matching by name |
| Legacy assignments/staffing, calendars, availability, note and bulk-project confirm | Business writers beyond Draft guards | Inventory explicit operation kinds, transaction/result validators and close all ingress; retain FullDay/Legacy namespaces |
| Driver/capability/Rig/weekend daily writes | Independent guarded/test APIs exist | Include enabled routes in writer catalogue even if UI disabled; keep production gates closed |
| Apply/Restore journals | Existing native exact IDs, pending, receipts and locks | Reference existing original operation; preserve its own receipt/transaction authority, no new ID or automatic archive |
| Backups/background workers | Affect files and may reserve SQLite outside ordinary UI commands | Account jobs/connections explicitly; active backup/maintenance prevents proof, no assumption that POST always means business write |
|153 whole-DB maintenance | Separate CLI/protocol | Remains separate and excluded; unknown/interrupted recovery state blocks C2 |
| Rust sidecar mutex / lazy start | Serializes one app's service use, not durable global proof | Check generation inside mutex; freeze also denies lazy service start and already queued work |
| Raw SQLite/old executable | May not obey C0/new native guard | No blanket coordination claim; unknown supported-access coverage is Unsupported; SQLite reservation only excludes writers while held |
| WebView prefs and browser records | Day key is not the only storage domain; default folder is not DB binding | Native store/window/origin registry, exact key classification; no old-store scan/adoption/clearing |

Initial catalogue must list each fixed Tauri command and backend mutation/read
with connection or filesystem effects. CI/static inventory is a completeness
aid, not an authorization proof. Unknown routes/background workers block proof.
Do not classify only by GET/POST: read-only previews can POST, and background
backup effects outlive a response. Read transactions must also drain before
declaring supported DB handles closed.

## Trust boundaries and store ownership

```mermaid
flowchart LR
  WV[Registered WebView] -->|typed operation, original request| B[Native coordinator and ingress generation]
  B -->|durable Intent then Dispatching| L[Native request ledger]
  B -->|scoped grant| S[Owned sidecar and writer catalogue]
  S --> DB[SQLite transaction]
  S -->|validated outcome or Unknown| L
  B --> R[Native store/origin/window registry]
  B -->|freeze, drain, stop, lease handoff| M[Held maintenance session]
  L --> M
  R --> M
  M --> V[Verified Quiescent candidate for exact scope]
  V --> N[migration_allowed=false]
```

All names/DTOs below are **proposed**, not deployed schemas/formats:

- Native-created profile root binds DB ProfileId, canonical file identity and
  schema/history, build/resource identity, StoreId, explicit user-data folder,
  WebView profile/environment, allowed release origin, window registry and boot
  generation. IDs/labels and hashes alone are not physical ownership or signatures.
- Start with a **new exclusive synthetic profile and store before first load**.
  No automatic import/adoption of an existing browser directory, other profile,
  unknown legacy key or130D10. Production defaults/paths stay unchanged.
- Validate IPC caller using native WebView/window context and current native
  Source/navigation state, not sender-supplied profile/origin/window strings.
  Deny unregistered windows, child frames/navigation/new-window access; opening
  another permitted window changes the registry generation and invalidates proof.
- Require evidence of exclusive environment ownership, not only a custom folder.
  Investigate WebView2 ExclusiveUserDataFolderAccess and native exit events at
  the **locked** Tauri/wry versions; no supported integration is assumed today.
  If not available/reliably observable, remain Unsupported; no private Chromium
  arguments, security disabling, dependency upgrade or OS policy workaround.
- Prevent new WebViews while frozen. If a maintenance path closes the renderer,
  register appropriate native lifetime notifications before closing and keep
  ownership until verified environment shutdown. A destroyed window alone is
  insufficient; no user-data folder deletion/clear is part of this protocol.

Primary references checked December4: Microsoft documents [UDF ownership](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/user-data-folder),
[exclusive UDF access](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environmentoptions2),
[BrowserProcessExited](https://learn.microsoft.com/en-us/microsoft-edge/webview2/reference/win32/icorewebview2environment5?view=webview2-1.0.4129.50)
and [native source/message validation](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/security).
Their documented capabilities do not prove this application's integration.
Tauri2.12.4 [builder reference](https://docs.rs/tauri/2.12.4/tauri/webview/struct.WebviewWindowBuilder.html)
is background only: direct2.12.5 documentation was inaccessible in this review,
so exact locked API/source feasibility and real Windows binding remain **Open**.
Do not claim latest/nearby docs qualify the locked runtime.

## Native intent lifecycle and outcome rules

Proposed header: format/version, ProfileId, operation kind, original RequestId,
canonical payload SHA and required expected revisions, native instance/store/
window context, monotonic generation, event sequence, timestamps for diagnostics.
Full original payload is needed for identity comparison; preserve it locally,
never include business contents/absolute paths/secrets in public diagnostics.

1. Under coordinator serialization, verify profile/caller/generation and no
   unresolved incompatible intent. Exclusively create/flush the intent before
   granting the operation. On write/flush failure, **do not dispatch**.
2. Persist Dispatching before sending any request bytes. Recheck the current
   admission generation immediately before dispatch. Freeze wins against queued
   or not-yet-admitted work; known admitted work must be drained/accounted.
3. Validate the complete known operation outcome: request/profile/payload context,
   returned IDs/revisions/flags, and endpoint-specific transaction semantics.
   Only proven commit or proven rejection can become a durable terminal result.
   HTTP status, absence of receipt, matching name or a disabled button is not enough.
4. Retain OutcomeUnknown for transport loss, crash, contradictory/malformed reply
   or terminal-ledger persistence failure. Never issue a new key or infer rollback.
   Existing per-operation authoritative read-only receipt resolution may later be
   explicitly invoked with its original ID; C2 adds no automatic resolution.
5. Master Create lacks a current general server receipt: after an ambiguous
   commit, native intent alone **cannot resolve it**. Block maintenance and new
   conflicting saves until an independently approved reconciliation contract
   exists. Do not match Employee by name or retrofit fake idempotency silently.

Native ledger events and business SQLite commits are **not one atomic transaction**.
Power/process failure can leave a committed business write and nonterminal native
record. After restart, even Intent-only records are conservatively Unknown unless
independent authoritative evidence settles them; missing later files do not prove
that no network bytes were sent. Local C2 records do not replace existing day/
Apply/Restore receipts, pending archives or153 journals.

The proposed new owned-store mode needs a separately reviewed **native day-editor
journal adapter**, not merely a second log written after the existing localStorage
call. In that new mode, every legitimate business intent is registered through
the native adapter before dispatch; browser state is a non-authoritative view.
Legacy localStorage request keys remain read-only blocking evidence, not silently
adopted or removed. A claimed renderer empty view never substitutes for this
complete producer/ingress invariant. Existing ordinary-profile behavior remains
unchanged. This persistence change is part of C2-B approval, not delivered here.

Persist an unclean-boot/session-open marker before enabling any write producer;
seal session-closed only after all admitted work and durable outcomes are accounted
for. On startup, missing/corrupt/mismatched boot inventory or an unclosed session
keeps write ingress frozen while independent validation runs. Losing an intent
file cannot be interpreted as a clean previous boot. Normal filesystem durability
is an explicit assumption requiring real fault qualification; this design does
not detect an adversarial rollback of an entire internally consistent filesystem
or prove arbitrary hardware honors flush. Unknown evidence blocks, not repairs.

Use exclusive, append-only per-request events and strict sequence/identity/digest
validation; retain torn/unknown files and stop admission. Hashes detect accidental
changes, not an adversarial local administrator. No auto compaction/retention,
encryption policy or clear-pending override is selected. Retain current per-kind
payload budgets (including larger existing Draft formats); do not truncate them
to the C1 observation limit. Exact new header/catalogue/storage limits need review;
quota exhaustion must reject **before** business dispatch, not discard evidence.

## Maintenance protocol and lock ordering

Do **not** make the existing exclusive C0 Lease reentrant or hold it for the
entire app lifetime: normal storage.connect would then collide with its own lock.
Use two explicitly different roles:

1. A native **coordinator instance guard** prevents competing supported C2
   coordinators and owns the profile/store registry and persistent generation.
2. Existing **C0 database Lease** remains connection/maintenance scoped. The
   maintenance worker owns it; native Rust never competes for that same handle.

Proposed state sequence:
`Running → Freezing → Draining → SupportedHandlesClosed → BackendReserved →
Attested → Revoked/Closed`. Any unreadable/Unknown stage is Blocked, not Running.

- Atomically close native write/registration/new-window/lazy-start ingress and
  advance the fence generation before checking the ledger. Backends must reject
  stale/missing scoped grants too; an old bearer token/renderer flag is insufficient.
- Enumerate admitted in-flight operations and jobs. A deadline is a refusal,
  never proof they stopped. Pending/Unknown, unknown worker or unreadable ledger
  blocks. Normal cancellation before dispatch must be known and durably sealed;
  cancelling an already sent operation does not clear its intent.
- Close all supported DB handles and stop the owned normal sidecar, verifying its
  exact process lifetime/exit. Retain native freeze while handing off to a matching
  maintenance worker. No kill of unknown processes; unproven ownership/exit blocks.
- Worker acquires C0 Lease and SQLite reservation, validates profile/schema/full
  digest/external state and independent SafetyPoint. Native controller keeps its
  separate guard and verifies the exact store/window environment state. Control
  channel binds process handles, boot nonce/generation and profile; lost channel
  revokes the session. Do not treat PID alone as unique process identity.
- Only the conjunction of complete registered coverage, terminal intents, no
  active supported work, physical-store proof and continuously held backend
  reservation can yield **Verified Quiescent for this exact controlled scope**.
  Unregistered origins/stores/clients are Unsupported, not silently excluded.
- Exported reports are views, not bearer permits. Release, restart, navigation,
  new window, input/source/registry change or channel failure revokes proof.
  A future migration would need **separate authorization inside the same held
  worker session**; no check/export/reacquire sequence is equivalent. This design
  never sets migration_allowed=true, even for Verified Quiescent.

Continuous SQLite reservation is not proof all arbitrary old/raw clients obey
the coordinator. Positive scope starts only in a newly owned controlled test
environment; unknown old client access remains a blocker. Production/cross-version
client exclusion requires its own actual executable/locking qualification, not
a global process-name scan or absence claim.

## Crash and recovery decision matrix

| Interruption | Next start / allowed action |
| --- | --- |
| Intent/file flush uncertain, before known dispatch | Preserve files, Unknown; no implicit second request |
| Dispatch begun, no authoritative response | Unknown with original ID/payload; no new-key retry |
| Server commit, response lost | Unknown; existing exact receipt read if supported, otherwise Blocked |
| Valid result seen, terminal event not durable | Unknown; do not claim Saved or rollback |
| Fully validated durable terminal | May be accounted as terminal after strict revalidation; not proof of every other store |
| Freeze/drain interrupted or sidecar exit unproven | Keep startup write ingress closed until fresh full inspection |
| Attested then broker/worker/WebView exits | Proof revoked; no persisted Ready can survive a boot |
| Registry/ledger sequence/hash unreadable | Blocked, preserve original artifacts; no auto repair/delete |

First and second reopens must use the same unresolved request identities and
produce no replay, cleanup or new business change. There is no generic rollback
engine and no use of a backup to overwrite an uncertain postcommit database.

## Owner choices and smallest implementation slices

All below remain **Proposed; design delivery is not implementation approval**.

| Choice | Recommendation / approval needed |
| --- | --- |
| C2-D1 initial scope | New synthetic profile **and** native-created exclusive store only; no legacy adoption or production rollout |
| C2-D2 authority | Native append-only intent before dispatch, exact existing IDs and type-specific result validators; preserve old transaction/receipt semantics |
| C2-D3 physical ownership | First separately qualify locked-runtime custom UDF, exclusivity, origin/window lifecycle and exit visibility; Unsupported if any capability cannot be proved |
| C2-D4 ambiguous master saves | Conservative Unknown/block, no automatic replay; master receipt/Unknown Create recovery designed independently before PR A |
| C2-D5 storage/privacy/bounds | Synthetic-only local envelopes; bounded quota fails before dispatch; no production encryption/retention/cleanup defaults inferred |

Suggested next approved slice **C2-A capability qualification**: compile and run
the exact native store lifecycle/identity/exclusivity on two new synthetic
stores, without business writes, migration or enabling Verified Quiescent.
Only after review, separately implement **C2-B intent/admission authority** and
its complete writer inventory, fault matrix and retained Unknown behavior.
End-to-end combined proof is another qualification gate, not inferred from the
two parts. PR A/schema/backup-v2/#175 still require their own approvals.
