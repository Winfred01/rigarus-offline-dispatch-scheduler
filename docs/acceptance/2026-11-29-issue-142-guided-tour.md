# Issue142 — guided tour engineering acceptance

## Current Issue143 follow-up

The latest candidate ec93279 has a [new T01–T10 matrix and native evidence](2026-11-29-issue-143-tour-qualification.md).
T08 is now PASS with real isolated WebView corruption and quota failure. T10
remains NOT RUN: nine read/navigation groups passed, but full legacy UIA has
Foreman-clear and Project-selector FAIL subcases, and some advanced workflows
remain unexecuted. Exact480/606/613px keyboard/focus subsets PASS after bounded
product fixes. Narrator, OS DPI and high contrast are still NOT RUN; licensed
offline VM remains BLOCKED. The PR150 results below remain historical, not
blanket passes for the new binary. No production/customer/release authorization.

## Sources, build and scope

Base main `34955a3faffdae6c5043bd7618489eafd34a85b5`, main CI46233462898
three jobs successful; PR145–149 human-merged. Design commit `d04a303`, initial
product `da29996`, strict malformed-marker refinement `6040dd4`. See the
[fresh source/figure map, decisions and state diagram](../design/2026-11-29-issue-142-guided-tour.md).
Only142/143, no business schema/API/writer/permission changes. Original design,
all DBs, screenshots/UIA trees, raw build/test/process logs and recovery artifacts
remain local. Synthetic-only evidence root nickname `guided-tour-evidence`.
No130 D10 access, new request or retry. No merge, Issue closure or Release.

Current Windows11 Pro25H2 x64, kernel10.0.26200.9974; WebView2 installed
158.0.4370.45 (older installed versions also present), network connected. Real
Tauri Release + matching packaged Python sidecar, app0.1.0; developer tools exist
on this host. This is **not** a no-development-tools machine or offline VM.
The existing Evaluation VM is expired: qualified install/offline WebView2/upgrade/
OS reboot remain BLOCKED; no license/security/network configuration changed.

## Behavior delivered

The tour starts only after fixed authenticated `/health` returns exact ready.
Startup is reused/bounded60s; health read15s and1024bytes. Service failure offers
Retry without a modal or feature-success claim. Existing modals defer the tour.
Each real module introduction has What/How/safety, step/total, Previous/Next,
Skip/Finish, close/Escape. One rapid double-click cannot advance multiple steps.
Help closes before restarting1, and exit returns connected focus/Help. Known
View-section destinations leave the guide and navigate only. No project/sample/
employee/JSON is automatically created or loaded; recovery has no write action.

LocalStorage contains only format1/content_version/exit status at the existing
application origin, per Windows user/WebView store, **not per business database**.
Missing/corrupt values prompt once per process after readiness. Any valid content
revision's dismissal stays dismissed; upgrades do not force replay. Skip, Finish,
Close, Escape and View-section persist exit. Read/write exceptions are nonfatal;
write failure warns it may return next launch. Only this key is touched.

## Historical PR150 native T01–T10 matrix

PASS is the actual stated scope below. A partial composite remains NOT RUN.

| Case | Status | Actual evidence and remaining boundary |
| --- | --- | --- |
| T01 new first-use state | PASS | Fresh synthetic WebView opens main/ready then Step1; no login/sample creation. This is fresh app storage, **not installer acceptance** |
| T02 complete and reopen | PASS | Viewed all9 on populated profile; Enter on Finish, Alt+F4, same EXE/profile/WebView reopen shows workbench without tour |
| T03 step3 Skip | PASS | Help replay1 →2→3 → Skip; normal close/reopen does not prompt; Help still available |
| T04 Close / Escape | PASS | X and Escape exit cleanly, no obscuring modal; X then reopen retains dismissal. Native Escape exit observed; its same marker persistence also covered automatically |
| T05 Help Replay | PASS | Repeated Help → Restart returns1 with exactly one modal; Space after exit opens Help, proving focus return; Tab+Enter invokes Restart |
| T06 empty database | PASS | Separate schema21 profile with0 Projects/WorkItems/Crews/Employees/Rigs completes all9; no business records added |
| T07 service failure/recovery | PASS | Isolated EXE copy initially lacks sidecar resources: no Welcome, visible readiness Retry; copy matching sidecar only into this disposable runtime, Retry → actual ready → Step1. Not a timeout/process-crash test |
| T08 corrupt/unwritable preferences | NOT RUN | Automated malformed/oversize/unknown-format/array-status/read-error/write-quota cases PASS; real WebView corruption/quota injection not performed |
| T09 no business writes | PASS | Three exact synthetic identities; coherent all-table digest unchanged, integrity ok, FK empty, no pending; no source edits needed |
| T10 all existing page workflows | NOT RUN | Native Job Schedule/Crew Board/Help and safe View Project Management navigation observed after tour; entire employee/search/recommendation/chain/calendar/availability/settings native composite not repeated. Full automated regression PASS |

Initial full native runs used `da29996`. The only subsequent product delta adds
`typeof status === string`, with unchanged Dialog/content/navigation/readiness;
its failing-then-passing malformed marker case and repeated full frontend suite
are separate evidence, never described as native WebView corruption testing.

### Keyboard, layout and design comparison

Actual Tab moves from heading to a section link; Shift+Tab reaches Close.
Reverse traversal reaches Finish, Enter completes. Tab+Enter restarts from Help;
Space after Skip opens returned Help; Escape closes. Native Dialog keeps underlying
business controls inert. UIA reports its focused root for some controls, so visible
focus rings and resulting actual actions were checked rather than trusting that
single UIA property. Initial native Next double-click reached2, not3. Previous
returned3→2 and Next2→3. Compact shell/Dialog matches original L01/L06/UI47;
the new nine-step content is the owner's additive requirement, not an original
figure. All limits are stated; no enabled export/Restore/Apply action is invented.

Configured480px client (482×992 captured outer window) PASS: wrapped title/copy,
multi-link Step3, X, Skip/Previous/Next reachable. Final refined artifact completed
all9 again in606×992 outer window, then Finish and same-store reopen without
forced guide. Exact613px was NOT RUN: requested sizing produced606px, which is
the actual measured evidence, not a substituted613 claim. Narrator speech,
125/150/200% OS DPI, high contrast and real reduced-motion setting are NOT RUN;
ARIA/live progress/labels and forced-colors/reduced-motion CSS are implemented,
not claimed as screen-reader or OS-setting acceptance.

## Logical SQLite evidence

No intentional Store edits during these UI tests. Schema21 stayed21, all tables
included (Projects, WorkItems, people/Crews/Rigs, daily and legacy calendars/
availability/Drafts/membership/Rig evidence, immutable history/versions/receipts).

| Synthetic profile | Before = after canonical digest | Integrity / FK / pending |
| --- | --- | --- |
| native-01 | `4dd249e5ac898a295bbf3361ec645822c5462728b64492f260f264412ad5c19a` | ok /0/0 |
| empty-01 | `0983c56e05f143d65249c402d6b8f3a186c06503c956cd527f022cca11df95fa` | ok /0/0 |
| unready-01 | `73462d25df71b1e65ee4353caf211c94cf7955aa2dd43c74450d888ca0cb8d75` | ok /0/0 |

FullDayDraft1 and LegacyHalfDay1/notes/actual staff/history in native-01 remain
independent and unchanged; zero new versions/Restore receipts. Empty profile's
pre-existing initializer DemoProjects row is in the before digest; the tour did
not create it. No raw WAL/file-size comparison was used as business proof.

## Automated verification and reproducible commands

Locked `uv sync --locked --group bundle`, `npm ci --no-audit --no-fund`,
`dotnet restore Rigarus.sln --locked-mode` and Cargo `--locked` builds: PASS.

| Layer / command | Result |
| --- | --- |
| Python `python -m unittest discover -s tests -v` (900s bound) |816 PASS,387.025s |
| Frontend `npm test` |144 PASS, including13 new tour tests; repeated144 PASS after marker refinement |
| Rust `cargo +1.95.0 test --release --locked --features tauri/custom-protocol --manifest-path src-tauri/Cargo.toml` |39 PASS, including1 new strict readiness contract |
| Legacy .NET Release build/tests, no-restore |35 PASS;0 build warnings/errors |
| Packaged sidecar `RIGARUS_SIDECAR_TEST_EXE=… python -m unittest discover -s tests -p test_sidecar.py -v` |20 PASS repeated,36.814s |
| `ruff check`, `ruff format --check` | PASS,158 files |
| `npm run format`, `npm run build`, `cargo fmt --check`, .NET whitespace verify | PASS |
| Windows Release + `npm run tauri -- build -- --locked` | PASS initial candidate; final artifact details below |
| Windows PowerShell `scripts/Test-TauriAcceptanceHarness.ps1` | PASS; PS7 attempt encountered existing CommandNotFound environment mismatch, then rerun in CI's PS5 shell |

**1,034 independent automated tests =816+144+39+35,14 new.** Packaged20 are
repeats, not additional independent tests. Malformed array marker reproduced
12/13 before tightening,13/13 after. Initial build helper under PS5 treated
PyInstaller's normal stderr as an error; corrected the local execution shell to
PS7, no repository build/CI assertion change or product workaround.

Staged privacy and Markdown UTF8/local links PASS:7 changed Markdown files,
172 local links. No raw logs/images/DBs committed. Windows CI is reported against
the exact PR head in its checks and delivery comments; local PASS is not remote CI.

### Final artifacts and final native refinement

Final `6040dd4` Windows Release/NSIS rebuild PASS. Application and installer both
0.1.0 (engineering candidate, no new version/tag/Release). Final readiness/empty
all9/Finish/reopen and no-write checks PASS with these exact hashes:

| Artifact | SHA256 |
| --- | --- |
| rigarus-dispatch.exe | `b3c5a0256d16505ad2a741fe5c90b84dacef78ee84ef6523aa5cecdce40587b7` |
| matching Rigarus.Sidecar.exe | `c534493bec7ed906c14c6c056d81c941aeb856ae6e338c84841455ce5717354a` |
| Rigarus Dispatch_0.1.0_x64-setup.exe | `db486bdfa26c2a8eda54ba6824865742f2ff25d1b38e26ea47b258cc1263bb09` |

Earlier full native Skip/Close/Help/failure checks used initial `da29996`:
EXE `b114d7ff8f0adbc7d126ab0212e0446e132fa623c1498fa465bd5495cac0aba7`,
same sidecar; earlier installer
`643b88321af7b5514ca840b50ec94ab222790be3e793cba39f4d146c8e81b421`.
Do not conflate the two artifacts. Only status-type rejection changed; final
frontend144 repeats and final native nine-step/reopen were actually rerun.
There was no platform approval rejection or major-operation request this slice;
all native actions were isolated tour/navigation/preferences under existing scope.

## Remaining release boundaries

Tour engineering evidence is not customer signoff or Release Ready. Complete
candidate-specific native composites/accessibility and qualified disconnected
install/upgrade/reboot, operator whole-database backup/recovery and approved safe
synthetic distribution. Keep production Daily/Apply/Restore/Publish closed.
Next independent minimum: #34/#143 consistent local backup/recovery qualification
and explicit operator instructions, then candidate-wide Windows/release gate
review. Formal PDF/Excel follows the first limited customer review/feedback.
