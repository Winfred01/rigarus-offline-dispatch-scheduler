# Issue143 /142 — native tour qualification, before-code plan

## Baseline and authorization

Public Winfred01/rigarus-offline-dispatch-scheduler; fetched main
`c70a929b3d604708d46e4732e5b9327412143ec0`, PR150 merged, main
[CI46238399906](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/46238399906)
success. Issues142/143 Open, no open PR; independent branch
`codex/issue-143-tour-native-qualification`. Root README/untracked guides and
original designs remain untouched. Owner's current explicit request authorizes
isolated preference-fault tests, native tour/module qualification and minimal
demonstrated fixes. No new business rules, schema, writers, exports, backup
implementation, distribution or130 D10 action.

## Design Compliance Checklist

Fresh inspection November29,2026 UTC; checkout mtimes09:43:18UTC, recorded as
checkout metadata, not authority. Exact local hashes/times remain local.

| Source | Last-changing revision | Relevant section/read scope |
| --- | --- | --- |
| AGENTS |880c79b| Design-First, synthetic A/B/C scope, privacy |
| DEV-DESIGN-CHECKLIST |d3b9bea| source identity, UI evidence and plan |
|00-PROJECT-PLAN|a34e315| limited pre-export preview, qualification |
|09-DELIVERY-PLAYBOOK|5fc4122| native/offline/customer/release separation |
|02-ARCHITECTURE|35623b4| coherent typed search, daily/legacy and scope |
|03-DATA-MODEL|b20bd30| schema21 invariants and immutable history |
|05-DEMO-ACCEPTANCE|e2ce6c5| first-ready tour and mixed read-only workflows |
|10-CLIENT-DECISIONS|e2ce6c5| per-user WebView preference, closed writers |
|design/2026-11-29-issue-142-guided-tour|6040dd4| readiness, strict marker, exits/navigation |
|acceptance/2026-11-29-issue-142-guided-tour|e2ce6c5| historical T01–10; T08/T10 gaps |
|Issue142/143 and PR150/current main CI|live baseline above| engineering scope, no release |

Original local `Rigarus_UI_Design_Updated_2026-11-24.docx` freshly parsed and
original images/text actually viewed: L01/image53 (XML11–13 navigation/week),
L06/image58 (36–38 actual employee week), UI47/image52 (487–489 Help/focus).
SHA256 `d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Figure/XML locators, not rendered page numbers. Newer L figures supersede old
concepts; exports remain deferred despite prototype buttons. No tour figure in
the original: owner's explicit nine-step contract governs. Originals stay local.

Inspected guided-tour.tsx/state, main/Help/Dialog, desktop launch/window/Wait/
cleanup/functional routines, acceptance/Uia harness and shared support/diagnostics.
Current UIA immediately navigates Data after window discovery; startup has no
explicit Welcome handling. It sets smoke SQLite root but not a unique WebView
directory and does not clear inherited writer flags. Do not treat that startup
assumption as a product failure or silently suppress the new guide.

| Requirement | Authority/status | Planned evidence/change |
| --- | --- | --- |
|T08 missing/corrupt/quota state in actual WebView|Confirmed owner; partial historical| owned process/profile, real Storage API and UI exit, digest equality |
|T10 actual modules after tour|Confirmed; historical partial| separate seeded read-only native walkthrough; not just mocked contracts |
|UIA first-run vs regression|Confirmed; missing| exact Welcome recognition, UI Skip/Finish, bounded transition and owned window |
|Keyboard/accessibility|Confirmed; partial| native keyboard/layout; actual Narrator/DPI only when safely observable |
|No business writes/gate opening|Confirmed invariant| independent logical snapshots and unchanged journals/IDs/history |

## Implementation Plan

1. Reproduce the old official script's startup behavior with an isolated synthetic
   root and matching baseline executable. Retain failure diagnostics; no product
   change before reproduction.
2. Add reusable script-only tour handoff in `TauriGuidedTour.ps1`, called by
   `Test-TauriDesktop.ps1`: `TourMode=FirstRun` verifies all9 and Finish/reopen
   only; `Regression` observes real Welcome then Skip before existing scenarios.
   Reopen requires retained dismissal; startup-error path remains a real failure
   test, not a tour-success shortcut. No direct marker preseed or production skip.
3. Every launched process clears inherited RIGARUS/WEBVIEW2 switches then receives
   only its owned root, separate WebView directory and accessibility argument.
   Verify HWND/PID on each observation/action. Freshly resolve React/UIA controls,
   exact title/step/unique modal, single bounded invocation; keep original checks,
   finite budgets, diagnostics, exit/sidecar checks and safely scoped cleanup.
4. Add synthetic controller/diagnostic tests to `Test-TauriUiaHarness.ps1`, keep
   `Test-TauriAcceptanceHarness.ps1` integration; copy matching helper into the
   existing acceptance kit. Test normal first-run/Skip/retained, late tour, duplicate
   modal, missing controls, wrong step, hard failures and timeout without desktop
   access. These are tool contracts, not native GUI passes.
5. For T08 use the actual Tauri WebView only. Process-local WebView2 debugging
   argument, dedicated new data folder and exact owned target URL/profile/DB
   identity verification before attachment. Microsoft documents this environment
   argument; no registry/security/firewall change. Access only tour key and owned
   synthetic preference/quota fixture keys, no tokens/cookies or real profile.
   Set malformed tour values in the owned store, then reopen; fill bounded owned
   origin fixture storage to actual quota, then use real UI Skip/Close to trigger
   the application's real setItem failure. Distinguish actual quota exhaustion
   from monkeypatch/frontend simulation. If attachment/storage fault cannot be
   safely proven, record native NOT RUN rather than add a production fault API.
6. Seed separate synthetic read-only fixture through official Stores, then snapshot
   all tables/identity/integrity/FK/journals. Exercise Project/people/Rig, daily/old
   evidence, mixed typed Locate/search, recommendation/impact/chain previews,
   supported history/read-only recovery gates, Help/settings and disabled reports.
   Cancel all editors. Any intentionally saved CRUD fixture gets separate deltas.
7. Test native keyboard/focus,480/606 and exact613 when measurable. Any WebView
   media/device-scale emulation is labelled emulation, not OS DPI/high-contrast or
   actual Narrator speech. Do not change global settings for convenience. Record
   incomplete composites as NOT RUN; licensed offline VM remains BLOCKED.
8. Fix only reproduced product or tool defects, extend regression first, update
   this plan before a scope change. No algorithm/domain changes. Run locked/full
   Python/frontend/Rust/.NET/packaged sidecar/format/Release/NSIS/privacy/docs/CI.
9. Update current T01–10 with candidate-specific subcases and evidence layers,
   exact commits/hashes/OS/network, plus142/143 progress. One Draft PR; no merge,
   Issue closure, Release, deployment, customer data or130 D10 touch. Next34
   whole-database backup/recovery remains independent.

## Risks and initial status

No business-rule ambiguity or missing original source blocks this bounded slice.
WebView quota/native automation availability is an execution dependency. Missing
qualified licensed disconnected Windows VM blocks install/upgrade/OS reboot.
Narrator speech/global DPI cannot be inferred from ARIA/emulation. All new native
subcases start NOT RUN; prior142 outcomes are historical, not inherited passes.
No migration; rollback removes additive tools/minimal proven UI fixes, retaining
all business records and owned local evidence.

### Evidence-driven tool refinements

The original official flow timed out on DEMO-001 after attempting navigation
without tour handoff. New native FirstRun completed all9/Finish/reopen and clean
sidecar exit. Full legacy regression then reached weekly checks but Windows
PowerShell5 parsed the existing UTF8/no-BOM Sunday–Saturday string into wrong
codepoints. A new exact-label AST assertion reproduced FAIL in the real PS5
runtime. Preserve UTF8 BOM on that script; do not change the intended label or
relax matching. The initial new controller also exposed a PowerShell dynamic-
scope callback-name collision; rename that callback and retain the bounded
normal/stuck/late/error contract tests. These are test-tool corrections, not
scheduling rule changes. Add consistent snapshot equality around tour-only
FirstRun/reopen, separate from the intentionally mutating legacy suite.

### Native quota finding and bounded product correction

A real owned WebView quota exhaustion reproduced the storage-write failure.
At480px, the warning's computed z-index3 places it behind the sticky schedule
toolbar (20); hit-testing its centre returns the date input, not the warning.
The workspace and Help remain usable, but the required warning is unreadable.
Raise this nonmodal notice above sticky navigation, constrain its width away
from the rail, and add an accessible dismiss action. Re-run actual quota and
hit-testing plus Help/keyboard/dismiss and logical SQLite equality. Do not
change storage semantics, readiness, business data or test gates.

### Legacy selector finding

Full native regression passes tour handoff and reaches the existing Project
calendar selector. Diagnostics show the intended Project selected but popup
still Expanded, with focus on the owned HWND: Enter did not close the popup.
Use its fresh supported Collapse pattern only after exact value matching, as
the existing general selector does. Retain the total wait budget and final
exact value plus Collapsed assertion. Re-run saved calendar checks; popup text
alone is not evidence of a committed selection.

### Native keyboard finding

With the actual owned WebView foregrounded and document.hasFocus=true, Step1
Tab from Skip to Next then falls onto body. The native dialog alone does not
meet the owner's focus-containment requirement. Add opt-in focus containment
to the existing Dialog, enabled only by GuidedTour. Preserve native traversal
between interior controls; wrap first/last and route initial heading focus to
the appropriate boundary. Exclude disabled/hidden controls. Test the small
boundary model, then reproduce actual Tab/ShiftTab/Enter/Space/Escape at480,
606 and613px. Other dialogs retain their previous behavior.

The subsequent native Escape check also found an invalid return target on first
use: the captured body is connected but not focusable, so the existing fallback
does not select Help. Restore only a connected, visible, enabled tabbable prior
target; otherwise focus the actual Help button. Preserve valid prior controls.
Re-run native Escape after Enter/Space navigation and Help replay.
