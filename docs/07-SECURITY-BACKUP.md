# Local data and backup

Runtime data belongs to the operator's local Windows profile. Keep the database, its WAL sidecars, attachments and diagnostic files out of GitHub and shared demo packages. Commit fictional source fixtures only. The CI privacy gate checks tracked paths and common secret formats. Review staged text and synthetic inputs for customer information as well.

Issue #152 adds managed, verification-only database snapshots under the controlled profile's `backups/` directory. Creation is limited to explicitly enabled isolated synthetic profiles; production encryption and complete recovery policy remain unapproved. Data → Backups lists files, inspects metadata, creates a consistent snapshot and independently verifies it. There is no Restore, Replace or Delete action. #153 owns future whole-database recovery.

Capture reserves SQLite's writer slot with `BEGIN IMMEDIATE`, drains existing writers, then copies a pinned read observation using SQLite Online Backup API. The reservation blocks other SQLite writers, including legacy connections; timeout fails closed. No source DML, DDL, migration, checkpoint or repair is performed. Main-file/WAL/SHM copying is prohibited. Verification compares all schema objects and typed table rows, including sequences, after integrity/FK checks. Budgets apply to pages, time, space, rows, archive structure and response bytes.

Format `rigarus-sqlite-backup-v1` contains only `manifest.json` and `data/rigarus.db`. The strict manifest records UTC, application/build, schema and all migration identities, profile identity, schema/logical digests, member bytes/SHA-256 and explicit coverage. Verify also hashes the entire archive. SHA-256 is not encryption, source authentication or a digital signature. Files are unencrypted synthetic-only material, never suitable for publishing.

There is no implemented attachment/reference model in schema21. Nonempty or unsafe `attachments/` refuses capture rather than claiming inclusion. External Draft Apply/Restore guards, pending journals and receipt archives are excluded and untouched; database receipt/history tables are included. Coverage is therefore always **not a complete disaster-recovery package**. Never inspect the protected #130 D10 scene. Use new synthetic recovery fixtures only.

Staging files are exclusively created, flushed and fully reverified. Same-volume no-overwrite publication preserves existing files. Cancellation is best effort before publication; an already completed backup remains. Only this operation's proven-owned incomplete files may be removed. Interrupted/uncertain material is retained and never listed as a completed backup. There is no automatic retention/deletion, removable export or arbitrary destination selector.

See [format, inventory and failure boundaries](design/2026-11-29-issue-152-safe-backup.md) and [actual qualification evidence](acceptance/2026-11-29-issue-152-safe-backup.md). A verified package is not evidence of successful restoration, customer UAT or production approval.

The [proposed SQLite backup and restore ADR](adr/ADR-002-sqlite-backup-restore.md) defines the maintenance boundary, archive format, recovery procedure and M7 test matrix.

## #153 isolated synthetic database recovery

The separate [recovery contract](design/2026-11-29-issue-153-staged-restore.md) qualifies only fresh registered synthetic A/B roots, exact current build, schema21 and canonical migration/schema objects. A v1 backup remains verification-only. A new, separately issued `rigarus-synthetic-db-eligibility-v1` proof binds its immutable bytes and checkpoint coverage; it is not source authentication or production authorization.

Only a process-local `RIGARUS_DATABASE_RECOVERY_TEST=1` plus exact smoke root and lab registry enables the maintenance worker. The normal sidecar stops before maintenance; root admission guards and exclusive NTFS file handles refuse concurrent data access. A verified Online Backup safety archive precedes staging, checkpoint, closed-image rollback copy and atomic single-file activation. Append-only phase journals retain the original request. Startup reconciles that original request before SQLite initialization; ambiguity blocks writable startup. Source lineage remains explicit after activation into a different synthetic root.

There is no customer restore, migration, attachment promotion or external Draft journal restoration. Old backups, safety archives and rollback evidence are retained. #130 D10 is never inspected. Database-only verification does not qualify full disaster recovery, UAT or release.