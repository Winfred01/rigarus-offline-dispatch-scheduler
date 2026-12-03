# Issue168 — desktop UI parity: design compliance and implementation plan

## Baseline and authority

Owner request December2,2026: implement168 first;169 begins only after stage-one
acceptance. No installer/Portable ZIP release before both stages are accepted.
The supplied documents are requirements/reference evidence, not independent
authorization to execute historical release, reset or production procedures.
Latest fetched default branch: `b0679788d26756be5c2f277f37fb92b06ba955b6`
(human merge166). Fresh dedicated checkout, initially empty; no unrelated changes.
Branch `codex/168-desktop-ui-parity`; no existing open PR found at inspection.

Read current sections of00-PROJECT-PLAN,09-DELIVERY-PLAYBOOK,02-ARCHITECTURE,
03-DATA-MODEL,05-DEMO-ACCEPTANCE,10-CLIENT-DECISIONS,AGENTS and
DEV-DESIGN-CHECKLIST. Also inspected December1 acceptance35/143 and current
React, Rust bridge, schedule-workbench API and existing tests. Historical
acceptance is provenance only, never a new native/offline PASS.

External reference: owner-supplied December2 Employee Skills Fixed DOCX,
SHA256 `1470b18ddc88b7b392953cd38be5c44441e40a8ce4531badf477b783058efa4c`.
Read November24 L01–L25 explanations and December2 addendum A–F; extracted and
visually inspected original embedded L01–L25 images (relationships62–86).
These are HTML concept screenshots, not native desktop evidence. Figure IDs
are verified; Word pagination is not. Original source, extracted text/images,
machine locations and modification metadata stay in ignored local evidence.
The older UI01–47 do not override these figures or the owner's Full Day decision.
Supplied plan/playbook v2.2 November28 current sections were also read; current
repository documents contain later merged implementation and acceptance limits.

## Design Compliance Checklist

Tracked source revisions inspected:00/09/05/10 at73f5813,02 atc98e6df,
03 atb20bd30,AGENTS at880c79b,checklist atd3b9bea. Checkout modification times
were December2 10:14:11 UTC (not authority dates). External DOCX modification
time December2 10:07:23 UTC; its verified hash above is authoritative identity.

- Confirmed: six modules; bottom Settings/Help; real SQLite/API, synthetic test
  data, loading/error/empty distinctions and no simulated save/publication.
- Confirmed: #99 Full Day for new scheduling; retain typed LegacyHalfDay IDs,
  slots, notes, workers, revisions/history and current production gates.
- Confirmed: L01/L04/L05 range controls, L03 exact typed Locate returning to1W,
  Crew/Rig/Employee views; actual resources, not Home Crew/default Rig inference.
- Confirmed: L15/L16 independent sorting, stable text/leading zeroes, filter then
  paginate. Do not infer completion from estimates or saved Draft counts.
- Existing/Partial: weekly workbench, two-second/reduced-motion Locate, Employee
  Week, Projects master/sorting, independent daily/legacy availability, preview,
  Draft history/recovery and managed backups. See the25-row acceptance matrix.
- Missing/Partial: multiweek/Gantt, Rig board, visible unsupported workflow
  entries, monthly evidence navigation and recurrence surface. Backend-supported
  controls must use existing contracts; absent writers remain explicitly disabled.
- Open business policies stay open: legal qualification, Foreman authority,
  persisted dependency/lock policy, final Published/export. Prototype clicks do
  not approve these. #169 skill changes are deferred until stage-one acceptance.

## Implementation Plan

1. Record each L01–L25 before/after, actual source, executable comparison status
   and repeatable acceptance case. Keep native/offline unexecuted cases NOT RUN.
2. Extend `schedule_workbench.py` with a separate bounded read-only window route
   for up to364 local dates. Reuse one pinned SQLite view and existing resource
   validators/budgets, not composition of independently read weeks. Preserve the
   seven-date week/Locate contracts. No schema migration or scheduling write.
3. Extend the fixed Rust command to that route; implement range/date helpers and
   real Job/Crew/Rig projections in `day-workbench.tsx`, sharing typed records.
   4W and12–52W Gantt summarize saved records; drill into exact1W detail.
   Locate must reset span and any hiding filters without accepting changed IDs.
4. Align navigation and explicitly label/disable unavailable export, batch Apply,
   Published history, approval writers, import and maintenance writers. Surface
   existing read-only checks/actual staffing through the same real source. Never
   show an empty success state for an unimplemented backend.
5. Align People calendar with real evidence; preserve daily/legacy source choice,
   unknown cells, read failures and employee-change invalidation. Recurrence
   writes require a real supported backend; otherwise explain disabled status.
6. Preserve existing project CRUD/sorting/bulk import and backup contracts. Make
   supported entry routing explicit and keep all failure states actionable.
7. Run focused range/API invariance and UI-state tests, frontend full suite and
   format/build, backend regression, applicable Rust/Windows CI/privacy. Capture
   actual EXE with an isolated synthetic profile and exact source/binary hashes
   when an executable can be built. Do not substitute browser renderings.

All data interactions retain loading/empty/failure/retry; old replies cannot
populate a newly selected range/person. Dialogs reuse existing keyboard/focus
handling; controls have accessible labels and narrow layouts scroll internally.
Changes are additive read/UI work: no migration, deletion, automatic conversion,
customer DB access, new production gate, merge, Issue closure or Release.
Rollback is code revert; existing SQLite needs no downgrade. Test synthetic
all-table logical identity/integrity/FKs before/after reads.

## Acceptance and risks

### Pre-code month-calendar amendment

Inspection confirmed the current desktop evidence contract deliberately permits
only seven dates. Add a separate employee-only monthly read route (at most31
ordered dates within one calendar month), optional month argument on the fixed
native reader and equivalent complete response checks in Rust/React. Preserve
existing seven-date default and response format/profile binding/128KiB/10second
SQL/15second HTTP bounds. Reuse one pinned `snapshot` read; never combine four
independent weeks. UI month cells show actual daily plus raw AM/PM evidence and
open existing evidence details. No daily, recurring, leave or approval writer is
enabled. Disable recurring creation explicitly; latest-wins is prototype behavior,
not an approved persisted rule. Test leap February, month/year boundaries, invalid
cross-month range, missing evidence, legacy separation and zero SQL changes.

### Native comparison follow-up plan

Actual Windows EXE9f81c2e and synthetic schema21 showed the real4W/12W window,
Rig grouping and typed Gantt→1W Locate. Native inspection also found indistinct
selected span buttons and an unreadable seven-column Employee table inside the
new double-column layout. Before final captures: give selected span controls a
distinct accessible appearance; use a three-column directory with existing
profile/status values and retained Edit/Employee Week actions; fit all seven
month weekdays in the detail pane; avoid nested main landmarks and duplicated
owner selection inside the embedded calendar. Extend the existing employee search
to literal name/ID/Home Crew lookup for L17, preserving SQL escaping and every
stored field/invariant. No Crew optionality or skill catalog change in168.

The GitHub connector has no attachment upload capability. If sanitized native
images are committed as review evidence, preserve the strict privacy scan: only
explicitly reviewed image paths and exact Git blob hashes may be permitted. Never
allow a wildcard PNG path or an original source image. This is limited to the
owner-requested synthetic EXE evidence, not general diagnostics or customer images.

The same native inspection found Projects rendered list then detail vertically;
the source-only description of an existing double-column page was incomplete.
Add an explicit responsive list/detail grid, retaining independent scrolling,
sorting, page selection and all existing CRUD actions. The before matrix must
record the actual stacked baseline rather than calling it a match.

L02 scope safeguard: the multiweek controls must not widen a dialog labelled
selected-week review. Enable saved-check Review only in1W and include the exact
loaded dates in its title. Other multiweek read-only attention/resource views
remain range-scoped; Publish remains disabled in every span.

The25-row [matrix](../acceptance/2026-12-02-issue-168-ui-parity.md) is the stage-one
review surface. Engineering checks, native EXE inspection, disconnected VM UAT
and owner acceptance are separate. December1's expired Evaluation VM is a known
historical blocker; do not claim a qualified replacement exists without checking.
Do not touch130 D10 or unrelated retained recovery state. Stage169 remains
unstarted until168 acceptance; all future employee/skill migrations must retain
old data, backups, revisions and both scheduling granularities.
