# PR162 dual-protocol merge and unified native qualification — November30,2026

Refs86/154/161/143. **Integration complete; unified native gate FAIL.**
This is the existing PR162 candidate branch, not a merge to main or release.

## Source, review and actual conflict resolution

Main `a10c8066e5b75ab6a9e4a243c9cc30775ea30cd1` is the human merge of160.
162 previous head `18384ba1c0e237dd10fbd6ed422ef46837470e82`; current branch
`codex/issue-154-employee-save-stability`. Design `1d800f7906ea37193bf3c5e8f49e87b0242fe53e`,
merge `683ec6e27af300fa143852e89332879dc765fad2`, frozen tool/test candidate
`2b09a89a0c0525668762f442a13503c2deb3f1fe`. Final documentation SHA is in PR.
Root preexisting README/Chinese guide/design changes retained; clean isolated
worktree reused. Existing Open/ready review state retained, no replacement PR.

Three real conflicted files, one hunk each, manually combined; no whole-file
ours/theirs selection. New-TauriAcceptanceKit unites all required helpers;
Test-TauriDesktop imports both native helpers, keeps Project initialization and
B field navigation/initialization/current-owner failure diagnostics;
Test-TauriUiaHarness retains both hash sets. AcceptanceHarness auto-merged, then
adds dual integration contract. Both source reports and every prior FAIL retained.

Project Unicode literal batch remains separate from Employee/Crew/Foreman
Home/Down/Enter navigation. No generic third input protocol or product change.
Both require real exact values/Collapsed, owned focus/foreground, bounded reads,
no uncertain key resend or repeated Save. GUI30/exit12 unchanged. New regression
loads both native packet types together; checks distinct route/fallback/parameters/
preparation/imports and existing fail-closed models in one PS5.1 process, plus
Tower and uncommitted-required-field cases. Kit includes/hash-checks each helper.
[Fresh source revisions, original figures and pre-code plan](../design/2026-11-30-pr-162-uia-integration.md).

## Same exact runtime package, new integrated tools

Runtime source and locked package files diff exactly equal to build
`9232da99d5867aca593fd8364f74ae0edc3fb64f`. Reused extracted0.1.0 Windows x64
EXE/sidecar/NSIS; no new host installation. CI's subsequently rebuilt artifact is
not described as this native-tested package. Exact official verifier SHA256:
`6252ceae59eaf8e49ebcc27f955f29df8dfe52b8451be47aaf02238cba2458a5`.

| Artifact | SHA256 |
| --- | --- |
| EXE |148943ce19e2a05d9d628a3dacbfb13f51c7735c8f8007f1d553bbe58fb884ea|
| Sidecar |2345df1e87c4775177d0cf174e906f82a0bad8972f11e343eadfce779705333a|
| NSIS |a618289f6ea2d6ddbdccba32f0aec7e975f9d1bf0be357e436847fc684101ade|

Licensed Win11Pro25H2 x64 build26200.9974 (live LicenseStatus1), interactive
Session1, non-admin token, connected network. Each official owned WebView browser
158.0.4370.45. Hidden is the console-hidden supervisor on this same desktop,
not Session0/headless. No security/ACL/network/layout/license change or OS reboot.

## Four official combination runs — no extra observers

Each run new synthetic profile, same frozen tool commit/package, no human input:

```powershell
powershell.exe -NoProfile -STA -File scripts/Test-TauriDesktop.ps1 `
  -Executable <verified-extracted-exe> -PreserveSyntheticProfile `
  -IncludeProjects -IncludeCrews -IncludeForemen -IncludeMultiDay `
  -IncludeEmployeeWeek -IncludeWorkingCalendars `
  -DiagnosticLog <owned-local-log> -UiaDiagnosticLog <owned-local-jsonl>
```

Supervisor outer300s; worker has original Default30/exit12. Supervisor0 means
result capture, never worker success. Successful runs must reach reopen, original
data/history/selection assertions, startup-error display and exit.

| Case | Worker seconds | Supervisor seconds | Worker/supervisor exit | Result |
| --- | --- | --- | --- | --- |
|unified-normal-1|100.151|100.689|0/0|PASS|
|unified-normal-2|100.608|101.149|0/0|PASS|
|unified-hidden-1|42.542|43.101|2/0|FAIL|
|unified-hidden-2|95.481|96.041|0/0|PASS|

**Normal2/2PASS; Hidden1PASS/1FAIL. Unified four-run gate FAIL.**
Successful cases cover actual Project CRUD/search, Crew/Employee saves and
reopen, Foreman A/B/Unassigned/A exact4 histories, legacy staffing/Availability,
multiday JobSchedule/CrewBoard, EmployeeWeek/WorkingCalendars, first/reopen
Project exact Unicode choice, tour handoff, startup-error and owned exits.
These flags do not exercise Rig inventory or every daily/preview module.

Hidden1 fails at `choice:foreman-employee:home-acknowledged` after30.012s. Actual
label remains Synthetic Foreman A, Expanded, owned window foreground; required
Unassigned acknowledgement absent. It stops before the later B Save/clear
sequence. DB retains two active Employees and only the initial A appointment
history; no erroneous B Save or duplicate history. Control reference/foreground
observations do not prove native-popup input/renderer cause. **Cause Unconfirmed**,
no product rule fix, timeout increase or input retry. This is an existing
Foreman protocol path still intermittently failing with both helpers loaded;
not proof that one helper interfered with the other. Keep154 open. Do not erase
it with individual-branch historical PASS or another local attempt.

All4 schema21 integrity=ok/FK0. Three successful fixtures retain exact4Foreman
rows; failed fixture1row at its real stop boundary. Stable IDs/notes/revisions,
full reopen digests and legacy lifecycle assertions retained. No unexpected
Draft/Restore versions/receipts/pending; intended fixture CRUD is distinct from
read-only invariance. Final exact-package process residue0.

## Additional module coverage — separate native renderer input

Existing synthetic fixture/client reused with owned app/browser/loopback listener
proof and actual Windows Tauri WebView input. These are **not** Windows UIA,
manual Narrator or substitutes for the four-run gate. All production writer
switches absent. Original version fixtures are created by the official isolated
TestClient fixture before baseline; UI performs reads only. Daily recommendation
date fields were explicitly prepared in renderer state, so this does not qualify
the native date-picker input mechanism. All raw screenshots/JSON/logs stay local.

| Owned fresh case | Whole result / seconds | Scope and retained limitations |
| --- | --- | --- |
| native-modules-01 |PASS /42.376|10groups: tour completion, Projects/people/Crew/Rig list, daily versus legacy calendars/Availability, mixed kind+ID1 Locate/notes, EmployeeWeek, search, finish/start recommendation/impact/chain Current reset, Help/settings/reports, Help replay|
| native-version-01 |PASS /10.650|Nonempty DraftVersion1 OriginalBefore/After and same version after actual app reopen; production Restore Prepare disabled|
| native-modules-02 |FAIL /32.632|Local helper incorrectly searched visible text for Rig aria-label, then2dependent navigation failures. Not a proved product defect; all errors/screenshots retained|
| native-modules-03 |PASS /47.052|11groups incl corrected exact Rig Edit aria locator, fields and Cancel/noSave; actual worker and accurately missing actual Rig, mixed namespace notes, other original groups|
| native-inverse-01 |FAIL /8.208|Read-only inverse/Current and disabled Restore/Publish passed, then local helper expected Cancel instead of actual Return to Schedule; full case remains FAIL|
| native-inverse-02 |PASS /7.937|Read existing version and supported inverse comparison, warnings/closed writers, correct Return to Schedule, no Restore execution|

All6 complete pre/post schema+rows/type/sequence logical digests and profile IDs
unchanged, integrityok/FK0/pending0, including failed helpers. Version fixtures
retain their original nonempty DraftVersions1; no new restore version/receipt.
FullDay1 and Legacy1 stay separate; actual saved employees/notes are read, no
HomeCrew/defaultRig inference. Positive recorded actual-Rig detail remains NOT RUN
because this fixture correctly records no actualRig; inventory is not allocation
approval. Rig save CRUD, full keyboard/Narrator/DPI/fault combinations are NOT RUN.

10actual native contexts total:4UIA(3PASS/1FAIL),6renderer(4PASS/2FAIL). Do not
sum their subgroups or repeat framework tests into a false native pass count.
Earlier independent 160/162 attempts remain separately linked historical evidence.

## Engineering checks and delivery boundaries

PASS locally: locked npm/uv-bundle restores, frontend159/Prettier/type/Vite,
Ruff181, historical.NET locked restore/format/Release35, exact packaged sidecar21
repeats, full PS5.1 acceptance/UIA/kit contracts and32script parsing, privacy/docs/
UTF8/links/whitespace. New integration has6 structural/routing groups, existing
21Project/24Foreman/4Unicode/4navigation contracts run with both helpers loaded;
repeat invocations are not new independent tests. The first new harness regex
escaping error was corrected before freezing; its failed setup log is retained.
Full local Python876PASS in488.833s; local independent framework subset1070
(Python876/frontend159/.NET35), packaged21 repeats separate. Exact final-head
Windows CI/Rust results are reported in PR, not inherited from205/206 or main207. CI rebuilds WindowsRelease/NSIS and Rust.

Local raw index: `uia-162-integration-evidence/` source/mtime/UI figures, real merge
resolution inventory, official supervisor reports/JSONL/console, package identity,
full coherent data audits, renderer screenshots/results/ownership, profile proofs,
engineering logs. Public GitHub receives only source/tests/sanitized documents.
No original DOCX/image/database/log/backup or absolute customer path is uploaded.

## Remaining gates

- Foreman Home acknowledgement intermittent failure:154 Unconfirmed, unified
  candidate native FAIL. No complete main qualification while162 is unmerged.
- Rig positive allocation detail/CRUD and complete accessibility, fault and
  integrated all-module interaction variants: NOT RUN, not implied by list checks.
- Qualified disconnected VM install/upgrade/OS reboot BLOCKED.153R13/R14/R19
  composite NOT RUN.130D10 untouched without read/retry/cleanup.
- Customer limited review/UAT NOT RUN; production/Release unapproved; **not Release
  Ready**. No merge of162, Issue closure, Release, customer DB or production gate.
