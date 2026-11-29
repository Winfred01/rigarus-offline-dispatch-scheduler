import type { SavedKind, SavedTarget } from "./workbench-state";
export type SearchRecord = {
  key: string;
  type: string;
  id: number;
  title: string;
  summary: string;
  destination: string;
  projectId?: number;
  date?: string;
  recordKind?: SavedKind;
  revision?: number;
};
export type SearchVisit = {
  record_kind: SavedKind;
  id: number;
  revision: number;
  work_item_id: number;
  project_id: number;
  crew_id: number;
  crew_name: string;
  local_date: string;
  slot: "AM" | "PM" | null;
  job_number: string;
  site_id: string;
  site_name: string;
  work_type: string;
  notes: string;
};
export type ScheduleSearch = {
  format: "rigarus-schedule-search-v1";
  database_identity: string;
  term: string;
  records: SearchVisit[];
  has_more: boolean;
  readonly: true;
  validation_status: "Pending";
  applyable: false;
  publishable: false;
};
export function scheduleRecords(
  value: ScheduleSearch,
  term: string,
): SearchRecord[] {
  if (
    !value ||
    value.format !== "rigarus-schedule-search-v1" ||
    value.term !== term ||
    !/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(
      value.database_identity,
    ) ||
    value.readonly !== true ||
    value.validation_status !== "Pending" ||
    value.applyable !== false ||
    value.publishable !== false ||
    !Array.isArray(value.records) ||
    value.records.length > 200 ||
    typeof value.has_more !== "boolean"
  )
    throw Error("Saved schedule search has the wrong context. Retry search.");
  const seen = new Set<string>();
  return value.records.map((r) => {
    const key = `${r.record_kind}-${r.id}`;
    if (
      !["FullDayDraft", "LegacyHalfDay"].includes(r.record_kind) ||
      ![r.id, r.revision, r.work_item_id, r.project_id, r.crew_id].every(
        (n) => Number.isSafeInteger(n) && n > 0,
      ) ||
      (r.record_kind === "FullDayDraft"
        ? r.slot !== null
        : !["AM", "PM"].includes(r.slot!)) ||
      seen.has(key)
    )
      throw Error(
        "Saved search record has incomplete typed identity. Retry search.",
      );
    seen.add(key);
    return {
      key,
      type: "Schedule",
      id: r.id,
      recordKind: r.record_kind,
      revision: r.revision,
      title: `${r.job_number} · ${r.work_type} · ${r.local_date} ${r.slot ?? "Full Day"}`,
      summary: `${r.record_kind} #${r.id} · WorkItem #${r.work_item_id} · ${r.site_id} · ${r.site_name} · ${r.crew_name} · Draft revision ${r.revision}${r.notes ? ` · ${r.notes}` : ""} · Validation pending`,
      destination: "Schedule / Job Schedule",
      date: r.local_date,
      projectId: r.project_id,
    };
  });
}
export function searchType(record: SearchRecord, type: string) {
  return (
    type === "All types" ||
    record.type === type ||
    (type === "Full Day Schedule" && record.recordKind === "FullDayDraft") ||
    (type === "Legacy AM/PM Schedule" && record.recordKind === "LegacyHalfDay")
  );
}
export function searchTarget(record: SearchRecord): SavedTarget {
  if (
    record.type !== "Schedule" ||
    !["FullDayDraft", "LegacyHalfDay"].includes(record.recordKind!) ||
    ![record.id, record.revision].every(
      (n) => Number.isSafeInteger(n) && n! > 0,
    ) ||
    !record.date
  )
    throw Error("Search target is incomplete. Search again.");
  return {
    record_kind: record.recordKind,
    id: record.id,
    date: record.date,
    revision: record.revision,
  };
}
export type SearchRead<T> = {
  term: string;
  loading: boolean;
  value?: T;
  error?: string;
};
// One physical IPC read; superseded queries replace the queued query, never queue a storm.
export function latestSearch<T>(
  read: (term: string) => Promise<T>,
  publish: (state: SearchRead<T>) => void,
  clock: {
    schedule: (run: () => void, ms: number) => number;
    cancel: (id: number) => void;
  },
) {
  let epoch = 0,
    running = false,
    timer: number | undefined,
    wanted: { term: string; ticket: number } | undefined;
  const pump = () => {
    if (running || timer !== undefined || !wanted) return;
    const request = wanted;
    wanted = undefined;
    running = true;
    void Promise.resolve()
      .then(() => read(request.term))
      .then((value) => {
        if (epoch === request.ticket)
          publish({ term: request.term, loading: false, value });
      })
      .catch((error) => {
        if (epoch === request.ticket)
          publish({ term: request.term, loading: false, error: String(error) });
      })
      .finally(() => {
        running = false;
        pump();
      });
  };
  const close = () => {
    epoch++;
    wanted = undefined;
    if (timer !== undefined) clock.cancel(timer);
    timer = undefined;
  };
  return {
    close,
    search(term: string) {
      close();
      wanted = { term, ticket: epoch };
      publish({ term, loading: true });
      timer = clock.schedule(() => {
        timer = undefined;
        pump();
      }, 200);
    },
  };
}
