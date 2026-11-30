# #86 selection stability: Design Compliance Checklist

## Live baseline and source review

November30,2026: origin/main freshly fetched at
`10f0e6c41c44ffd32f4169785f95ebf637f5bf00`, public repository,143 preview priority.
157/158/159 are human-merged;86/154/143 Open. Main CI204 was running at initial
inspection;201/202 succeeded. These are not native GUI results. New independent
branch `codex/issue-86-project-selection-stability`; root README/language/design
edits and all other worktrees retained. Phase B will start only after bounded A
delivery, from then-latest main, never by merging this branch.

All required sources reopened in this checkout (UTCmtime2026-11-30T07:45:56Z,
checkout metadata only). Last-changing revisions and relevant sections:

| Source | Revision | Read sections |
| --- | --- | --- |
| AGENTS / DEV-DESIGN-CHECKLIST |880c79b / d3b9bea|Complete Design-First, A/B/C, scope/privacy/approval rules |
| Project plan00 / delivery09 |a34e315 / 5fc4122|143 pre-export preview order; native, offline and release gates |
| Architecture02 / model03 |c98e6df / b20bd30|Tauri/local authenticated readers; schema21 and shared Project calendars |
| Acceptance05 |81424d1|Project selection protocol, calendar/reopen, tour, Foreman and153 boundaries |
| Decisions10 |c98e6df|Confirmed preview priority, separate calendars/Unknown, A/B/C, Foreman history |
| Current86 evidence |d8369ad|All15 retained attempts and exact artifact/tool identities |
| Current154 evidence |5a15b2a|20 attempts, uncommitted clear and remaining Employee saved failure |
|143 capability audit |e2ce6c5|Actual versus historical capabilities and remaining release gaps |

Read current86 all5 comments,154 no comments,143 current plan/comments,158/159
original PR bodies and their empty comment timelines;157 read-only. Checked
Select-WorkingProject, timing/diagnostic/probe/harness/fixture, React legacy
WorkingCalendar roster/onChange, and the merged Foreman tools. No current source
proves a React defect. Acceptance05's older no-Collapse sentence is historical;
main actually includes151's value-checked Collapse, which is preserved initially.

Local original `Rigarus_UI_Design_Updated_2026-11-24.docx` reopened, explanatory
paragraphs34–38 and original L06/image58 actually viewed. SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`,
mtime2026-11-24T23:15:38Z. This is a concept Employee Week navigation/selector
figure, not a native screenshot or permission for prototype Export/Publish.
Current Working Calendars structure comes from actual code. Original DOCX,
full source inventory, images and paths remain local.

## Compliance and experiments

| Requirement | Existing fact / evidence needed | Case |
| --- | --- | --- |
| Correct Project, exact label and Collapsed | Old Hidden expanded but chose SYN-WEEK-010; stable reference/foreground not enough | New package Normal/Hidden and observation on/off |
| Input causal chain | Prior send boundaries do not prove OS delivery or renderer consumption | Bounded owned-window keyboard events, UIA events, optional isolated WebView observation |
| Keep assertion strength | One text send, Enter at most once, total30s and exit12; no Save replay or fixed delays | Existing protocol regression plus precise new regression if justified |
| Preserve source | Official new-empty-root fixture or actual GUI-created fixture; full logical snapshot/FK/history | Reduced read-only probe and original full affected flow |
| Observer interference | Separate instrumented from observer-off final runs; no large options scan before typing | Paired trials on same package/rules, fresh profile each |
| Classification | A tooling/B readiness/C input/D product/E environment/F unknown | No defect inference merely from timeout/disabled |

## Implementation Plan (before implementation)

1. Commit design; locked-restore/build/freeze one new Windows Release, sidecar
   and NSIS. Record actual runtime/build/tool commits, hashes, OS/WebView/session/
   network. Never modify old packages. No database/schema/policy/gate changes.
2. Run untouched current full and reduced reopen Normal/Hidden with fresh
   synthetic profiles. Preserve all failures and numeric worker/supervisor exits.
3. Add diagnostic-only instrumentation to the reduced probe, opt-in and bounded:
   UIA current/fresh owner/RuntimeId/value/expansion/options capabilities;
   OS keyboard observation only while the exact owned HWND/PID is foreground,
   never modify/block events, no other-window text; optional isolated loopback
   WebView event observation for the exact synthetic target only. No customer
   paths/tokens or raw evidence in GitHub. If an observation is unavailable,
   record that limitation rather than infer consumption.
4. Compare observer-on/off and current text delivery alternatives only as
   controlled diagnostic experiments, one request per case, unchanged total
   budget and final assertions. No fixed readiness delay or looping text/Enter.
   A successful alternative alone is not a root-cause proof.
5. If evidence proves a tool defect, first add failing regression/update plan,
   then minimal bounded tool correction. Product defect requires a separate
   Defect Issue and plan update before React/Tauri changes. If still unknown,
   bounded diagnostics/FAIL/UNKNOWN is the deliverable.
6. Run affected full/reduced observer-off Normal/Hidden, target2 independent
   full runs per mode where executable. Explicitly list what the existing
   verifier actually covers and unsupported/unexecuted required modules. New
   main joint qualification cannot be claimed while fixes remain separate Drafts.
7. Applicable Python/sidecar/frontend/Rust/.NET, PS5.1/harness, locked restores/
   format/Release/NSIS, privacy/docs and exact-head CI; independent Draft PR86.
   Only then create Phase B's independent latest-main worktree for Employee save.

Initial new cases NOT RUN. All existing failed samples remain evidence, not
silently fixed by CI. Runtime stays Windows11 x64 offline-capable/single operator/
local SQLite. No business feature, PDF/Excel, production writer, customer data,
merge, Issue closure, Release, host reboot or security/licensing/ACL change.
130 D10 untouched;153 R13/R14/R19 NOT RUN; qualified offline VM install/upgrade/
OS restart BLOCKED. Engineering, native GUI, customer UAT and production remain
separate. No formal release approval is requested by this slice.

## Evidence-driven experiment update

New package9232da9: baseline full and reduced Normal/Hidden passed, but OS-only
Hidden failed with28 complete injected key transitions, no Ctrl/Alt/drop, wrong
SYN-WEEK-007/Expanded. Thin OS+renderer Hidden failed with SYN-WEEK-008/Expanded;
DOM remained value empty/index0 and emitted no input/change. Native popup key
handling is not exposed as DOM keydown; absence does not prove lost renderer
input. Foreground thread HKL08040804 is observed, not proof of an IME cause.
Full UIA/OS/renderer observation passed separately, so timing remains a confound.

Controlled next alternative: one standard OS SendInput KEYEVENTF_UNICODE batch
for the exact synthetic ASCII text, still verify the unchanged target value and
Collapsed protocol under30s. No language/security setting, DOM value assignment,
event dispatch, text retry or Save. Compare both modes and observer on/off before
deciding whether a tool correction is supported. Partial OS injection must fail
closed without retry. If ineffective, retain it as failed experiment, not a fix.

The Unicode boundary passed the thin OS+renderer case with exact literal scan
codes and trusted input/change to DOM value101/index1, then4 observer-off fresh
reopen cases (Normal/Hidden each2) passed without input retries. Keep both old
transport failures and the old transport baseline passes. This supports a narrow
tool compatibility correction for literal delivery, not an IME/React root-cause
claim or elimination of all platform intermittency. Adopt Unicode only for the
exact synthetic Project text; Enter and the complete selection protocol remain
unchanged. Add packet/layout-independence, owner, invalid-text and uncertain-
partial-delivery regression plus matching acceptance-kit inclusion before final
frozen full runs. No product Defect Issue is warranted by the current evidence.
