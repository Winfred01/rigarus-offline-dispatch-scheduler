# Typed global schedule search and revision-safe Locate — engineering evidence

Refs99/119/143; next independent G02 slice after human-merged148. Baseline
`81b763c94389d683894e192e96328f7ca72b6ee2`; branch
`codex/issue-99-typed-global-search`. Pre-code plan `70da460`, product `3d9ee09`,
native-observed master-detail wording correction `98ec7f9`. Required sources,
revisions, actual original UI40–43/L03 images and decision boundaries are in
[Design Compliance Checklist / Implementation Plan](../design/2026-11-29-typed-global-search.md).
The original November24 DOCX SHA remains
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`;
originals, raw images/logs/databases stay local, never in this public repository.

## Result and boundaries

CtrlK global search now reads both active FullDayDraft and LegacyHalfDay metadata,
with explicit Full Day/AM/PM, typed ID, revision, Project/WorkItem, Crew, site/date
and saved notes. Master record searches remain. Combined Schedule and per-kind
filters do not convert or merge records. Search does not infer actual staff/Rig,
progress, driver eligibility or dispatch authority. Cancelled visits remain in
existing history and are not active Locate targets.

The fixed authenticated GET `/schedule-search?term=...` pins one query-only
schema21/profile snapshot. Unicode casefold **literal** matching,160-character
query,200returned rows plus explicit has_more,10s SQL deadline/5s busy wait/1MiB
response. Rust binds the current canonical profile and echoed query, validates
complete shapes/typed keys/dates/slots/revisions/false flags, bounds bytes before
JSON parse and limits each HTTP read to15s. No arbitrary path/SQL, schema change,
resource algorithm or write-review token. All results Pending/Apply=false/
Publish=false, metadata at read rather than live Current.

The existing popover reuses its style/keyboard controls; one physical read with
debounced latest-query replacement ignores obsolete/closed responses. At most100
loaded matches are rendered, with an explicit refine notice when more exist;
this is not a complete result count. Master reader defaults stay unchanged;
GlobalSearch alone omits the old redundant legacy-only assignment fan-out.
Opening carries kind+ID+observed revision to coherent Workbench Locate, which
checks the fresh revision before changing its week, filters or target focus.

## Executed engineering tests

| Check / actual command | Result |
| --- | --- |
| uv sync --locked --group bundle; npm ci; locked .NET restore | PASS |
| Ruff check/format, Prettier, TypeScript/Vite; rustfmt | PASS |
| python -m unittest discover -s tests -v | PASS,816,412.860s suite/413.943s process within900s cap |
| npm test | PASS,131; final wording correction rerun131PASS,0skipped |
| cargo +1.95.0 build/test --release --locked --features tauri/custom-protocol | PASS,38Rust tests3.41s |
| dotnet format whitespace --verify-no-changes --no-restore; Release build/test | PASS,35 tests,0warnings/errors |
| Build-RigarusSidecar.ps1; packaged test_sidecar.py | PASS,20 repeated tests40.567s within180s cap |
| Test-TauriAcceptanceHarness.ps1 | PASS,existing synthetic timeout/protocol/snapshot regression; its expected TIMEOUT fixture is not a native app failure |
| Windows Release | PASS |
| Windows NSIS | PASS after normal app close and verified no holding process; final package301.18MiB |
| staged privacy / whitespace / Markdown UTF8 and local links | Execute at evidence commit, actual result recorded in PR |
| exact-head Windows CI | Pending push; PR links the final head/run, not main's result |

**1020 independent tests PASS**,17 new:816Python(+8),131frontend(+7),38Rust(+2),
35.NET. Packaged20 and focused repeats are not added again. New coverage includes
real SQLite equal IDs, Unicode/notes/literal punctuation, active versus cancelled,
limits/error/identity/no-write proofs, real Python→Rust/frontend wire mutations,
independent type filters/revision refusal and actual deferred Promise timing for
single-flight/coalescing, close/reopen, late success/error and same-query retry.

Initial restricted runs stalled before entering the route: faulthandler identified
Python asyncio socketpair accept during TestClient initialization. Only verified
owned temporary unittest processes were ended; permitted loopback reruns passed,
without changing host network/security settings. One new fixture initially lacked
its backend import path; fixed and frontend rerun passed. Initial Rust query()
method was unavailable with the locked minimal reqwest features; used the already
available URL query-pair encoder, not new dependencies/feature changes. Initial
NSIS failed because the test EXE was launched before packaging finished; close
the owned app, confirm no process holds that EXE and rerun packaging. These are
recorded failures/corrections, not unexplained PASS or relaxed assertions.

## Actual native synthetic environment

Connected Windows11 Pro25H2 x64/build26200.9974 developer test host with installed
WebView2, **not a disconnected VM**. Version0.1.0, matching built sidecar; no install,
new tag, Release or distribution. Exact locally observed artifact SHA256 values
and final-build recheck are linked from PR; native checks before the wording fix
used product3d9ee09 EXE
`eb4676bc1b6cedcf594d6d62e7763b5030670d8da56fbd7a2be0337def722835`
and sidecar
`d0257ea4bcc7618be5a9ace1b3c8a354c254654cda58860b4e57ad07d5f983f7`.
Do not equate a later artifact hash with an earlier observed binary.
Final98ec7f9 source build was reopened on the same profile and the corrected
Person detail wording checked. Final SHA256:

| Artifact | SHA256 |
| --- | --- |
| rigarus-dispatch.exe | `9cd09068078c594354814495516ab5ed500bf5a464838933c4f9c38705a7e00c` |
| Rigarus.Sidecar.exe | `d0257ea4bcc7618be5a9ace1b3c8a354c254654cda58860b4e57ad07d5f983f7` |
| Rigarus Dispatch_0.1.0_x64-setup.exe | `0fc8b9b3cd0060e35416f771c4b9b5ca0959cab872994c6eb4427168ccf094b5` |

Owned root `typed-search-evidence/native-01`, exact `data/rigarus.db`, schema21,
UUID `ef550ef5-43cb-4df1-98e6-c92160bc8bba`. Official Store fixtures and consistent
synthetic backup; only child smoke root/isolated WebView folder, no inherited
RIGARUS writer/fault flags. All production Daily/Apply/Restore/Publish gates closed.
FullDayDraft#1 and LegacyHalfDay#1 PM have distinct saved dates/Crew/notes and
actual worker1, with no invented actual Rig.

Baseline all-table logical digest
`3cf9649888facd45bf6b24ce5c91a5091884001c8a0ee477350ac922c8bbe3e4`
remained identical after both kinds' search/Locate. An intentionally separate
official DayDraftStore note edit for FullDayDraft#1 revision2→3 preserved its
stable ID/date/Crew/actual worker and appended normal history/members. Exactly
DayDraftAssignments/DayDraftChanges/DayDraftMembers/sqlite_sequence changed;
all legacy/calendar/resource/version/receipt tables unchanged. New baseline
`52488c8bc34eb2712404dae9b71ae901fea7adf3484f53c127512381645ef388`.
Subsequent stale refusal/research/Person dialog/cancel/normal exit matched this
second baseline: integrity_check=ok, FK empty, no pending and no new DraftVersion,
RestoreVersion or receipt. A first preparation script used the wrong Store method
name and stopped before any write; corrected to official read/save and verified
the original baseline again. No130 D10 file/request/database was inspected.

## Native matrix (separate from contracts)

| Case | Status | Observed scope |
| --- | --- | --- |
| Mixed search, equal integer IDs | PASS | Query retained → FullDayDraft#1 Full Day November23/Crew1/rev2 and LegacyHalfDay#1 PM November24/Crew2/rev2, separate notes |
| CtrlK/Enter Full Day Locate | PASS | November29 empty current week → November22–28, focused saved-FullDayDraft-1 card |
| CtrlK/Down/Enter Legacy Locate | PASS | Same integer1 → focused saved-LegacyHalfDay-1 card/dateNovember24, not the Full Day card |
| Source changed after search | PASS | Retain rev2 search, official note edit→rev3, clicking old result reports changed/type/ID/revision; prior Job Schedule week/filters retained |
| Re-search current revision | PASS | Reopened search shows rev3/new note; Enter locates successfully, no repeated write |
| Person search and details | PASS | Exact Synthetic Availability A#1 opens correct People details; Escape cancels. Found the old misleading staffing footer and corrected it separately |
| Final wording/binary reopen | PASS | After successful final NSIS, same profile reopens; CtrlK/Person query and detail show master data does not establish actual dated staffing/dispatch approval. Earlier mixed Locate steps retain their own initial EXE identity |
| Combined/per-kind/Person filter UI | NOT RUN | Pure filters and actual mixed results PASS; no fresh complete native selector matrix |
| Empty/limits/Unicode query UI | NOT RUN | Real SQLite/API/contract tests PASS, no full native query-boundary matrix |
| Native timeout/busy/corrupt/sidecar restart | NOT RUN | API error and strict Rust wire tests PASS, not actual native faults |
| Narrow/full keyboard/Narrator/DPI | NOT RUN | Basic actual CtrlK/arrows/Enter/Escape exercised; full accessibility and resize matrix not executed |
| Other boards/calendar/recommendation/history | NOT RUN | Full automated regressions PASS, no fresh all-feature native flow claimed |
| Offline installation/upgrade/WebView2/OS reboot | BLOCKED | No qualified legal replacement for expired Evaluation VM; host reopen/build/CI cannot substitute |
| Customer Demo/UAT/production/Release | BLOCKED | Not granted by engineering continuation; independent preview gates remain |

## Next and delivery

Human Draft PR review, exact-head CI and the outstanding native/offline/customer
gates remain explicit. After this independent search slice is reviewed, next
minimal product task is142 first-ready-start offline linear tour/Help replay,
without business writes;143 preview qualification/backup/recovery still required.
No auto merge, Issue closure, Release, real data, exports or production opening.
