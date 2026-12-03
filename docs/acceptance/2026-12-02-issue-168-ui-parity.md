# Issue168 — L01–L25 native desktop parity matrix

Stage one: **owner acceptance PENDING**. Stage169: **NOT STARTED**. Disabled
verifies an honest unsupported boundary, not implementation of that writer.
Issue168 explicitly permits disabled unsupported controls.

Reference: original November24 L01–L25 and December2 corrections in the supplied
DOCX, inspected locally, never uploaded. [Source identity and Design Compliance
Checklist](../design/2026-12-02-issue-168-ui-parity.md).
Actual before EXE: `b0679788d26756be5c2f277f37fb92b06ba955b6`.
Actual after EXE: `2cda6f879ad4793f247cf42070fe0ae8286be2a6`.
Separate copies of one synthetic SQLite fixture; no HTML renders.
[Conditions, hashes, tests and file report](2026-12-03-issue-168-engineering-evidence.md).

| Figure | Before / source | Implemented after and remaining difference | Actual native evidence / limits |
| --- | --- | --- | --- |
| L01 | Partial: six modules,1W,Job/Crew; main/schedule/day-workbench | Added real4W/Gantt,Rig/check filters and workflow entries. Employee Week still has older subnavigation. | [Before](native-168/before-1w.jpg) → [After](native-168/final-schedule.jpg). Six modules visited; Sunday–Saturday; both typed record kinds visible. Partial visual parity. |
| L02 | Saved-check review; no formal Publish | Exact loaded week in title; disabled outside1W. Publish disabled. | [Review](native-168/final-review.jpg), [4W guard](native-168/final-4weeks.jpg). Real Blocked/Pending retained; Escape returned focus. No publication. |
| L03 | Existing schedule-locate/workbench-state | Gantt segment uses exact kind/ID/revision; returns to1W and clears hiding filters. | [Cue](native-168/final-locate-cue.jpg) / [cleared](native-168/final-locate-cleared.jpg). Equal numeric FullDay/Legacy ID1 retained. Samples at433ms/9961ms prove appearance/removal, not precise duration. Two-second tests PASS; native reduced-motion/stale-target NOT RUN. |
| L04 | Missing4W | Separate bounded window API, one pinned read-only SQLite snapshot, weekly drill-down. | [4W](native-168/final-4weeks.jpg): Nov29–Dec26,five records. Range/read-only tests PASS. Native forward/back/error subcases NOT RUN. |
| L05 | Missing12–52W Gantt | Real saved-date segments and scrolling weekly columns, not inferred continuous duration. | [12W](native-168/final-gantt.jpg) / [52W last column](native-168/final-gantt-52-end.jpg): through Nov27,2027. Invalid bounds tested. Partial layout parity. |
| L06 | Existing employee-week reader | Retained explicit FullDay/legacy workers, actual Rig, unknown raw availability and employee/week chooser. | [Employee Week](native-168/final-employee-week.jpg): Employee1 has two explicit visits; Home Crew not attendance. Native switching/borrow-save NOT RUN; relevant regression PASS. |
| L07 | Existing read-only employee export preview | Draft preview; PDF/Excel disabled pending immutable Published snapshot. | [Preview](native-168/final-export-preview.jpg): DRAFT–NOT CONFIRMED, disabled outputs; Escape/focus observed. Disabled boundary verified. |
| L08 | No durable exception queue | Needs Attention projects current real checks with Inspect/Locate; explicitly not a resolved queue. | [Checks](native-168/final-attention.jpg). Durable assignment/resolution unavailable. Partial. |
| L09 | Validation exists; no consent desktop writer | Saved dated weekend records/checks; Record Approval disabled. | [Empty weekend range](native-168/final-weekend.jpg): no matching visits, not approval success. Nonempty consent native NOT RUN; empty headers cramped. |
| L10 | Draft versions exist; Published snapshots absent | Published History visibly unavailable; gated Draft recovery/version entry separate. | [Navigation](native-168/final-schedule.jpg). No invented Published history. Native Draft write/restore NOT RUN here; existing regression PASS. |
| L11 | Per-WorkItem/downstream previews, no general atomic batch | Current-page selection; Schedule Selected disabled; real previews retained. | [Selection](native-168/final-projects.jpg). No repeated single writes pretending to implement batch. |
| L12 | General batch Apply/Undo absent | Disabled batch boundary; existing exact synthetic Draft recovery remains separate. | [Page2](native-168/final-projects-page2.jpg). Batch before/after/Undo unavailable/NOT RUN. Read-only native session preserved full-table logical identity. |
| L13 | Existing day-recommendation-preview | Confirmed positive Remaining Days; finish/start sort; no conversion from half-day estimates. | Actual EXE: entered2 confirmed days and Civil Crew1; real preview returned Dec4→Dec7, retained missing worker/Rig checks and disabled Publish. No committed screenshot for this interaction. Error/no-feasible/sort regression PASS; manual subcases NOT RUN. |
| L14 | Existing typed detail/editor; locks/delay absent | Actual workers/Rig/notes/revision/checks, exact Locate and gated editor/recommendation. | [Detail](native-168/final-detail.jpg): FullDayDraft1,Employee1,Rig1. Escape/focus observed. Lock/delay/pause/production edit unavailable. |
| L15 | Projects actually stacked list/detail | Responsive double-column grid, page size20, page checkbox and retained selection; no inferred progress. | [Before](native-168/before-projects.jpg) → [After](native-168/final-projects.jpg) / [page2](native-168/final-projects-page2.jpg):26 projects,20 selected,other6 unchecked,detail retained. Partial: status/batch disabled; backlog heading and legacy Assign remain. |
| L16 | Existing independent table-sort | Filter→sort→page; quantities numeric, identifiers unchanged text/leading zeroes; Actions unsorted. | [Ascending Job column](native-168/final-projects.jpg),Site0001 retained. Automated2/10 quantity,direction,stable identity/filter tests PASS. Identifier natural order is open Issue45 proposal; SYN-10 precedes SYN-2 lexically, not claimed natural PASS. |
| L17 | Full-width roster and separate weekly evidence | Compact directory plus real employee month; name/ID/HomeCrew search; daily/raw-half labels and Unknown. | [Before](native-168/before-people.jpg) → [Month](native-168/final-people.jpg):Dec3 Unavailable,unrecorded dates Unknown. Month/leap/year/stale/identity bounds tested. Native month switch/error NOT RUN. |
| L18 | Legacy AM/PM editor,daily read-only | Month cells open dated evidence; two halves never imply FullDay authority. | [Independent sources](native-168/final-people.jpg). Legacy save/reload regression PASS; native saves NOT RUN. FullDay exception writer disabled. |
| L19 | Recurrence persistence absent | Add Recurring Rule explicitly disabled; no invented latest-wins persistence. | [Month end/limits](native-168/final-month-limits.jpg). Disabled boundary observed; create/edit unavailable. |
| L20 | Actual workers in typed detail,legacy staffing editor | New Actual Staffing projection uses explicit assigned people, no HomeCrew inference. | [Detail](native-168/final-detail.jpg) / [Crew reference](native-168/final-crew.jpg):two roster references,one actual worker. Native Actual Staffing handoff/borrow-save NOT RUN; writer not added in168. |
| L21 | Real Rig store/condition checks; no maintenance writer | Maintenance Windows unavailable entry and actual Rig Board link. | Maintenance entry visited; screenshot excluded for unrelated overlay. [Rig board](native-168/final-rig.jpg):actual Rig1 vs unassigned. No fake save/impact scan. Partial. |
| L22 | Reports/formal export deferred | Company/Crew/Calendar PDF explicitly disabled. | [Reports](native-168/final-reports.jpg). No prototype printing or confirmed output. |
| L23 | Existing workbook preview and Bulk Add Projects | Real import contracts retained; Data XLSX preview and separate Projects bulk flow. | [Data](native-168/final-data.jpg). Native file import/duplicate/cancel/error NOT RUN; import regressions PASS. CSV prototype layout not claimed identical. |
| L24 | Availability import/impact pipeline absent | Availability import explicitly disabled in People/Data. | [People](native-168/final-people.jpg) / [Data](native-168/final-data.jpg). No fake import or attention events. |
| L25 | Existing SQLite backup/recovery | Real catalog/profile/build; closed production Create/Restore gates retained. | [Backups](native-168/final-backups.jpg):no managed backups,creation closed. Native manifest verify/restore NOT RUN here; regression and packaged sidecar PASS. No browser JSON/reset replacement. |

## Acceptance gates

- Engineering runtime verification: PASS at the exact after-code commit; linked report and CI.
- Native inspection: executed under stated development-host conditions, with
  partial/disabled/NOT RUN subcases above. No blanket25-page parity PASS.
- Disconnected Windows VM install/upgrade/restart/UAT: **NOT RUN**. No VM creation,
  Hyper-V change or host reboot attempted under the owner's latest instruction.
- Owner/customer stage-one acceptance: **PENDING**. Stage169: **NOT STARTED**.
- Production gates, merge, Release, Portable ZIP publication, Issue closure and
  customer database access: **NOT PERFORMED**.
