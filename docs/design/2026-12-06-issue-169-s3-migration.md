# S3 three-table compatibility migration — design review

**Design/pre-implementation review only. S3 execution is NOT APPROVED.**
Baseline `1b66e307401395a2810a4b567a38c5302837319d`, December6,2026;
public repository, branch `codex/issue-169-s3-migration-design` in an isolated
worktree. Root README/untracked owner work and all previous evidence are preserved.

## Design Compliance Checklist

[Owner7462328351](https://github.com/Winfred01/rigarus-offline-dispatch-scheduler/issues/169#issuecomment-7462328351)
accepts S2 **with conditions, FreshOfflineLab evidence only**, and authorizes
this S3 documentation/source/architecture review. It does not authorize even
synthetic DDL. PR195/196/197 are human-merged; merged-main CI332 is SUCCESS.
Earlier Pending labels in PR180/193 retain their historical meaning.168 and
D1–D5/S1–D5 decisions are not reopened; PR A and175 are not unlocked.

| Source actually reviewed | Revision at baseline | Relevant scope |
| --- | --- | --- |
| AGENTS / DEV-DESIGN-CHECKLIST |880c79b /d3b9bea| Current authorization, source identity, design-first, human merge |
|00 plan /10 decisions |f03594c| Current employee split, separate gates; dated historical entries versus latest owner decision |
|09 delivery /05 acceptance |73f5813| Engineering/installed/UAT/production separation; day/history/backup acceptance |
|02 architecture /03 data |c98e6df /b20bd30| FullDay/Legacy typed identity, staffing snapshots, current required HomeCrew, migration history |
|07 security /ADR002 |c98e6df| Database-only Online Backup and excluded external recovery state |
| December4 migration review /owner choices |e4cc2bf| Rebuild, external triggers, proposed models and conditional D6 |
| S1 offline /Employee Save |f5d327e| FK-before-BEGIN boundary; future Employee-specific aggregate/receipt |
| S2 base /output report |93e5838 /8bf7b00| Actual held/resource/failure evidence and its limits |
| schema_registry /backup_format |52de88b| Frozen21/v1, exact versus historical Manifest validation |
| storage /day_migration /daily_weekend_migration |f6daaff /681bb6f /7604d2a| Actual constraints, indexes, direct and external dependencies |
| compatibility /maintenance_attestation /day_backup |1e616e7 /1e616e7 /f57a775| Real lease, S2 typed FK1/query-only1, backup reader/verification |
| roster API/store/types, employee-week-data, driver/capability/calendar migrations; historical .NET initializer |Current baseline source| Nullable consumers, incoming references, independently committing Save and old-client limits |
| Live169/175/167 and PR195/196/197 |December6 live reads| Current requirements and explicit implementation boundaries |

Local ignored source ledger records SHA256, last-changing full revision, checkout
mtime UTC and read UTC for required sources. Checkout mtimes are not approval
dates. Reads select the affected sections of the large historical repository
documents, not a claim of new acceptance of every historical item. No UI/layout
change: original UI figures/DOCX are N/A and not claimed newly inspected.

| Requirement | Authority / present state | Review output |
| --- | --- | --- |
| Three nullable HomeCrew columns, stable history |Confirmed business direction; all three currently NOT NULL| Exact object inventory and single-transaction proposal |
| FK policy before transaction |Confirmed SQLite constraint; S2 cannot perform it| Independent S3 connection and explicit exclusion timeline |
| Frozen21/v1 versus future N |Confirmed preservation; N not assigned| Separate lab descriptor and future archive policy |
| Fresh versus used profiles |S2 accepted only for finite fresh actors| Separate S3-A/S3-B; unknown actors refuse |
| Employee Save/skills |Existing design only| Dependency review, no business code/table additions |
| S3 execution, S3-A tests |Not authorized| Every new execution case remains NOT RUN |

## Implementation Plan — documents only

1. Read exact current constraints, all schema dependencies and C0/C1/S2 lifetimes;
   compare SQLite primary documentation. No database, initializer or probe run.
2. Specify independent connection/FK policy, continuous external admission,
   writer-reservation boundaries, backup readers and COMMIT limitations.
3. Record exact copied fields/objects/sequence preservation, version/backup
   boundaries, Unknown and two-reopen classification.
4. Deliver this architecture, a separate schema inventory, future acceptance
   matrix and precise S3-A owner implementation decision sheet. No source,
   migration, registry, runtime, workflow or automation changes.
5. Check strict UTF8, local links, Markdown/whitespace/diff and staged privacy;
   commit/push Docs-only Draft PR and update169. No manual build/product/native
   test or CI dispatch. Record automatically triggered CI honestly and separately.

The protocol, matrix and implementation decision below are proposals for review,
not a callable migration entry point. All global states stay false:
`migration_allowed=false`, `preparation_allowed=false`, `Verified Quiescent=false`.
