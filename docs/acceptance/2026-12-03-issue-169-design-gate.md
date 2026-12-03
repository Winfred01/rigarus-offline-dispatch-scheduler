# #169 employee workflow — design-gate evidence

This is **design preparation**, not implementation or employee-import acceptance.
Current product predecessor: main
`42d217b6baf97f3b902d93b4030d660845f5c0d4`, human merge174.
Design commit `8ec85d2` precedes any product edits; this branch contains no
runtime, test, dependency-lock or migration change. Root unrelated edits remain.

## Completed inspection

- Current168/169/25/28/99, merged174 and current main were rechecked. No explicit
 168stage-one acceptance was found. [Existing matrix](2026-12-02-issue-168-ui-parity.md#acceptance-gates)
 still records PENDING; current product work is BLOCKED, not implicitly approved.
- Required source revisions and original L17/L20 image/text inspection are in the
 [foundation checklist](../design/2026-12-03-issue-169-employees.md).
- Missing Crew is enforced in UI/API/store and three NOT NULL table definitions;
 nullable projection/history/backup compatibility is an implementation dependency,
 not a cosmetic button fix. No production or synthetic schema was migrated here.
- Local SQLite3.50.4 in-memory ALTER COLUMN probe returned the expected syntax
 error and retained its original table definition. This establishes the current
 runtime limitation, not a migration/rollback PASS. Newer syntax was checked
 against SQLite's official documentation; no runtime upgrade was performed.
- Existing XLSX dependency/lock metadata inspected: openpyxl3.1.5 MIT,
 defusedxml0.7.1 PSFL. Employee XLSX parser/packaged qualification is NOT RUN.
- Dedicated [child175](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/175)
 tracks the dependent Create Only bulk slice; no product PR B is created early.

## Actual checks in this session

| Check | Actual result / evidence scope |
| --- | --- |
| Existing Employee API/store suite |4PASS in isolated synthetic fixtures; current positive Home Crew requirement remains, including null rejection. Not an optional-Crew feature pass. |
| Existing Crew roster suite |3PASS, current lifecycle and migration-failure baseline only. |
| Existing project bulk suite |16PASS, current parser/preview/transaction baseline only. Not employee bulk support. |
| New employee/tag/import tests |0executed; E01–E20 are NOT RUN in the [future catalogue](../design/2026-12-03-issue-169-bulk-employees.md#acceptance-catalogue). |
| Markdown UTF8/relative links and staged privacy |PASS:199Markdown files,675relative links,0missing; privacy630staged paths and diff whitespace checks. No originals/raw diagnostics/databases uploaded. |
| Current baseline main CI243 |3/3PASS, [run47070916311](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/actions/runs/47070916311). Historical for this documentation branch; do not call it new-head CI. |
| Current design PR CI |Check exact head/status in the linked PR; not prefilled PASS. |
| New native GUI/screenshots |NOT RUN; no new product UI exists. Original design images are not software captures. |
| New migration/packaged employee import |NOT RUN; no product implementation past the unresolved gate. |
| Qualified offline install/upgrade/OS restart |BLOCKED; no qualified VM was created or used by this task. |

23baseline tests passed,0new feature tests. Product build/locked restore/format
and complete runtime regression are not necessary local checks for these Markdown
changes; repository CI runs its existing full workflow separately. Any green
existing suite cannot change the employee feature cases to PASS.

## Review decisions and next slice

Review168stage acceptance, then the proposed compatible table-rebuild and
backup-version boundary, business-number/name matching and tag normalization.
Product PR A starts only after those gates clear. Product PR B starts from a
new branch of then-latest main containing a human-merged, qualified A. WorkItem
skill requirements and general existing-employee mass updates are separate.

No customer database, production migration, Apply/Restore/Publish switch,
protected130D10, host reboot, merge, Issue closure or new Release operation.
Customer acceptance and production authorization remain separate and unapproved.
