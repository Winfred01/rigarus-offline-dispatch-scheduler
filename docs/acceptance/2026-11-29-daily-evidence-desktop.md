# Full Day working calendars and employee availability — engineering evidence

Refs #26/#77/#101/#143. Read-only desktop compatibility, not a new daily editor.
Baseline `28611ccafd37380db2f6c0a50a6705c62d668eb1`; isolated branch
`codex/issue-101-daily-evidence-desktop`. Pre-code Design-First commit `5951399`;
product `aebdd6b`, native-observed label fixes `9584a77`, final selected-mode style
`2ab1eb8`. Required sources, current revisions, original DOCX SHA and actually
viewed L06/L15/L17/L18 figures are recorded in the
[design/compliance plan](../design/2026-11-29-daily-evidence-desktop.md).

## Product and safety boundary

Schedule → Working calendars and People → Availability now default to Full Day
Daily Evidence. Choose Crew/Project or Employee, navigate a local Sunday–Saturday
week, search the owner, jump to a date, reload, and inspect a day's source, note,
daily event revision and AM/PM event revisions. The second mode retains Legacy
edit/history controls; its paired Full day means **Legacy AM + PM**. No new daily
Save, Apply, Publish, dependency or qualification policy is introduced.

Fixed authenticated read projection uses the existing conservative resolver and
one query-only snapshot. Rust binds profile UUID/scope/id/range, validates dense
dates and complete provenance/false gates; maximum7days and128KiB before JSON
parse,15s per HTTP read,10s SQL progress deadline and5s SQLite busy wait. No path,
SQL, write-review token or writer is exposed. React ignores superseded/unmounted
responses, clears selection-specific state, disables concurrent Reload and rereads
on focus return. Current means an existing review receipt at load, never dispatch
approval. Schema21 and all production write gates are unchanged.

## Actual Windows conditions and binary correspondence

Windows11 Pro25H2 x64, build26200.9974, connected development test host. Installed
WebView2 directories include158.0.4370.45. This is **not an offline VM** and no host
component, policy, permission, network or license setting was changed. NSIS built
successfully; its installation was not executed here. Version0.1.0, no new tag or
Release. Final native tree `2ab1eb8`:

| Artifact | SHA-256 |
| --- | --- |
| Release rigarus-dispatch.exe | `744793017ea34d9be8703a6acaaf7eca2f199153c69c9fa0fd7b603e3982faac` |
| Matching Rigarus.Sidecar.exe | `90c387cad6c78aee96036525c6a86452c1b2b407552aa3c9343a294e711963f5` |
| Rigarus Dispatch_0.1.0_x64-setup.exe | `1bb977a1d05795255fef33331a4c9cc27206d625942e071d6497acc3a9b65b17` |

Initial normal-flow native checks used `aebdd6b` EXE
`742ed2d5891e79fa1207e2140f04843cb1d74b763006db0658dc9370f63591d1`
with the same sidecar. They found misleading outer Legacy wording and an unstyled
mode strip; the final binary corrected both and was rechecked, including source
change/Busy/reload/details/Escape/Tab, mixed boards and reopen. No claim that every
initial step was repeated after these presentation-only fixes.

## Isolated synthetic data and invariance

Owned smoke root `daily-evidence-desktop-evidence/native-01`, exact DB
`data/rigarus.db`, UUID `7a2f6787-a669-4929-9544-dc748c8a54a1`, schema21. Only child
process smoke root and isolated WebView storage were set; inherited RIGARUS flags
were removed. Daily/editor/Apply/Restore/fault writer flags were absent. Fixtures
use official Stores and a coherent synthetic backup, never customer data.

Baseline full logical digest:
`22e75604e54910e6635ead3db7a8595cb89bd952b5ab658eefff2533e643e9fa`.
Initial daily/legacy/owner/detail/cancel and normal exit/reopen left it unchanged.
An explicitly intentional official WorkingCalendarStore edit changed only Crew1
November23 PM Working → NotWorking, source revision6→7. Changed tables were
WorkingCalendarCells, WorkingCalendarChanges and sqlite_sequence. No daily history,
Draft, personnel, Rig, version or receipt was changed by this fixture operation.
Post-edit digest:
`b8d8ea006ff07139d8157a610aeb3100bb43e5fb93b01ca9e907112c87467f97`.
Subsequent final native reads/Busy/reload/boards/reopen matched that second baseline.
integrity_check=ok, foreign_key_check empty, no pending journal; no new DraftVersion,
RestoreVersion or Receipt. The fixture has FullDayDraft#1 and LegacyHalfDay#1 with
explicit worker1 and separate retained notes; no actual Rig allocation is invented.

Busy injection was a bounded separate synthetic connection: temporarily WAL→DELETE,
BEGIN EXCLUSIVE for45s, **no business DML**, then rollback and restore WAL in finally.
Native read showed Source Error and Evidence unavailable, never positive/empty
capacity. Lock-release marker confirmed WAL restored and identical post-edit digest;
native Reload then recovered the Stale/negative source result. This is an explicit
exclusive-lock fault fixture, not evidence that normal WAL activity is corruption.

Raw screenshots, source inventories, process identities, snapshots, logs and hashes
remain in that local evidence root. Only this sanitized record is committed. #130
D10 requests/pending/receipts were not inspected, retried or altered.

## Native matrix (distinct from automated contracts)

| Case | Status | Actual evidence / remaining subcases |
| --- | --- | --- |
| A Crew explicit Full Day | PASS | November23 Working/Current at load, daily change7/revision4 and separate Legacy change8/revision6; missing weekend remains Unknown |
| A Project independent | PASS | Switch scope using native keyboard selection: Project1 November23 NotWorking/Current while Crew was Working; no inferred WorkItem override |
| B only Legacy positives | PASS | Employee2 two Available halves, no daily event/revision0 → Unknown/Needs Review; no automatic conversion |
| B mixed daily/missing | PASS | Employee1 November24 both Available halves but no daily assertion → Unknown/Needs Review |
| C explicit negative | PASS | Employee1 November25 Unavailable/Current despite two old Available halves; all history retained |
| D source revision | PASS | Official separate edit above, final UI Reload resolves November23 NotWorking/Stale while detail still shows recorded Working; no renewed Current |
| E Employee A→B→A | PASS | Native keyboard selections, B has no daily evidence and no A state; return restores A's own evidence |
| E Project/Crew and inactive | PASS | Independent scope selection; inactive Employee3 retained Unavailable/history and long name, not deleted |
| E forced delayed switching / rapid Crew race | NOT RUN | Normal sequential switching covered; context guards tested and effect cleanup present in code, but forced UI timing itself was not exercised |
| Legacy access and cancel | PASS | Both legacy modes, existing calendar controls/history and Availability Record dialog; Escape without save; enums/old writer unchanged |
| Final source-mode presentation | PASS | Existing selected view style and no misleading whole-page Legacy banner in final EXE |
| F native SQLite Busy/recovery | PASS | Explicit bounded exclusive-lock fixture, Source Error/unavailable, lock release/WAL restore/no DML, successful Reload |
| F normal close/reopen | PASS | Owned process normal Alt+F4 and restart, same identity/digest and closed writer flags; not OS reboot evidence |
| F invalid date/leap/year | PASS | Final native480px view: invalid2028-02-30 shows alert and disables Go;2028-02-29 loads Feb27–Mar4 with missing evidence Unknown;2027-01-01 loads Dec27–Jan2 |
| F empty database | NOT RUN | Real SQLite/API empty-evidence contracts PASS; native empty database not executed |
| F timeout/corrupt/truncated/sidecar restart | NOT RUN | Strict Rust/Python contracts PASS; no native HTTP timeout, corrupt response or sidecar termination executed |
| F keyboard/accessibility | NOT RUN | Real combo keyboard, Escape detail/cancel and Tab to next date verified; UIA names/date/source present. Exhaustive Tab/Shift+Tab/Space and actual Narrator speech not executed |
| F narrow calendar/detail | PASS | Final EXE approximately480px client/482px outer width, same992px height: source modes and navigation wrap, page/table scrolling, detail close/back visible; Escape returns focus to the date button. Initial border drag did not resize; actual check used the app window Size menu |
| F DPI | NOT RUN | No125–200% scaling or Narrator claim; long inactive name separately checked at1442×992 |
| Job Schedule/Crew Board/Employee Week | PASS | Actual native mixed FullDayDraft#1 and LegacyHalfDay#1, explicit worker and separate notes retained; Employee Week shows no invented actual Rig |
| Typed Locate/Auto-Recommend/BeforeAfter/history | NOT RUN | Full automated regressions PASS; no fresh end-to-end native path executed in this slice |
| Daily production gate | PASS | Native launched without writer switches; readonly controls only; existing API write-denial and sidecar tests PASS |
| Offline install/upgrade/WebView2/OS reboot | BLOCKED | Existing expired Evaluation VM has no qualified legal replacement; host/CI/build do not substitute |
| Customer Demo/UAT/production/Release | BLOCKED | No approval and remaining preview gates; engineering success is not customer signoff |

Compound F/E fault/accessibility coverage remains incomplete; the individual PASS
rows do not imply the entire requested fault matrix passed. No unresolved failing
executed business/read-contract case; the presentation defects were fixed above.

## Actual regression commands and results

| Command / check | Result |
| --- | --- |
| uv sync --locked --group bundle; npm ci; cargo +1.95.0 fetch --locked; dotnet restore Rigarus.sln --locked-mode | PASS |
| uv run --locked ruff check; ruff format --check | PASS,155Python files |
| uv run --locked python -m unittest discover -s tests -v | PASS,808;368.612s suite/369.701s process within900s cap |
| npm run format; npm test; npm run build | PASS,124frontend tests; final labels/style rerun124PASS, TypeScript/Vite build |
| cargo +1.95.0 fmt --check; build/test --release --locked --features tauri/custom-protocol | PASS,36Rust tests |
| dotnet format whitespace --verify-no-changes --no-restore; build/test -c Release --no-restore | PASS,35 historical tests,0warnings/errors |
| scripts/Build-RigarusSidecar.ps1; packaged test_sidecar.py | PASS,19 repeated subset tests44.861s |
| npm run tauri -- build -- --locked | PASS,Windows Release/NSIS with matching sidecar |
| scripts/Test-TauriAcceptanceHarness.ps1 | PASS,synthetic harness regression; expected one-second timeout fixture is not a real product timeout |
| staged Test-RepositoryPrivacy.ps1; git diff --check; changed Markdown UTF8/fences/local links | Run at evidence commit; final output/CI linked from PR |

**1003 independent automated tests PASS**:808Python+124frontend+36Rust+35.NET,
**16 new** versus987 baseline (8Python including packaged case,5frontend,3Rust).
Packaged19 are repeated validation, not added to1003. Subsequent targeted repeats
are also excluded. These do not replace the native NOT RUN rows above. Exact-head
Windows CI and review status are recorded in the Draft PR after push.

## Remaining preview gates and next slice

Human review, native fault/keyboard/Narrator/narrow cases, qualified offline
install/upgrade/reboot, backup/recovery and customer approval remain separate.
Next independent slice: typed global search/Locate for FullDayDraft and
LegacyHalfDay, then #142 guided tour. No exports, new half-day editor, migrations,
production writer, merge, Issue closure or Release in this slice.
