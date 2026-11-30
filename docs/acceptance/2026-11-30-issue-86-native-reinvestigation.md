# #86 — current-build native Project investigation

## Verdict and identity

**Root cause UNCONFIRMED; classification F. Native Hidden gate remains FAIL.**
The timeout is reproduced on current runtime source, not assumed from old90/151.
No React/Tauri business code, input protocol, wait budget, Save behavior, schema
or gate changed. The confirmed diagnostic defect (ControlType.ToString hid the
actual UIA type) is corrected; it is not the Project selection root cause.

Base main `30230ad91d09135b7130cc5bb5cb97b025948e59`, main CI200 success;
PR157 human merged, inspected read-only. Independent86 branch; [Design-First](../design/2026-11-30-issue-86-native-reinvestigation.md)
commit `e10da783918c1e3c6fb9eb9eb2d2957fe25ca78a`, also the tested package build.
Frozen diagnostic/tool commit `c258d5fa0ef512e3258449dc8cb34e74db7959b3`.
Runtime source paths are identical between those commits and main; added Python
fixture is a development test helper, not an embedded product change.

Windows11 Pro25H2 x64 **26200.9974**, licensed status1, network connected,
interactive Session1; actual owned WebView2 child **158.0.4370.45**.
Windows PowerShell5.1.26100.9818. Hidden means hidden PowerShell console on that
same interactive desktop, not Session0/headless/qualified offline VM. No host
security, ACL, licensing, network, install or restart changes.

New0.1.0 NSIS built with locked dependencies, extracted into a new local folder;
matching frozen sidecar stamp verified. This is not host installer acceptance.

| Member | SHA256 |
| --- | --- |
| NSIS | `59bde756ab940593bc999f3f1d0cb5025c9d66a11ad23e6950f8e3a5e508a552` |
| Native EXE | `641a586ccade7b71e205c0e57e83cd197b21874193e701b8b7fa14c46df2e238` |
| Sidecar EXE | `cdc3d76a77f3eb0c53a1f9b622b86d457a4dfab125acbb79922984ea3a9d97d2` |
| Official verifier (unchanged) | `4c9ab7b14c9519eb265aa90880abc0008f5879e01d31d5745d59931d43433d03` |
| Frozen reduced probe | `67758ace6898bf8796f2435179b1637d2339108d1bec6b8cc0efa45476aa7f7c` |
| Final diagnostic module | `ad29629bdecf99de25527a09bba5d017307689e3a4a8db4f74695352d13bb116` |

## Reproduction and observations

Full flow: official Test-TauriDesktop with IncludeProjects/IncludeCrews/
IncludeEmployeeWeek/IncludeWorkingCalendars, no Foreman154. It exercises existing
legacy Draft/staffing/Availability/Employee Week/calendar save and reopen asserts.
Default GUI30s / exit12s, one shared30s Project choice deadline; outer worker300s.
No text/Enter/Save retry added. Worker exit and supervisor completion are separate:
outer exit0 means it captured the child outcome, **not** GUI PASS.

Reopen-only: a NEW empty owned root, official in-process test API creates101
Projects,1 Crew/Employee/WorkItem and1 Project calendar revision (4 legacy cells).
This is **seeded setup, not GUI save evidence**. Actual Tauri first ready/Skip,
normal close, same-profile reopen/retained tour, Employee Week selection, Legacy
Working Calendars→Project→single text→exact value/Collapsed→saved dates read.
Full logical equality is checked separately. It cannot replace a failed full flow.

Final c258d5f results:

| Case | Mode | Worker / outer seconds | Worker / supervisor exit | Actual result |
| --- | --- | --- | --- | --- |
| qualified-full-normal | Normal |72.107 /72.659|0 /0|PASS full save/reopen/startup-error/normal-exit chain|
| qualified-full-hidden | Hidden |77.862 /78.431|2 /0|FAIL first Project text acknowledgment30.016s; later calendar save/reopen NOT RUN|
| qualified-normal | Normal observed seeded reopen |10.345 /10.893|0 /0|PASS exact label/Collapsed, saved dates and complete no-write proof|
| qualified-hidden | Hidden observed seeded reopen |38.711 /39.241|2 /0|FAIL reopened Project text acknowledgment30.007s; data unchanged|

Final observed Hidden: true ControlType.ComboBox, enabled/onscreen. Original and
fresh RuntimeId both `42,12649400,4,5,1,834`; owned foreground Tauri PID28612,
renderer provider PID2536, actual foreground HWND16844372. Scope Project/date
2026-11-30 are sampled UI facts before the later target-date jump. Focus stays
inside the owned popup. One `SYN-14-UI` SendWait boundary pair; no Enter because
the target value was never acknowledged. Actual UIA events:

| Relative milliseconds | Property / observed value |
| --- | --- |
|744|ExpandCollapse=Expanded|
|1498|Value=`SYN-WEEK-010 · Synthetic scale 10 (#10)`|
|30093 sample|still wrong value / Expanded, not target `SYN-14-UI`|

Expanded tree exposes102 option proxies; parent Selection and item SelectionItem
are unsupported, so absent IsSelected is **unknown**, not false/unloaded. The
target exists in the saved fixture and expanded labels; disabled proxy controls
are not force-invoked. Closed-tree child0 never establishes absence of data.
Observed Normal emitted Expanded→exact target→Collapsed. A recognized transient
Collapse refusal in one exploratory success is retained; not the Hidden cause.

UIA properties/events and SendWait boundaries establish the observed sequence,
not low-level OS key delivery or renderer consumption. No sampled stale reference
or external foreground theft is shown; this does not exclude unsampled changes.
No basis to claim D/product defect, E/environment root cause, or a completed
selection fix. A/B/C remain hypotheses; no speculative product defect Issue.

## All retained attempts, including failures

Earlier exploratory diagnostics are not silently treated as frozen c258d5f runs.
All use this same e10da78 product package; final rows above have pre-launch tool
commit/script hashes. Exact raw identities and full stages are local.

| Local case nickname | Result / boundary | Worker exit | Worker / outer seconds |
| --- | --- | --- | --- |
| baseline-normal |FAIL before app: inherited PS7 module path hid Get-FileHash; GUI NOT RUN|1|not launched /0.336|
| baseline-normal02 |PASS untouched full Normal|0|69.268 /70.500|
| baseline-hidden |FAIL untouched full Hidden, first Project; later reopen NOT RUN|2|76.696 /77.210|
| reduced-normal |FAIL probe setup omitted existing required Level; Project NOT RUN|2|32.902 /34.204|
| reduced-normal02 |FAIL corrected NEW setup, first Project; save/reopen NOT RUN|2|37.520 /38.046|
| observed-reopen-normal |FAIL before app: fixture CLI module lookup; GUI NOT RUN|1|not launched /1.063|
| observed-reopen-normal02 |PASS observed seeded reopen|0|10.577 /11.078|
| observed-reopen-hidden |FAIL observed seeded reopened Project|2|38.546 /39.072|
| seeded-reopen-normal |PASS seeded reopen without observer|0|10.049 /10.561|
| seeded-reopen-hidden |FAIL seeded reopen without observer|2|38.425 /38.951|
| final-observed-normal |PASS exploratory final diagnostic format|0|10.423 /10.940|
| qualified-normal / qualified-hidden |final frozen results above|0 /2|see final matrix|
| qualified-full-normal / qualified-full-hidden |final frozen full results above|0 /2|see final matrix|

No failed profile was reset or saved again. The setup errors were corrected only
in new roots. PS7→Python→PS5 module-path inheritance was proved by a read-only
command-discovery control; removing that inherited variable in the **child**
restores standard PS5 paths, not system security or execution-policy changes.

## Changes and engineering checks

- TauriUiaDiagnostics: actual ControlType, foreground HWND/PID, explicit Selection
  capabilities. Preserve full nested exception/invocation/stack and fresh owner.
- TauriUiaChoiceTrace: opt-in owned-control property events, bounded buffer256 /
 45s; no provider reads in callbacks, no global keyboard/focus capture, no input.
- Test-TauriProjectReopen: import official function AST only, optional seeded
  read-only reopen, optional observation; original selector/budgets untouched.
- project_choice_fixture.py: official API writes only to a NEW empty validated
  task temp root; refuses existing/non-owned inputs. No customer paths or gates.
- Three new tool regressions: current owner/scope/date and actual type; missing
  context stays missing; unowned HWND rejected before observer registration.
  Included in the existing acceptance harness; not extra product framework tests.

PASS: PS5.1 parsing18 scripts; full existing UIA/Project/acceptance harness plus3
new tool cases; Ruff check/format177 files; frontend159 and format/type/build;
calendar Store/API6 tests; Release/Rust51 at e10da78; NSIS build; legacy.NET35
locked restore/format/build/tests and packaged21 repeated validations PASS. Full870
backend rerun is delegated to exact-head Windows CI, not claimed as a local run.
No unrelated product/UIA assertions were removed or budgets extended.

## Data, exit and evidence limits

All generated databases independently reopen, schema21/canonical migrations,
integrity=ok/FK0. All7 seeded reopen scenes preserve the complete initial
schema/logical proof, including IDs, calendar revision/history, sequences and
all43 tables; zero Draft/Restore versions/receipts/pending. Failed text selection
does not write calendar data. Full scenes have explicitly expected master,
availability, staffing and legacy Draft writes; they are not a read-only claim.
Full Normal retains all saved/reopened calendar/history assertions. Failed full
Hidden stops with102 Projects/2 Employees/11 Crews/4 legacy visits before calendar
write; it is not full acceptance. No FullDay conversion, production flag or
unrelated database access.

PASS native cases close Tauri/sidecar normally; FAIL cases use existing exact-owned
cleanup, not a claimed normal app exit. Worker exit2 is retained. Closed-database
audits and owned Tauri/sidecar residue checks are separate from GUI PASS.

Local-only evidence index: `.local/uia-86-evidence`, `*-supervisor.local.json`,
console/log/JSONL, `audit-results.local.json`, `sources.local.json`, UI source/hash,
package hashes and process cleanup. Absolute temp roots are confined to that
local index. No raw screenshots/logs/databases/DOCX/archives are committed.

Remaining: low-level key-delivery/renderer-consumption proof and intermittent
mechanism UNCONFIRMED; screenshots/Narrator/DPI NOT RUN. Valid disconnected
install/upgrade/OS reboot BLOCKED. Native Hidden still FAIL despite engineering
checks or future CI PASS. Customer UAT NOT RUN, production/Release NOT APPROVED.
153 R13/R14/R19 remain NOT RUN;130 D10 untouched;157 not edited. Human review
required. Next task154 uses a fresh main branch, never this unmerged branch.
