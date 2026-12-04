# #168 stage-one final review — Design Compliance Checklist and plan

## Baseline and authority

Reviewed December4,2026, approximately07:10–07:30 UTC. Public repository
Winfred01/rigarus-offline-dispatch-scheduler; fetched main
`1884c254c8f3bb602a9440da93164e94d4bf51d9` (human merge178).
Isolated branch `codex/issue-168-final-review`; unrelated root README changes,
Chinese guide and owner design directory remain untouched. No open PR existed
when this slice began. PR170–174/176/177/178 are merged;168/169/175 remain open.

The owner's December4 instruction limits acceptance to clear operations, correct
real data, coherent navigation and absence of critical misleading behavior.
It expressly does not require implementing every L01–L25 prototype feature.
This is authority to prepare an engineering recommendation and owner decision
**draft**, not evidence of owner acceptance. Do not change the recorded169 gate
to approved, start employee product work, or treat a documentation merge as signoff.

## Sources actually reread

Tracked revisions below are last-changing commits, not checkout timestamps.
These required files were checked out at approximately07:20:54 UTC December4;
that timestamp does not establish approval. Original metadata is independent.

| Source | Revision / identity | Sections inspected and use |
| --- | --- | --- |
| AGENTS / DEV-DESIGN-CHECKLIST |880c79b / d3b9bea| Complete instructions; evidence authority, isolated slice, documentation-only checks |
| 00-PROJECT-PLAN / 10-CLIENT-DECISIONS |8ec85d2| Current employee/bulk predecessor, Preview order, Full Day and independent evidence rules |
| 09-DELIVERY-PLAYBOOK / 05-DEMO-ACCEPTANCE |73f5813| Restricted trial, qualified installation, native versus CI/UAT/production gates |
| 02-ARCHITECTURE / 03-DATA-MODEL |c98e6df / b20bd30| Typed search/Locate, daily evidence, preview/source freshness, schema21 and history preservation |
| [L01–L25 matrix](../acceptance/2026-12-02-issue-168-ui-parity.md) |4708a92| All25 rows and remaining subcases; no blanket parity claim |
| [170 evidence](../acceptance/2026-12-03-issue-168-engineering-evidence.md), [171 continuation](../acceptance/2026-12-02-issue-168-followup.md), [172 UIA](../acceptance/2026-12-02-issue-168-uia.md) |Current main files; their original runtime identities retained| Native layout/data preservation, N01–N15 navigation, U01–U11 persistence/legacy tests and failures |
| [173 plan](2026-12-02-issue-168-remaining.md), [174 plan](2026-12-03-issue-168-keyboard.md), PR173/174 actual descriptions |e66ac89 /09094fd heads|173's description still says native evidence in progress; do not promote it to a complete native PASS.174's dated native checks cover specific later shared-table interactions |
| [177 month](../acceptance/2026-12-03-issue-168-month-acceptance.md), [178 source errors](../acceptance/2026-12-04-issue-168-source-error.md) |7fc0fa0 /4708a92 heads| M01–M06, S01–S06, exact package/source equality, expected Store repair separated from read-only invariance |
| [169 foundation](2026-12-03-issue-169-employees.md), [bulk design](2026-12-03-issue-169-bulk-employees.md), [design gate](../acceptance/2026-12-03-issue-169-design-gate.md) |Merged176/58a7f22 head| Nullable Home Crew across three tables, historical readers, versioned backup compatibility, matching policies and175 dependency |
| Live GitHub |December4 reads|168/169/175/143/19/142/34/35/36/153/45/86/154/161; PR170–174/176–178;248 jobs and249 main run |

Google Drive skill used to recheck original file metadata. Canonical DOCX:
`Rigarus_UI_Design_Updated_2026-11-24.docx`,14,768,876 bytes, modified
November24 23:15:38.711 UTC, SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Drive ID `1Hxz0_kdAsbNE8h7ZyzvaizPZqdql7Btn`; authorized local bytes match.
The requested `(1)` suffix is not treated as a different approved version.
Freshly extracted/read **L01–L25 adjacent text and original images53–77**, viewed
as five local contact sheets. No Word page numbering/rendering is claimed.
These are HTML-prototype concepts, including mock Publish/batch/recurrence/JSON
reset operations, not implemented desktop screenshots or business-rule approval.
Originals/contact sheets stay local. Existing synthetic native captures
final171-project-directory,final171-assign,final-people and final-detail were
also visually rechecked with their original provenance; no new GUI capture.

## Requirement mapping and evidence decisions

| Requirement | Authority / current implementation | Review action / acceptance evidence |
| --- | --- | --- |
| Four stage-one criteria |Confirmed December4 owner scope; current implemented UI only| Assess separately and issue a bounded conclusion with evidence |
| Disabled/Deferred future operations |Explicitly permitted; current main labels writers unavailable| Inspect actual disabled controls and reasons; do not require prototype parity |
| Real identity and conservative evidence |Confirmed Full Day rules; typed records, no Home Crew/half-day inference| Reuse U02/U04/U07–10,M03/M04,S01–06; inspect current readers/gates |
| Navigation and cancel |Existing modern navigation and exact WorkItem handoff| N01–15,U02/U09,174 keyboard review; identify untested subpaths explicitly |
| Error and recovery behavior |Existing source guard and fail-closed errors| Preserve all six178 cases, intentional rev2 repair and unexecuted Timeout/races |
| Owner acceptance and169 dependency |Open; no affirmative owner decision found| Supply a clearly unapproved decision draft; no product changes |
| Employee migration and175 |Proposed mechanism; separate unresolved approvals| Enumerate review prerequisites, not approve table rebuild or start bulk work |

Current `main.tsx`, `day-workbench.tsx`, `employees.tsx` and `daily-evidence.tsx`
were checked for actual entries, unavailable reasons, identity/error handling and
the existing zero-Crew limitation. The last item is explicitly future169 scope,
not a new168 P1 under this review's definition. Known old86/154/161 tool failures
remain traceable; [164 causal evidence](../acceptance/2026-12-01-issue-154-causal.md)
does not prove a product Foreman defect, nor a new-main complete native PASS.

Whole `src` tree of main equals the174 CI runtime `d1ba42951ffcdce613b9976d586d4a1bb2cd0a23`:
`039d0aff30637b35a72cd1c8c497a327d8cc4f11`. This supports reusing177/178
observations with the original binary stamp, not calling that binary rebuilt at
this documentation HEAD. Older170–172 observations remain attributed to older
products; later markup/focus changes receive only174's specific coverage.

## Implementation Plan — documentation only

1. Commit this checklist/plan before the final review and owner draft.
2. Add a final report with25 rows, four criteria, actual operator paths, known
   defects, evidence levels, test-gap routing and one recommendation.
3. Add a directly reviewable owner decision draft with no prefilled signature or
   approval; keep169 product and175 closed pending their independent gates.
4. Validate strict UTF8, local Markdown links, whitespace and staged privacy;
   push a focused branch/Draft PR and post sanitized progress to168.
5. Record exact-head CI honestly. No local product build/locked restore/full
   regression or new native tests: no runtime/dependency changes and no newly
   identified critical evidence gap requiring another experiment.

No UI/API/domain/persistence/schema/test assertion or gate change. No SQL/file
recovery, new fixture, process control, installation or host changes. No130D10
access. No new Release or inference about any already published asset. No merge,
Issue closure or declaration of customer UAT/production approval. The final
report is an engineering recommendation; the owner is the decision authority.
