# Issue71: mixed Full Day employee week, pre-code checklist

## Baseline and sources

Fetched main `3dc4b9888062c5c80482bafe93b05c8a3454291a`; public repository.
Main CI46203214902 PASS. PR146 remains Open/Draft, no review feedback, CI180
3/3 PASS; do not merge it or depend on its unmerged code. This independent143 G02
slice follows the owner's current continuation and confirmed mixed-display rule.
Issue71 remains Open (M2); its formal exports are deferred by143, not cancelled.
Branch `codex/issue-71-full-day-week`, separate worktree; root README/design work
and130 D10 preserved. No other current open employee-week PR was found.

Required sources reread and identity/mtime/SHA recorded locally this session:
AGENTS880c79b; checklistd3b9bea; plan00, architecture02, model03, acceptance05
at a34e315; delivery09/audit143 at5fc4122; decisions10 at74fb2db; previous71
checklist/evidence f7e650c. Relevant sections: current pre-export priority and
human/data gates; schema13/14/17/21 compatibility; actual workers and daily Rig;
Employee Week/working-calendar projections; current mixed-record decision.
Checkout UTCmtime is not an authoring/policy date. Exact inventory stays local.

Original local November24 UI DOCX SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`:
fresh text extraction and actual original figures L06/image58, UI16/image25,
UI17/image26 and UI18/image27 viewed. Body blocks35–38 and330–344 are XML
locators, not rendered page numbers. UI20 text350–354 also read. The L06 legacy
half-day concept does not override later confirmed mixed Full Day/AM-PM display
or143's deferred exports. Original DOCX/figures remain local.

## Design Compliance Checklist

| Requirement and authority | Actual source/code gap | Planned acceptance |
| --- | --- | --- |
| Confirmed mixed display (decisions20/99,143 G02) | EmployeeWeek currently reads only legacy list_assignments; daily saved members invisible | Explicitly assigned full-day and half-day visits visible together, typed equal ID distinct |
| L06/UI16 actual people/borrowed Crew | Existing coherent schedule_workbench includes both kinds, exact members, notes/Rig/checks | Same Home Crew does not grant membership; real borrowed Crew, stable ID/revision/notes/Rig shown |
| UI18 empty/failed/changed person | Existing keyed effects guard late results | Seven empty dates; no old person's cards/details/preview after identity change; errors not Unscheduled |
| UI17 preview and143 export deferral | Old export preview supports only legacy and falsely says Rig unconfigured globally | Mixed immutable local preview, DRAFT NOT CONFIRMED, no export/file/writer |
| Typed Locate119 | Existing week/locate read path supports record_kind+id | Employee detail opens exact daily or half-day Job Schedule card; no integer fallback |
| Daily14 vs legacy9 availability | Existing panel only reads AM/PM availability | Label it Legacy AM/PM; never infer daily capacity, leave, consent or compliance |
| Resource unknowns | Existing workbench carries Pending/Blocked checks, false gates | Display exact checks; actual Rig absence/stale kept explicit; no inferred assignment/approval |

No new business defaults. Active board excludes Cancelled as its existing contract;
history remains unchanged, not recreated here. No history deletion/conversion.
Daily availability/calendar editing, global daily search and future exports remain
separate tasks. Full-day availability must not be derived from two legacy positives.

## Implementation Plan

1. Replace employee read projection with existing authenticated
   `schedule_workbench` action `week`, same at-most-seven-date bounded coherent
   query-only SQLite source and60s native timeout. No SQL/path accepted by React,
   no API/Rust route, schema, resource validator, writer or dependency changes.
2. Add a defensive typed employee projection that validates full weekly context,
   false gates, record kinds/IDs/dates/revisions/member/check metadata and unique
   typed keys before filtering actual configured workers. Preserve source input.
3. Reuse EmployeeWeek cards/details/preview/scroll design; display Full Day or
   Legacy AM/PM, actual dated Crew, ID/revision, notes and recorded Rig/context,
   warnings. Parent navigation supplies typed Locate. Remove misleading legacy-
   only banner for this mixed view; do not change legacy editors.
4. Preserve independent legacy availability read/error, visibly label its scope.
   Keep effect cancellation and key checks for person/week/roster/reload; prevent
   stale details/preview during Loading/error and disable export preview then.
5. Add projection/contract tests for exact members, same numeric IDs, cross-year,
   malformed/incomplete/wrong-context reads, empty and unknown evidence, no source
   mutation. Add API fixture regression for real current daily+legacy staff/Rig.
6. Run locked restores, formats/types, Python/frontend/Rust/.NET regression,
   sidecar/Windows build, privacy/docs and exact-head Windows CI. Native synthetic
   tests: mixed cards/detail/Locate, employee/empty/borrowed/reload/week, preview
   disabled exports, keyboard/Escape/narrow and normal reopen. Compare coherent
   logical SQLite digest/integrity/FK and journals. No customer data/test writers.

Read/loading/empty/error/retry and late-response states are separate. Known
checks remain Blocked/Pending, overall Validation Pending/Apply=false/Publish=false.
Risks: whole-week existing bounded validator can reject oversized scope; report
read failure rather than partial personal rows. Existing roster reads are separate
observations, not a live source freshness claim. Formal Narrator/DPI and qualified
disconnected installer/upgrade/reboot require their own actual evidence.

## Execution status

Native follow-up found a concrete retained-target navigation defect: after an
employee legacy typed Locate, returning to Employee Week remounts LegacySchedule
with the old target and immediately returns to Job Schedule. Before the fix,
update the plan: clear the consumed app-level target when navigating away from
Job Schedule; keep the exact target while revealing its card. Recheck both kinds
of Locate followed by return/employee switching on the rebuilt native binary.
Also replace the inherited provisional-AM/PM footer for the mixed Employee view.
These are navigation/text fixes, not data or policy changes.

Before product edits: implementation/build/native cases NOT RUN. The new PR and
sanitized acceptance record will distinguish automation from real native/offline
and customer acceptance. No merge, Issue closure, Release or production approval.
