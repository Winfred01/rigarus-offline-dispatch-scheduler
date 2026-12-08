import type { SavedVisit } from "./workbench-state";

const positiveId = (value: unknown): value is number =>
  Number.isSafeInteger(value) && (value as number) > 0;
const object = (value: unknown): value is Record<string, unknown> =>
  !!value && typeof value === "object" && !Array.isArray(value);
const text = (value: unknown): value is string => typeof value === "string";
const date = (value: unknown): value is string =>
  text(value) &&
  /^\d{4}-\d{2}-\d{2}$/.test(value) &&
  Number.isFinite(Date.parse(value + "T00:00:00Z")) &&
  new Date(value + "T00:00:00Z").toISOString().slice(0, 10) === value;

function validVisit(
  row: unknown,
  start: string,
  end: string,
): row is SavedVisit {
  if (!object(row)) return false;
  return (
    (row.record_kind === "FullDayDraft" ||
      row.record_kind === "LegacyHalfDay") &&
    [row.id, row.revision, row.work_item_id, row.project_id, row.crew_id].every(
      positiveId,
    ) &&
    date(row.local_date) &&
    row.local_date >= start &&
    row.local_date <= end &&
    (row.record_kind === "FullDayDraft"
      ? row.slot === null
      : ["AM", "PM"].includes(String(row.slot))) &&
    [
      row.crew_name,
      row.notes,
      row.job_number,
      row.site_id,
      row.site_name,
      row.work_type,
      row.compatibility_status,
    ].every(text) &&
    typeof row.staffing_configured === "boolean" &&
    Array.isArray(row.workers) &&
    row.workers.length <= 10000 &&
    row.workers.every(
      (w) =>
        object(w) &&
        positiveId(w.id) &&
        text(w.name) &&
        (w.home_crew_id === null || positiveId(w.home_crew_id)) &&
        typeof w.active === "boolean",
    ) &&
    new Set(row.workers.map((w) => w.id)).size === row.workers.length &&
    (row.actual_rig_id === null || positiveId(row.actual_rig_id)) &&
    typeof row.rig_context_stale === "boolean" &&
    row.validation_status === "Pending" &&
    row.applyable === false &&
    row.publishable === false &&
    Array.isArray(row.checks) &&
    row.checks.length <= 10000 &&
    row.checks.every(
      (c) =>
        object(c) &&
        text(c.check) &&
        text(c.state) &&
        Array.isArray(c.reasons) &&
        c.reasons.every(text),
    )
  );
}

// Validate the complete week before selecting a person: a bad row must never
// turn a failed/incomplete source into an apparently clear personal week.
export function readEmployeeWeek(
  value: unknown,
  start: string,
  end: string,
): SavedVisit[] {
  if (
    !date(start) ||
    !date(end) ||
    start > end ||
    Date.parse(end) - Date.parse(start) > 6 * 86400000 ||
    !object(value) ||
    value.start_date !== start ||
    value.end_date !== end ||
    value.readonly !== true ||
    value.validation_status !== "Pending" ||
    value.applyable !== false ||
    value.publishable !== false ||
    !text(value.view_fingerprint) ||
    !/^[a-f0-9]{64}$/.test(value.view_fingerprint) ||
    !Array.isArray(value.records) ||
    value.records.length > 100000 ||
    !value.records.every((row) => validVisit(row, start, end))
  )
    throw Error(
      "Employee week is incomplete or has the wrong context. Reload to retry.",
    );
  const rows = value.records as SavedVisit[];
  if (new Set(rows.map((r) => `${r.record_kind}:${r.id}`)).size !== rows.length)
    throw Error(
      "Employee week contains duplicate typed records. Reload to retry.",
    );
  return rows;
}

// Home Crew is reference data, never dated membership. Keep both ID namespaces.
export function employeeVisits(
  rows: SavedVisit[],
  employeeId: number,
  days: string[],
) {
  return rows
    .filter(
      (r) =>
        positiveId(employeeId) &&
        days.includes(r.local_date) &&
        r.staffing_configured &&
        r.workers.some((w) => w.id === employeeId),
    )
    .sort(
      (a, b) =>
        a.local_date.localeCompare(b.local_date) ||
        a.record_kind.localeCompare(b.record_kind) ||
        (a.slot ?? "").localeCompare(b.slot ?? "") ||
        a.crew_id - b.crew_id ||
        a.id - b.id,
    );
}

export const employeeSlot = (row: SavedVisit) =>
  row.record_kind === "FullDayDraft" ? "Full Day" : `Legacy ${row.slot}`;
export const employeeRig = (row: SavedVisit) =>
  row.actual_rig_id === null
    ? "Not assigned"
    : `#${row.actual_rig_id}${row.rig_context_stale ? " · Context stale — needs review" : " · Recorded, validation pending"}`;
