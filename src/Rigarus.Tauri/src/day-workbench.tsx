import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState } from "react";
import type { ScheduleView } from "./schedule";
import { ScheduleNavigation } from "./schedule-navigation";
import { assignmentWorkItem } from "./project-assignment";
import type { AssignmentSeed } from "./assignment-fields";
import { Dialog } from "./dialog";
import { DayRecommendationPreview } from "./day-recommendation-preview";
import { DayEditor } from "./day-editor";
import { DraftConfirmation } from "./draft-confirmation";
import { DraftRestore } from "./draft-restore";
import type { DraftReceipt } from "./draft-confirmation-state";
import type { DraftRecord } from "./day-editor-state";
import { PreviewEpoch, reasonLabel } from "./day-preview-state";
import { localToday, validLocalDate } from "./assignment-fields";
import { dayNumber, displayDate, shiftDay } from "./week";
import { scheduleWindow, visibleVisits } from "./schedule-window";
import { locateScroll, createLocateCue } from "./schedule-locate";
import {
  savedKey,
  savedKind,
  locateRevision,
  weekRange,
  revealTypedFilters,
  visitsForCell,
  activeProblems,
  type SavedVisit,
  type SavedKind,
  type SavedTarget,
} from "./workbench-state";
type Work = {
  id: number;
  project_id: number;
  job_number: string;
  site_id: string;
  site_name: string;
  type: string;
};
type Weekly = {
  start_date: string;
  end_date: string;
  crews: { id: number; name: string; type: string; active: boolean }[];
  work_items: Work[];
  people: SavedVisit["workers"];
  records: SavedVisit[];
  readonly: true;
  validation_status: "Pending";
  applyable: false;
  publishable: false;
  view_fingerprint: string;
  target?: { record_kind: SavedKind; id: number; revision: number };
};
function validResult(value: Weekly) {
  return (
    value.readonly === true &&
    value.validation_status === "Pending" &&
    value.applyable === false &&
    value.publishable === false &&
    Array.isArray(value.records) &&
    value.records.every(
      (r) =>
        savedKind(r.record_kind) &&
        r.validation_status === "Pending" &&
        r.applyable === false &&
        r.publishable === false &&
        validLocalDate(r.local_date),
    )
  );
}
export function DayWorkbench({
  view,
  onView,
  day,
  onDay,
  target,
  onLegacy,
  assignmentSeed,
  onSeedConsumed,
}: {
  view: ScheduleView;
  onView: (v: ScheduleView) => void;
  day: string;
  onDay: (d: string) => void;
  target?: SavedTarget;
  onLegacy: () => void;
  assignmentSeed?: AssignmentSeed;
  onSeedConsumed: () => void;
}) {
  const [span, setSpan] = useState<1 | 4 | "gantt">(1);
  const [weeks, setWeeks] = useState(12);
  const range = scheduleWindow(day, span === "gantt" ? weeks : span),
    rangeKey = `${range.start}/${range.end}`;
  const [data, setData] = useState<Weekly>(),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0),
    [field, setField] = useState(day);
  const [crew, setCrew] = useState(""),
    [project, setProject] = useState("");
  const [rig, setRig] = useState(""),
    [statusFilter, setStatusFilter] = useState("");
  const [detail, setDetail] = useState<SavedVisit>(),
    [review, setReview] = useState(false),
    [recommend, setRecommend] = useState<Work>();
  const [workId, setWorkId] = useState(""),
    [kind, setKind] = useState<SavedKind>("FullDayDraft"),
    [identity, setIdentity] = useState("");
  const [editor, setEditor] = useState<{ id?: number; workItemId?: number }>();
  const [transaction, setTransaction] = useState(false);
  const [restore, setRestore] = useState(false);
  const [focusKey, setFocusKey] = useState<string>(),
    [highlight, setHighlight] = useState<string>();
  const epoch = useRef(new PreviewEpoch()),
    alive = useRef(true),
    skipRange = useRef("");
  const consumed = useRef<SavedTarget | undefined>(undefined);
  const tools = useRef<HTMLDetailsElement>(null);
  const [cue] = useState(() =>
    createLocateCue<string>(setHighlight, {
      schedule: (run, ms) => window.setTimeout(run, ms),
      cancel: (id) => window.clearTimeout(id),
    }),
  );
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
      epoch.current.next();
      cue.dispose();
    };
  }, []);
  useEffect(() => setField(day), [day]);
  useEffect(() => {
    if (skipRange.current === rangeKey) {
      skipRange.current = "";
      return;
    }
    const ticket = epoch.current.next();
    setBusy(true);
    setData(undefined);
    setError("");
    void invoke<Weekly>("schedule_workbench", {
      action: span === 1 ? "week" : "window",
      input: { start_date: range.start, end_date: range.end },
    })
      .then((value) => {
        if (!alive.current || !epoch.current.current(ticket)) return;
        if (
          !validResult(value) ||
          value.start_date !== range.start ||
          value.end_date !== range.end
        )
          throw Error("Wrong weekly context");
        setData(value);
      })
      .catch(() => {
        if (alive.current && epoch.current.current(ticket)) {
          setData(undefined);
          setError(
            "Unable to read a complete week. Reload; unknown data is not a clear schedule.",
          );
        }
      })
      .finally(() => {
        if (alive.current && epoch.current.current(ticket)) setBusy(false);
      });
  }, [rangeKey, attempt]);
  useEffect(() => {
    if (!assignmentSeed || busy || !data) return;
    try {
      const workItemId = assignmentWorkItem(data.work_items, assignmentSeed);
      setDetail(undefined);
      setEditor({ workItemId });
    } catch (failure) {
      setError(String(failure));
    }
    onSeedConsumed();
  }, [assignmentSeed, busy, data, onSeedConsumed]);
  function navigate(next: string) {
    epoch.current.next();
    cue.clear();
    setFocusKey(undefined);
    setDetail(undefined);
    skipRange.current = "";
    onDay(next);
    setAttempt((x) => x + 1);
  }
  async function locate(
    recordKind: SavedKind,
    id: number,
    expectedRevision?: number,
  ) {
    if (!savedKind(recordKind) || !Number.isSafeInteger(id) || id <= 0) {
      setError("Choose a record type and a positive saved ID.");
      return false;
    }
    const ticket = epoch.current.next();
    cue.clear();
    setFocusKey(undefined);
    setBusy(true);
    setError("");
    setDetail(undefined);
    setReview(false);
    try {
      const value = await invoke<Weekly>("schedule_workbench", {
        action: "locate",
        input: { kind: recordKind, id },
      });
      if (!alive.current || !epoch.current.current(ticket)) return false;
      const row = value.records.find(
        (r) => r.record_kind === recordKind && r.id === id,
      );
      if (
        !validResult(value) ||
        !row ||
        value.target?.record_kind !== recordKind ||
        value.target.id !== id ||
        value.target.revision !== row.revision ||
        !locateRevision(expectedRevision, row)
      )
        throw Error("Wrong target");
      const revealed = revealTypedFilters({ crew, project }, row);
      setCrew(revealed.crew);
      setProject(revealed.project);
      setRig("");
      setStatusFilter("");
      setSpan(1);
      const next = weekRange(row.local_date);
      if (`${next.start}/${next.end}` !== rangeKey)
        skipRange.current = `${next.start}/${next.end}`;
      setData(value);
      if (tools.current) tools.current.open = false;
      onView("Job Schedule");
      onDay(row.local_date);
      setFocusKey(savedKey(row));
      return true;
    } catch {
      if (alive.current && epoch.current.current(ticket))
        setError(
          "Locate failed: the typed record may have changed, been removed, cancelled or become unreadable. Week and filters were retained; reload/search again and check its type/ID/revision.",
        );
      return false;
    } finally {
      if (alive.current && epoch.current.current(ticket)) setBusy(false);
    }
  }
  async function refreshTransaction(receipt: DraftReceipt): Promise<boolean> {
    const row =
      receipt.after?.find((r) => r.status === "Draft") ?? receipt.after?.[0];
    return row ? refreshSaved(row) : false;
  }
  async function refreshSaved(row: DraftRecord): Promise<boolean> {
    if (row.status === "Draft") return locate("FullDayDraft", row.id);
    const ticket = epoch.current.next();
    const next = weekRange(row.local_date);
    setBusy(true);
    cue.clear();
    setFocusKey(undefined);
    try {
      const value = await invoke<Weekly>("schedule_workbench", {
        action: "week",
        input: { start_date: next.start, end_date: next.end },
      });
      if (
        !alive.current ||
        !epoch.current.current(ticket) ||
        !validResult(value) ||
        value.start_date !== next.start ||
        value.end_date !== next.end
      )
        return false;
      if (`${next.start}/${next.end}` !== rangeKey)
        skipRange.current = `${next.start}/${next.end}`;
      setData(value);
      onDay(row.local_date);
      setSpan(1);
      setError("");
      return true;
    } catch {
      setError(
        "Cancellation receipt confirmed; week refresh failed. Reload without cancelling again.",
      );
      return false;
    } finally {
      if (alive.current && epoch.current.current(ticket)) setBusy(false);
    }
  }
  useEffect(() => {
    if (target && target !== consumed.current) {
      consumed.current = target;
      void locate(
        target.record_kind ?? "LegacyHalfDay",
        target.id,
        target.revision,
      );
    }
  }, [target]);
  useEffect(() => {
    if (
      !focusKey ||
      busy ||
      !data ||
      editor ||
      recommend ||
      transaction ||
      restore
    )
      return;
    const card = document.getElementById(`saved-${focusKey}`),
      scroll = card?.closest<HTMLElement>(".week-scroll");
    if (!card || !scroll) {
      setError("The exact typed card could not be revealed. Reload the week.");
      setFocusKey(undefined);
      return;
    }
    const p = scroll.getBoundingClientRect(),
      r = card.getBoundingClientRect();
    const pos = locateScroll(
      p,
      r,
      {
        top: scroll.scrollTop,
        left: scroll.scrollLeft,
        height: scroll.scrollHeight,
        width: scroll.scrollWidth,
      },
      {
        top: scroll.querySelector("thead")?.getBoundingClientRect().height ?? 0,
        left: scroll.querySelector("th")?.getBoundingClientRect().width ?? 0,
      },
    );
    scroll.scrollTop = pos.top;
    scroll.scrollLeft = pos.left;
    card.focus({ preventScroll: true });
    cue.start(focusKey);
    setFocusKey(undefined);
  }, [focusKey, busy, data, view, editor, recommend, transaction, restore]);
  const shown =
    data?.start_date === range.start && data.end_date === range.end
      ? data
      : undefined;
  const rows = visibleVisits(shown?.records ?? [], {
    crew,
    project,
    rig,
    status: statusFilter,
  });
  const rigs = [
    ...new Set((shown?.records ?? []).map((r) => r.actual_rig_id)),
  ].sort((a, b) => (a ?? 0) - (b ?? 0));
  const projects = [
    ...new Map(
      (shown?.work_items ?? []).map((w) => [w.project_id, w]),
    ).values(),
  ];
  const groups =
    view === "Crew Board"
      ? (shown?.crews ?? [])
          .filter((c) => !crew || c.id === Number(crew))
          .map((c) => ({
            id: c.id,
            title: c.name,
            sub: c.type,
            crew: true,
            rig: false,
          }))
      : view === "Rig Board"
        ? rigs
            .filter((id) => rows.some((r) => r.actual_rig_id === id))
            .map((id) => ({
              id: id ?? 0,
              title: id === null ? "Rig not assigned" : `Rig #${id}`,
              sub: "Recorded actual Rig; stale context remains Needs Review",
              crew: false,
              rig: true,
            }))
        : projects
            .filter(
              (p) =>
                (!project || p.project_id === Number(project)) &&
                rows.some((r) => r.project_id === p.project_id),
            )
            .map((p) => ({
              id: p.project_id,
              title: p.job_number,
              sub: `${p.site_id} · ${p.site_name}`,
              crew: false,
              rig: false,
            }));
  const tableView = [
    "Needs Attention",
    "Weekend Approvals",
    "Actual Staffing",
  ].includes(view);
  const tableRows = rows.filter((r) =>
    view === "Needs Attention"
      ? activeProblems(r).length > 0
      : view === "Weekend Approvals"
        ? [0, 6].includes(new Date(r.local_date + "T12:00:00Z").getUTCDay())
        : true,
  );
  function changeSpan(next: 1 | 4 | "gantt") {
    epoch.current.next();
    cue.clear();
    setFocusKey(undefined);
    setDetail(undefined);
    skipRange.current = "";
    setSpan(next);
    setAttempt((n) => n + 1);
  }
  function openRecommendation(w?: Work) {
    if (w) {
      setDetail(undefined);
      setRecommend(w);
    }
  }
  return (
    <main className="schedule-page project-master day-workbench">
      <p className="breadcrumb">Schedule / {view} / Full Day workbench</p>
      <h1>{view}</h1>
      <ScheduleNavigation view={view} onView={onView} onLegacy={onLegacy} />
      <p className="preview-pending">
        <strong>Full Day workbench · Draft / Validation pending</strong> —
        saved-record views. Legacy AM/PM is retained for review. The independent
        daily editor is gated for synthetic testing; production daily writes,
        dispatch Apply, locks and production version restore remain unavailable.
        Exact plan recording and single-version Restore are synthetic-only. No
        dispatch or publication approval.
      </p>
      <div className="week-toolbar">
        <button
          id="recover-draft-plan"
          disabled={busy}
          onClick={() => {
            setDetail(undefined);
            setTransaction(true);
          }}
        >
          Draft plan recovery / Versions
        </button>
        <button
          id="open-draft-restore"
          disabled={busy}
          onClick={() => {
            setDetail(undefined);
            setRestore(true);
          }}
        >
          Draft Restore / Recovery
        </button>
        <button
          disabled={busy}
          id="open-day-editor"
          onClick={() => {
            setDetail(undefined);
            setEditor({});
          }}
        >
          New / Recover Full Day Draft
        </button>
        <button
          aria-label="Previous period"
          disabled={range.start < shiftDay("0001-01-01", range.days.length)}
          onClick={() => navigate(shiftDay(range.start, -range.days.length))}
        >
          ‹
        </button>
        <button onClick={() => navigate(localToday())}>Today</button>
        <button
          aria-label="Next period"
          disabled={range.end === "9999-12-31"}
          onClick={() => navigate(shiftDay(range.end, 1))}
        >
          ›
        </button>
        <strong>
          {displayDate(range.start)} – {displayDate(range.end)}
        </strong>
        <label>
          Jump to local date
          <input
            type="date"
            value={field}
            onChange={(e) => setField(e.target.value)}
          />
        </label>
        <button
          onClick={() =>
            validLocalDate(field)
              ? navigate(field)
              : setError("Choose a valid local date.")
          }
        >
          Go
        </button>
        <div role="group" aria-label="Schedule span">
          <button aria-pressed={span === 1} onClick={() => changeSpan(1)}>
            1 Week
          </button>
          <button aria-pressed={span === 4} onClick={() => changeSpan(4)}>
            4 Weeks
          </button>
          <button
            aria-pressed={span === "gantt"}
            onClick={() => changeSpan("gantt")}
          >
            12W Gantt
          </button>
        </div>
        {span === "gantt" && (
          <label>
            Weeks
            <select
              value={weeks}
              onChange={(e) => {
                epoch.current.next();
                cue.clear();
                setFocusKey(undefined);
                setDetail(undefined);
                skipRange.current = "";
                setWeeks(Number(e.target.value));
              }}
            >
              {Array.from({ length: 41 }, (_, n) => n + 12).map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
          </label>
        )}
        <button
          onClick={() => {
            setDetail(undefined);
            setReview(true);
          }}
          disabled={!shown || span !== 1}
          title="Select 1 Week to review the anchored week's saved checks."
        >
          Review saved checks
        </button>
        <button disabled>Publish — not available</button>
        <button
          disabled
          title="Formal calendar export requires a validated immutable Published snapshot."
        >
          Export Calendar PDF — unavailable
        </button>
      </div>
      <div className="week-toolbar">
        <label>
          Crew filter
          <select
            value={crew}
            onChange={(e) => {
              cue.clear();
              setCrew(e.target.value);
            }}
          >
            <option value="">All Crews</option>
            {shown?.crews.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Rig filter
          <select
            value={rig}
            onChange={(e) => {
              cue.clear();
              setRig(e.target.value);
            }}
          >
            <option value="">All Rigs</option>
            {rigs.map((id) => (
              <option key={id ?? "unassigned"} value={id ?? "unassigned"}>
                {id === null ? "Not assigned" : `Rig #${id}`}
              </option>
            ))}
          </select>
        </label>
        <label>
          Check status
          <select
            value={statusFilter}
            onChange={(e) => {
              cue.clear();
              setStatusFilter(e.target.value);
            }}
          >
            <option value="">All statuses</option>
            <option value="blocked">Known blockers</option>
            <option value="pending">Pending without known blockers</option>
          </select>
        </label>
        <label>
          Project filter
          <select
            value={project}
            onChange={(e) => {
              cue.clear();
              setProject(e.target.value);
            }}
          >
            <option value="">All Projects</option>
            {projects.map((p) => (
              <option key={p.project_id} value={p.project_id}>
                {p.job_number}
              </option>
            ))}
          </select>
        </label>
        <button
          id="reload-day-workbench"
          onClick={() => {
            skipRange.current = "";
            cue.clear();
            setDetail(undefined);
            setAttempt((x) => x + 1);
          }}
        >
          Reload range
        </button>
      </div>
      <details ref={tools} className="workbench-tools">
        <summary>Locate &amp; Auto-Recommend</summary>
        <form
          className="week-toolbar"
          onSubmit={(e) => {
            e.preventDefault();
            void locate(kind, Number(identity));
          }}
        >
          <label>
            Record type
            <select
              value={kind}
              onChange={(e) => setKind(e.target.value as SavedKind)}
            >
              <option>FullDayDraft</option>
              <option>LegacyHalfDay</option>
            </select>
          </label>
          <label>
            Saved ID
            <input
              inputMode="numeric"
              value={identity}
              onChange={(e) => setIdentity(e.target.value)}
            />
          </label>
          <button disabled={busy || !/^\d+$/.test(identity)}>
            Locate saved record
          </button>
        </form>
        <div className="week-toolbar">
          <label>
            WorkItem recommendation
            <select value={workId} onChange={(e) => setWorkId(e.target.value)}>
              <option value="">Select a WorkItem</option>
              {shown?.work_items.map((w) => (
                <option value={w.id} key={w.id}>
                  {w.job_number} · {w.type} · WorkItem #{w.id}
                </option>
              ))}
            </select>
          </label>
          <button
            disabled={!workId || !shown}
            onClick={() =>
              openRecommendation(
                shown?.work_items.find((w) => w.id === Number(workId)),
              )
            }
          >
            Auto-Recommend
          </button>
        </div>
      </details>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {busy && <p role="status">Reading a coherent saved range…</p>}
      {shown && (
        <>
          <p role="status">
            {shown.records.length} saved record(s) in the complete loaded range
            · {rows.length} visible · Checks observed at load time; reload after
            changes.
          </p>
          {tableView ? (
            <section>
              <p>
                {view === "Needs Attention"
                  ? "Read-only current validation observations; this is not a persisted or resolved exception queue."
                  : view === "Weekend Approvals"
                    ? "Actual dated workers and saved consent checks. Approval editing is unavailable."
                    : "Only explicitly assigned workers are shown. Home Crew does not imply attendance."}
              </p>
              {view === "Needs Attention" && (
                <div className="day-preview-toolbar">
                  <button
                    disabled
                    title="A persistent exception queue and impact rescan are not implemented."
                  >
                    Re-scan All Schedules — unavailable
                  </button>
                  <button
                    disabled
                    title="Use the separate WorkItem recommendation preview; exception rescheduling is not implemented."
                  >
                    Preview Reschedule — unavailable
                  </button>
                </div>
              )}
              {view === "Weekend Approvals" && (
                <button disabled>Record approval — unavailable</button>
              )}
              <div
                className="week-scroll"
                role="region"
                tabIndex={0}
                aria-label={`${view} saved records, ${range.start} through ${range.end}`}
              >
                <table className="list" aria-label={`${view} saved records`}>
                  <thead>
                    <tr>
                      <th scope="col">Date / record</th>
                      <th scope="col">Project / WorkItem</th>
                      <th scope="col">Crew / actual Rig</th>
                      <th scope="col">Actual workers / checks</th>
                      <th scope="col">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {tableRows.map((r) => (
                      <tr
                        key={savedKey(r)}
                        aria-label={`${r.record_kind} ${r.id} ${r.local_date} ${r.slot ?? "Full Day"}`}
                      >
                        <td>
                          {r.local_date} {r.slot ?? "Full Day"}
                          <br />
                          {r.record_kind} #{r.id}
                        </td>
                        <td>
                          {r.job_number} · {r.work_type}
                        </td>
                        <td>
                          {r.crew_name} / {r.actual_rig_id ?? "Not assigned"}
                        </td>
                        <td>
                          {r.staffing_configured
                            ? r.workers.map((w) => w.name).join(", ") ||
                              "Explicitly empty"
                            : "Not configured"}
                          <CheckDisclosure row={r} />
                        </td>
                        <td>
                          <button
                            aria-label={`Inspect ${r.record_kind} ${r.id} ${r.local_date} ${r.slot ?? "Full Day"}`}
                            onClick={() => setDetail(r)}
                          >
                            Inspect
                          </button>
                          <button
                            aria-label={`Locate ${r.record_kind} ${r.id} ${r.local_date} ${r.slot ?? "Full Day"}`}
                            disabled={busy}
                            onClick={() =>
                              void locate(r.record_kind, r.id, r.revision)
                            }
                          >
                            Locate
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {!tableRows.length && (
                <p>
                  No saved records match this range and filters. This does not
                  certify dispatch readiness.
                </p>
              )}
            </section>
          ) : span !== 1 ? (
            <section
              className="multiweek-schedule"
              aria-label="Multiweek saved schedule"
            >
              {span === "gantt" && (
                <p className="gantt-legend">
                  D = Full Day; AM / PM = legacy. Each segment is one saved
                  date, not a continuous reservation. Select a segment to locate
                  its exact record.
                </p>
              )}
              <div
                className={`week-scroll ${span === "gantt" ? "gantt-scroll" : ""}`}
                role="region"
                tabIndex={0}
                aria-label="Saved multiweek schedule"
              >
                <table
                  className={`week-grid multiweek-grid ${span === "gantt" ? "gantt-grid" : ""}`}
                  style={{
                    minWidth: `${240 + range.weeks.length * (span === 4 ? 220 : 120)}px`,
                  }}
                >
                  <thead>
                    <tr>
                      <th scope="col">
                        {view === "Crew Board"
                          ? "Crew"
                          : view === "Rig Board"
                            ? "Actual Rig"
                            : "Project"}
                      </th>
                      {range.weeks.map((w, index) => (
                        <th
                          key={w.start}
                          scope="col"
                          aria-label={`Week ${index + 1}: ${w.start} through ${w.end}`}
                          title={`${w.start} – ${w.end}`}
                        >
                          {span === "gantt" && (
                            <span>
                              W{index + 1} · {w.start.slice(0, 4)}
                            </span>
                          )}
                          <time dateTime={w.start}>
                            {span === 4 ? "Week of " : ""}
                            {new Intl.DateTimeFormat("en", {
                              month: "short",
                              day: "numeric",
                              timeZone: "UTC",
                            }).format(new Date(w.start + "T12:00:00Z"))}
                          </time>
                          {span === 4 && (
                            <small>
                              {w.start} – {w.end}
                            </small>
                          )}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {groups.map((g) => (
                      <tr key={g.id}>
                        <th scope="row">
                          {g.title}
                          <p>{g.sub}</p>
                        </th>
                        {range.weeks.map((w) => {
                          const visits = rows.filter(
                            (r) =>
                              (g.crew
                                ? r.crew_id === g.id
                                : g.rig
                                  ? (r.actual_rig_id ?? 0) === g.id
                                  : r.project_id === g.id) &&
                              r.local_date >= w.start &&
                              r.local_date <= w.end,
                          );
                          return (
                            <td key={w.start}>
                              {visits.length ? (
                                <>
                                  <span>
                                    {
                                      visits.filter(
                                        (r) => r.record_kind === "FullDayDraft",
                                      ).length
                                    }{" "}
                                    {span === "gantt" ? "D" : "Full Day"} /{" "}
                                    {
                                      visits.filter(
                                        (r) =>
                                          r.record_kind === "LegacyHalfDay",
                                      ).length
                                    }{" "}
                                    {span === "gantt"
                                      ? "AM/PM"
                                      : "legacy AM/PM"}
                                  </span>
                                  <span>
                                    {
                                      visits.filter((r) =>
                                        r.checks.some(
                                          (c) => c.state === "Blocked",
                                        ),
                                      ).length
                                    }{" "}
                                    {span === "gantt"
                                      ? "blocked"
                                      : "known blocker(s)"}
                                  </span>
                                  {span === "gantt" && (
                                    <div
                                      className="saved-week-segments"
                                      aria-label="Saved date segments"
                                    >
                                      {visits.map((r) => (
                                        <button
                                          key={savedKey(r)}
                                          style={{
                                            gridColumn: `${dayNumber(r.local_date) - dayNumber(w.start) + 1} / span 1`,
                                          }}
                                          title={`${r.job_number} ${r.local_date} ${r.record_kind} #${r.id} ${r.slot ?? "Full Day"}`}
                                          aria-label={`Locate ${r.record_kind} ${r.id} ${r.local_date} ${r.slot ?? "Full Day"}`}
                                          disabled={busy}
                                          onClick={() =>
                                            void locate(
                                              r.record_kind,
                                              r.id,
                                              r.revision,
                                            )
                                          }
                                        >
                                          {r.slot ?? "D"}
                                        </button>
                                      ))}
                                    </div>
                                  )}
                                  <button
                                    aria-label={`Open ${g.title} week ${w.start} through ${w.end}`}
                                    onClick={() => {
                                      changeSpan(1);
                                      navigate(w.start);
                                    }}
                                  >
                                    Open week
                                  </button>
                                </>
                              ) : (
                                <span className="multiweek-empty">
                                  No saved records
                                </span>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
                {!groups.length && (
                  <p>No saved records match this range/view.</p>
                )}
              </div>
            </section>
          ) : (
            <div
              className="week-scroll"
              role="region"
              tabIndex={0}
              aria-label="Full Day and legacy weekly schedule"
            >
              <table className="week-grid">
                <thead>
                  <tr>
                    <th scope="col">
                      {view === "Crew Board"
                        ? "Crew / reference roster"
                        : view === "Rig Board"
                          ? "Recorded actual Rig"
                          : "Project / Job number"}
                    </th>
                    {range.days.map((d) => (
                      <th
                        key={d}
                        scope="col"
                        className={
                          [0, 6].includes(range.days.indexOf(d))
                            ? "weekend"
                            : ""
                        }
                      >
                        {validLocalDate(d) ? (
                          <>
                            <time dateTime={d}>
                              {new Intl.DateTimeFormat("en", {
                                weekday: "short",
                                timeZone: "UTC",
                              }).format(new Date(d + "T12:00:00Z"))}
                            </time>
                            <br />
                            {d}
                          </>
                        ) : (
                          "Outside supported dates"
                        )}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {groups.map((g) => (
                    <tr key={g.id}>
                      <th scope="row">
                        <strong>{g.title}</strong>
                        <p>{g.sub}</p>
                        {g.crew && (
                          <>
                            <small>
                              Home roster — reference only, not attendance
                            </small>
                            {shown.people
                              .filter((p) => p.home_crew_id === g.id)
                              .map((p) => (
                                <div key={p.id}>
                                  {p.name}
                                  {p.active ? "" : " · Inactive"}
                                </div>
                              ))}
                          </>
                        )}
                      </th>
                      {range.days.map((d) => (
                        <td key={d}>
                          {visitsForCell(
                            rows.filter((r) =>
                              g.crew
                                ? r.crew_id === g.id
                                : g.rig
                                  ? (r.actual_rig_id ?? 0) === g.id
                                  : r.project_id === g.id,
                            ),
                            d,
                          ).map((r) => (
                            <button
                              key={savedKey(r)}
                              id={`saved-${savedKey(r)}`}
                              className={`schedule-card ${r.record_kind === "LegacyHalfDay" ? "workbench-legacy" : ""} ${highlight === savedKey(r) ? "locate-highlight" : ""}`}
                              onClick={() => {
                                setError("");
                                setDetail(r);
                              }}
                              aria-label={`${r.record_kind} ${r.id} ${r.job_number} ${r.local_date} ${r.slot ?? "Full Day"}`}
                            >
                              <strong>
                                {r.record_kind === "FullDayDraft"
                                  ? "Full Day"
                                  : `Legacy ${r.slot}`}{" "}
                                · {r.work_type}
                              </strong>
                              <span>
                                {r.job_number} · {r.crew_name}
                              </span>
                              <span>
                                {r.record_kind} #{r.id} · Draft
                              </span>
                              <span>
                                {r.staffing_configured
                                  ? `${r.workers.length} explicitly selected worker(s)`
                                  : "Actual staffing not assigned"}
                              </span>
                              <span>
                                {activeProblems(r).some(
                                  (c) => c.state === "Blocked",
                                )
                                  ? "Known blocker(s)"
                                  : "Validation pending"}
                              </span>
                            </button>
                          ))}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
              {!groups.length && (
                <p>
                  No saved records match this week/view. Empty dates do not
                  imply completed work.
                </p>
              )}
            </div>
          )}
        </>
      )}
      {detail && (
        <Dialog
          title={`${detail.record_kind} #${detail.id} · ${detail.job_number} · ${detail.local_date} ${detail.slot ?? "Full Day"}`}
          onClose={() => setDetail(undefined)}
        >
          <p>
            Draft / Validation pending · revision {detail.revision} ·{" "}
            {detail.compatibility_status}
          </p>
          <dl>
            <dt>WorkItem / Project / Crew IDs</dt>
            <dd>
              {detail.work_item_id} / {detail.project_id} / {detail.crew_id}
            </dd>
            <dt>Site</dt>
            <dd>
              {detail.site_id} · {detail.site_name}
            </dd>
            <dt>Notes</dt>
            <dd className="preserve-lines">{detail.notes || "None"}</dd>
            <dt>Actual workers</dt>
            <dd>
              {detail.staffing_configured
                ? detail.workers
                    .map(
                      (w) =>
                        `${w.name} (#${w.id}, Home Crew #${w.home_crew_id})`,
                    )
                    .join(", ") || "Explicitly empty"
                : "Not configured; Home Crew is not attendance"}
            </dd>
            <dt>Recorded actual Rig ID</dt>
            <dd>
              {detail.actual_rig_id ?? "Not assigned"}
              {detail.rig_context_stale
                ? " · Context stale — Needs Review"
                : ""}
            </dd>
          </dl>
          <Checks row={detail} />
          <div className="day-preview-toolbar">
            <button onClick={() => void locate(detail.record_kind, detail.id)}>
              Locate exact saved card
            </button>
            <button
              onClick={() =>
                openRecommendation(
                  shown?.work_items.find((w) => w.id === detail.work_item_id),
                )
              }
            >
              Auto-Recommend
            </button>
            <button
              disabled={detail.record_kind !== "FullDayDraft"}
              onClick={() => {
                setEditor({ id: detail.id });
                setDetail(undefined);
              }}
            >
              Edit Full Day Draft
            </button>
            <button disabled title="Lock persistence is not implemented.">
              Lock / unlock — unavailable
            </button>
            <button
              disabled
              title="Move and reassignment workflows are not implemented here."
            >
              Move / reassign — unavailable
            </button>
            <button disabled title="Delay recording is not implemented here.">
              Report Work Delay — unavailable
            </button>
            <button disabled>Apply / Publish — not available</button>
            <button onClick={() => setDetail(undefined)}>Close</button>
          </div>
        </Dialog>
      )}
      {review && (
        <Dialog
          className="saved-review-dialog"
          title={`Selected-week saved checks · ${range.start} – ${range.end} · Validation pending`}
          onClose={() => setReview(false)}
        >
          <p>
            All saved records in this week, including filtered cards. These
            subchecks are observations, not full dispatch approval.
          </p>
          <p role="status" className="saved-review-summary">
            {shown?.records.length ?? 0} saved record(s) ·{" "}
            {shown?.records.filter((r) =>
              r.checks.some((c) => c.state === "Blocked"),
            ).length ?? 0}{" "}
            record(s) with known blockers · Validation pending
          </p>
          <div
            className="saved-review-table"
            role="region"
            tabIndex={0}
            aria-label={`Saved checks table, ${range.start} through ${range.end}`}
          >
            <table className="list" aria-label="Selected-week saved checks">
              <thead>
                <tr>
                  <th scope="col">Date / record</th>
                  <th scope="col">Project / work</th>
                  <th scope="col">Saved observations</th>
                  <th scope="col">Action</th>
                </tr>
              </thead>
              <tbody>
                {shown?.records.map((r) => (
                  <tr key={savedKey(r)}>
                    <td>
                      {r.local_date} {r.slot ?? "Full Day"}
                      <br />
                      {r.record_kind} #{r.id}
                    </td>
                    <td>
                      {r.job_number} · {r.work_type}
                    </td>
                    <td>
                      <CheckDisclosure row={r} />
                    </td>
                    <td>
                      <button
                        onClick={() =>
                          void locate(r.record_kind, r.id, r.revision)
                        }
                      >
                        Locate {r.record_kind} #{r.id}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!shown?.records.length && (
            <p>
              No complete loaded week / no saved records. Publication remains
              unavailable.
            </p>
          )}
          <button disabled>Publish — not available</button>
          <button onClick={() => setReview(false)}>Close</button>
        </Dialog>
      )}
      {recommend && (
        <DayRecommendationPreview
          key={recommend.id}
          projectId={recommend.project_id}
          workItemId={recommend.id}
          jobNumber={recommend.job_number}
          workType={recommend.type}
          onClose={() => setRecommend(undefined)}
          onSaved={refreshTransaction}
        />
      )}
      {transaction && (
        <DraftConfirmation
          onClose={() => setTransaction(false)}
          onSaved={refreshTransaction}
        />
      )}
      {editor && (
        <DayEditor
          id={editor.id}
          initialWorkItemId={editor.workItemId}
          day={day}
          works={data?.work_items ?? []}
          crews={data?.crews ?? []}
          people={data?.people ?? []}
          onSaved={refreshSaved}
          onClose={() => {
            setEditor(undefined);
            requestAnimationFrame(() =>
              document.getElementById("open-day-editor")?.focus(),
            );
          }}
        />
      )}
      {restore && (
        <DraftRestore
          onClose={() => setRestore(false)}
          onSaved={refreshSaved}
        />
      )}
    </main>
  );
}
function Checks({ row }: { row: SavedVisit }) {
  return (
    <ul>
      {row.checks.map((c, i) => (
        <li key={`${c.check}-${i}`}>
          <strong>
            {reasonLabel(c.check)}: {c.state}
          </strong>{" "}
          — {[...new Set(c.reasons)].map(reasonLabel).join("; ")}
        </li>
      ))}
    </ul>
  );
}

function CheckDisclosure({ row }: { row: SavedVisit }) {
  const problems = activeProblems(row);
  const blocked = problems.filter((c) => c.state === "Blocked").length;
  return (
    <details className="saved-check-disclosure">
      <summary>
        {blocked} blocked · {problems.length - blocked} for review
      </summary>
      <Checks row={row} />
    </details>
  );
}
