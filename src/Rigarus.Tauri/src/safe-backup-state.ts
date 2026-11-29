/** Only managed UUIDs cross IPC. Backup verification never enables restoration. */
export type BackupEntry = {
  backup_id: string;
  size: number;
  modified_utc: string;
  validation_status: "Unverified";
};
export type BackupManifest = {
  backup_format: "rigarus-sqlite-backup-v1";
  backup_id: string;
  created_utc: string;
  application_version: "0.1.0";
  build_commit: string;
  database: {
    schema_version: 21;
    migration_ids: string[];
    profile_id: string;
    schema_sha256: string;
    logical_sha256: string;
  };
  coverage: {
    database: "Included";
    attachments: "NotImplemented";
    recovery_files: "ExcludedUnapproved";
    disaster_recovery_complete: false;
  };
  encryption: "NoneSyntheticOnly";
  members: { path: "data/rigarus.db"; size: number; sha256: string }[];
  restore_compatibility: string;
};
export type BackupInspection = {
  backup_id: string;
  archive_size: number;
  archive_sha256: string | null;
  validation_status: "MetadataOnly" | "Verified";
  manifest: BackupManifest;
};
export type BackupJob = {
  request_id: string;
  backup_id: string;
  kind: "Create" | "Verify";
  state: "Queued" | "Running" | "Committed" | "Cancelled" | "Failed";
  phase: string;
  error: string | null;
  inspection: BackupInspection | null;
};
export type BackupContext = {
  protocol: 1;
  profile_id: string;
  application_version: "0.1.0";
  build_commit: string;
  creation_enabled: boolean;
  coverage: BackupManifest["coverage"];
  backups: BackupEntry[];
  job: BackupJob | null;
  inspection: BackupInspection | null;
};
export type BackupOperation = { id: string; profile: string };
export const backupActive = (job: BackupJob | null) =>
  job?.state === "Queued" || job?.state === "Running";
export function backupResult(
  context: BackupContext,
  expected?: BackupOperation,
): BackupContext {
  // Rust validates the complete bounded contract before IPC returns. Retain an
  // additional UI binding so late status from another selection cannot certify it.
  if (
    expected &&
    (context.profile_id !== expected.profile ||
      context.job?.request_id !== expected.id)
  )
    throw new Error(
      "Backup operation identity changed. Keep the original operation ID.",
    );
  if (
    context.protocol !== 1 ||
    context.coverage.disaster_recovery_complete !== false
  )
    throw new Error("Unsupported backup coverage. No success certified.");
  return context;
}
export function backupMessage(job: BackupJob): string {
  switch (job.state) {
    case "Committed":
      return `${job.kind === "Create" ? "Backup created and verified" : "Backup verified"}. Database only; not a complete disaster-recovery package.`;
    case "Failed":
      return `Backup operation failed: ${job.error ?? "UNKNOWN"}. No success certified. Existing backups retained.`;
    case "Cancelled":
      return "Backup operation cancelled. Existing backups retained.";
    default:
      return `${job.kind}: ${job.phase}. Waiting with a bounded operation deadline.`;
  }
}
