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
