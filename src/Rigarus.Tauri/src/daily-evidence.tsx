import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { localToday, validLocalDate } from "./assignment-fields";
import { weekDays, shiftDay, displayDate } from "./week";
import { Dialog } from "./dialog";
import {
  evidenceText,
  evidenceFor,
  type EvidenceScope,
  type DailyEntry,
  type DailyEvidenceSnapshot,
} from "./daily-evidence-fields";
import type { Crew, Person, Project } from "./workspace-data";

export function EvidenceModes({
  daily,
  onChange,
}: {
  daily: boolean;
  onChange: (daily: boolean) => void;
}) {
  return (
    <div
      className="view-tabs"
      role="group"
      aria-label="Calendar evidence source"
    >
      <button
        id="evidence-mode-daily"
        aria-pressed={daily}
        aria-current={daily ? "page" : undefined}
        onClick={() => onChange(true)}
      >
        Full Day — Daily Evidence
      </button>
      <button
        id="evidence-mode-legacy"
        aria-pressed={!daily}
        aria-current={!daily ? "page" : undefined}
        onClick={() => onChange(false)}
      >
        Legacy AM/PM — Existing Records
      </button>
    </div>
  );
}

export function DailyEvidence({
  employee = false,
  navigation,
}: {
  employee?: boolean;
  navigation?: ReactNode;
}) {
  const [scope, setScope] = useState<EvidenceScope>(
    employee ? "Employee" : "Crew",
  );
  const [crews, setCrews] = useState<Crew[]>([]),
    [projects, setProjects] = useState<Project[]>([]),
    [people, setPeople] = useState<Person[]>([]);
  const [id, setId] = useState(0),
    [search, setSearch] = useState("");
  const [rosterBusy, setRosterBusy] = useState(true),
    [rosterError, setRosterError] = useState(""),
    [rosterRetry, setRosterRetry] = useState(0);
  const [day, setDay] = useState(localToday),
    [jump, setJump] = useState(localToday);
  const [reload, setReload] = useState(0),
    [busy, setBusy] = useState(false);
  const [snapshot, setSnapshot] = useState<{
      key: string;
      value: DailyEvidenceSnapshot;
    }>(),
    [failure, setFailure] = useState<{ key: string; message: string }>();
  const [detail, setDetail] = useState<DailyEntry>();
  const reading = useRef(false);
  const days = weekDays(day),
    validDays = days.filter(validLocalDate),
    start = validDays[0],
    end = validDays.at(-1)!;
  const key = `${scope}/${id}/${start}/${end}`;
  const options =
    scope === "Crew"
      ? crews.map((c) => ({
          id: c.id,
          label: `${c.name} (#${c.id})${c.active ? "" : " · Inactive"}`,
        }))
      : scope === "Project"
        ? projects.map((p) => ({
            id: p.id,
            label: `${p.job_number} · ${p.site_name} (#${p.id})`,
          }))
        : people.map((p) => ({
            id: p.id,
            label: `${p.name} (#${p.id})${p.active ? "" : " · Inactive"} · Home Crew #${p.home_crew_id}`,
          }));
  const current =
    !busy && !rosterBusy && !rosterError && snapshot?.key === key
      ? snapshot.value
      : undefined;
  const error = failure?.key === key ? failure.message : "";
  useEffect(() => {
    let active = true;
    setRosterBusy(true);
    setRosterError("");
    const request = employee
      ? invoke<Person[]>("search_employees", { term: "" }).then((p) => ({
          p,
          c: [] as Crew[],
          w: [] as Project[],
        }))
      : Promise.all([
          invoke<Crew[]>("search_crews", { term: "" }),
          invoke<Project[]>("search_projects", { term: "" }),
        ]).then(([c, w]) => ({ p: [] as Person[], c, w }));
    void request
      .then(({ p, c, w }) => {
        if (active) {
          setPeople(p);
          setCrews(c);
          setProjects(w);
        }
      })
      .catch(() => {
        if (active) {
          setPeople([]);
          setCrews([]);
          setProjects([]);
          setRosterError(
            "Could not load calendar owners. Reload owners to retry.",
          );
        }
      })
      .finally(() => {
        if (active) setRosterBusy(false);
      });
    return () => {
      active = false;
    };
  }, [employee, rosterRetry]);
  useEffect(() => {
    if (!rosterBusy && !rosterError)
      setId((old) =>
        options.some((o) => o.id === old) ? old : (options[0]?.id ?? 0),
      );
  }, [scope, people, crews, projects, rosterBusy, rosterError]);
  useEffect(() => {
    let active = true;
    setSnapshot(undefined);
    setFailure(undefined);
    setDetail(undefined);
    if (!id || rosterBusy || rosterError) {
      setBusy(false);
      return;
    }
    setBusy(true);
    reading.current = true;
    void invoke<DailyEvidenceSnapshot>("read_daily_evidence", {
      scope,
      entityId: id,
      startDate: start,
      endDate: end,
    })
      .then((value) => {
        if (active)
          setSnapshot({ key, value: evidenceFor(value, scope, id, validDays) });
      })
      .catch((e) => {
        if (active) setFailure({ key, message: String(e) });
      })
      .finally(() => {
        if (active) {
          setBusy(false);
          reading.current = false;
        }
      });
    return () => {
      active = false;
    };
  }, [scope, id, start, end, reload, rosterBusy, rosterError]);
  useEffect(() => {
    const refresh = () => {
      if (!document.hidden && !reading.current) setReload((n) => n + 1);
    };
    window.addEventListener("focus", refresh);
    document.addEventListener("visibilitychange", refresh);
    return () => {
      window.removeEventListener("focus", refresh);
      document.removeEventListener("visibilitychange", refresh);
    };
  }, []);
  const move = (next: string) => {
    if (validLocalDate(next)) {
      setDay(next);
      setJump(next);
      setDetail(undefined);
    }
  };
  const caption = employee ? "Employee availability" : "Working calendars";
  return (
    <main className="schedule-page project-master daily-evidence-page">
      <p className="breadcrumb">
        {employee ? "People / Availability" : "Schedule / Working calendars"}
      </p>
      <h1>{caption}</h1>
      {navigation}
      <p>
        <strong>Full Day — Daily Evidence · Read only.</strong> Explicit daily
        assertions and Legacy AM/PM are separate evidence. Two positive
        half-days do not confirm a Full Day.
      </p>
      <div className="week-toolbar">
        {!employee && (
          <label>
            Calendar scope
            <select
              id="daily-evidence-scope"
              value={scope}
              onChange={(e) => {
                setScope(e.target.value as EvidenceScope);
                setId(0);
                setSearch("");
              }}
            >
              <option>Crew</option>
              <option>Project</option>
            </select>
          </label>
        )}
        <button
          aria-label="Previous daily evidence week"
          onClick={() => move(shiftDay(day, -7))}
          disabled={!validLocalDate(shiftDay(day, -7))}
        >
          Previous week
        </button>
        <button onClick={() => move(localToday())}>Today</button>
        <button
          aria-label="Next daily evidence week"
          onClick={() => move(shiftDay(day, 7))}
          disabled={!validLocalDate(shiftDay(day, 7))}
        >
          Next week
        </button>
        <strong>
          {displayDate(start)} – {displayDate(end)}
        </strong>
        <label>
          Jump to local date
          <input
            id="daily-evidence-date"
            value={jump}
            maxLength={10}
            onChange={(e) => setJump(e.target.value)}
          />
        </label>
        <button disabled={!validLocalDate(jump)} onClick={() => move(jump)}>
          Go to daily evidence date
        </button>
      </div>
      {!!jump && !validLocalDate(jump) && (
        <p role="alert">Choose a valid local date (YYYY-MM-DD).</p>
      )}
      <div className="search-controls">
        <label>
          Find {scope.toLowerCase()}
          <input
            id="daily-evidence-search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <label>
          {scope}
          <select
            id="daily-evidence-owner"
            disabled={rosterBusy || !!rosterError || !options.length}
            value={id || ""}
            onChange={(e) => setId(Number(e.target.value))}
          >
            <option value="" disabled>
              Choose {scope.toLowerCase()}
            </option>
            {options
              .filter(
                (o) =>
                  o.id === id ||
                  o.label.toLowerCase().includes(search.toLowerCase()),
              )
              .map((o) => (
                <option key={o.id} value={o.id}>
                  {o.label}
                </option>
              ))}
          </select>
        </label>
        <button
          id="reload-daily-evidence"
          disabled={busy || rosterBusy || !id || !!rosterError}
          onClick={() => setReload((n) => n + 1)}
        >
          Reload daily evidence
        </button>
        <button
          disabled={rosterBusy}
          onClick={() => setRosterRetry((n) => n + 1)}
        >
          Reload owners
        </button>
      </div>
      {!!search &&
        !options.some((o) =>
          o.label.toLowerCase().includes(search.toLowerCase()),
        ) && <p>No matching owners. Current selection retained.</p>}
      <p role="status" aria-live="polite" aria-atomic="true">
        {rosterBusy
          ? "Loading owners…"
          : busy
            ? "Loading daily evidence…"
            : current
              ? `Loaded ${scope} #${id}. Evidence observed at last load; reload after source changes.`
              : !id && !rosterError
                ? options.length
                  ? "Choose an owner to read its daily evidence."
                  : `No ${scope.toLowerCase()} records. Add master records in the existing directory.`
                : ""}
      </p>
      {rosterError && (
        <p role="alert" className="error">
          {rosterError}
        </p>
      )}
      {error && (
        <p role="alert" className="error">
          Source Error: {error} No working capacity or availability was assumed.
        </p>
      )}
      <div
        className="week-scroll"
        role="region"
        aria-label={`${scope} daily and legacy evidence calendar`}
        tabIndex={0}
        aria-busy={busy || rosterBusy}
      >
        <table className="week-grid availability-grid">
          <thead>
            <tr>
              <th scope="col">
                {scope} ·{" "}
                {options.find((o) => o.id === id)?.label ?? "Choose owner"}
              </th>
              {days.map((d, i) => (
                <th
                  key={d || i}
                  scope="col"
                  className={i === 0 || i === 6 ? "weekend" : ""}
                >
                  {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"][i]}
                  <br />
                  {validLocalDate(d)
                    ? displayDate(d)
                    : "Outside supported dates"}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(["Full Day", "Legacy AM", "Legacy PM"] as const).map((row) => (
              <tr key={row}>
                <th scope="row">{row}</th>
                {days.map((d, i) => {
                  const entry = current?.entries.find(
                    (e) => e.local_date === d,
                  );
                  const half =
                    row === "Legacy AM" ? entry?.legacy_am : entry?.legacy_pm;
                  return (
                    <td
                      key={d || i}
                      className={i === 0 || i === 6 ? "weekend" : ""}
                    >
                      {!validLocalDate(d) ? (
                        "Outside supported dates"
                      ) : !entry ? (
                        <span>
                          {error || rosterError
                            ? "Evidence unavailable"
                            : id
                              ? "Loading…"
                              : "Choose owner"}
                        </span>
                      ) : row === "Full Day" ? (
                        <div
                          className={`daily-evidence-cell working-${entry.state}`}
                        >
                          <strong>{evidenceText(entry.state)}</strong>
                          <small>
                            Review: {entry.review_status}
                            {entry.review_status === "Current"
                              ? " (at load)"
                              : ""}
                          </small>
                          <small>
                            {entry.source === "DailyEvidence"
                              ? `Daily revision ${entry.revision}`
                              : "No daily record"}
                          </small>
                          <button
                            id={`daily-evidence-${d}`}
                            aria-label={`${d} Full Day ${evidenceText(entry.state)}, ${entry.review_status}; view evidence`}
                            onClick={() => setDetail(entry)}
                          >
                            View evidence
                          </button>
                        </div>
                      ) : (
                        <div
                          className={`daily-evidence-cell working-${half!.state}`}
                        >
                          <strong>{evidenceText(half!.state)}</strong>
                          <small>
                            {half!.revision === null
                              ? "No legacy record"
                              : `Legacy revision ${half!.revision}`}
                          </small>
                        </div>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {current && (
        <p>
          Owner daily revision {current.revision}; Legacy source revision{" "}
          {current.legacy_revision}. Read-only observation, not a resource
          reservation.
        </p>
      )}
      <p>
        {employee
          ? "Home Crew does not prove attendance. Available is not approved leave, driver eligibility or weekend consent."
          : "Every WorkItem inherits its Project calendar. Crew and Project are checked independently; Working in one does not establish the other."}{" "}
        Calendar and availability evidence never certifies personnel, drivers,
        skills, Rig or dispatch safety. Validation Pending · Apply=false ·
        Publish=false.
      </p>
      {detail && current && (
        <Dialog
          title={`Daily evidence · ${scope} #${id} · ${detail.local_date}`}
          onClose={() => setDetail(undefined)}
        >
          <dl className="record-detail">
            <dt>Resolved Full Day</dt>
            <dd>{evidenceText(detail.state)}</dd>
            <dt>Review status</dt>
            <dd>{detail.review_status} · observed at load</dd>
            <dt>Recorded daily assertion</dt>
            <dd>{evidenceText(detail.recorded_state)}</dd>
            <dt>Source</dt>
            <dd>
              {detail.source} · change {detail.change_id ?? "Not recorded"} ·
              daily revision {detail.revision ?? "Not recorded"}
            </dd>
            <dt>Legacy review acknowledged</dt>
            <dd>
              {detail.legacy_reviewed
                ? "Yes — receipt may still be Stale"
                : "No"}
            </dd>
            <dt>Legacy AM</dt>
            <dd>
              {evidenceText(detail.legacy_am.state)} · change{" "}
              {detail.legacy_am.change_id ?? "Not recorded"} · revision{" "}
              {detail.legacy_am.revision ?? "Not recorded"}
            </dd>
            <dt>Legacy PM</dt>
            <dd>
              {evidenceText(detail.legacy_pm.state)} · change{" "}
              {detail.legacy_pm.change_id ?? "Not recorded"} · revision{" "}
              {detail.legacy_pm.revision ?? "Not recorded"}
            </dd>
            <dt>Notes</dt>
            <dd className="preserve-lines">{detail.notes || "—"}</dd>
            <dt>Database identity</dt>
            <dd>{current.database_identity}</dd>
          </dl>
          <p>
            No changes are saved. A Current review receipt is not dispatch
            approval.
          </p>
          <button onClick={() => setDetail(undefined)}>
            Back to daily evidence
          </button>
        </Dialog>
      )}
    </main>
  );
}
