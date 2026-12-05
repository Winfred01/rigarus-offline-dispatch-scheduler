# Next owner decisions — Proposed, not implementation authority

## Confirmed authority retained

[Owner decision 7434593456](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7434593456)
accepts T1–T4: strict 0x8007139F; partial native evidence only; A04 FAIL/full C2-A
NOT READY; no repeated probes; unsent clarification and alternative design allowed;
C2-B, PR A, three-table migration and #175 blocked. These are **Confirmed**, not
decisions to request again. Main reviewed: 5bb822b7d54a7eeaa26f464458aa26c260632a91.

This sheet proposes **new** choices after reading the
[architecture](2026-12-05-issue-169-closed-store-maintenance.md),
[unsent English draft](2026-12-05-issue-169-webview2-upstream-clarification.md) and
[alternative/risk review](../acceptance/2026-12-05-issue-169-c2-alternatives-review.md).
Approval of a document is not approval to implement every component described.

| Decision | Recommendation / tradeoff | Current status and approval effect |
| --- | --- | --- |
| CS-D1 — bounded architecture scope | One fresh synthetic Profile/physical Store, one registered business window, existing native supervisor and owned sidecar; reject unregistered participants. Avoid generic multi-user/service infrastructure | **Proposed**. Architecture acceptance only; native bootstrap/IPC changes still need a named implementation contract |
| CS-D2 — evidence and qualification | Keep ClosedObserved separate from a live CandidateHeld. A04 remains an independent failed gate; no cooperative guard, empty key or browser exit bypass. Keep all authority flags false | **Proposed design** consistent with Confirmed T1–T4. No alternative positive contract is approved |
| CS-D3 — C0 composition boundary | Design a live-session SafetyPoint adapter and exact normal-to-maintenance handoff before implementation; no standalone-capture JSON permit or nested lease workaround | **Proposed**. Core-interface/maintenance-worker design and implementation need independent authorization; no #153 changes |
| CS-D4 — smallest future coding slice | Only if owner explicitly narrows T4: one existing receipt-backed Full Day Create native intent-before-dispatch/freeze/Unknown prototype, fresh synthetic pair, all other writers Unsupported | **BLOCKED / Proposed**, bounded C2-B work. Accepting this sheet alone does not authorize it, migration, full Closed-Store proof, PR A or #175 |
| CS-D5 — vendor communication | Review sanitized draft; decide separately whether, where and by whom to send. No raw logs/Stores/attachments, no claim of SDK defect | **DRAFT / NOT SENT**. Current approval covers preparation only; external submission requires explicit separate authorization |
| CS-D6 — Runtime comparison | Defer unless vendor guidance or a specific falsifiable hypothesis justifies an official-source/security/license/version/package review | **Deferred / Proposed**. No download, install, switch, pin-to-old or new diagnostic run authorized |
| CS-D7 — cost and stopping gate | If trustworthy coverage is infeasible at single-operator product scale, stop at Blocked and review priorities instead of growing a general coordination platform | **Proposed**. Do not lower safety criteria; recommendations/history and later employee exports remain product goals |

## Suggested decision text for later owner review

“I accept the architecture comparison and sanitized draft as review materials.
This does not accept A04, complete C2-A/C2-B, Verified Quiescent or migration
qualification. T1–T4 stay effective. No sending, Runtime change, native bootstrap,
request-authority implementation or C0 interface change is authorized merely by
this document acceptance. Any next slice will name exact components, synthetic
scope, tests, stop conditions and retained gates in a separate approval.”

This is a **draft**, not a recorded owner decision. Do not mark CS-D1–D7 approved
unless an actual later owner statement does so.

## Minimum content of any future implementation authorization

- Exact existing operation and original request/terminal receipt semantics;
  profile/store/Origin/window/build identities and finite writer coverage.
- Whether a limited part of T4 is explicitly released. If not, C2-B stays blocked.
- Named bootstrap/guard/IPC/backend/C0 interfaces permitted to change; current
  production startup and #153/Draft Restore semantics remain excluded otherwise.
- New synthetic scope only; fail-closed Unknown, bounded resources/cancellation,
  crash/reopen evidence, no pending cleanup/replay/new request identity.
- Source/package identity and separate unit/API/native acceptance, including
  what remains Unsupported. No implicit claim against old/non-cooperative clients.
- Continued false preparation/migration/Verified Quiescent flags, no new Schema,
  PR A/175, customer data, production gates, merge, Release or host configuration.

The next approved prototype cannot unlock a whole Profile while only one writer
is supported. Complete writer authority, Store qualification/coverage, closed
lifecycle, held C0 safety-point integration and independent migration approval
remain subsequent prerequisites. No business implementation is started here.
