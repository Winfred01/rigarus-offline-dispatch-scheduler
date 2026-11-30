# #86 — current-build Project UIA reinvestigation

## Design Compliance Checklist

Fresh main `30230ad91d09135b7130cc5bb5cb97b025948e59`, public repository,
main Windows200/run46357335510 success. PR157 is human merged/closed; inspected
read-only, not modified. Issue86 Open and all5 comments reread;154 Open/no comments.
Historical90 and151 merged. Root README/Chinese/design edits and other worktrees
preserved. New branch `codex/issue-86-project-dropdown-reinvestigation`.

Sources reopened in this worktree; checkout mtimes2026-11-30T05:22:41Z are recorded
locally and are not authority. Current milestone/143 pilot priority and distinct
engineering/native/customer/production gates remain in force.

| Source | Last-changing revision | Applicable sections |
| --- | --- | --- |
| AGENTS / DEV checklist |880c79b / d3b9bea|Design-First, A/B/C, privacy, independent human-reviewed slices|
| plan00 / playbook09 |a34e315 / 5fc4122|143 preview priority, native/offline/installation gates|
| architecture02 / model03 |c98e6df / b20bd30|legacy working-calendar owner/readiness; schema21, typed daily/legacy data|
| acceptance05 |81424d1|86 original protocol, tour handoff and153 separation|
| decisions10 |c98e6df|A/B/C scope, Project inheritance/Unknown, no new policy|
| 86 input-sequence design |1c23cfd|focus→expanded→value→same-value/collapsed, shared original budget|
| 143 tour qualification |d74c4e5|ec93279 reopened Project text timeout30s, Foreman154 separate|

Original local2026-11-24 UI DOCX was reopened; SHA256
`d8a7c0de16dcbbe3c0a4aafe62ab136b4ef4c58737c2fb6c6d818f7981cf743c`.
Actually viewed L06 image58, paragraphs34–38: Employee Week selector/navigation,
saved actual workers and refresh after selection. It is a concept image, not a
native screenshot or definition of the UIA protocol. Working-calendar legacy
UI and values are taken from current working-calendar.tsx, not invented from
the figure. Raw document/images and source-location metadata stay local.

| Requirement | Current evidence / preserved constraint | Acceptance |
| --- | --- | --- |
| Exact owner |working-owner re-resolved at each stage; final catch identifies explicit context|stage snapshots: real value, RuntimeId, patterns, foreground, current scope/date|
| Choice acknowledgment |main selector already acknowledges expansion before one text send|keep Default30/SlowVm150 total choice budget, one text, Enter at most once, exact final label + Collapsed|
| New vs historical |90 proved protocol gap on old frozen VM package;151 ec93279 failed earlier text acknowledgment|new package/hash/profile and Normal/Hidden outcomes; no inherited PASS or guessed internal cause|
| Preserve data |read-only snapshots, known synthetic calendar writes/history and reopen assertions|integrity/FK/full logical proof, no hidden save retry or unrelated change|
| Diagnostic attribution |last-operation can lag between generic actions|current operation owner at exception boundary; no old tour context assigned to dropdown|
| Classification |A tool / B readiness / C input / D product / E environment / F unresolved|only supported causal claims; confirmed product defect needs separate Issue/plan first|

## Implementation Plan

1. Build/freeze matching Release, sidecar and NSIS from this design commit using
   locked dependencies. Record source and tool SHA, OS/WebView/network and owned
   profile identity. Reuse cache, not old PASS. No DB migration or product change.
2. Run main's current official affected full reopen flow Normal then Hidden in
   fresh profiles, without Foreman154 steps. Keep all raw failures/exits/timing.
   Hidden is a hidden supervisor on the same interactive desktop, not Session0.
3. Create bounded reduced saved-calendar→close/reopen→Employee Week→Working
   Calendars→Project probe using real official functions, preserved final asserts,
   new synthetic roots only. Capture original interaction before changing it.
4. Add necessary diagnostic observations, not speculative behavior: stage/action
   order, fresh owner/window, supported patterns, scope/date, input boundaries,
   exposed options after input/failure; absence in a closed tree means unknown.
   Do not add expensive pre-text child enumeration or arbitrary waits. Separate
   observation timing from an uninstrumented control; log UIA capability limits.
5. Only after repeatable evidence, update this plan and add exact regression
   before a bounded tool fix. Product defect requires an explicit defect Issue
   before React/Tauri changes. If unresolved, retain FAIL/UNKNOWN and deliver
   diagnosis, not a fictitious fix. No Save replay/timeout increase/forced values.
6. Run affected native full/reduced Normal/Hidden, PS5.1 parsing/UIA/choice/harness,
   SQLite/history/reopen and owned-process cleanup; applicable engineering checks,
   staged privacy/UTF8/links and exact-head Windows CI. Independent Draft PR86.
7. Only after PhaseA bounded delivery, refetch main and create independent154
   branch. No merge of A to enable B; never include unmerged A modifications in B.

Initial native cases NOT RUN. Customer UAT/production unapproved, disconnected
VM install/upgrade/OS reboot BLOCKED.153 R13/R14/R19 remain NOT RUN. No130 D10,
157 edits,86/154 combined PR, Release, host/security/license change or production
write gate. All real paths/logs/screenshots/databases remain authorized local only.

## Evidence-driven diagnostic refinement

The untouched full Normal flow passed; untouched Hidden and reduced Normal
reproduced text-acknowledgment timeout at the FIRST Project choice. Later calendar
save/reopen is therefore NOT RUN in those failed cases, not a claimed reopen
failure. One earlier reduced fixture omitted the existing required employee
Level; its setup failure is retained, corrected in a NEW root, not retried Save.
For an independent reopen-only probe, permit an explicitly labelled official
test-API seeded calendar/roster in a new empty owned root, followed by actual
native first-open/close/reopen/Employee Week/Project selection with complete
read-only equality. It does not replace or make the original failed full flow
PASS. No product/UI/choice-protocol or wait-budget change is authorized by this
diagnostic refinement. OS key delivery remains unproven by send-boundary logs.
