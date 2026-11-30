# Issue154/161 Employee Save and Foreman native qualification — 2026-11-30

Refs [154](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/154), [161](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/161), preview143. Independent from Phase A Draft160.

## Exact identity and conditions

Base main `10f0e6c41c44ffd32f4169785f95ebf637f5bf00`; independently fetched again before Phase B. Design `bc202c241abb14a5e0923321d7ed8c3ed361163f`, evidence-plan updates159e08c/cddde75; frozen tools `d105b09431f917b5ac506da865cd02797dcd5e4f`. No Phase A unmerged code imported or merged. Product runtime source unchanged from main.

Same immutable0.1.0 package as Phase A, built `9232da99d5867aca593fd8364f74ae0edc3fb64f` before any tool change; only design differed from main at application build. Installer extracted, not installed on host.

| Member | SHA-256 |
| --- | --- |
| EXE |148943ce19e2a05d9d628a3dacbfb13f51c7735c8f8007f1d553bbe58fb884ea|
| Sidecar |2345df1e87c4775177d0cf174e906f82a0bad8972f11e343eadfce779705333a|
| NSIS |a618289f6ea2d6ddbdccba32f0aec7e975f9d1bf0be357e436847fc684101ade|

Windows11Pro25H2 x64 build26200.9974, licensed, network connected, interactive Session1, non-admin token. Actual owned WebView2 child158.0.4370.45 observed per case. Hidden hides supervisor console on this same desktop; not Session0/headless. Default GUI30s, exit12s, outer300s unchanged. Supervisor0 alone is not PASS. No security/ACL/layout/license/network changes, host reboot or production switch.

## Reproduction and cause boundaries

Original full IncludeForemen: create/rename Civil Crew; create Tower Home; create A/B via required HomeCrew/skill/eligibility; single Save; appointA/B; invalidateB; clear; reappointA; verify4 history rows; close/reopen and recheck. Baseline Normal/Hidden both failed Employee saved before the clear stage.

Failure-only observations in two Hidden attempts: required HomeCrew still Select a crew, Collapsed/focused, native Please select an item in the list. Both DBs contain zero Employees. Other baseline failures retained the first Employee and failed creating the second. Thus enabled Save was not proof of valid setup or successful submit. HTTP dispatch/React dirty state were not directly observed; browser validation plus DB absence/source required constraint support a fixture selection defect, not a proved backend or Foreman rule failure.

Intermediate exact-choice experiment caught another setup error: Tower Home actually Civil, not Tower. One other sample failed Foreman Home acknowledgement. All are retained below. Native-popup/internal renderer/IME mechanism remains Unconfirmed. No product defect or change to Foreman rules is claimed.

## Bounded correction

Required HomeCrew/skill and Crew type now use the existing fixture exact-choice protocol. Home once, acknowledge exact index0, each Down once and acknowledge exact intermediate label, at most one Enter, require exact final label and Collapsed within one unchanged30s deadline. Required placeholders reject. Focus/owned foreground and re-resolved control checks preserved; setup Expand remains bounded3, no uncertain input or Save retry.

Navigation transport is one standard Win32 SendInput key-down/up pair for Home/Down/Enter only, checked owned HWND/PID/foreground, x64 ABI40. Partial/unknown delivery fails, no fallback/resend. Prepare type before app launch. No arbitrary text/DOM mutation, new business module or second selection state machine. Optional failure-only Employee evidence keeps original error chain/current owner; matching acceptance kit includes/hash-checks helpers. Separate minimal probe performs exactly two Saves and complete logical comparison over reopen.

## Every native attempt, including failures

All extra input/renderer observers OFF in final qualified and minimal cases. Diagnostic-full only enables failure-boundary reads; it does not inspect before selection. No failed sample discarded.

| Case | Worker seconds | Outer seconds | Worker/supervisor | Result |
| --- | --- | --- | --- | --- |
|baseline-full-hidden|39.247|39.782|2/0|FAIL|
|baseline-full-normal|39.094|39.643|2/0|FAIL|
|corrected-full-hidden-1|34.738|35.251|2/0|FAIL|
|corrected-full-hidden-2|22.265|22.792|0/0|PASS|
|corrected-full-normal-1|22.1|22.977|0/0|PASS|
|corrected-full-normal-2|43.061|43.586|2/0|FAIL|
|corrected-minimal-hidden|10.886|12.25|0/0|PASS|
|diagnostic-full-hidden-1|36.776|37.772|2/0|FAIL|
|diagnostic-full-hidden-2|36.832|37.377|2/0|FAIL|
|diagnostic-full-normal-2|44.406|44.942|2/0|FAIL|
|diagnostic-full-normal|21.289|22.273|0/0|PASS|
|final-minimal-hidden|11.223|11.723|0/0|PASS|
|final-minimal-normal|10.523|11.036|0/0|PASS|
|minimal-normal|10.775|11.287|0/0|PASS|
|native-keys-full-hidden-1|22.118|23.2|0/0|PASS|
|qualified-final-hidden-1|22.796|23.327|0/0|PASS|
|qualified-final-hidden-2|21.384|21.904|0/0|PASS|
|qualified-final-normal-1|21.518|22.021|0/0|PASS|
|qualified-final-normal-2|21.805|22.427|0/0|PASS|

19 actual attempts:12PASS/7FAIL. Four final full cases at frozen d105b09: Normal2/Hidden2 PASS. Original/intermediate FAILs remain historical failures; scoped correction does not erase them. Final minimal Normal/Hidden each PASS with2single Saves, exact HomeCrew and Unverified driver, close/reopen/full logical digest unchanged.

Each final full case preserves two stable Employee IDs and Tower Home, exact4 append-only Foreman snapshots A→B→Unassigned→A, invalidB retained warning, HomeCrew/driver assertions; closes and reopens, tests startup error, confirms sidecar exit. All19 own databases schema21/integrity=ok/FK0. Consistent read-only logical/schema/profile proofs retained locally; zero Draft/Restore versions or receipts/pending. Intentional fixture CRUD/history differences are not described as globally read-only. Matching package residual processes0 at audit after all native/sidecar tests.

## Engineering checks and evidence scope

PASS: locked uv bundle and npm offline restore, frontend159/Prettier, Ruff179files; related roster3+fixture3; .NET locked restore/format/Release35; PS5.1 parse27scripts; full acceptance/UIA harness with existing15Foreman cases +7required-choice regressions, new navigation4 packet/owner groups, matching kit checks; packaged exact sidecar21 repeats separately. Source runtime unchanged; fresh current-head CI must supply full Python/Rust/Windows installer status, linked in Draft PR. Do not inherit old main or Phase A CI.

Local-only failed execution records also retained: sandbox frontend143PASS/8FAIL (Python subprocess timeout/backup fixture execution), uv sandbox cache denied; permitted frontend rerun159/159PASS. Initial direct unittest module command had1import error; official discover rerun3+3PASS. No source/test assertion weakened. These setup errors are distinct from native GUI FAILs.

Raw local evidence index: `uia-stability-154-evidence/` supervisor JSON, UIA JSONL, console/acceptance logs, audit-results.local.json, profile identity/logic/schema/history, source UI19–22 original views, source inventory, checks and hashes. Original paths/screenshots/databases/DOCX/logs are excluded from GitHub. Commands: `python supervise.py Normal|Hidden <case>` runs official `Test-TauriDesktop.ps1 -IncludeForemen -PreserveSyntheticProfile` with fixed budgets; minimal passes `Test-TauriEmployeeSave.ps1` instead. Authoritative function definitions/owned-process teardown reused.

## Release gates

| Gate | Status / boundary |
| --- | --- |
| Final Employee/Foreman affected-chain Normal2/Hidden2 |PASS on same immutable product package and frozen B tool commit|
| Phase A affected-chain Project Normal2/Hidden2 |Separate Draft160 evidence; not imported into this branch|
| All-module joint latest-main Normal2/Hidden2 |NOT RUN while two independent fixes remain Draft; do not splice separate branch successes|
| FullDay/Legacy collision, Rig, recommendation/chain preview, history/Restore, Help Replay in B native cases |NOT RUN; B scoped fixture has no nonempty FullDay/Legacy data, cannot claim mixed-data qualification|
| Narrator/DPI/accessibility beyond performed interaction |NOT RUN|
| Qualified offline VM install/upgrade/OS restart |BLOCKED; no bypass of expired Evaluation|
|153 R13/R14/R19 composite |NOT RUN|
|130 D10 |Untouched, no read/retry/cleanup|
| Customer UAT / production / Release |NOT RUN / unapproved; no readiness claim|

No product business rule, schema, API or runtime gate changed. No merge, Issue closure, Release, customer data access, production write or deployment. Human review required.
