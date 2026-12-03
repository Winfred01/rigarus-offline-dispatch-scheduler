# Issue168 continuation after human merge170

## Baseline and Design Compliance Checklist

Owner continuation December2,2026 (America/Edmonton): repair remaining UI gaps,
especially Employee Week navigation, Projects heading and Assign routing; keep
169 deferred and do not publish installers/Portable ZIP. These instructions
authorize UI engineering, not acceptance, production writes or distribution.

Fresh fetch: main `b3b7cb5d1834c89e6ca98e271017d8ac371d81d6`, human merge170.
PR170 is already merged/closed, head `a95ee293e48397d9d46f51f88dc070c4405ccb5f`;
the merged tree matches that head. A merged PR cannot accept additional code.
Continue on `codex/168-ui-followup-from170`, create a linked follow-up Draft PR,
and append its evidence link to170. No unrelated changes in the working tree.

Read current applicable sections again: AGENTS/DEV-DESIGN-CHECKLIST;
00-PROJECT-PLAN (current scope, milestones, Full Day rule),09-DELIVERY-PLAYBOOK
(qualification versus restricted trial and day-upgrade gates),02-ARCHITECTURE
(mixed Employee Week, daily editor/workbench),03-DATA-MODEL (daily compatibility),
05-DEMO-ACCEPTANCE (mixed week, native/offline and compatibility gates),
10-CLIENT-DECISIONS (authorization and unchanged production gates),168 Issue,
170 discussion and current168 matrix/design/evidence. Revisions unchanged:
00/09/05/10=`73f5813`,02=`c98e6df`,03=`b20bd30`,AGENTS=`880c79b`,
checklist=`d3b9bea`; checkout mtimes December2 10:14:11 UTC. Read/fetch verified
December3 approximately04:07–04:10 UTC (December2 local). Prior CI228 is historical
evidence, not a PASS for this continuation.

Rechecked owner-supplied December2 Employee Skills Fixed DOCX:
SHA256 `1470b18ddc88b7b392953cd38be5c44441e40a8ce4531badf477b783058efa4c`,
14772003bytes, modified December2 10:07:23 UTC. Read original L01/L06/L15/L16
text and December2 addendum A; visually reinspected their original embedded
figures62/67/76/77. They are HTML concept screenshots, not native evidence.
Figure locators verified; Word pagination is not asserted. Complete DOCX,
extracted references and local machine paths stay local. Documents skill used
for read-only source inspection; no Word artifact is edited/delivered.

| Requirement | Authority / current difference | Intended change / acceptance |
| --- | --- | --- |
| L01/L06 common Schedule subnavigation | Confirmed owner/UI request; Employee Week currently renders old five-tab navigation | One shared modern navigation for workbench, Employee Week and Working calendars; active tab, Rig/attention/weekend/history boundaries consistent; legacy explicitly reachable |
| L06 same selected week and actual people | Confirmed; mixed reader already implemented | Keep one-week toolbar, typed records, worker chooser, pending checks and export gates; switching pages must not retain a consumed Locate/Assign target |
| L15 Projects label | Confirmed; all-project directory misleadingly says Unscheduled backlog | Neutral Project directory heading and accessible table name; preserve filtering/sort/page/selection and leading-zero display |
| L15 Assign / latest Full Day rule | Confirmed latest owner request supersedes historical unchanged legacy handoff | Open real gated Full Day editor with exact Project+WorkItem, local date and no inferred Crew/workers; missing/mismatched target fails explicitly; cancel/revisit does not reopen |
| L09 empty table spacing | Existing small layout gap in matrix | Add table width/cell padding for actual check/staffing tables; no approval writer |
| Unavailable backend workflows | Confirmed168 allows honest disabled controls | Remain disabled; no fake recurrence, Publish, export, maintenance or batch success |

Identifier natural ordering remains the open Issue45 proposal; this continuation
does not silently change it. Addendum B–F/169 are out of scope until stage-one
acceptance. Original designs/documents do not authorize historical release steps.

## Implementation Plan (before product edits)

1. Add shared `schedule-navigation.tsx`; wire DayWorkbench and auxiliary
   Employee Week/Working Calendar pages to it. Retain explicit legacy navigation
   and Overview through compatibility mode; keep active state unique and controls
   keyboard accessible. Narrow widths wrap existing tabs rather than clip them.
2. Remove the Project Assign→legacy seed effect. Pass its one-shot typed seed to
   DayWorkbench. Wait for a successful coherent roster/work-item read, validate
   both IDs against that read, then open DayEditor with the matching initial
   WorkItem. Consume the seed; clear it on navigation. Loading/errors offer retry,
   missing/moved targets show an error, never silently choose the first item.
3. Add only an initial WorkItem prop to DayEditor. Existing saved-record loading,
   pending-request journal/reconciliation and default-closed synthetic/production
   gates take precedence. No automatic Save, new Crew/person selection or retry.
   Escape/Cancel uses existing Dialog focus handling; because the Projects
   opener unmounts during routing, close also focuses the workbench's New/Recover
   Full Day Draft button as a connected fallback. No writes from opening.
4. Correct Projects heading/table ARIA text; add local table spacing CSS.
   Preserve current CRUD, sort/page/selection and every old record/history.
5. Add focused exact Project/WorkItem handoff tests; run frontend full tests,
   format/type/build, staged privacy and Windows CI. No backend/Rust/schema/API
   changes planned; existing full regression remains a CI gate.
6. Build real EXE from recorded commit with project-local toolchains. Use an
   independently marked synthetic profile with all write gates closed. Exercise
   normal navigation including Employee→Rig→Employee, employee switch, calendar
   mode, Projects Assign exact non-first WorkItem, Cancel/Escape/revisit, explicit
   legacy entry and empty table; retain actual screenshots/binary hashes and
   before/after all-table logical digest/integrity/FKs.

Rollback is a code revert; no SQLite migration or data downgrade. Do not touch
130 D10, customer data, journals or production Apply/Restore/Publish. Qualified
disconnected VM install/upgrade/restart/UAT is a separate NOT RUN limitation,
not a reason to misreport native host checks or enable Hyper-V/reboot the host.
All new acceptance results remain NOT RUN until executed and recorded.

### Navigation remount amendment before the affected code change

Source review after native8a74fd5 found Main deliberately keys Working calendars
separately. A component-local legacy boolean is lost when that page requests
Job Schedule and Main remounts Schedule. Preserve that cleanup/key boundary;
represent explicit Legacy compatibility as a ScheduleView route instead, derive
the mode from it, and keep internal legacy Job/Overview navigation distinct from
modern tabs. Rebuild and exercise Working calendars→Legacy→Employee Week plus
the Project Assign path again. Earlier8a74fd5 captures retain their own provenance.
