import { journalKey, readJournal } from "./day-editor-state.ts";

type Reader = Pick<Storage, "length" | "key" | "getItem">;
type Pending = {
  kind: "DayEditor" | "DatabaseRecoveryHint";
  profile_id: string | null;
  request_id: string;
};
export type MaintenanceObservation = {
  format: "rigarus-maintenance-observation-v1";
  profile_id: string;
  claimed_store_id: string | null;
  origin:
    | "http://tauri.localhost"
    | "https://tauri.localhost"
    | "tauri://localhost"
    | "Unknown";
  read_status: "Observed" | "Unreadable" | "Changed" | "Invalid";
  coverage: "KnownKeysOnly";
  unknown_keys: boolean;
  pending: Pending[];
};
const uuid = (s: string) =>
  /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(s);
const prefix = "rigarus.day-editor.pending.v1.";
const hint = "rigarus.synthetic-database-recovery.v1";
const preferences = new Set([
  "rigarus.guided-tour.v1",
  "rigarus.appearance.v1",
]);

/** Negative read evidence only. Never an authoritative empty-store verdict. */
export function observeMaintenance(
  storage: () => Reader,
  profile: string,
  origin: string,
  claimedStore: string | null = null,
): MaintenanceObservation {
  if (!uuid(profile) || (claimedStore !== null && !uuid(claimedStore)))
    throw Error("Invalid observation identity");
  const report: MaintenanceObservation = {
    format: "rigarus-maintenance-observation-v1",
    profile_id: profile,
    claimed_store_id: claimedStore,
    origin: [
      "http://tauri.localhost",
      "https://tauri.localhost",
      "tauri://localhost",
    ].includes(origin)
      ? (origin as MaintenanceObservation["origin"])
      : "Unknown",
    read_status: "Observed",
    coverage: "KnownKeysOnly",
    unknown_keys: false,
    pending: [],
  };
  let invalid = false;
  try {
    const source = storage();
    const keys = () => {
      const count = source.length;
      if (!Number.isSafeInteger(count) || count < 0 || count > 128)
        throw Error("Observation limit");
      const result: string[] = [];
      for (let i = 0; i < count; i++) {
        const key = source.key(i);
        if (key === null || key.length > 256 || result.includes(key))
          throw Error("Uncertain storage keys");
        result.push(key);
      }
      return result.sort();
    };
    const before = keys();
    const values = new Map<string, string | null>();
    for (const key of before) {
      const text = source.getItem(key);
      if (text !== null && text.length > 64000)
        throw Error("Observation limit");
      values.set(key, text);
      if (key.startsWith(prefix)) {
        const identity = key.slice(prefix.length);
        try {
          if (!uuid(identity)) throw Error("Invalid journal identity");
          const pending = readJournal(
            { getItem: (k) => (k === journalKey(identity) ? text : null) },
            identity,
          );
          if (pending)
            report.pending.push({
              kind: "DayEditor",
              profile_id: identity,
              request_id: pending.request_id,
            });
        } catch {
          invalid = true;
        }
      } else if (key === hint && text !== null) {
        try {
          const value = JSON.parse(text);
          if (
            !value ||
            value.version !== 1 ||
            !uuid(value.source_root_id) ||
            !uuid(value.request_id)
          )
            throw Error("Invalid retained hint");
          report.pending.push({
            kind: "DatabaseRecoveryHint",
            profile_id: null,
            request_id: value.request_id,
          });
        } catch {
          invalid = true;
        }
      } else if (!preferences.has(key)) {
        report.unknown_keys = true;
      }
    }
    if (
      JSON.stringify(before) !== JSON.stringify(keys()) ||
      before.some((k) => source.getItem(k) !== values.get(k))
    )
      report.read_status = "Changed";
    else if (invalid) report.read_status = "Invalid";
  } catch {
    report.read_status = "Unreadable";
  }
  return report;
}
