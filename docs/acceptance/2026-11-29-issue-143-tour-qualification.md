# Issue143 — first-run tour native qualification

## Candidate and source traceability

Base `c70a929b3d604708d46e4732e5b9327412143ec0`; fetched origin/main,
public repository, owner-merged PR150, main CI46238399906 successful. Issues142
and143 remain Open. Original root edits retained in a separate worktree.
Design-first commit `2be3455`; tool/notice `bcb4f85`, modal loop `3916f2c`,
final product `ec93279`. No business/API/schema changes or new authorization.
See [the fresh checklist and implementation plan](../design/2026-11-29-issue-143-tour-qualification.md).

Freshly checked sources at base: AGENTS880c79b, checklist d3b9bea,
plan00 a34e315, playbook09 5fc4122, architecture02 35623b4, data-model03 b20bd30,
acceptance05/decisions10 e2ce6c5, previous142 design6040dd4/acceptance e2ce6c5.
Existence, Git revision, SHA256 and checkout mtime captured locally (mtime is
not business authority). Required source and applicable sections actually read.
Original local `Rigarus_UI_Design_Updated_2026-11-24.docx` SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`:
freshly viewed images53/58/52 and L01/L06/UI47 text (XML11–13/36–38/487–489).
Original figures explain navigation/week/Help/focus; the nine-step tour is the
owner's additive requirement. Original file and all raw evidence stay local.

## Environment and exact artifacts

Windows11 Pro25H2 x64,10.0.26200.9974, network connected, installed WebView2
158.0.4370.45 (older versions coexist). Developer tools present. App and NSIS
0.1.0 engineering build, not a release/tag or no-development-tools acceptance.
Final product tree ec93279 built with locked dependencies and matching sidecar.

| Artifact | SHA256 |
| --- | --- |
| rigarus-dispatch.exe | `0377fcc788da8936a6a7988fea91c0a888ae963b53ae41037aff3901ee6ccf83` |
| Rigarus.Sidecar.exe | `91596048f12608ac4084b4e5028cf97f3071111ff820fa178231c787ac73fb3f` |
| Rigarus Dispatch_0.1.0_x64-setup.exe | `c041b261fa9b0a9a5da5dd39584715e9fe64b8657e81aafd65b8f2e6f134bfbd` |

Reported running runtime from owned CDP Browser.getVersion: Edg/158.0.4370.45. No installer executed on this host. The Evaluation VM is expired; licensed
replacement unavailable. Disconnected install/upgrade/WebView2 supplement/OS
reboot remain BLOCKED. No license, firewall, security, global DPI or OS preference
changes. Production Daily/Apply/Restore/Publish remain closed. No130 D10 access.

## Reproduced findings and minimal corrections

1. Official regression could invoke inert background navigation before handling
   Welcome, then timeout on DEMO-001. Add a shared bounded controller with explicit
   FirstRun and Regression modes. Fresh profiles must actually show Step1; never
   suppress the production tour. Regression observes/Skips once and verifies no
   residual modal plus Job Schedule. Reopen must retain dismissal or fail.
2. Windows PowerShell5 decoded the existing UTF8/no-BOM weekly label incorrectly.
   Exact-label AST test failed before and passed after preserving UTF8 BOM.
   Do not relax the Sunday–Saturday name or change product labels.
3. Project choice had the exact desired value but remained Expanded after Enter,
   with focus on the owned HWND. Only after fresh exact-value matching, use its
   supported UIA Collapse pattern. Same total deadline and final value/Collapsed
   assertion. Persistent no-effect/wrong value/unknown failures still fail.
4. Real native Storage quota failure warned but at480px a sticky toolbar obscured
   its z-index3 notice. Raise above sticky controls, constrain away from rail and
   add Dismiss tour notice. Native hit-testing proves the notice is now in front.
5. Actual focused WebView Tab from Next escaped to body. Opt-in Dialog containment
   is enabled only for GuidedTour; interior native ordering remains untouched.
   First-use Escape also selected connected but unfocusable body. Restore a
   visible enabled prior tabbable control, otherwise the real Help button.

Local CDP helper refinements are not product findings: DOM return values exceeded
CDP serialization depth; use Boolean probes. Disabled select placeholders require
correct indexing, Locate closes its tool panel, review details start expanded,
and comparison is a labelled region rather than a table. A resize also requires
retaining the owned HWND for normal close instead of selecting a Tao event helper.
Early helper failures are retained; do not call them product failures or PASSES.

## Evidence layers and reproducible procedures

All roots are task-created, schema21, identity checked against a synthetic
manifest, with SQLite exactly at `<root>/data/rigarus.db`. Child-only smoke root
and WebView directory; inherited RIGARUS/WEBVIEW2 overrides removed, no writer
flags. No preference fault or direct storage edit targeted a real Windows-user profile. The pre-fix baseline launch used the old inherited WebView defaults; all subsequent launches explicitly isolate the WebView folder. No test fixture added to the
product. Official UIA process/HWND checks and sidecar cleanup remain strict.

- **UIA FirstRun:** run the command documented in05 with TourMode FirstRun,
  GUI30s/exit30s, preserved synthetic profile. Observe Step1, Next8, Finish,
  coherent business digest equality, normal close/reopen, no tour, clean sidecar.
- **UIA Regression:** default Regression with IncludeProjects/Crews/Foremen/
  Availability/EmployeeWeek/WorkingCalendars, GUI30s/exit30s. It intentionally
  creates/edits synthetic legacy fixtures and verifies SQL/reopen/history;
  this mutating suite is separate from read-only digest proofs.
- **T08 WebView:** task-local loopback CDP port from the owned WebView directory,
  exact app origin and spawned executable/identity. Actual renderer input and
  real Storage, not a browser mock or standalone website. Write only the tour
  key with each invalid value, reload the real WebView renderer, assert Step1 and successful
  Skip writes format1. This is not per-corruption process restart. Official UIA independently proves process reopen. Missing case also exercises Step3 Skip. Only an owned
  synthetic filler key is used for quota: bounded binary search causes genuine
  QuotaExceededError, then UI Skip must exit, show readable warning, preserve
  absent marker and unrelated appearance preference. Dismiss and Help still work.
- **T10 renderer walkthrough:** real Tauri + packaged sidecar, explicit synthetic
  A/B/C fixture, nine steps/Finish, actual clicks/key input. Date field preparation
  for single recommendation uses scripted DOM input events, recorded separately
  from UIA/manual interaction. No frontend mock, direct business API writes or
  SQLite writes. Synthetic dependency/lock JSON is review input, not saved policy.
- **Keyboard:** native visible HWND resize with measured client480/606/613×760,
  DPR1; actual renderer Tab/ShiftTab/Enter/Space/Escape, focus observations,
  Help replay and screenshots. This is renderer keyboard automation, not manual
  Narrator evidence. Forced-colors/reduced-motion are labelled WebView media
  emulation only, never OS settings or speech.

Task-local evidence nickname `.local/tour-native-evidence` contains raw console,
UIA JSONL, source inventories, screenshots, profiles and manifests. Nothing raw
is uploaded. Final case nicknames and outcomes below are updated only from
executed assertions. No platform approval rejection or major operation request;
normal sandbox escalations were allowed, no user approval loop or bypass.

## Current T01–T10 matrix

Partial composites remain NOT RUN. Prior142 results below are not inherited.

| Case | Status | This candidate's actual evidence / remaining scope |
| --- | --- | --- |
| T01 fresh app store | PASS | Official fresh FirstRun reaches ready then Step1; not installation acceptance |
| T02 Finish/reopen | PASS | All9, Finish, normal process exit, same-store reopen without tour, clean sidecar |
| T03 Step3 Skip/reopen | NOT RUN | Step3 Skip and persisted marker PASS; renderer reload and later Skip dismissal process reopen observed, exact Step3→process-reopen composite not separately completed |
| T04 Close/Escape | NOT RUN | Escape/focus return at three widths PASS; Close button activated with Enter PASS; all steps/mouse exit variants not fully repeated |
| T05 Help Replay | PASS | Repeated actual Help → Restart → Step1, Escape restores open-help |
| T06 empty data | PASS | Fresh schema21 FirstRun all9; zero business records added |
| T07 service abnormal | NOT RUN | Official regression checks database startup error; separate sidecar-unavailable/recovery tour composite not repeated |
| T08 WebView preferences | PASS | Actual fresh WebView,7 corrupt values with renderer reload, genuine quota failure, safe Skip/notice/dismiss/Help; not simulated Storage and not every-corruption process restart |
| T09 no business writes | PASS | Five final candidate synthetic identities,43-table coherent digests unchanged, integrity ok, FK empty, no pending or version/receipt increments; UIA FirstRun also compares digest across Finish/reopen |
| T10 all module workflows | NOT RUN | Nine module read/navigation groups PASS, including both sorts/impact/chain Current and typed mixed-ID Locate. Full legacy UIA has two FAIL subcases below; actual Stale source edit, saved-Rig allocation/history and empty/error variants not fully repeated |

Narrator speech,125/150/200% OS DPI, actual OS high contrast/reduced-motion and
large-font/long-text composites: NOT RUN. Only actual measured widths and stated
keyboard/media subsets can be PASS. Missing qualified offline VM: BLOCKED.


### Final native groups and retained failures

| Evidence nickname | Actual result |
| --- | --- |
| first-run-qualified | PASS, all9/Finish/process reopen,7.135s, coherent SQLite snapshots and both sidecar exits0 |
| storage-webview-qualified | PASS, fresh missing marker, Step3 Skip,7 damaged values, real renderer reload, Help replay and keyboard Close |
| quota-release-final | PASS, bounded real quota at5,242,760 filler characters; marker remains absent, appearance unchanged; readable notice/Dismiss/Help; normal exit |
| keyboard-release | PASS stated keyboard cases at exact480/606/613 client pixels (outer496/622/629×799); visible owned HWND, DPR1; two media-emulation cases separate |
| modules-release-final | PASS9 read-only groups below,36.37s; real final EXE/sidecar |
| regression-qualified | FAIL: legacy Foreman clear sequence waits Save Foreman enabled30s, total46.332s. Tour Skip/handoff and prior appointments/history checks passed. Root cause not proved; no product Foreman change made |
| calendar-qualified | FAIL: separate legacy Project calendar selector on reopen times out waiting text acknowledgment30s, total96.336s. Earlier calendar/employee workflow passed; do not call this complete regression PASS |
| storage-release-final | Local CDP reopen readiness FAIL after missing/syntax cases; no debug target within60s, not a demonstrated app startup/storage failure. Replaced corruption evidence with explicitly labelled real renderer reload; failure retained |

The same full legacy suite passed on earlier bcb4f85 artifact (75.657s), but that
is not a final ec93279 native PASS. The two final UIA failures must be investigated
without increasing limits, replaying saves, disabling tour or removing assertions.
All failed scenes retained. Final read-only verification and host process inventory
found no owned Tauri/sidecar remaining. No protected recovery actions executed.

| modules-release-final group | Scope actually exercised |
| --- | --- |
| Projects | Search SYN-CHAIN-1, details/WorkItems; no CRUD |
| People/Crews/Foreman | Saved employees and Crew/Foreman section accessible; no appointment writes |
| Rigs | Inventory and saved synthetic Rig details visible; default Rig is not actual dated Rig evidence |
| Working calendars | Full Day Crew/Project/date, Reload, Legacy editor and back; no save |
| Availability | Select two people, known negative/available/missing daily state, Legacy AM/PM, Reload; no save |
| Schedule | Job Schedule/Crew Board/Employee Week; FullDayDraft1 and LegacyHalfDay1 separately Locate/open details; notes/explicit people and AM/PM retained |
| Global Search | Saved synthetic result list returned; all result→Locate/return variants not fully repeated |
| Recommendation/impact/chain | Explicit8days, bounded source dates, selected Crew, native Preview, both orderings, Preview Impact; matching synthetic JSON chain, three Before/After rows, Refresh Current, input invalidation, reorder/recompute, safe return/Cancel |
| History/Help/Settings/Reports | Recovery read-only/closed production gate, Help replay entry, Appearance cancel and disabled formal export; no nonempty historical Restore writes |

Final five read-only roots: storage-webview-qualified, quota-release-final,
modules-release-final, keyboard-release and failed storage-release-final all have
unchanged coherent logical digest, integrity_check=ok, empty foreign_key_check,
no pending. Populated module root:4 Projects/4 WorkItems/2 Crews/2 Employees/1 Rig,
9 FullDayDraft/2 LegacyHalfDay;0 DraftVersions/RestoreVersions/RestoreReceipts,
all unchanged. Other roots are fresh empty business data. No intentional Store
edits were needed. UIA fixture mutations are separately accounted by its existing
SQL/history/reopen assertions; they are not part of read-only equality claims.

## Engineering checks

Locked npm/uv/.NET restore, full Python816, frontend148, Rust39, legacy.NET35:
**1,038 independent framework tests,4 new**. Packaged sidecar20 repeat validations
are not additional independent tests. PowerShell adds10 bounded tour controller
cases,1 exact PS5 label decoding and1 Enter-no-effect Project case; existing
hard-failure/no-commit/shared-deadline tests retained. Report these12 tool cases
separately instead of inflating the framework count. UIA/acceptance harness PASS.

Ruff check/format158 files, Prettier, TypeScript, rustfmt, .NET whitespace,
Windows Release/NSIS PASS. Initial sandbox frontend spawned Python timed out at
unchanged45s; native-permitted rerun all148 PASS. No assertions loosened. Initial
local helper callback scoping/serialization/selector/close issues were corrected
and rerun, not hidden. Windows CI must be checked at the final PR head; local
builds and tests do not prove remote CI or offline installation.

## Remaining preview gates

No customer Demo/UAT/production/Release approval. Complete outstanding native
T04/T07/T10 and accessibility subcases, qualified offline install/upgrade/reboot,
#34 whole-database backup/recovery and candidate-wide release review. Next
independent task is #34; this PR does not implement it. Keep formal exports after
first limited feature feedback, no chain Apply or production gate changes.
