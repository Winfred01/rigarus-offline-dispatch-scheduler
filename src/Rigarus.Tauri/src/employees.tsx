import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState, type SubmitEvent } from "react";
import { DailyEvidence } from "./daily-evidence";
import { EmployeeForm } from "./employee-form";
import {
  emptyEmployee,
  employeeErrors,
  homeCrewLabel,
  legacyEmployeeInput,
  readFoundation,
  readSavedEmployee,
  type Employee,
  type EmployeeDraft,
  type Foundation,
} from "./employee-foundation";

type HomeCrew = {
  id: number;
  name: string;
  type: "Civil" | "Tower";
  active: boolean;
};
function crewLabel(crew: HomeCrew) {
  return (
    crew.name +
    " (" +
    crew.type +
    " #" +
    crew.id +
    (crew.active ? ")" : ", inactive)")
  );
}

export function EmployeeRoster({
  onOpenWeek,
}: {
  onOpenWeek: (id: number) => void;
}) {
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [crews, setCrews] = useState<HomeCrew[]>([]);
  const [foundation, setFoundation] = useState<Foundation>();
  const [uncertain, setUncertain] = useState(false);
  const [duplicates, setDuplicates] = useState<{ id: number; name: string }[]>(
    [],
  );
  const [duplicateReviewed, setDuplicateReviewed] = useState(false);
  const [search, setSearch] = useState("");
  const [appliedSearch, setAppliedSearch] = useState("");
  const [editor, setEditor] = useState<{
    id: number | null;
    draft: EmployeeDraft;
  }>();
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [selectedEmployee, setSelectedEmployee] = useState<number>();
  const editTrigger = useRef<HTMLElement | null>(null);
  const crewsById = new Map(crews.map((crew) => [crew.id, crew]));

  async function load(term: string) {
    const [matches, homeCrews, storage] = await Promise.all([
      invoke<Employee[]>("search_employees", { term }),
      invoke<HomeCrew[]>("search_crews", { term: "" }),
      invoke<unknown>("read_employee_foundation"),
    ]);
    const supported = readFoundation(storage);
    setEmployees(matches);
    setFoundation(supported);
    setCrews(homeCrews);
    setAppliedSearch(term);
  }

  async function refresh(term: string) {
    setBusy(true);
    setError("");
    setStatus("");
    try {
      await load(term);
    } catch (failure) {
      setError(String(failure));
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    void refresh("");
  }, []);

  useEffect(() => {
    if (!editor && editTrigger.current?.isConnected)
      editTrigger.current.focus();
  }, [editor]);

  function edit(employee?: Employee) {
    editTrigger.current = document.activeElement as HTMLElement | null;
    setError("");
    setStatus("");
    setDuplicates([]);
    setDuplicateReviewed(false);
    if (employee) {
      const { name, home_crew_id, skill_level, foreman_eligible, active } =
        employee;
      setEditor({
        id: employee.id,
        draft: {
          ...emptyEmployee(),
          name,
          home_crew_id,
          skill_level,
          foreman_eligible,
          active,
        },
      });
    } else {
      setEditor({ id: null, draft: emptyEmployee() });
    }
  }

  function update(changes: Partial<EmployeeDraft>) {
    setDuplicateReviewed(false);
    if (editor)
      setEditor({ ...editor, draft: { ...editor.draft, ...changes } });
  }

  async function save(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!editor || busy || uncertain) return;
    const problems = employeeErrors(editor.draft);
    if (problems.length) {
      setError(problems.join(" "));
      return;
    }
    if (!foundation) {
      setError("Reload employee storage before saving.");
      return;
    }
    let input;
    try {
      input = legacyEmployeeInput(editor.draft, foundation);
    } catch (failure) {
      setError(String(failure));
      return;
    }
    setBusy(true);
    setError("");
    let dispatched = false;
    try {
      const preview = await invoke<{
        readonly: boolean;
        saved: boolean;
        legacy_save_allowed: boolean;
        possible_duplicates: { id: number; name: string }[];
      }>("preview_employee_foundation", {
        employee: { ...editor.draft, employee_id: editor.id },
      });
      readFoundation(preview);
      if (
        preview.readonly !== true ||
        preview.saved !== false ||
        preview.legacy_save_allowed !== true
      )
        throw Error(
          "Employee storage cannot save this selection. Nothing was submitted.",
        );
      if (
        !Array.isArray(preview.possible_duplicates) ||
        preview.possible_duplicates.length > 20 ||
        preview.possible_duplicates.some(
          (p) =>
            !Number.isSafeInteger(p.id) ||
            p.id <= 0 ||
            typeof p.name !== "string",
        )
      )
        throw Error(
          "Employee duplicate review is incomplete. Reload before saving.",
        );
      setDuplicates(preview.possible_duplicates);
      if (preview.possible_duplicates.length && !duplicateReviewed) {
        setError("Review the matching employees and confirm before saving.");
        return;
      }
      dispatched = true;
      const saved = readSavedEmployee(
        await invoke<unknown>("save_employee", {
          id: editor.id,
          employee: input,
        }),
        input,
        editor.id,
      );
      setEditor(undefined);
      setSelectedEmployee(saved.id);
      setStatus("Employee saved.");
      try {
        await load(appliedSearch);
      } catch {
        setError(
          "Employee was saved, but the roster could not refresh. Reload the roster; do not save again.",
        );
      }
    } catch (failure) {
      if (dispatched) setUncertain(true);
      setError(String(failure));
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="frame project-master">
      <div className="page-heading">
        <h1>Employees</h1>
        <button
          disabled={busy || !!editor || !foundation}
          title={
            !foundation
              ? "Load the employee roster before creating an employee."
              : undefined
          }
          onClick={() => edit()}
        >
          New employee
        </button>
      </div>
      {editor ? (
        <section aria-labelledby="employee-editor-title">
          <h2 id="employee-editor-title">
            {editor.id === null ? "New employee" : "Edit employee"}
          </h2>
          <EmployeeForm
            draft={editor.draft}
            crews={crews}
            foundation={foundation}
            busy={busy}
            uncertain={uncertain}
            duplicates={duplicates}
            duplicateReviewed={duplicateReviewed}
            onDuplicateReview={setDuplicateReviewed}
            onChange={update}
            onSubmit={save}
            onCancel={() => {
              setEditor(undefined);
              setError("");
            }}
          />
        </section>
      ) : (
        <div className="employee-directory-calendar">
          <section aria-labelledby="employee-list-title">
            <h2 id="employee-list-title">Employee roster</h2>
            <form
              className="project-search"
              onSubmit={(event) => {
                event.preventDefault();
                if (!busy) void refresh(search);
              }}
            >
              <label htmlFor="employee-search">
                Employee name, ID or Home Crew
              </label>
              <div className="search-controls">
                <input
                  id="employee-search"
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                />
                <button disabled={busy}>Search</button>
              </div>
            </form>
            <p className="project-status" role="status">
              {busy ? "Loading employees…" : status}
            </p>
            {employees.length ? (
              <div className="project-table">
                <table aria-label="Employee records">
                  <thead>
                    <tr>
                      {["Employee", "Home crew", "Profile / status"].map(
                        (label) => (
                          <th key={label} scope="col">
                            {label}
                          </th>
                        ),
                      )}
                    </tr>
                  </thead>
                  <tbody>
                    {employees.map((employee) => {
                      const crew =
                        employee.home_crew_id === null
                          ? undefined
                          : crewsById.get(employee.home_crew_id);
                      return (
                        <tr key={employee.id}>
                          <td>
                            <button
                              className="job-link"
                              aria-label={`Select employee calendar for ${employee.name}`}
                              aria-current={
                                selectedEmployee === employee.id
                                  ? "true"
                                  : undefined
                              }
                              disabled={busy}
                              onClick={() => setSelectedEmployee(employee.id)}
                            >
                              {employee.name}
                            </button>
                            <small>Employee #{employee.id}</small>
                            <div>
                              <button
                                className="job-link"
                                disabled={busy}
                                onClick={() => onOpenWeek(employee.id)}
                              >
                                Employee Week
                              </button>
                              <button
                                className="job-link"
                                aria-label={"Edit " + employee.name}
                                disabled={busy}
                                onClick={() => edit(employee)}
                              >
                                Edit
                              </button>
                            </div>
                          </td>
                          <td>
                            {crew
                              ? crewLabel(crew)
                              : homeCrewLabel(employee.home_crew_id, crews)}
                          </td>
                          <td>
                            <div>Level {employee.skill_level}</div>
                            <div>
                              {employee.foreman_eligible
                                ? "Foreman eligible"
                                : "Foreman not eligible"}
                            </div>
                            <div>Driver: {employee.driver_status}</div>
                            <div>{employee.active ? "Active" : "Inactive"}</div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            ) : !busy && !error ? (
              <p>
                {!crews.length
                  ? "No employees or crews yet. New employee opens an unassigned form; saving it requires the employee storage upgrade."
                  : appliedSearch
                    ? "No employees match your search."
                    : "No employees yet."}
              </p>
            ) : null}
          </section>
          {selectedEmployee ? (
            <DailyEvidence
              key={selectedEmployee}
              employee
              embedded
              initialEmployeeId={selectedEmployee}
            />
          ) : (
            <section>
              <h2>Employee calendar</h2>
              <p>
                Select an employee to inspect monthly daily and legacy evidence.
              </p>
            </section>
          )}
        </div>
      )}
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </main>
  );
}
