import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState } from "react";
import { Dialog } from "./dialog";
import {
  ChainReviewState,
  chainDeadline,
  chainFlags,
  chainQuery,
  type ChainQuery,
} from "./replanning-state";

type Saved = {
  record_kind: string;
  record_id: number;
  work_item_id: number;
  project_id: number;
  crew_id: number;
  local_date: string;
  revision: number;
  status: string;
  staffing_configured: boolean;
  employee_ids: number[];
  legacy_slot: string | null;
  notes: string;
  rig: { actual_rig_id: number | null; context_stale: boolean } | null;
};
type Check = { check: string; state: string; reasons: string[] };
type Plan = {
  work_item_id: number;
  project_id: number;
  original_crew_id: number;
  proposed_crew_id: number;
  confirmed_remaining_days: number;
  previous_confirmed_remaining_days: number | null;
  before: Saved[];
  proposed: Saved[];
  start_date: string;
  finish_date: string;
  dependency_reasons: string[];
  skipped_dates: { local_date: string; reasons: string[] }[];
  checks: { local_date: string; checks: Check[] }[];
};
type Option = {
  option_id: number;
  start_date: string;
  finish_date: string;
  plans: Plan[];
  proposal_fingerprint: string;
};
type Result = {
  review_id: string;
  database_identity: string;
  input_fingerprint: string;
  proposal_fingerprint: string;
  freshness: "Not checked";
  status: string;
  order: ChainQuery["order"];
  policy_status: string;
  coverage_complete: boolean;
  calculation_complete: boolean;
  omitted_by_limit: number;
  affected_work_item_ids: number[];
  explicit_edges: {
    predecessor: number;
    successor: number;
    lag: number;
    kind: string;
    lag_unit: string;
  }[];
  work_info: {
    work_item_id: number;
    project_id: number;
    job_number: string;
    site_name: string;
    work_type: string;
  }[];
  locks: {
    work_item_id: number;
    observation: {
      confirmed: boolean;
      start_date: string | null;
      crew_id: number | null;
      full_assignment: boolean;
    } | null;
  }[];
  saved_scope: Saved[];
  protected_assignments: Saved[];
  protected_rig_claims: unknown[];
  diagnostics: {
    work_item_id: number | null;
    state: string;
    reason: string;
    local_date: string | null;
    crew_id: number | null;
    details: string[];
  }[];
  options: Option[];
};

function span(rows: Saved[]) {
  const dates = rows
    .filter((r) => r.status === "Draft")
    .map((r) => r.local_date)
    .sort();
  return dates.length
    ? `${dates[0]} → ${dates[dates.length - 1]}`
    : "Not recorded";
}
function Records({ rows }: { rows: Saved[] }) {
  return rows.length ? (
    <ul className="chain-records">
      {rows.map((r, i) => (
        <li key={`${r.record_kind}:${r.record_id}:${r.local_date}:${i}`}>
          <strong>
            {r.record_kind} #{r.record_id}
          </strong>{" "}
          · {r.local_date} {r.legacy_slot ?? "Full Day"} · {r.status} rev
          {r.revision} · Project #{r.project_id} / WorkItem #{r.work_item_id} /
          Crew #{r.crew_id}
          <br />
          Employees:{" "}
          {r.staffing_configured
            ? r.employee_ids.join(", ") || "Recorded empty roster"
            : "Not recorded"}{" "}
          · Rig: {r.rig?.actual_rig_id ?? "Not recorded"}
          {r.rig?.context_stale ? " — Context stale / Needs Review" : ""}
          <br />
          Notes: {r.notes || "Not recorded"}
        </li>
      ))}
    </ul>
  ) : (
    <p>Not recorded</p>
  );
}
export function ReplanningPreview({
  workItemId,
  projectId,
  onClose,
}: {
  workItemId: number;
  projectId: number;
  onClose: () => void;
}) {
  const [scope, setScope] = useState("");
  const [days, setDays] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [order, setOrder] = useState<ChainQuery["order"]>("EarliestFinish");
  const [profile, setProfile] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [fresh, setFresh] = useState("Not checked");
  const [result, setResult] = useState<{ data: Result; query: ChainQuery }>();
  const [selected, setSelected] = useState<number>();
  const state = useRef(new ChainReviewState());
  const alive = useRef(true);
  const inFlight = useRef(false);
  const freshTicket = useRef(0);
  async function context() {
    setError("");
    try {
      const r = await chainDeadline(
        invoke<{ database_identity: string }>("chain_preview", {
          action: "context",
          input: {},
        }),
      );
      if (!alive.current) return;
      if (!chainFlags(r)) throw new Error("Invalid source context.");
      setProfile(r.database_identity);
    } catch (e) {
      if (alive.current) {
        setProfile("");
        setError(String(e));
        setFresh("Source Error");
      }
    }
  }
  useEffect(() => {
    alive.current = true;
    void context();
    return () => {
      alive.current = false;
      state.current.edit();
      freshTicket.current++;
    };
  }, []);
  function edit() {
    state.current.edit();
    freshTicket.current++;
    // An edit invalidates the result, not the physical read already in flight.
    // Keep the existing synchronous guard until its bounded completion.
    setFresh(result ? "Stale" : "Not checked");
    setError("");
  }
  async function preview(nextOrder = order) {
    if (inFlight.current) return;
    let query: ChainQuery;
    try {
      query = chainQuery(
        scope,
        workItemId,
        projectId,
        days,
        confirmed,
        profile,
        nextOrder,
      );
    } catch (e) {
      setError(String(e));
      return;
    }
    const ticket = state.current.recompute();
    freshTicket.current++;
    inFlight.current = true;
    setBusy(true);
    setError("");
    setFresh("Not checked");
    setResult(undefined);
    setOrder(nextOrder);
    try {
      const data = await chainDeadline(
        invoke<Result>("chain_preview", { action: "preview", input: query }),
      );
      if (!alive.current || !state.current.epoch.current(ticket)) return;
      if (
        !chainFlags(data) ||
        data.database_identity !== profile ||
        data.order !== nextOrder ||
        data.freshness !== "Not checked"
      )
        throw new Error("Mismatched chain response. No Current certified.");
      setResult({ data, query });
      setSelected(data.options[0]?.option_id);
      setFresh("Not checked");
    } catch (e) {
      if (alive.current && state.current.epoch.current(ticket)) {
        setError(String(e));
        setFresh("Source Error");
      }
    } finally {
      if (alive.current) {
        inFlight.current = false;
        setBusy(false);
      }
    }
  }
  async function refresh() {
    if (!result || inFlight.current) return;
    const epoch = state.current.epoch;
    const version = epoch.next();
    const ticket = ++freshTicket.current;
    inFlight.current = true;
    setBusy(true);
    setFresh("Checking");
    setError("");
    try {
      const r = await chainDeadline(
        invoke<{
          status: string;
          review_id: string;
          input_fingerprint: string;
          reason: string;
        }>("chain_preview", {
          action: "freshness",
          input: {
            review_id: result.data.review_id,
            query: result.query,
            input_fingerprint: result.data.input_fingerprint,
          },
        }),
      );
      if (
        !alive.current ||
        ticket !== freshTicket.current ||
        !epoch.current(version)
      )
        return;
      if (
        !chainFlags(r) ||
        r.review_id !== result.data.review_id ||
        r.input_fingerprint !== result.data.input_fingerprint
      )
        throw new Error("Mismatched freshness response.");
      setFresh(state.current.observe(r.status));
    } catch (e) {
      if (
        alive.current &&
        ticket === freshTicket.current &&
        epoch.current(version)
      ) {
        setFresh("Source Error");
        setError(String(e));
      }
    } finally {
      if (alive.current) {
        inFlight.current = false;
        setBusy(false);
      }
    }
  }
  useEffect(() => {
    function focus() {
      if (result && !state.current.stale && !inFlight.current) void refresh();
    }
    window.addEventListener("focus", focus);
    return () => window.removeEventListener("focus", focus);
  }, [result]);
  const data = result?.data;
  const option = data?.options.find((o) => o.option_id === selected);
  const edited = state.current.stale;
  function lockLabel(id: number) {
    const l = data?.locks.find((x) => x.work_item_id === id)?.observation;
    return !l?.confirmed
      ? "Unknown Lock Evidence — Needs Review"
      : `Start Date Lock: ${l.start_date ?? "None declared"}; Crew Lock: ${l.crew_id ?? "None declared"}; Full Assignment Lock: ${l.full_assignment ? "Yes" : "No declared"} (explicit review input)`;
  }
  return (
    <Dialog
      title="Preview Downstream Impact"
      onClose={onClose}
      initialFocus="#chain-days"
      className="chain-dialog"
    >
      <div className="chain-preview">
        <p>
          <strong>Read-only preview. No schedule changes will be saved.</strong>
          <br />
          Validation Pending · Apply=false · Publish=false. Explicit review
          input — not saved dependency policy.
        </p>
        <p id="chain-source">
          Source: Project #{projectId} / WorkItem #{workItemId}. Saved facts are
          read from the controlled local profile; dependencies, locks and effort
          are supplied assertions, not company approval.
        </p>
        <details className="chain-guide">
          <summary>Field guide / Synthetic Example — not saved policy</summary>
          <p>
            SQLite facts: database identity, existing Project / WorkItem / Crew
            IDs, saved FullDay ID / Revision, notes and history. Read them from
            this exact isolated profile. This form cannot create missing
            records.
          </p>
          <dl>
            <dt>Source WorkItem / Confirmed Remaining Days</dt>
            <dd>
              The selected WorkItem and Project must match a node. Enter a
              positive whole number and explicitly confirm it. Saved Draft count
              is not remaining effort.
            </dd>
            <dt>Nodes / Project / Crew</dt>
            <dd>
              Each node identifies one existing WorkItem, its parent Project,
              original Crew and independent remaining confirmation. Maximum64
              nodes.
            </dd>
            <dt>Explicit Dependencies / Finish-to-Start / lag</dt>
            <dd>
              Supply edges explicitly: successor starts after predecessor finish
              +1+nonnegative calendar-day lag. Maximum256 edges. Adjacent dates
              do not prove a dependency.
            </dd>
            <dt>Independent Locks</dt>
            <dd>
              Each node supplies confirmed Start Date, Crew and Full Assignment
              observations, or null for Unknown. A contradictory Crew Lock can
              block the candidate; no lock override is saved.
            </dd>
            <dt>Replacement ID / Revision</dt>
            <dd>
              List only reviewed FullDayDraft IDs and current revisions. A stale
              revision needs a new source read and explicit review; never
              substitute a LegacyHalfDay ID.
            </dd>
            <dt>Proposed Employees / Proposed Rig</dt>
            <dd>
              Provide actual proposed employee IDs and Rig evidence separately
              for each local date and Crew. Missing evidence remains Pending;
              old approval is not proof for a new date.
            </dd>
            <dt>Source database identity / Dependency coverage</dt>
            <dd>
              The profile UUID must match. Traversal and coverage describe only
              the supplied synthetic graph, not company policy or confirmed
              complete dependencies.
            </dd>
          </dl>
          <details>
            <summary>Synthetic Example: A → B → C</summary>
            <p>
              A remaining5→8 (or2), B2, C2; explicit A→B and B→C FinishToStart
              edges, lag0 CalendarDaysAfterFinish. Example B Start Date
              Lock2026-11-30 blocks the delayed chain. All IDs, dated people/Rig
              and replacement revisions must come from the matching prepared
              fixture.
            </p>
            <p>
              Use the repository instructions
              samples/synthetic-only/downstream-preview.md to generate
              review.local.json from the official synthetic fixture. Its UUID is
              generated for that profile, not a universal sample. No automatic
              fill, database creation or business save occurs here.
            </p>
          </details>
        </details>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void preview();
          }}
        >
          <div className="day-preview-fields">
            <label>
              Explicit Remaining Days
              <input
                id="chain-days"
                aria-describedby="chain-source"
                inputMode="numeric"
                value={days}
                onChange={(e) => {
                  edit();
                  setDays(e.target.value);
                  setConfirmed(false);
                }}
              />
            </label>
            <label>
              Candidate sorting
              <select
                id="chain-order"
                value={order}
                onChange={(e) => {
                  edit();
                  setOrder(e.target.value as ChainQuery["order"]);
                }}
              >
                <option value="EarliestFinish">Earliest Finish</option>
                <option value="EarliestStart">Earliest Start</option>
              </select>
            </label>
          </div>
          <label className="day-preview-check">
            <input
              id="chain-confirmed"
              type="checkbox"
              checked={confirmed}
              onChange={(e) => {
                edit();
                setConfirmed(e.target.checked);
              }}
            />
            I explicitly confirm the source Remaining Days for this review.
          </label>
          <details open={!result}>
            <summary>
              Explicit review scope, dependencies and lock observations
            </summary>
            <p id="chain-scope-help">
              Paste the versioned synthetic review JSON: nodes/parent/Crew,
              positive confirmations, inclusive dates, explicit FS/calendar-day
              edges, lock observations, per-date proposed people/Rig, exact
              FullDay ID/revision scope and traversal order. No saved dependency
              or lock policy is created. Missing locks remain Unknown; nothing
              is inferred from dates. Blank means dependencies not confirmed.
            </p>
            <label>
              Existing review scope JSON
              <textarea
                id="chain-scope"
                rows={8}
                value={scope}
                maxLength={1_900_000}
                aria-describedby="chain-scope-help"
                spellCheck={false}
                onChange={(e) => {
                  edit();
                  setScope(e.target.value);
                }}
              />
            </label>
          </details>
          {!scope.trim() && (
            <p>
              Dependencies not confirmed — downstream planning needs review.
            </p>
          )}
          {error && (
            <p role="alert" className="error" id="chain-error">
              {error}
            </p>
          )}
          <div className="day-preview-toolbar">
            <button id="chain-preview" disabled={!profile || busy}>
              {busy ? "Loading…" : "Preview"}
            </button>
            {!profile && (
              <button type="button" onClick={() => void context()}>
                Retry source context
              </button>
            )}
            <button
              id="chain-refresh"
              type="button"
              disabled={!result || busy}
              onClick={() => void refresh()}
            >
              Refresh source status
            </button>
            <button type="button" onClick={onClose}>
              Back / Cancel / Close
            </button>
          </div>
        </form>
        <p role="status" aria-live="polite" aria-atomic="true">
          {busy
            ? "Loading — read-only request in progress. Close or Escape is available. "
            : ""}
          Freshness: <strong>{fresh}</strong>
          {fresh === "Stale" ? " — Recompute with reviewed inputs." : ""}
          {data
            ? ` · ${data.status} · ${data.calculation_complete ? "Complete calculation" : "Incomplete"} · Dependency coverage ${data.coverage_complete ? "Complete for supplied scope" : "Incomplete"}`
            : ""}
          {option
            ? ` · Selected candidate ${option.option_id} of ${data?.options.length}; Validation Pending.`
            : ""}
        </p>
        <p>
          Current only means this retained review matched a fresh SQLite read.
          It is not resource reservation, dependency approval or dispatch
          safety.
        </p>
        {data && (
          <>
            <details>
              <summary>
                Explicit dependencies / locks / source fingerprints
              </summary>
              <p>
                Review {data.review_id}; input {data.input_fingerprint};
                proposal {data.proposal_fingerprint}. {data.policy_status}
              </p>
              <ul>
                {data.explicit_edges.map((e, i) => (
                  <li key={i}>
                    WorkItem #{e.predecessor} → #{e.successor}: {e.kind}, lag{" "}
                    {e.lag} {e.lag_unit}
                  </li>
                ))}
              </ul>
              <ul>
                {data.locks.map((l) => (
                  <li key={l.work_item_id}>
                    WorkItem #{l.work_item_id}: {lockLabel(l.work_item_id)}
                  </li>
                ))}
              </ul>
            </details>
            <h3>Candidate comparison</h3>
            {!data.options.length && (
              <div
                className="chain-table-scroll"
                tabIndex={0}
                role="region"
                aria-label="Protected WorkItems without a candidate"
              >
                <table>
                  <thead>
                    <tr>
                      <th>WorkItem</th>
                      <th>Current dates</th>
                      <th>Proposed</th>
                      <th>Locks</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.work_info.map((w) => (
                      <tr key={w.work_item_id}>
                        <td>
                          {w.job_number} / WorkItem #{w.work_item_id}
                        </td>
                        <td>
                          {span(
                            data.saved_scope.filter(
                              (r) =>
                                r.work_item_id === w.work_item_id &&
                                r.record_kind === "FullDayDraft",
                            ),
                          )}
                        </td>
                        <td>
                          Not calculated — inspect diagnostics; saved data
                          unchanged
                        </td>
                        <td>{lockLabel(w.work_item_id)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <p>
              {data.options.length} option(s);{" "}
              {data.affected_work_item_ids.length} affected WorkItem(s);{" "}
              {data.omitted_by_limit} omitted by result limit. Each option
              remains Pending.
            </p>
            {!data.options.length && (
              <p>
                No Candidate — inspect diagnostics and protected saved records.
                No whole-chain success is certified.
              </p>
            )}
            <div className="day-preview-toolbar">
              {data.options.map((o) => (
                <button
                  type="button"
                  key={o.option_id}
                  aria-pressed={selected === o.option_id}
                  disabled={edited || busy}
                  onClick={() => setSelected(o.option_id)}
                >
                  Compare option {o.option_id}: {o.start_date} → {o.finish_date}
                </button>
              ))}
            </div>
            {option && (
              <>
                <div
                  className="chain-table-scroll"
                  tabIndex={0}
                  role="region"
                  aria-label="WorkItem Before and After comparison"
                >
                  <table>
                    <thead>
                      <tr>
                        <th>Project / WorkItem</th>
                        <th>Current dates</th>
                        <th>Proposed dates</th>
                        <th>Crew before → proposed</th>
                        <th>Confirmed remaining before → proposed</th>
                      </tr>
                    </thead>
                    <tbody>
                      {option.plans.map((p) => {
                        const info = data.work_info.find(
                          (w) => w.work_item_id === p.work_item_id,
                        );
                        return (
                          <tr key={p.work_item_id}>
                            <td>
                              {info?.job_number ?? `Project #${p.project_id}`} ·{" "}
                              {info?.site_name} / WorkItem #{p.work_item_id}{" "}
                              {info?.work_type}
                            </td>
                            <td>{span(p.before)}</td>
                            <td>
                              {p.start_date} → {p.finish_date}
                              <br />
                              {p.proposed.length} reviewed dates
                            </td>
                            <td>
                              #{p.original_crew_id} → #{p.proposed_crew_id}
                            </td>
                            <td>
                              {p.previous_confirmed_remaining_days ??
                                "Not recorded"}{" "}
                              → {p.confirmed_remaining_days}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
                {option.plans.map((p) => (
                  <details key={p.work_item_id}>
                    <summary>
                      WorkItem #{p.work_item_id} — dates, locks and all resource
                      reasons
                    </summary>
                    <p>{lockLabel(p.work_item_id)}</p>
                    <p>
                      Dependency reason:{" "}
                      {p.dependency_reasons.join("; ") ||
                        "Explicit changed root / no inferred dependency"}
                    </p>
                    <h4>Current saved records</h4>
                    <Records rows={p.before} />
                    <h4>Proposed — never saved</h4>
                    <Records rows={p.proposed} />
                    <h4>Skipped dates</h4>
                    <ul>
                      {p.skipped_dates.map((s) => (
                        <li key={s.local_date}>
                          {s.local_date}: {s.reasons.join("; ")}
                        </li>
                      ))}
                    </ul>
                    <h4>Per-date resource checks</h4>
                    <ul>
                      {p.checks.map((c) => (
                        <li key={c.local_date}>
                          {c.local_date}
                          <ul>
                            {c.checks.map((x, i) => (
                              <li key={i}>
                                {x.check}: <strong>{x.state}</strong> —{" "}
                                {x.reasons.join("; ") || "No additional reason"}
                              </li>
                            ))}
                          </ul>
                        </li>
                      ))}
                    </ul>
                  </details>
                ))}
              </>
            )}
            <details open={!data.options.length}>
              <summary>
                All diagnostics / lock conflicts ({data.diagnostics.length})
              </summary>
              <ul>
                {data.diagnostics.map((d, i) => (
                  <li key={i}>
                    {d.state} · WorkItem {d.work_item_id ?? "scope"} · Crew{" "}
                    {d.crew_id ?? "Not recorded"} · {d.local_date ?? ""}:{" "}
                    {d.reason} {d.details.join("; ")}
                  </li>
                ))}
              </ul>
            </details>
            <details>
              <summary>
                Saved review scope and protected records (
                {data.protected_assignments.length})
              </summary>
              <h4>Coherent saved scope</h4>
              <Records rows={data.saved_scope} />
              <h4>Protected / not released</h4>
              <Records rows={data.protected_assignments} />
              <p>
                Protected stale Rig claims: {data.protected_rig_claims.length}.
                Their occupancy is retained, not inherited as new approval.
              </p>
              <details>
                <summary>Complete protected Rig context</summary>
                <pre>{JSON.stringify(data.protected_rig_claims, null, 2)}</pre>
              </details>
            </details>
          </>
        )}
      </div>
    </Dialog>
  );
}
