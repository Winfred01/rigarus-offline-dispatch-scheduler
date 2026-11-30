# #154 Foreman clear / disabled Save: Design Compliance Checklist

## Independent baseline and source identity

Inspected November30,2026. Public repository; fresh origin/main
`30230ad91d09135b7130cc5bb5cb97b025948e59`; branch
`codex/issue-154-foreman-clear-uia`. Phase A has its separate Draft PR158;
none of its unmerged changes is included here. Root workspace edits are retained.
PR157 is merged and is inspected read-only, never edited. Main CI200 passed;
this is not a native Foreman result. Issue154 is Open with no comments at inspection.
Issue86 and all five comments, PR90/151 and their one comment each were read
during Phase A and their current source remains the same at this baseline.

Required sources were reopened in this worktree, checkout mtimes
2026-11-30T06:01:32Z (checkout metadata, not authority). Last-changing revisions:

| Source | Revision | Sections read / relevance |
| --- | --- | --- |
| AGENTS.md | 880c79b | All instructions, Design-First and A/B/C authorization |
| DEV-DESIGN-CHECKLIST.md | d3b9bea | Source identity, requirements, evidence and plan |
| 00-PROJECT-PLAN.md | a34e315 | Preview priority, milestone and human gates |
| 09-DELIVERY-PLAYBOOK.md | 5fc4122 | Vertical slice, evidence and acceptance boundaries |
| 02-ARCHITECTURE.md | c98e6df | Current Tauri/React/FastAPI layering and readers |
| 03-DATA-MODEL.md | b20bd30 | Foreman changes, migration compatibility |
| 05-DEMO-ACCEPTANCE.md | 81424d1 | Foreman appointment/history native check |
| 10-CLIENT-DECISIONS.md | c98e6df | Confirmed Foreman scope; development authorization |
| 2026-11-29-issue-143-tour-qualification.md | d74c4e5 | ec93279 Foreman clear failure; historical evidence only |

Local-only `Rigarus_UI_Design_Updated_2026-11-24.docx` was reopened and original
embedded images inspected: UI21 paragraphs349–353/image30 (Crew/Foreman list)
and UI22 paragraphs354–358/image31 (Crew details, summary and return).
SHA256 `d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`,
mtime2026-11-24T23:15:38Z. These are concepts, not implemented screenshots;
no page number inferred. L16/image68 is sorting, not a Foreman authority.
Full paths, original DOCX/images and raw diagnostics stay local.

## Requirements and existing implementation

| Requirement | Evidence / existing implementation | Boundary / test |
| --- | --- | --- |
| Clear inactive/ineligible current Foreman | Confirmed register: optional single immediate appointment; ForemanStore accepts null, appends history | No eligibility-policy change; A→B→invalid B→Unassigned |
| Save only dirty valid state | foreman-editor.tsx selected vs authoritative employee; fieldset busy/needsReload | Observe real label, current summary, Save enabled and history before assuming dirty state |
| Invalid retained employee remains visible | Disabled retained option after Unassigned; warnings in current summary | Check options and true committed selection, not index alone |
| UIA selection protocol | Existing Select-FieldIndex sends Home/arrows/Enter with fixed sleeps; no final acknowledgement | Diagnose focus, RuntimeId, expand/value and exact owner; do not force Save |
| History and stable references | ForemanChanges append-only, expected revision, no-op same appointment | Exact A/B/clear/A rows and reopen; Home Crew and driver unchanged |
| Foreman diagnostic ownership | Generic button helper does not set operation owner | Explicitly bind current operation; never attribute to earlier tour skip |

No product defect is confirmed. A timeout or disabled button alone cannot decide
between uncommitted popup, implicit form submission, wrong input owner, loading,
stale UIA reference or a product defect. DOM dirty/busy state is not claimed when
not exposed. Unknown evidence stays unknown.

## Implementation Plan

1. Commit this plan before tool or product edits. Build a new matching Windows
   Release/sidecar/NSIS from this independent branch; record SHA256 and OS/WebView.
2. Preserve original full `-IncludeForemen` Normal and Hidden results under
   Default GUI30/exit12. Hidden is an interactive-session supervisor, not Session0.
3. Add a bounded Foreman-specific diagnostic/reopen probe using existing official
   functions. Observe before/after focus, Home, Enter, clear and Save: exact
   HWND/PID, fresh/old RuntimeId, value, expansion, option capabilities, current
   Foreman, Save enabled, status, exceptions and read-only database history.
   Reopen after B invalidation before clear, retaining this task's own fixture.
4. If a tool defect is proved, add a precise failing regression and minimal
   protocol correction within existing budgets. Never force enable, repeat Save
   or weaken final value/history assertions. If a product defect is proved,
   create a Defect Issue and update the plan before product changes. If unknown,
   deliver diagnostics with FAIL/UNKNOWN rather than a fabricated fix.
5. Repeat Normal/Hidden, full affected flow and clean exit; assert exact history,
   persisted references, integrity/FK and expected intentional writes separately
   from read-only observations. Run PS5.1 parsing, tool and affected product tests,
   locked restore/format/build/privacy/docs and exact-head Windows CI.
6. Separate Draft PR154 scope, human review, no merge/Issue closure/Release.

No API, schema, business rule, migration, production flag or layout change is
planned. Existing FullDay/Legacy typed identities remain untouched. Test setup
uses only new owned synthetic smoke roots. No access to #130 D10. No changes to
#86, #153 recovery, PR157, host security, licensing, network or global settings.

## Acceptance before execution

All new native cases NOT RUN until observed: Normal/Hidden baseline, invalid B
reopen, clear acknowledgement, single explicit Save, four-row history/reopen,
owned-process exit, integrity/FK, owner attribution and exact-head CI.
Offline install/upgrade/OS reboot BLOCKED without a qualified licensed VM.
#153 R13/R14/R19 remain NOT RUN. Customer UAT and production remain unapproved.

## Evidence-driven plan update before tool correction

New e293849 package: original full Normal timed out at the second Save (A→B,
before invalidation); Hidden saved B then failed the required inactive warning.
Its database had eligible=false but active=true. These are retained failures,
not the historical clear failure. Both errors incorrectly reported owner
`tour:Skip Tour`; this diagnostic defect is confirmed.

Separate official-API seeded A/B/invalid-B setup, actual native close/reopen,
clear/save/reappoint/reopen passed Normal and Hidden with step observations.
In both, Home changed the collapsed value and enabled Save, then blind Enter
expanded the select. Do not infer that this explains the historical timeout or
that diagnostic timing is neutral. The Issue154 root remains Unconfirmed.

Scope now: fix only generic button diagnostic ownership; add exact regression
for disabled Save/failure and preserve original selection/30s/Save behavior.
Add optional bounded property observation to the independent Foreman probe,
plus unobserved-choice seeded runs to distinguish observation effects. No
product Defect Issue or product edit is justified by these samples.

Further unobserved-choice Hidden seeded reopen reproduced the target timeout:
before Save and after30.025s the value was still disabled retained B, collapsed,
focused, enabled/visible, same RuntimeId and foreground owned HWND/PID. Save was
correctly disabled and history still A/B. The original key sequence did not
commit Unassigned. Low-level key delivery remains unproved; no product bug is
inferred. Normal same original sequence passed. Observation timing matters.

Next minimal tool correction: only the Foreman employee selector and its two
eligibility/active setup selectors use a bounded exact-label protocol, explicit
focus/foreground/expanded acknowledgement, one Home/arrows sequence, exact value
acknowledgement, Enter only if expanded, and final same-value+Collapsed. Reuse
existing UIA pattern/exception diagnostics and30s total, no Save retry. Add fake
provider regression for dropped input, delayed states, wrong final value,
unsupported/ambiguous providers and no repeated keys. Preserve old failing runs.
An auxiliary early probe choice-state call had wrong argument order; correct it
and rerun; its independently named foreman-boundary snapshots remain separate.

The initial bounded helper passed full Hidden, but full Normal failed closed at
setup eligibility Expand returning with unchanged Collapsed. Add at most3
Expand attempts only after a fresh still-Collapsed read,250ms apart, within the
same30s deadline; never resend selection/Enter/Save. Add silent-Expand regression.
Keep that failed run. Include the new required helper in generated acceptance
kits and assert its hash; otherwise the configuration test fails before startup.
