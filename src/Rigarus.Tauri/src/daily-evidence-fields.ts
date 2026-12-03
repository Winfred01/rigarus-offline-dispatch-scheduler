export type EvidenceScope = "Crew" | "Project" | "Employee";
export type EvidenceState =
  "Working" | "NotWorking" | "Available" | "Unavailable" | "Unknown";
export type HalfEvidence = {
  state: EvidenceState;
  change_id: number | null;
  revision: number | null;
};
export type DailyEntry = {
  local_date: string;
  state: EvidenceState;
  recorded_state: EvidenceState | null;
  review_status: "Current" | "Stale" | "Needs Review" | "Not recorded";
  needs_review: boolean;
  known_blocked: boolean;
  legacy_reviewed: boolean;
  change_id: number | null;
  revision: number | null;
  notes: string;
  source: "DailyEvidence" | "NoDailyEvidence";
  legacy_am: HalfEvidence;
  legacy_pm: HalfEvidence;
};
export type DailyEvidenceSnapshot = {
  format: "rigarus-daily-evidence-desktop-v1";
  database_identity: string;
  scope: EvidenceScope;
  entity_id: number;
  start_date: string;
  end_date: string;
  revision: number;
  legacy_revision: number;
  entries: DailyEntry[];
  readonly: true;
  validation_status: "Pending";
  applyable: false;
  publishable: false;
};
export function evidenceText(state: EvidenceState | null): string {
  return state === null || state === "Unknown"
    ? "Not recorded / Unknown"
    : state === "NotWorking"
      ? "Not Working"
      : state;
}
// Rust validates the full response; this guard additionally binds the rendered
// selection/range and prevents a malformed/mock/late IPC value becoming a clear week.
export function evidenceFor(
  value: DailyEvidenceSnapshot,
  scope: EvidenceScope,
  id: number,
  days: string[],
  monthly = false,
) {
  const allowed =
    scope === "Employee"
      ? ["Available", "Unavailable", "Unknown"]
      : ["Working", "NotWorking", "Unknown"];
  if (
    !value ||
    value.format !== "rigarus-daily-evidence-desktop-v1" ||
    !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(
      value.database_identity,
    ) ||
    value.scope !== scope ||
    value.entity_id !== id ||
    value.start_date !== days[0] ||
    value.end_date !== days.at(-1) ||
    value.readonly !== true ||
    value.validation_status !== "Pending" ||
    value.applyable !== false ||
    value.publishable !== false ||
    !Array.isArray(value.entries) ||
    value.entries.length !== days.length ||
    days.length > (monthly ? 31 : 7) ||
    (monthly &&
      (scope !== "Employee" ||
        days[0]?.slice(0, 7) !== days.at(-1)?.slice(0, 7))) ||
    !days.length ||
    !value.entries.every(
      (e, i) =>
        e &&
        e.local_date === days[i] &&
        allowed.includes(e.state) &&
        ["Current", "Stale", "Needs Review", "Not recorded"].includes(
          e.review_status,
        ) &&
        typeof e.needs_review === "boolean" &&
        typeof e.known_blocked === "boolean" &&
        e.known_blocked === (e.state === allowed[1]) &&
        e.needs_review ===
          (e.state === "Unknown" ||
            e.review_status === "Stale" ||
            e.review_status === "Needs Review") &&
        e.legacy_am &&
        allowed.includes(e.legacy_am.state) &&
        e.legacy_pm &&
        allowed.includes(e.legacy_pm.state) &&
        (!allowed.slice(0, 1).includes(e.state) ||
          (e.review_status === "Current" &&
            e.recorded_state === e.state &&
            e.source === "DailyEvidence")),
    )
  )
    throw Error(
      "Daily evidence has the wrong context or is incomplete. Reload to retry.",
    );
  return value;
}
