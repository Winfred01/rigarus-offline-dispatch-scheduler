# #86 literal Project selection compatibility and native qualification

Refs #86 and preview plan #143. Base freshly fetched main
`10f0e6c41c44ffd32f4169785f95ebf637f5bf00`; design/build
`9232da99d5867aca593fd8364f74ae0edc3fb64f`; frozen tools
`1ea4306601642bb382948ac89af4f3cf4eed9b08`.
[Source/version checklist and pre-code plan](../design/2026-11-30-issue-86-selection-stability.md).
157/158/159 were already human-merged; no merge/Issue closure/Release here.

## Result and causal limits

**Scoped #86 full affected flow passed twice Normal and twice Hidden on one
frozen new package, extra observers OFF.** This is not all-module customer
qualification or a main containing unmerged fixes. Product source/schema/gates
are unchanged. No proven React defect or product Defect Issue.

Two current-build legacy virtual-key input failures are retained. OS-only
Hidden observed all28 injected transitions for SYN-14-UI, no dropped trace,
Ctrl/Alt false, stable owned foreground; wrong SYN-WEEK-007/Expanded persisted.
Thin OS+renderer Hidden observed the same28 transitions but wrong SYN-WEEK-008;
DOM remained empty/index0/Select a Project and had no input/change. Native popup
keyboard handling did not expose DOM keydown, so absence is not proof of lost
renderer input. HKL08040804 was observed, not an established IME root cause.
Both failures timed out at the exact target acknowledgement, never became PASS.

The explicit-literal transport sent one standard Win32 Unicode batch:18
VK_PACKET down/up transitions with exact literal scan codepoints, then at most
one Enter. Thin renderer observation showed trusted input/change to value101,
index1 and the exact target label. Four extra-observer-off reduced controls
(Normal/Hidden each2) passed. Legacy full/reduced baseline passes and full
observer-on pass also remain: observation changes timing and compatibility is
intermittent. Normal legacy thin observer control passed separately after input
types were prepared before app launch. Do not claim all virtual-key cases fail.

Confirmed: the old automation text transport can fail its literal-choice
contract in this environment, while the tested replacement meets it. The
internal Windows/IME/native-popup mechanism remains Unconfirmed. This is a
bounded tool compatibility correction, not a claim of universal platform repair.

## Exact package / environment

One newly built NSIS0.1.0 x64, matching extracted EXE/sidecar, embedded build
9232da9. Runtime source is identical to main10f0e6c and the tool commit; later
changes are verifier/diagnostic/test/doc only. No host installation occurred.

| Member | SHA256 |
| --- | --- |
| NSIS | `a618289f6ea2d6ddbdccba32f0aec7e975f9d1bf0be357e436847fc684101ade` |
| EXE | `148943ce19e2a05d9d628a3dacbfb13f51c7735c8f8007f1d553bbe58fb884ea` |
| Sidecar | `2345df1e87c4775177d0cf174e906f82a0bad8972f11e343eadfce779705333a` |
| Frozen official verifier | `6b24bd8f3f82d2640fb3a2228d79ef23e116fd54011456b89f52150bf27d07f7` |

Windows11 Pro25H2 x64 26200.9974, licensed host, connected network, interactive
Session1, **non-admin token**. Actual owned WebView child158.0.4370.45 observed
in all four final full runs. Windows PowerShell5.1.26100.9818; Windows snapshot
SQLite3.53.4. Hidden hides the PowerShell supervisor console on the same desktop;
not Session0/headless/offline VM. No security/ACL/licensing/language/network
configuration, host installation or reboot change. Tool permission to access
the interactive desktop did not elevate the Windows token.

## Reproduction and correction

Reduced fixture: official test API creates NEW empty synthetic profile,101
Projects/Crew/Employee/WorkItem and saved legacy Project calendar. Real first
open/Welcome Skip → close/reopen → Employee Week → Working Calendars → Project
→ exact target+Collapsed → saved dates → complete read-only equality → exit.
Seeded setup is not claimed as GUI calendar saving. Full cases independently
exercise original GUI creation, save/history and reopening.

`Send-WorkingProjectKeys` changes only literal SYN-14-UI to one owned-foreground
Unicode SendInput batch. Wrong owner or partial/unknown delivery fails closed;
never resend. Enter still uses the existing path; focus/Expanded/target/same
value+Collapsed and original Default30s/exit12s/shared deadline remain. Type
preparation occurs before launching the app, not as a readiness delay. No Save
retry, fixed delay, DOM value assignment/event dispatch or product change.
Acceptance kit includes and hash-verifies its helper.

Optional diagnostics are separate: exact HWND/PID OS observer up to45s/128
events, always CallNext and unhook; own-control UIA property observer; loopback
WebView reader proves verifier→app→browser/listener ownership before connecting,
records only target events/DOM state, no user action. Observer errors cannot
change native status. Debug port is enabled only in the new seeded diagnostic
process, not final runs or production. All raw observations remain local.

## Complete retained attempt matrix

All supervisor exits0 mean result capture, not worker PASS. Fixed outer300s,
new independent synthetic profile each run. Worker duration includes the final
retained-profile event; outer includes supervision/diagnostic shutdown.

| Case | Mode | Worker/outer seconds | Worker exit | Actual result |
| --- | --- | --- | --- | --- |
| baseline-reopen-normal | Normal |9.789/11.084|0|PASS old input, observers off |
| baseline-reopen-hidden | Hidden |9.125/9.651|0|PASS old input, observers off |
| baseline-full-normal | Normal |69.014/69.560|0|PASS old full affected flow |
| baseline-full-hidden | Hidden |68.593/69.156|0|PASS old full affected flow |
| os-reopen-hidden | Hidden |38.184/38.720|2|FAIL old input, OS trace; target timeout30.009s |
| renderer-reopen-hidden | Hidden |10.649/11.628|0|PASS old input, full UIA/OS/renderer observers |
| renderer-thin-hidden | Hidden |38.076/38.783|2|FAIL old input, OS/renderer; target timeout30.017s |
| unicode-thin-hidden | Hidden |9.731/10.770|0|PASS Unicode, real OS/DOM input/change |
| unicode-off-normal-1 | Normal |8.301/8.810|0|PASS Unicode reduced, all extra observers off |
| unicode-off-hidden-1 | Hidden |8.494/9.003|0|PASS same control |
| unicode-off-normal-2 | Normal |9.112/9.627|0|PASS same control |
| unicode-off-hidden-2 | Hidden |9.232/9.736|0|PASS same control |
| qualified-full-normal-1 | Normal |71.268/72.254|0|PASS frozen full affected chain, observers off |
| qualified-full-hidden-1 | Hidden |70.399/71.141|0|PASS same frozen chain |
| qualified-full-normal-2 | Normal |72.731/73.247|0|PASS same frozen chain |
| qualified-full-hidden-2 | Hidden |67.153/67.660|0|PASS same frozen chain |
| legacy-renderer-normal | Normal |9.470/10.532|0|PASS legacy control, OS/renderer, prewarmed type |

17 attempts:15PASS/2FAIL; no failed sample discarded. Final Project first/reopen
choice times milliseconds: N1 731/726, H1 729/735, N2 746/730, H2 741/760.
No pre-input102-option scan in final qualification, no extra input observer/CDP.
App/sidecar normal exits code0 in successful cases; failures retain original
owned cleanup and are not called normal exits. Final exact-package residue0.

## Data and actual coverage

All17 generated databases: schema21, integrity=ok/FK0. All11 seeded cases retain
the entire initial logical/schema/profile/history proof, including failed
choices. No new versions/receipts/Draft pending. Full cases intentionally create
legacy synthetic CRUD/assignments/calendars; exact original history/revision/
staffing/date/cancel/reopen assertions all retained. Normal WAL/checkpoint file
changes are not treated as business mutations. No customer database or130 D10.

The full affected command is Test-TauriDesktop with IncludeProjects/IncludeCrews/
IncludeEmployeeWeek/IncludeWorkingCalendars. It covers real tour Skip/handoff,
Project CRUD/search, Crew, legacy Draft/staffing/Availability, Employee Week,
Job Schedule/calendar conflict/pending/history, first/reopen Project choices,
SQLite snapshots, startup error and exits. It does **not** claim Help Replay,
Foreman154, Rig inventory, all FullDay mixed-view/Locate, Auto-Recommend/chain
UI/history/Restore or all accessibility coverage. Those require the separate
Phase B and a final named all-module candidate; do not combine branch successes
or unmerged fixes into a main joint PASS.

## Engineering verification

PASS locally: locked uv bundle/npm offline/Rust restore; Windows Release/NSIS;
Rust51 at frozen app build; frontend159/Prettier/type/Vite; calendar Store/API6;
new diagnostic URL scope/budget3; .NET locked restore/format/build35. Local
distinct framework subset254; packaged sidecar21 repeats are separate. Full
Python belongs to current-head CI and cannot be inferred from this subset.
Ruff181, PS5.1 parsing27scripts, full acceptance/UIA harness including original
Project21 cases,2 new owner guards/4 Unicode contracts and kit dependency,
staged privacy/docs/whitespace checked before delivery. Native failures were not
turned into pass by the engineering tests. Current-head CI is linked in the PR.

Local-only evidence index: `uia-stability-86-evidence/` supervisor results,
OS/UIA/renderer JSONL, source/version inventory, build/regression logs, hashes,
audit-results.local.json and owned-process report. Original UI DOCX/L06 figure,
databases and raw logs/screenshots never uploaded.

## Remaining gates

- Lower-level native-popup/IME mechanism and other device/runtime coverage:
  Unconfirmed/NOT RUN. Current correction is scoped to this tested input path.
- Full all-module main joint2Normal/2Hidden: NOT RUN while fixes are unmerged;
  these four cases are the #86 affected chain only.
- Phase B Employee saved/Foreman on new latest-main branch: next independent task.
- Narrator/DPI, qualified offline VM install/upgrade/OS restart: NOT RUN/BLOCKED
  respectively.153 R13/R14/R19 NOT RUN.130 D10 untouched.
- Customer UAT NOT RUN; production/Release unapproved. No release readiness
  claim, merge, Issue closure, deployment or production gate change.
