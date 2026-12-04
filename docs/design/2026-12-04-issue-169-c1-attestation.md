# #169 C1 — bounded WebView and maintenance attestation

## Design Compliance Checklist — before product edits

December4,2026 UTC. Fetched main `2c7a215a0c27693413234d3ef3c52423972b3bf5`;
PR181 is actually merged, not Draft. Product source equals C0's reviewed source;
its255/256 CI results are historical evidence, not a new C1 qualification.
Owner now explicitly authorizes limited C1 implementation on new disposable
synthetic profiles, while requiring separate approval for a major persistence
redesign. Branch `codex/issue-169-c1-webview-attestation`; dirty root preserved.
No PR A,175, actual migration, new schema, production gate or153 protocol change.

Sources read again: AGENTS880c79b/checklistd3b9bea; plan8ec85d2 employee/bulk
sequence; playbook73f5813 qualification boundaries; architecturec98e6df153
maintenance; datab20bd30 typed records/history; demo73f5813 remaining native gates;
decisionsf6daaff C0 authorization; security/ADR backup-versus-recovery boundary;
merged180 migration review and C0 design/acceptance52de88b/ce3ed98. Checkout mtimes
are approximately19:14 UTC, not approval dates. Live169 owner/comment and181
merge/review metadata checked. No UI layout changes; no original UI image is
claimed inspected in this C1 component task. Original UI source remains private.

## Actual state sources and trust boundary

| Source / current lifecycle | What it establishes | What it cannot establish |
| --- | --- | --- |
| day-editor-state.ts / day-editor.tsx | Create/Edit/Cancel retain original request in `rigarus.day-editor.pending.v1.<profile>` before submit; read at open/resolve; clear only after matching definitive receipt, with failures retained | Rust/Python cannot independently read that origin's durable contents; absence in one renderer cannot attest every store |
| Master/legacy saves through Rust sidecar.rs | Project/Employee/Crew/Rig/Foreman/calendar/availability/legacy writes can be active without that day-editor key | No generic persistent unknown-save receipt exists; zero day-editor keys does not settle these operations |
| main.rs with_sidecar | Process mutex serializes normal commands;153 ACTIVE checks prevent its lazy restart during that maintenance | Not a durable all-instance/WebView attestation contract |
| draft_journal.rs | Exact Apply/Restore pending and separate receipt archives, scoped guard | Guard alone does not cover master writers; archive existence alone is not unresolved state or clearance |
| database-recovery.tsx | Local original-request hint; durable153 journal remains authoritative | Hint is neither empty-state proof nor permission to reconcile153 |
| tauri.conf.json / main.rs | One configured main window; default WebView directory/origin behavior is not explicitly registered to a DB profile | Cannot prove arbitrary additional origin/store/old binary coverage from this config |
| C0 Scope / storage.connect | Registered new roots, exact schema/profile, supported connector lease and SQLite reservation | Arbitrary old clients/raw connections do not obey the OS guard; DB snapshot excludes browser state |

Closing a renderer does not erase its localStorage pending request; submitted
server work may commit without a response. A missing receipt is Unknown, not a
failed Save. Preferences `rigarus.guided-tour.v1` and `rigarus.appearance.v1`
are not business-request journals. Other/unrecognized keys remain unsupported.
Do not inspect or mutate real WebView LevelDB, AppData or130D10 to fill this gap.

```mermaid
flowchart LR
  WV[WebView known-key read observation] -->|untrusted negative evidence| C1[C1 bounded classifier]
  DB[C0 registered profile and exact schema] --> C1
  L[Held OS lease and SQLite write reservation] --> C1
  C1 --> B[Pending / Unknown / Mismatch / Unsupported]
  B --> N[migration_allowed=false]
  V[Future native durable request authority and owned store lifecycle] -. separate approval .-> Q[Verified Quiescent candidate]
  Q -. never migration authorization by itself .-> N
```

## Honest implementation boundary

Reliable positive WebView attestation requires a native authority for pending
intent **before** any relevant request can enter a writer, plus independently
owned/registered WebView storage lifetime and complete window/origin inventory.
That is a substantial persistence/lifecycle change. C1 must not implement it
implicitly, repurpose153, or accept renderer `clean=true`/empty keys as proof.

This slice therefore implements useful **partial protection**, not a fabricated
Verified Quiescent producer:

1. Pure TypeScript bounded, read-only known-key observation. Retain original IDs;
   no business payloads in diagnostics, no set/remove/clear, no automatic submit.
   Detect read failure, malformed pending, foreign profile and changing reads.
   Coverage remains KnownKeysOnly, even when no keys exist.
2. Python session component on C0's new scoped roots only, extra C1 test flag.
   Hold C0 OS Lease and SQLite BEGIN IMMEDIATE reservation throughout inspection
   and recheck. Validate external state, schema/history/profile and full digest.
   Other supported connectors fail while held; raw SQLite writers are bounded by
   SQLite. No claim of controlling every old client or read-only connection.
3. Strict bounded observation DTO, exact profile comparison, session/instance/
   lease nonce binding and explicit evidence scope. Renderer origin/store labels
   remain **claims**, not authenticated physical storage identities.
4. Recheck only within the same live session; changed input or stale session
   rejects. Closing/restart revokes the in-memory report. Exported JSON is always
   non-authoritative (`usable=false`); no report is a bearer migration permit.
5. Separate fixed gated sidecar CLI for one bounded observation argument,
   fixed database from the controlled smoke root; no HTTP/React arbitrary-path
   bridge, SQL input, new permission or existing startup behavior change.
   Only sanitized IDs/enums are accepted, not business payloads. A bounded
   argument avoids an open stdin pipe creating an unbounded protocol wait.
6. No C0 result is changed. Even a held, verified backend reservation or valid
   historical SafetyPoint leaves WebView Unsupported and migration false.

## State lifecycle and check-then-act boundary

Proposed evidence format `rigarus-maintenance-observation-v1` is a transient
read observation, **not** backup-v2, a new DB schema or persistent recovery journal.

| Condition | C1 result / preserved action |
| --- | --- |
| Busy supported connector or SQLite writer | Pending/Active or blocked session acquisition; no retry loop |
| Valid unresolved original request or recovery hint | Pending/Active; exact ID retained, no Resolve/Replay/Archive |
| Malformed read, changed observation, profile mismatch | Unknown/Mismatch; retain storage, no write |
| Read failure, unknown key, unverifiable store/window/origin | Unsupported; no positive attestation |
| Empty known-key observation and reserved backend | Unsupported, backend-only protection explicitly reported |
| Session closed/restarted or observation changes after check | Old result invalid; reacquire and inspect again |
| Future fully supported independently verified authority | Verified Quiescent may be added only after separate design/implementation approval |

There is no API accepting a historical result to execute migration. Reservation
and OS lease must remain continuously held for any future guarded consumer;
once released, no cached observation can authorize even a preparation step.
The current CLI closes before returning JSON, so its report is explicitly expired.
This avoids presenting a check-then-act gap as solved by timestamp/fingerprint.
No new Save is sent, and no unknown write is declared failed/committed.

## Implementation Plan and verification obligations

Commit this document before code. Add narrowly scoped backend and TS modules,
unit tests, fixed CLI dispatch and one packaged regression. No C0/backup-v1/153
protocol, Rust IPC or application UI edits are needed for the partial boundary.
Use existing exact validation, Lease, path pinning and logical_digest components.
Run focused C0 ordinary/unmarked profile, archive separation and unknown-state
regression; full applicable suites/CI after implementation. Package a matching
sidecar and record native CLI identity, new fixture digest/FK/integrity, pending
retention, reopens and owned residue. It is not a Tauri WebView/GUI installation.

| Future acceptance case | Required evidence before claiming full C1 |
| --- | --- |
| Fresh profile plus physically paired WebView | Native-created directory/origin/instance inventory, not renderer-supplied UUID |
| Every supported writer and queued request | Frozen ingress before drain; persistent native intent authority; late requests denied |
| JSON damage / read denial / foreign store/profile | Bounded failure, original pending bytes/ID preserved |
| Commit without response | Original ID, durable receipt comparison or Unknown; never new-key retry |
| Multiple windows/old binaries/unknown origins | Complete coordination or Unsupported; no process scan proves absence |
| Closing, abnormal exit and two reopens | Old session invalid, no auto replay/cleanup, fresh proof required |
| Check then new input/write | Continuous lease or revalidation; released report unusable |
| SafetyPoint and schema21/v1 compatibility | Independent proof, no new restore/migration permission |

Native WebView-store qualification and native durable-authority changes remain
NOT RUN/BLOCKED pending the separate architecture decision. Proposed next slice:
approve a native authoritative day-editor intent adapter and exact owned-store
lifecycle, without changing transaction/receipt semantics. Master-data unknown
Save outcomes still need a separate bounded contract before PR A. Existing
unresolved journals are not adopted, mirrored, deleted or automatically resolved.
The final verdict for this partial slice can only be **Ready with conditions /
Blocked for migration**, with actual test results recorded separately.
