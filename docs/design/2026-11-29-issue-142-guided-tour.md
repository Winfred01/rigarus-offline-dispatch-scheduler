# Issue142 — first-ready guided tour: pre-code design

## Baseline and authority

Public Winfred01/rigarus-offline-dispatch-scheduler, fetched main
`34955a3faffdae6c5043bd7618489eafd34a85b5`; PR145–149 human-merged.
Main [CI46233462898](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/46233462898)
completed success, three jobs. Issues142/143 remain Open. One isolated worktree,
branch `codex/issue-142-guided-tour`; root README/untracked documentation preserved.
Source refresh November29,2026 UTC. This owner's explicit nine-step implementation
request authorizes tour preferences and read-only navigation, not production,
distribution, customer acceptance or new business defaults. Preserve130 D10.

## Design Compliance Checklist

All listed files exist and were freshly inspected. Checkout modification times
are November29,2026 06:42:19 UTC (checkout time, not design authority); exact local
hash/mtime inventory stays in controlled evidence. Last-changing Git revisions:

| Source | Revision | Relevant sections |
| --- | --- | --- |
| AGENTS.md | 880c79b | Design-First, one slice, privacy, A/B/C gates |
| DEV-DESIGN-CHECKLIST | d3b9bea | source refresh, plan before product changes |
| 00-PROJECT-PLAN | a34e315 | pre-export limited preview priority,142 |
| 09-DELIVERY-PLAYBOOK | 5fc4122 | pilot gates, native/offline distinction |
| 02-ARCHITECTURE | 35623b4 | typed search, daily evidence, mixed employee week, chain UI |
| 03-DATA-MODEL | b20bd30 | schema21, typed identities, unchanged history |
| 05-DEMO-ACCEPTANCE | b20bd30 | current feature checks, pilot/production separation |
| 10-CLIENT-DECISIONS | 35623b4 | pre-export priority, synthetic/read-only policy |
| USER-GUIDE.en / zh-CN | a34e315 | startup, navigation, recovery, obsolete status summaries |
| acceptance/2026-11-28-issue-143-preview-audit | 35623b4 | G04 tour, G06–08, pilot P02 |
| Issue142/143 | live at main above | nine-step tour and separate preview/release gates |

Original local-only `Rigarus_UI_Design_Updated_2026-11-24.docx` freshly parsed;
SHA256 `d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Actually viewed original images L01/image53 (navigation/workbench, XML body9–13),
L06/image58 (employee week,34–38), UI47/image52 (Help/focus,485–489) and associated
text. Locators are XML/figure identifiers, not verified printed page numbers.
L01–L25 supersede historical figures. No original tour figure exists: owner's
explicit nine-step request is this additive interaction specification. Original
PDF/export buttons are concepts, not authority to enable export. Images/source
remain local, not committed. Current main/Help/Dialog/appearance/Schedule/employee
week/calendar/availability/chain-preview sources inspected against actual routes.

| Requirement | Authority / existing state | Implementation / verification |
| --- | --- | --- |
| Nine-step first-ready tour | Confirmed owner142; missing | compact existing Dialog, explicit progress, bounded linear transitions |
| persistent Skip/Finish/Close/Escape | Confirmed; Appearance localStorage exists | only version/status marker, restart and failure tests |
| Help replay and safe navigation | Confirmed; Help/current modules exist | close Help before tour; whitelist real destinations, no nested modal |
| truthful FullDay/legacy/resource/recovery/chain content | Confirmed current code and143 | preserve typed IDs, no auto sample/JSON load or business action |
| offline readiness, failure/corruption | Confirmed requirement | fixed authenticated health GET; bounded and retryable failure |
| keyboard, narrow/Narrator | Confirmed | actual native evidence separate from automated contracts |
| no business writes/schema/gates | Confirmed invariant | before/after coherent SQL digest, FK/integrity, pending checks |

### Differences and unresolved scope

Bilingual guides still describe legacy-only Employee Week/search and missing daily
editor despite merged120/147–149. Correct relevant descriptions in this slice.
No business ambiguity blocks tour. Missing qualified licensed offline VM blocks
installer/upgrade/OS-reboot acceptance, not host tour development. Narrator/DPI
require actual execution; otherwise NOT RUN. Original UI export concepts remain
deferred by current owner priority. No restoration or modification of130 D10.

## Interaction state diagram

```mermaid
stateDiagram-v2
    [*] --> Checking
    Checking --> Waiting: authenticated health ready, unseen
    Checking --> Idle: valid dismissal marker
    Checking --> Unavailable: health failure
    Unavailable --> Checking: explicit retry / Help replay
    Waiting --> Step1: no other modal open
    Step1 --> Step9: bounded Next / Previous through nine steps
    Step9 --> Idle: Finish, persist completed
    Step1 --> Idle: Skip / Close / Escape, persist exit
    Step9 --> Idle: Skip / Close / Escape, persist exit
    Idle --> Checking: Help Restart Guided Tour
```

Each intermediate step supports Previous/Next/Skip/Close/Escape; no wrap-around.
View this section persists dismissal and closes before known navigation. Help
restarts at1; it never clears business or local recovery data. Auto prompt only
once per application session, deferred while another native modal is open.

## Implementation Plan (before product code)

1. `guided-tour-state.ts`: strict bounded versioned local marker, nine immutable
   step definitions/safe destinations, pure transition/debounce logic and tests.
2. `guided-tour.tsx`: readiness coordinator and existing Dialog; focused step
   heading, progress, compact fixed footer, internal scroll, Previous/Next/Skip/
   Finish, no animation. Reject rapid/repeated-key advancement. Close restores
   connected previous focus or actual Help navigation fallback.
3. `main.tsx`, `system-tools.tsx`, existing CSS: integrate mounted host and Help
   replay; real navigation only. Never auto-open a writer or insert synthetic JSON.
4. Rust adds fixed authenticated `/health` readiness read, strict ready response,
   bounded bytes/time. Reuse sidecar lifecycle/auth. No React path/SQL, new Python
   business API, new flags, migration or business tables.
5. Storage: existing Appearance's origin-local localStorage mechanism, per current
   Windows user/application WebView store, **not per business database/profile**.
   Marker contains only format version, content version and completed/skipped/
   dismissed status. No IDs, paths, personal/business data, timestamps or step
   history. Content upgrades do not force replay. Missing/corrupt/unknown-format
   state is unseen; auto once per session. Failed reads/writes never block app;
   explicit exit closes, warns next launch may repeat. Help always replays1.
6. Test state/storage/readiness/races/navigation, full locked frontend/Python/Rust/
   legacy .NET/packaged sidecar, formats, Windows Release/NSIS, privacy/docs/CI.
   Native isolated synthetic and empty profiles: first appearance, all9, restart,
   step3Skip, replay, Close/Escape, keyboard/focus,480/613, data invariance. Record
   actual OS/network/artifact hashes; other accessibility/fault subcases honestly.
7. Update acceptance T01–T10, demo instructions, bilingual current guides and143
   audit follow-up. One Draft PR, Ref142/143; no merge/Issue closure/Release.

Rollback is removal of this additive UI/health command; preferences contain no
business content. Reading malformed preferences must never enumerate or clear
other localStorage. Tour completion is training UI state, not customer signoff.
All execution cases start NOT RUN until evidence is recorded separately.

### In-slice validation refinement

The malformed-preference regression added a JSON array in `status`: it reproduced
one failure (12/13), since coercion accepted `["completed"]`. Require an actual
string before the exit enum check; 13/13 then pass. This tightens the already
planned strict shape, adds no storage fields or business behavior. Native missing-
service qualification uses an isolated copy lacking sidecar resources, then copies
matching resources and retries; it never changes the installed/runtime source
artifacts or system configuration. No production fault endpoint is introduced.
