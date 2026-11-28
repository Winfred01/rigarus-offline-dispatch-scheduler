# Issue19 — coherent read-only sources and freshness

## Design Compliance Checklist

Baseline `60b8cec64bfd19193f2283e6484ae0387d10f19c`, human-merged140;
19 Open/M3 Demo C. No open PR returned by direct pulls API. Repository PUBLIC.
Main CI46188007767 was running at initial inspection, not assumed successful;
140 exact-head46179480380 is successful. Isolated
`codex/issue-19-replanning-source`; preserve unrelated root README/language/design
files and every older profile. No130 D10 file/receipt/operation is inspected.

Reread AGENTS880c79b/template d3b9bea,00 dc790cb,09/02/03/05 last1bf8341,
10 last93ed7c0,19 plan/gate dc790cb,core56e1bca and acceptance dc790cb.
Read current priority/Option C, delivery/privacy/engineering versus customer
gates, daily coherent source/resource sections, impact and schema20/21 history,
current authority and staged19 contracts. Full Git/hash/UTCmtime/read inventory
remains local. Historical chapters are not new missing-feature claims. No UI is
changed; original L05/L08/L12/L13 images were not freshly reviewed in this slice.
Future desktop comparison must refresh the applicable local original pages.

| Requirement | Actual baseline and section | Change / acceptance |
| --- | --- | --- |
| Pure chain calculation | Merged140 `replanning.py`, source plan and synthetic FS contract | Reuse unchanged kernel; build its typed input from real synthetic SQLite observations |
| One coherent view | Architecture Daily recommendation coherent inputs and read-only impact; `_read_day_sources`, ReadBudget | One mode=ro/query_only BEGIN, shared budget across nodes, no public Store composition; concurrent WAL old/new consistency |
| Identity and freshness | Data model read-only impact; DayEditorWorkspace schema19 lineage, schema21 current history | Expected canonical profile UUID, opaque path scope, node/source/notes/revisions/query fingerprints; re-read same query returns scoped Current/Stale |
| Raw resource validation | Existing day driver/capability/Rig/consent detached converters | Merge equal observations only; no caller-supplied Satisfied or legacy positive fallback |
| Exact typed preservation | Mixed day/legacy source helpers, core exact Replacement | Read legacy notes explicitly, retain cancelled/unrelated records; no ID alias or history writes |
| No false complete scope | Kernel horizon and evidence bounds; rig_sources includes stale outside-current-date claims | Out-of-horizon active target FullDay or unrepresentable Rig observation fails closed, never silently dropped |
| Explicit authority | Current owner continuation;10 register A/B/C engineering contract/D exclusion | Edges/locks/days caller-supplied and fingerprinted, not inferred or persisted; freshness does not certify their external truth |
| No dispatch |00 Option C/09 gates, core false flags | No schema/API/UI/writer/gate change; source errors never Current; all proposals Pending/false |

## Implementation Plan (commit before product code)

1. Add `replanning_snapshot.py` and `tests/test_replanning_snapshot.py` only for
   product/runtime tests. Frozen explicit NodeInput/CrewChoice/Query carry stable
   WorkItem/parent/original Crew, positive independent new/optional Before effort,
   earliest floors, dated actual proposed members/Rig, supplied locks/edges,
   exact Replacement revisions, traversal/coverage and expected database UUID.
   Contract must equal the merged synthetic FS name; no persistent policy default.
2. Pin current schema/integrity/FKs and UUID before all sources. Call existing
   connection-level day reader for every selected node using the **same**
   connection/ReadBudget and global nominated employees/Rigs/observed Crews.
   Reuse existing daily raw conversions and reject inconsistent overlapping
   observations. Read selected Project site labels and raw legacy Notes in that
   view. All target current identities are fingerprinted; active target FullDay
   outside the global horizon refuses rather than truncating a Before baseline.
3. Construct node calendars from persisted daily inputs (Project shared by
   WorkItems); never default weekdays/availability/staff/Rig/driver/consent or
   infer remaining work. Source `RequiredCrewCount` is preserved so unsupported
   multi-Crew remains Needs Review. Merge all horizon saved day/legacy records,
   typed notes and actual Rig. If an outside-current-horizon stale Rig claim
   cannot be expressed by the merged core request, explicitly reject this scope;
   do not weaken occupancy or expand the kernel in this slice.
4. Return a frozen snapshot containing the typed core request, metadata, opaque
   source scope, schema/lineage and per-node observation digests. Bind every field
   to a canonical logical SHA. Preview delegates to the pure kernel after read
   completion; pure Result freshness stays Not checked. Separate same-query
   freshness returns Current only for equal fresh observations at that read,
   Stale for missing/moved/context/identity or fingerprint changes. SQL/schema/
   busy/deadline/limit/unknown errors propagate without a freshness success or
   partial snapshot. External graph/lock authority remains supplied/not stored.
   An optional current-review argument rejects query/graph/lock edits as Stale
   before I/O; omitted means exactly the retained review, not external graph truth.
5. Reuse100k read units/30s SQL/end deadline/5s busy cap with a stricter8MB adapter
   materialization budget, existing64-node/100-global-Crew source bounds and core
   bounds. These are engineering caps. No DB/WAL physical hashing, init, migrate,
   checkpoint, write, network, UI, HTTP, chain Apply or Publish. Compute retains
   its deterministic work budget; read deadline is not claimed as hard preemption
   of synchronous OS or detached pure work.
   Bound explicit dated review/member/Rig units to8192 before canonicalizing the
   query or opening SQLite, so nested supplied rosters cannot evade source caps.
6. Tests: real synthetic A5→8/A5→2; deterministic order; exact same numeric day/
   half IDs and notes; calendars/actual members/driver/capability/Rig/consent and
   graph/query edits; source revisions outside horizon; known conflicts and
   missing proof; unsupported boundaries; one-connection authorizer/no writes,
   logical equality, integrity/FKs/reopen; concurrent WAL reader; identity/path/
   missing/old/future/corrupt/busy/unknown failures; shared row/byte/deadline caps.
7. Locked restores/formats, full applicable Python/frontend/Rust/.NET, packaged
   sidecar regression, Windows Release/NSIS, privacy/UTF8/links and new-head CI.
   Update actual source/C10/C12 evidence, never mark desktop, chain writer or
   licensed disconnected VM as passed. Draft PR19 for human review, no merge,
   Issue closure, Release/customer data or production action.

UI states/keyboard/Cancel are out of scope because there is no new desktop
entry point. A future API must whitelist projections, sanitize errors and invalidate
reviews when query/edges/locks change; no raw snapshot exposure is authorized.
Remaining risks: graph/lock persistence and production policy remain Proposed;
source budgets may require narrower scope; unrepresentable stale Rig claims need
a separately reviewed core extension. A Current observation never certifies safe
dispatch. Source adapter implementation does not accept customer Demo C/UAT.
