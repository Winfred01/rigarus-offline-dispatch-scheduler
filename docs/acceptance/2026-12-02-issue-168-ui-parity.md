# Issue168 — L01–L25 native desktop parity matrix

Baseline `b0679788d26756be5c2f277f37fb92b06ba955b6`. Reference: November24
L01–L25 in the supplied December2 DOCX; see [source/plan](../design/2026-12-02-issue-168-ui-parity.md).
Before means source inspection, not an executed native screenshot. All actual
EXE before/after captures and executable cases are **NOT RUN** until recorded
below. Partial/Missing are implementation states; Disabled is not a parity PASS.

| Figure | Requirement / before source | Difference and intended after | Executable acceptance case | Actual EXE comparison |
| --- | --- | --- | --- | --- |
| L01 | Partial: main/schedule/day-workbench; six modules,1W | Resource/status filters and visible real entry points | Navigate six modules; dates Sunday–Saturday; no fabricated cards | NOT RUN |
| L02 | Partial: saved-check review/typed Locate | Honest current checks; formal Publish disabled | Anchor review to selected week; blocker/empty cannot publish | NOT RUN |
| L03 | Existing: schedule-locate/workbench-state | Preserve typed exact record, focus/scroll/two-second cue | Equal numeric day/legacy IDs; hidden filters; reduced motion; stale target | NOT RUN |
| L04 | Missing:4W in real workbench | Coherent real4W summary and weekly drill-down | Forward/back28days; same filters; year boundary | NOT RUN |
| L05 | Missing:12–52W Gantt | Bounded real window; scroll and weekly record segments |12/52weeks; invalid range; cross-year; read error | NOT RUN |
| L06 | Existing/Partial: employee-week | Preserve actual assigned workers and1W scope | Switch employee/week; borrowed workers; no Home Crew attendance inference | NOT RUN |
| L07 | Partial: employee export preview; actual export disabled | Clearly disabled formal calendar export | Unsupported confirmation cannot print fake Published PDF | NOT RUN |
| L08 | Partial: real saved validation checks; no durable exception queue | Read-only Needs Attention; no fake tracked/resolved events | Known blockers and Pending; reload; Locate exact affected record | NOT RUN |
| L09 | Partial: real WeekendConsent validation; no desktop approval writer | Show real dated checks; approval controls disabled | Changed actual roster never inherits another worker approval | NOT RUN |
| L10 | Missing Published snapshot backend; Draft versions exist | Explicitly disabled Published History distinct from Draft versions | No invented version/empty-history success; existing Draft history remains reachable | NOT RUN |
| L11 | Partial: per-WorkItem and downstream previews | Batch writer unavailable; retain real previews | Preview is read-only; cannot simulate batch Apply | NOT RUN |
| L12 | Partial: real before/after, no atomic general batch/Undo | Explain disabled batch action; existing exact synthetic recovery separate | Cancel retains logical DB; no looped single Apply pretending atomic | NOT RUN |
| L13 | Existing: day-recommendation-preview | Positive confirmed Remaining Days; finish/start sorts | No feasible candidate retains diagnostics; no implicit write | NOT RUN |
| L14 | Partial: real typed detail/day editor; locks/delay writer absent | Keep real workers/Rig/notes/checks; unsupported actions disabled | Correct selected kind/ID/revision; Cancel/Escape/focus return | NOT RUN |
| L15 | Partial: projects double-column/master/bulk | Preserve actual CRUD; missing batch selection not implied complete | Select detail versus batch; search; leading-zero Site ID | NOT RUN |
| L16 | Existing/Partial: table-sort/projects | Preserve independent natural sort; Actions unsorted |2before10; toggle direction; one aria-sort per table; filter then page | NOT RUN |
| L17 | Partial: employees plus separate weekly evidence | Month/employee navigation using real evidence; no default Available | Switch people/month, unknown/error/empty and stale replies | NOT RUN |
| L18 | Existing legacy availability editor; daily read-only | Retain independent AM/PM; Full Day gate explicit | Save legacy exception/reload; never promote paired halves to daily approval | NOT RUN |
| L19 | Missing recurrence backend | Disabled Add Recurring Rule with explicit explanation | No invented latest-wins rule or fake persisted recurrence | NOT RUN |
| L20 | Partial: actual workers in typed detail; staffing editor legacy | Real Actual Staffing projection and exact detail | Borrowing changes actual date only; no Home Crew reassignment | NOT RUN |
| L21 | Partial: real Rig condition validation/store; no maintenance desktop writer | Clearly labelled Maintenance Windows unavailable | No fake save/impact scan; actual Rig conflicts remain visible | NOT RUN |
| L22 | Existing disabled Reports; formal export deferred | Calendar export entry explicitly disabled | Requires validated immutable Published snapshot; no prototype print | NOT RUN |
| L23 | Existing import-preview/bulk-projects | Label actual supported project import; preserve validation | Preview/cancel/duplicates/leading zeroes/transaction failure | NOT RUN |
| L24 | Missing Availability Import/impact write pipeline | Explicit disabled import/scan entry | Cannot claim import success or create fake attention events | NOT RUN |
| L25 | Existing safe-backup/database-recovery | SQLite managed backup; no browser JSON/reset substitution | List/inspect/verify real manifest; production Create/Restore gates preserved | NOT RUN |

## Results

- Design original figure extraction/inspection: PASS (local only; not native UI).
- Backend/frontend/Rust/Windows build and regression: NOT RUN.
- Actual current EXE before/after screenshots: NOT RUN.
- Current-head Windows CI: NOT RUN; previous CI is not this branch qualification.
- Qualified Windows disconnected VM installation/upgrade/restart/UAT: NOT RUN.
- Stage-one owner acceptance: PENDING. Stage169: NOT STARTED.
- Release/Portable ZIP publication: prohibited by current owner instruction;
  none performed. No merge, Issue closure or customer database modification.
