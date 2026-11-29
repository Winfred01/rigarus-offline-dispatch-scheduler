# Typed Full Day / legacy global search — pre-code checklist and plan

## Refreshed baseline and sources

Refs99/119/143, G02 compatibility before142. Owner's explicit next-slice instruction
and current continuation authorize read-only typed global search/Locate, not new
policy, writers, export, tour or release. Public repository, fetched main
`81b763c94389d683894e192e96328f7ca72b6ee2`;148 verified human-merged, no open PR.
Main CI46226587461 running;148 exact-head CI46223490152 all3 PASS. Independent
`codex/issue-99-typed-global-search` worktree preserves root README/language/original
design changes and all130 D10 files/actions.

Reread current relevant sections of AGENTS880c79b/checklistd3b9bea, plan00a34e315
(pre-export priorities), delivery095fc4122 (human/native/offline gates), architecture02,
model03, acceptance05, decisions10 and143 auditb20bd30 (daily/legacy/synthetic,
schema21 and search gap); daily desktop evidencef15b235. Checked file existence,
last Git revision, checkout UTCmtime and SHA; exact inventory stays local. Checkout
mtime is not policy authority. Read99/119/143 bodies/current progress,148/CI and
actual GlobalSearch/readWorkspace/main handoff/typed Workbench Locate and tests.

Freshly extracted November24 original DOCX, SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Actually viewed UI40–43/image45–48 and L03/image55 with XML body450–469/19–23
text. These are image/XML locators, not verified page numbers. Search popover,
type filter, stable identity, CtrlK/arrows/Enter/Escape and exact-card Locate guide
this extension. Prototype Publish/export/half-day screenshots do not authorize
writers or converting records. Original images/DOCX remain local. Keep current
Rigarus shell/popover/styles rather than drawing a new visual system.

## Design Compliance Checklist

| Requirement / source | Existing implementation / verified gap | Acceptance |
| --- | --- | --- |
| Owner mixed records,99/119 and UI40/42 | GlobalSearch uses only old assignments; main hardcodes LegacyHalfDay | Include both kind+ID namespaces, explicit Full Day/AM/PM labels, current persisted metadata |
| UI40/41/43 search and types | Existing master search/popover/keys retained | Project/WorkItem/Person/Crew/Rig search still works; combined and per-kind schedule filters, error versus empty, bounded results/refine notice |
| L03 exact Locate | Existing Workbench rereads typed target and coherent week | Carry observed revision; changed/cancelled/missing targets fail closed without highlighting wrong equal integer ID |
| No false staffing approval | Existing search labels every old visit actual staffing unassigned | Remove invented claim; metadata-only search never asserts attendance/resource safety |
| Architecture/schema21 | Existing authenticated loopback/profile, no mixed global index | Fixed query-only search route + Rust command, identity/query/shape/limit binding; no SQL/path exposure or migration |
|143/decisions and A/B/C | Read-only scope, synthetic tests, human review | No versions/receipts/pending/business mutation; closed Daily/Apply/Restore/Publish gates and130 D10 preserved |
| UI interaction | Existing cleanup guards and keyboard list | Clear superseded results immediately, debounce query, bounded in-flight reads, no late close/reopen response, Reload/error retry, focus and narrow layout |

## Implementation Plan (before product edits)

1. Add `schedule_search.py`: one mode=ro/query_only BEGIN, schema/profile check,
   explicit UNION of active DayDraftAssignments and DraftAssignments, stable
   local-date/kind/ID order. Return only metadata (kind/id/revision, project/WorkItem,
   Crew, type, site/job, local date, slot, notes), never a resource clearance.
   Literal Unicode casefold substring matching, bounded160-character query,
   at most200 results plus explicit has_more,10s SQL deadline/5s busy wait and
   1MiB response. No silently complete truncated snapshot; errors distinct from0.
   Cancellation/history remains in existing history, not the active search index.
2. Fixed authenticated GET `/schedule-search?term=...` and whitelisted Rust command.
   Read current profile status, strictly validate matching canonical identity,
   echoed query, complete root/row shapes, unique typed IDs, dates/slots/revisions,
   bounded strings/results/bytes and Pending/false flags.15s HTTP bounds, bytes
   bounded before parse. No arbitrary endpoint/path/SQL or writer fallback.
3. Keep master record reader unchanged by default; GlobalSearch skips redundant
   old-assignment loading and combines masters with the new typed search. Separate
   pure mapping/filter/request helpers enable real deferred-response tests.
   Debounce query and retain one physical schedule read with latest-query replacement;
   closed/edited inputs invalidate results. Display at most100 rows and honest
   loaded/has-more notice, refine query rather than presenting a complete count.
   Existing type/key controls and errors remain, plus explicit Full Day/Legacy
   schedule filters. Preserve source notes; do not invent workers/Rig/progress.
4. Main uses the result's explicit kind/id/revision. Extend optional SavedTarget
   revision for this handoff only; Workbench checks reread revision before changing
   week/filters/focus. Other typed Locate consumers retain their existing contract.
   No cancelled result navigation, fallback namespace or new editor.
5. Synthetic SQLite/API tests: equal IDs/different dates, notes/Unicode/literal
   punctuation, no matching/cancelled, limits/busy/corruption/auth/profile, all-table
   invariance; Rust/Python wire mutation/size tests; frontend mapping, type filters,
   stale/missing revision and actual deferred race/cancel/retry behavior.
6. Locked restores/format/full Python/frontend/Rust/.NET, packaged sidecar,
   Windows Release/NSIS, privacy/docs and exact-head Windows CI. Native isolated
   connected Windows: CtrlK search both kinds/equal IDs, proper exact Locate and
   notes, Person/Project regression, keyboard/Escape/reopen, source edit cancellation
   as a separately counted fixture change if executed. Digest/integrity/FK/journals.
   Record native fault/Narrator/DPI/VM cases NOT RUN/BLOCKED unless actually run.

## Decisions and limitations

Native Person search regression found the shared master-detail footer also
asserted Actual staffing not assigned despite this synthetic employee having
dated saved visits. Before the copy correction: replace that unsupported claim
with a statement that master data does not establish dated staffing. No member,
roster or saved-visit behavior changes; rerun frontend and inspect final native text.

No new business rule is needed for metadata search. Source UUID/revision is an
observation, not live Current/resource reservation. Display100/search200 bounds
are engineering budgets, not customer work limits; has_more requires refinement.
Search matches saved schedule identity/project/site/Crew/type/date/notes, not
inferred actual staff/Rig names; master Person/Rig search stays separate. Formal
history search, ranking weights, new dependency/locks, daily writes and exports
remain out of scope. No130 D10 inspection/action, host security/license changes,
automatic merge, Issue closure or Release. Qualified offline VM remains BLOCKED;
customer acceptance/production approval remain separate.
