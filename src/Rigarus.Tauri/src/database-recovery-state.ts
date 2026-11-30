export type RecoveryJob = {
  request_id: string;
  kind: "Checkpoint" | "Restore";
  phase: string;
  state: string;
  source_root_id: string;
  target_root_id: string | null;
  safety_backup_id: string | null;
  safety_sha256: string | null;
  before_logical_sha256: string | null;
  after_logical_sha256: string | null;
  recovered_profile_id: string | null;
  error: string | null;
};
export type DatabaseProof = {
  profile_id: string;
  logical_sha256: string;
  schema_version: 21;
  schema_sha256: string;
  migration_ids: string[];
};
export type RecoveryPlan = {
  format: string;
  lab_id: string;
  source_root_id: string;
  target_root_id: string;
  source_backup_id: string;
  source_archive_sha256: string;
  eligibility_sha256: string;
  source_database: DatabaseProof;
  target_database: DatabaseProof;
  build_commit: string;
  synthetic_only: true;
  production_restore: false;
  disaster_recovery_complete: false;
  plan_fingerprint: string;
};
export type RecoveryContext = {
  protocol: string;
  enabled: true;
  synthetic_only: true;
  production_restore: false;
  disaster_recovery_complete: false;
  build_commit: string;
  source_root_id: string;
  targets: { root_id: string; label: string; original_profile_id: string }[];
  checkpoints: {
    backup_id: string;
    source_profile_id: string;
    archive_sha256: string;
  }[];
  plan: RecoveryPlan | null;
  job: RecoveryJob | null;
  error: null;
};
const uuid = /^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/;
export const recoveryTerminal = (job: RecoveryJob | null) =>
  !!job &&
  ["Committed", "RolledBack", "Rejected", "Cancelled"].includes(job.phase);
export const originalResolved = (
  job: RecoveryJob | null | undefined,
  original: string | null,
) =>
  !original || (!!job && job.request_id === original && recoveryTerminal(job));

export function recoveryTransition(
  value: RecoveryContext,
  previous: RecoveryContext | undefined,
  original: string | null,
  action: string,
): RecoveryContext {
  if (action === "context") return value;
  return {
    ...value,
    targets: previous?.targets ?? value.targets,
    checkpoints: previous?.checkpoints ?? value.checkpoints,
    job:
      value.job ??
      (action === "prepare" &&
      previous &&
      originalResolved(previous.job, original)
        ? previous.job
        : null),
  };
}
// Rust verifies the entire bounded response first. Repeat identity and safety
// assertions at the UI boundary, especially for an original uncertain request.
export function recoveryResult(
  v: RecoveryContext,
  original?: string,
): RecoveryContext {
  if (
    !v ||
    v.protocol !== "rigarus-synthetic-db-desktop-v1" ||
    v.enabled !== true ||
    v.synthetic_only !== true ||
    v.production_restore !== false ||
    v.disaster_recovery_complete !== false ||
    v.error !== null ||
    !uuid.test(v.source_root_id) ||
    (original && v.job?.request_id !== original)
  )
    throw new Error(
      "Recovery response not certified. Retain the original request.",
    );
  if (
    v.job?.phase === "Committed" &&
    v.job.kind === "Restore" &&
    (!v.job.safety_backup_id ||
      !v.job.safety_sha256 ||
      !v.job.after_logical_sha256 ||
      !v.job.recovered_profile_id)
  )
    throw new Error("Incomplete recovery proof.");
  return v;
}
export const recoveryPreference = "rigarus.synthetic-database-recovery.v1";
export function retainedRequest(
  raw: string | null,
  root: string,
): string | null {
  try {
    const v = JSON.parse(raw ?? "null");
    return v &&
      Object.keys(v).length === 3 &&
      v.version === 1 &&
      v.source_root_id === root &&
      uuid.test(v.request_id)
      ? v.request_id
      : null;
  } catch {
    return null;
  }
}
