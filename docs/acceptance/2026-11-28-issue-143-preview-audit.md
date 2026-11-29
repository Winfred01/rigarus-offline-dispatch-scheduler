# Issue143 — pre-export pilot capability audit and remaining gates

G04 follow-up: [first-ready guided tour](2026-11-29-issue-142-guided-tour.md)
adds nine actual-module introductions, local dismissal and Help replay. Its
candidate-specific T01–T10 evidence does not qualify the full customer release,
backup/disaster recovery, disconnected install/upgrade/reboot, final accessibility
or UAT. Historical tour-absent entries below remain dated audit observations.

Next G02 follow-up: [typed global search plan](../design/2026-11-29-typed-global-search.md)
adds read-only FullDayDraft/LegacyHalfDay search and revision-bound Locate. The
dated gap table remains historical;142, backup/recovery and actual native/offline/
customer gates stay independent. No production writer or export is enabled.

Further G02 follow-up: [daily calendar/availability desktop evidence](2026-11-29-daily-evidence-desktop.md)
adds read-only Full Day versus raw Legacy comparison, not a production daily
editor. The source audit below remains historical. Global typed daily search,
142, backup/recovery and remaining native/offline/customer gates stay independent.

Follow-up: [Employee Week Full Day/legacy compatibility](2026-11-28-issue-71-full-day-week.md)
addresses only that G02 personal-view gap. The dated audit below remains its
original source snapshot; independent daily Availability/calendar editing,
global Full Day search, backup/recovery, qualification and142 remain separate.
Formal exports are still deferred and no pilot release readiness is inferred.

## Decision, baseline and evidence scope

The project owner's November28 instruction changes priority to existing desktop
improvement → first-run tour142 → Windows/stability qualification → explicitly
approved prerelease → limited customer review/feedback → formal exports. This
permits preparation, not release, real dispatch, final UAT or production writes.
See [decision](../10-CLIENT-DECISIONS.md#confirmed-pre-export-limited-customer-review-priority-november28-2026)
and the [pre-audit Design Compliance Checklist / Implementation Plan](../design/2026-11-28-issue-143-preview-audit.md).

Freshly fetched main: `f66ad8311a310925f18eef3993e10034f18c5152`.
PR140 and141 verified human-merged;141 product commit
`fea97317d5c69ef3999b04e265426ba6c09f9a7d`. Public repository;142/143 Open.
The independent audit branch changes documentation only. Root README/language
changes, original designs, other worktrees and130's blocked D10 state are untouched.
[Main CI](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/46191684010)
was rechecked: three jobs PASS. This is engineering CI, not customer/offline acceptance.

Sources reread: AGENTS880c79b, DEV-DESIGN-CHECKLISTd3b9bea; planning00,
architecture02, model03, acceptance05 at1ee27c3; delivery09 at1bf8341; decisions10
at7532fa9 before this branch's new priority decision. Relevant sections: current
daily/legacy boundaries, schema21/history, Option C/locks, exact recovery and
delivery/human/data gates. Current19 core/source and130 native/fault/variants
records, both guides and142/143/19/130 Issues were checked. Exact source hashes,
Git revisions, checkout UTCmtime and read inventory remain local; checkout times
are not policy versions.

Original local November24 UI DOCX SHA256:
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Read relevant L01–L25/UI39–47 explanatory text; actually viewed original figures
L01(image53),L06(58),L10(62),L12(64),L13(65),L15(67),L17(69),L18(70),L25(77).
These are section/image locators, not verified DOCX page numbers. Prototype
Published history, batch Apply, recurring availability and browser JSON backup
are design concepts, not proof of current Tauri features or confirmed defaults.
Original DOCX/images and raw evidence stay local, excluded from public GitHub.

## Classification and actual desktop capability

Tags are independent: **Implemented** means present in inspected code;
**Tested** always names its layer; **Preview-only** cannot persist that proposed
operation; **Disabled** means an intentional gate or a missing usable entry;
**Deferred** means excluded from this slice/pilot scope. **Broken** requires a
reproduced defect, not missing evidence or a closed safety gate. No fresh runtime
product defect was established by this navigation-only audit. No module below
has been newly customer-accepted. Historical tests are not fresh whole-flow passes.

Frontend paths below are relative to `src/Rigarus.Tauri/src/`; backend paths to
`src/Rigarus.Backend/rigarus_backend/`.

| Capability | Classification | Inspected implementation / evidence and remaining scope |
| --- | --- | --- |
| Project / WorkItem create/edit/search | Implemented; Tested(source/earlier regression, fresh navigation only) | `projects.tsx`, project handlers; actual Projects/list/search/Bulk Add/Assign/Auto-Recommend observed. No new CRUD save round trip in this audit |
| Bulk text/Excel import preview | Implemented; Tested(earlier automated/native records) | `bulk-projects.tsx`, `import-preview.tsx`; staged preview/transaction is not formal report export; not freshly exercised |
| Crew / Employee / Foreman | Implemented; Tested(existing automated evidence) | `roster.tsx`, `employees.tsx`, backend stores/history; no new native edit performed; Foreman approval does not certify dispatch |
| Rig inventory | Implemented; Tested(existing automated evidence) | `rigs.tsx` and inventory store; inventory is distinct from dated actual Rig occupancy/condition approval |
| Driver / Level / professional / actual Rig / weekend checks | Implemented(domain); Preview-only validation; Tested(automated) | Existing daily resource validators; missing evidence remains Pending, known conflicts Blocked. Complete operator evidence-entry workflow is not established |
| Project/Crew working calendars | Implemented(legacy desktop + independent daily backend); Tested(existing evidence) | `working-calendar.tsx` edits AM/PM or paired FullDay slots; daily stores are separate. No equivalent complete independent daily editor confirmed (G02) |
| Employee Availability | Implemented(legacy desktop + independent daily backend); Tested(existing evidence) | `availability.tsx`; Available/Unavailable/Not recorded. Empty is unknown; old slot evidence does not prove a new whole day (G02) |
| Job Schedule / Crew Board | Implemented; Preview-only saved-record workbench; Tested(fresh native navigation/display) | `day-workbench.tsx`; both typed record families observed separately, FullDay1 and Legacy1 coexist. Saved detail/typed Locate have earlier native proof, not a fresh Locate round trip here |
| Employee Week | Implemented(legacy); Full Day coverage Disabled/missing | `employee-week-data.ts` consumes `DraftAssignment[]`; native entry explicitly says Legacy AM/PM compatibility. Synthetic daily actual worker remains unscheduled there; no mixed-view completion claim (G02) |
| Global search | Implemented(master/legacy); Full Day schedule coverage Disabled/missing | `system-tools.tsx` indexes `data.assignments`, not daily records. Project search works separately; typed daily search gap (G02) |
| Auto-Recommend | Implemented; Preview-only; Tested(existing automated/native evidence) | `day-recommendation-preview.tsx`, daily generator/adapter; explicit positive Remaining Days, finish/start ordering, resource reasons. Single WorkItem only |
| A→B→C delay / earlier effort preview | Implemented(internal Python/source); Preview-only; desktop entry Disabled/missing | `replanning.py`, `replanning_snapshot.py`; merged140/141, no chain HTTP/Tauri/UI. Explicit synthetic dependency/lock contract, no inferred production policy (G01) |
| Before/After impact | Implemented(single WorkItem); Preview-only | `impact-preview.tsx` and `impact_preview.py`; exact saved scope/revisions. Multi-WorkItem comparison missing, not implied by backend19 |
| Human candidate selection / locks | Implemented(read-only single-candidate review); production lock management/override Disabled | Selection does not persist/apply; no complete confirmed lock editor or chain lock-override workflow. Explicit supplied kernel locks are not stored operator policy |
| Full Day Draft editor / history | Implemented; synthetic-only writes; normal Save Disabled; Tested(existing regression/native records) | `day-editor.tsx`; create/edit/cancel/actual workers/request recovery and stable revisions. This audit did not enable switches or write Drafts |
| Exact reviewed plan → unconfirmed Draft / versions | Implemented; production writes Disabled | `draft_apply.py`, native journal and versions review; known blockers reject, Pending acknowledgement does not make Passed. Formal dispatch Apply is not enabled |
| Single-version Draft Restore / receipt recovery | Implemented; production Restore Disabled; Tested(dated normal native flow) | `draft_restore.py`, Rust bridge/journal, `draft-restore.tsx`; exact inverse, append history, original key, verified archive. See130 limits below; not whole-database restore or Publish |
| Published version browser / formal Publish | Disabled/missing complete production workflow | L10 concept is not the Draft version inspector; no validated Published/export snapshot demonstrated |
| Settings / Help / errors | Implemented; Tested(source + fresh Help/Escape navigation) | Appearance local preview/cancel; contextual Help observed. Help/guide legacy terminology needs candidate-wide consistency. No fresh Narrator/error-recovery matrix (G08/G09) |
| Whole-database operator backup/recovery | Disabled/missing complete UI; engineering migration backup Implemented | `day_backup.py` consistent verified upgrade backup exists. Data menu is import/demo, not complete safe operator backup/recovery (G07) |
| First-run linear tour / Help replay | Disabled/missing; planned142 | Fresh clean WebView profile opens workbench without tour; no persistent tour implementation/Restart Guided Tour in inspected Help (G04) |
| Formal company/Crew/employee PDF/Excel | Deferred; Disabled | Actual Reports shows Company/Crew PDF unavailable. Pilot excludes formal export; import preview/browser print concepts do not satisfy export |

### Fresh bounded native observation (not full GUI regression)

New owned synthetic profile `native-01`, database exactly `data/rigarus.db`,
identity `994f49a4-f255-498c-986e-9317d9294cd5`. Prepared from the committed141
`ReplanningSnapshotTests` fixture via consistent SQLite backup, not customer data.
No existing Restore request/profile was used. Windows11Pro10.0.26200, network
connected; existing matched141 Release/sidecar, product version0.1.0. Product
source trees match main; no exact-main rebuild or installer run is claimed.

| Reused artifact | SHA256 / condition |
| --- | --- |
| Actual standalone EXE | `372c49c1295158cce903c9185c192e1a191e83e3d175e6e085c2ba767c48380b` |
| Matching sidecar | `836966a0b097549cdd8e7c5a53d287d566c6f0c8148be973e55f54c0f8c97c05` |
| Installer | NOT RUN; no install/upgrade or release-candidate identity assigned |

Only child-process smoke-root and isolated WebView user-data-folder overrides
were set; no editor/Apply/Restore/fault flags, global environment or security
changes. Real Computer Use navigation: Job Schedule → Crew Board → Employee Week
→ Project Management → Reports → contextual Help → Escape → normal application
close. Fresh settled accessibility states confirm the observations above; the
initial Job Schedule screenshot was visually inspected. This is not a complete
screenshot/layout, keyboard, Narrator, CRUD or recovery regression.

PASS normal start/navigation/Help Escape/exit and coherent database equality:
all-table/schema digest before=after
`3f6f799cb7abccab9f1aa52269176b672d71a13bff033499f7f0f3a56e1aecbe`;
identity unchanged; integrity_check=ok, foreign_key_check empty; nine daily and
one legacy row, zero DraftVersions/RestoreVersions/RestoreReceipts unchanged.
No Confirm/Resolve/Replay/Archive or business save executed. Raw observations,
profile and verification files remain local under the ignored audit evidence root.

## Gaps before a truthful customer preview

These are implementation/qualification gaps, not newly confirmed runtime bugs.
Resolve scope and blockers before assigning a release-ready label; do not expand
this documentation PR into all the following modules.

| Gap | Priority / next owner work | Required outcome |
| --- | --- | --- |
| G01 | Next independent19 product slice | Read-only desktop multi-WorkItem Before/After using merged141 coherent sources; explicit dependency/lock/effort provenance, coverage, skipped reasons, protected records, Current/Stale, finish/start comparison and Cancel; no chain Apply |
| G02 | High, scope with owner before pilot freeze | Reconcile daily versus legacy calendars/Availability, Employee Week and global search. Never present legacy absence as daily availability/no assignments; retain typed IDs/AM-PM and unknown evidence. Define which gaps must be implemented versus visibly excluded from this limited pilot |
| G03 | High, pilot preparation | Define supported isolated synthetic-profile/fixture delivery for a computer with no dev tools. Normal master/legacy CRUD is writable while daily gates are closed; do not call the entire application read-only or silently enable engineering flags. Full-day evidence must be reproducibly supplied/reviewed |
| G04 | High,142 after supported entries are settled | Native nine-step first-ready tour, persisted Skip/Finish/close, Help restart, visible progress, safe missing-entry fallback, no business writes, offline/keyboard/focus/Narrator/narrow-window validation |
| G05 | High, bounded130 follow-up | Complete remaining malformed receipt/guard/storage/Rejected/refresh compound cases and accessibility on exact candidate. Preserve specifically refused D10 request/pending/receipt; no retry/bypass |
| G06 | Release gate,35/41/143 | Legally usable disconnected Windows11 x64: new install/first launch, absent-WebView2 offline dependency, upgrade, OS restart and retained data. Current replacement environment unverified; BLOCKED, no license bypass |
| G07 | Release gate,34/143 | Verified consistent operator backup/recovery and rollback procedure, profile identity/schema compatibility and isolated restore proof. Draft Restore is not whole-database disaster recovery |
| G08 | High, guides/Help consistency | This slice corrects obsolete bilingual Restore/status summaries. Next align all candidate instructions, screenshots, legacy prompts and supported workflows; do not imply prototype features exist |
| G09 | Qualification,143/142 | Complete narrow/high-DPI/long-text/keyboard/focus/Narrator and100+ synthetic WorkItems/multi-month performance/error/recovery checks; source aria attributes alone are not a speech pass |
| G10 | Release gate,143 | Candidate version/tag/commit/app/sidecar/installer hashes, bilingual notes/limits/checklist/feedback, public asset privacy review and explicit release approval; none is assigned by this audit |

The existing [130 final-artifact matrix](2026-11-28-issue-130-native-variants.md)
records D01/D13/D17 PASS, D10/D18 BLOCKED and remaining composite cases NOT RUN
at its scope/date. Earlier real fault-injection evidence remains dated separately;
main/source CI does not rerun those native cases. No130 status is upgraded here.

### Concrete next implementation task

Implement **19 read-only desktop chain comparison**, in one new reviewed slice.
First resolve the operator input/review contract for explicit dependencies/locks/
positive remaining days; these are supplied engineering assertions today, not
persisted production policy. Add read-only backend transport/Tauri commands over
the existing coherent snapshot adapter, bounded typed response, request/cancel/
late-response handling, retained review and fresh-source checks. Present all
affected WorkItems with Before/Proposed, calendars/resources/lock conflicts,
coverage, skipped dates and stable finish/start ordering. Incomplete/Blocked/
Stale must stay visibly distinct. Preserve Job Schedule/Crew Board/typed Locate.
No database migration, dependency editor, chain transaction, lock override,
Remaining=0 completion or production switch is implied. Re-read original L12/L13
and the then-current sources before coding; decide exact files/contract/tests in
that slice's Design-First plan, not silently in this audit.

## Tour142 plan (not implemented by this PR)

After actual ready state, first-use welcome through nine steps: Welcome →
Project Management → Crew/People/Rig → Working Calendars/Availability → Job
Schedule/Crew Board/Employee Week/typed Locate → Auto-Recommend → Schedule
Adjustment → Version History/Restore → Help/Settings/next steps. Use actual
English labels, existing compact controls, Previous/Next/Skip/Finish and step/total.
Support Escape/close at every step, visible exit, focus return, keyboard, narrow
window and screen reader. Persist dismissal/completion locally across restarts;
define profile/version/upgrade semantics before coding. Help must restart it.
Never auto-create business data or require login/network. Missing/disabled entries
get honest text, not a dead action: Step7 cannot offer chain practice until its
desktop entry exists; Step8 must disclose synthetic-only writes; Employee Week
must disclose its then-current record coverage. Exports say Future Update.

## Candidate qualification and limited customer checklist

**NOT RELEASE READY.** `v0.1.0-preview.1` remains only a proposed name, not a
version bump/tag/release. No candidate frozen, no actual release approval, no
customer review/sign-off and no production dispatch authorization.

| Candidate requirement | Current status for a future preview candidate |
| --- | --- |
| Exact reviewed commit/version, installer/EXE/sidecar hashes and release notes | NOT RUN; audit baseline/reused artifacts are not a frozen release candidate |
| Complete locked tests/format/types/Windows Release/NSIS/privacy | NOT RUN on future candidate; current main CI3/3 PASS and historical141 independent936+sidecar18 repeats are engineering baselines only |
| Fresh install/start/exit, sidecar lifecycle, first-run tour | NOT RUN; navigation-only start/exit passed, tour absent |
| Qualified disconnected install/WebView2/upgrade/OS reboot/data retention | BLOCKED; qualified licensed replacement VM not established |
| Candidate-specific history/Restore/fault/backup recovery | NOT RUN; existing dated partial proof retained, D10 specific subcase BLOCKED |
| No unresolved release-blocking defects, performance/accessibility | NOT RUN; prioritized gap scope and qualification still required |
| Bilingual instructions, known limits, feedback, safe synthetic bootstrap | NOT RUN as final assets; guides' current-status corrections only |
| Public asset privacy, explicit owner tag/Release approval | NOT RUN / not granted; upload no customer files/DB/backups/original design/raw logs |

Limited review after those gates and explicit approved distribution:

| Step | Customer operation / expected check | Status |
| --- | --- | --- |
| P01 | Install/start approved candidate in authorized synthetic environment; version and hashes match | NOT RUN |
| P02 | Complete/skip/restart tour, then reopen without forced repetition | NOT RUN |
| P03 | Inspect/create only authorized synthetic Project/WorkItem; search/edit/reopen | NOT RUN |
| P04 | Inspect Crew/Employee/Foreman/Rig; distinguish inventory from dated qualification | NOT RUN |
| P05 | Set supported working/availability inputs; unknown remains unknown | NOT RUN |
| P06 | View mixed weekly records, actual staff/Rig/notes and exact typed Locate | NOT RUN |
| P07 | Review explicit Remaining Days and recommendation/resource reasons; no dispatch | NOT RUN |
| P08 | Compare supported multi-item delay/earlier-effort preview, locks, coverage and Cancel; no automatic save | NOT RUN |
| P09 | Inspect Draft history; only use approved supported synthetic recovery scope, preserve uncertain original request | NOT RUN |
| P10 | Close/reopen, verify data; follow tested backup/recovery/help and report feedback | NOT RUN |

For each execution record candidate version/commit/hashes, environment/network,
steps, PASS/FAIL/BLOCKED/NOT RUN, safe local screenshot locator, feedback category
(Bug/Change Request/Question/Training), priority, owner and follow-up. The reviewer
chooses Accepted / Accepted with conditions / Rejected for **this limited scope**;
conditions require owner/due date/retest. None is preselected here. Formal
PDF/Excel, final38 UAT, production data migration/dispatch and39/40 delivery remain
separate. Resume export design after scoped review feedback, preserving validated
Published snapshots and company/Crew/employee layout/typed-record consistency.

## This documentation slice validation

Fresh native bounded observations and SQLite equality PASS as above. Product
builds/full local regression NOT RUN here: Markdown-only changes, no new product
tests or migrations. UTF8/fences/relative links/whitespace/staged privacy and this
branch's Windows CI outcomes are recorded in the Draft PR at exact head. CI
running or succeeded is never substituted for native/offline/customer acceptance.
No merge, Issue closure, tag/Release, export code or production setting change.
