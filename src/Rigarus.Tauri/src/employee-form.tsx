import { useState, type SubmitEvent } from "react";
import {
  applySkillPreset,
  searchSkills,
  storageBlock,
  type EmployeeDraft,
  type Foundation,
} from "./employee-foundation";

export function EmployeeForm({
  draft,
  crews,
  foundation,
  busy,
  uncertain,
  duplicates,
  duplicateReviewed,
  onDuplicateReview,
  onChange,
  onCancel,
  onSubmit,
}: {
  draft: EmployeeDraft;
  crews: { id: number; name: string; active: boolean }[];
  foundation?: Foundation;
  busy: boolean;
  uncertain: boolean;
  duplicates: { id: number; name: string }[];
  duplicateReviewed: boolean;
  onDuplicateReview: (checked: boolean) => void;
  onChange: (changes: Partial<EmployeeDraft>) => void;
  onCancel: () => void;
  onSubmit: (event: SubmitEvent<HTMLFormElement>) => void;
}) {
  const [term, setTerm] = useState("");
  const [selectionError, setSelectionError] = useState("");
  const block = storageBlock(draft, foundation);
  const tags = foundation?.tags ?? [];
  function addDraftTag() {
    const name = term.trim();
    if (
      !name ||
      [...name].length > 64 ||
      /[\p{Cc}\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069|]/u.test(name)
    ) {
      setSelectionError(
        "Enter a skill name of 1 to 64 characters without control characters or |.",
      );
      return;
    }
    if (draft.new_tag_names.includes(name)) {
      setSelectionError("This new skill is already in your selection.");
      return;
    }
    onChange({ new_tag_names: [...draft.new_tag_names, name] });
    setTerm("");
    setSelectionError("");
  }
  return (
    <form
      className="project-editor employee-form"
      onSubmit={onSubmit}
      onKeyDown={(e) => {
        if (e.key === "Escape" && !busy && !uncertain) {
          e.preventDefault();
          onCancel();
        }
      }}
    >
      <fieldset disabled={busy || uncertain}>
        <div className="project-fields">
          <label>
            Employee name
            <input
              id="employee-name"
              value={draft.name}
              maxLength={100}
              required
              autoFocus
              onChange={(e) => onChange({ name: e.target.value })}
            />
          </label>
          <label>
            Employee number (optional)
            <input
              value={draft.employee_number}
              maxLength={64}
              onChange={(e) => onChange({ employee_number: e.target.value })}
              placeholder="Keep leading zeros, e.g. 0007"
            />
          </label>
          <label>
            Home crew (optional)
            <select
              id="employee-home-crew"
              value={draft.home_crew_id ?? ""}
              onChange={(e) =>
                onChange({
                  home_crew_id:
                    e.target.value === "" ? null : Number(e.target.value),
                })
              }
            >
              <option value="">Unassigned</option>
              {crews.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                  {c.active ? "" : " (inactive)"}
                </option>
              ))}
            </select>
          </label>
          <label>
            Skill level
            <select
              id="employee-skill"
              required
              value={draft.skill_level || ""}
              onChange={(e) =>
                onChange({ skill_level: Number(e.target.value) })
              }
            >
              <option value="">Select a level</option>
              {[1, 2, 3].map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
          </label>
          <label>
            Foreman eligibility
            <select
              value={draft.foreman_eligible ? "eligible" : "not-eligible"}
              onChange={(e) =>
                onChange({ foreman_eligible: e.target.value === "eligible" })
              }
            >
              <option value="not-eligible">Not eligible</option>
              <option value="eligible">Eligible</option>
            </select>
          </label>
          <label>
            Status
            <select
              value={draft.active ? "active" : "inactive"}
              onChange={(e) =>
                onChange({ active: e.target.value === "active" })
              }
            >
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
            </select>
          </label>
        </div>
        {foundation && !crews.length && (
          <p>
            No crews exist yet. You can prepare an unassigned employee here;
            saving requires the employee storage upgrade.
          </p>
        )}
        <section
          className="employee-skills"
          aria-labelledby="employee-skills-heading"
        >
          <h3 id="employee-skills-heading">Skills</h3>
          <p>
            Skill tags are separate from Skill Level, Foreman eligibility and
            Driver approval.
          </p>
          <label>
            Skill preset (optional)
            <select
              disabled={!foundation?.presets.length}
              defaultValue=""
              aria-describedby="preset-help"
              onChange={(e) => {
                const preset = foundation?.presets.find(
                  (p) => p.id === Number(e.target.value),
                );
                if (!preset) return;
                try {
                  onChange({
                    tag_ids: applySkillPreset(draft.tag_ids, preset, tags),
                  });
                  setSelectionError("");
                } catch (error) {
                  setSelectionError(String(error));
                }
                e.target.value = "";
              }}
            >
              <option value="">
                {foundation?.presets.length
                  ? "Add skills from a preset"
                  : "Saved presets require the employee storage upgrade"}
              </option>
              {foundation?.presets.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
          </label>
          <p id="preset-help">
            Applying a preset adds a copy of its skills. Later preset edits do
            not change the employee.
          </p>
          <label htmlFor="employee-tag-search">
            Find or prepare a skill tag
          </label>
          <div className="search-controls">
            <input
              id="employee-tag-search"
              value={term}
              maxLength={64}
              onChange={(e) => setTerm(e.target.value)}
            />
            <button
              type="button"
              className="secondary-button"
              onClick={addDraftTag}
              disabled={
                !term.trim() ||
                draft.new_tag_names.length + draft.tag_ids.length >= 50
              }
            >
              Add new skill to selection
            </button>
          </div>
          <div className="employee-skill-options">
            {searchSkills(term, tags).map((t) => (
              <label key={t.id}>
                <input
                  type="checkbox"
                  checked={draft.tag_ids.includes(t.id)}
                  onChange={(e) =>
                    onChange({
                      tag_ids: e.target.checked
                        ? [...draft.tag_ids, t.id]
                        : draft.tag_ids.filter((id) => id !== t.id),
                    })
                  }
                />
                {t.name}
              </label>
            ))}
          </div>
          <ul className="employee-skill-selection" aria-label="Selected skills">
            {draft.tag_ids.map((id) => (
              <li key={id}>
                {tags.find((t) => t.id === id)?.name ?? `Skill #${id}`}{" "}
                <button
                  type="button"
                  aria-label={`Remove skill ${id}`}
                  onClick={() =>
                    onChange({ tag_ids: draft.tag_ids.filter((i) => i !== id) })
                  }
                >
                  Remove
                </button>
              </li>
            ))}
            {draft.new_tag_names.map((name, index) => (
              <li key={index}>
                {name} <small>New · not saved</small>{" "}
                <button
                  type="button"
                  aria-label={`Remove ${name}`}
                  onClick={() =>
                    onChange({
                      new_tag_names: draft.new_tag_names.filter(
                        (_, i) => i !== index,
                      ),
                    })
                  }
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
          <p>
            New skills are only draft selections here. Nothing is added to the
            shared catalogue until a supported employee save is confirmed.
          </p>
          {selectionError && (
            <p role="alert" className="error">
              {selectionError}
            </p>
          )}
        </section>
        {block && (
          <p
            id="employee-storage-block"
            className="employee-storage-block"
            role="status"
          >
            {block} Your form has not been saved.
          </p>
        )}
        {duplicates.length > 0 && (
          <section aria-label="Possible duplicate employees">
            <p>
              Existing employees with the same name:{" "}
              {duplicates.map((p) => `${p.name} (#${p.id})`).join(", ")}. No
              records will be merged.
            </p>
            <label>
              <input
                type="checkbox"
                checked={duplicateReviewed}
                onChange={(e) => onDuplicateReview(e.target.checked)}
              />
              I reviewed these matches and intend this save.
            </label>
          </section>
        )}
        <div className="actions">
          <button
            disabled={!!block}
            aria-describedby={block ? "employee-storage-block" : undefined}
          >
            Save employee
          </button>
          <button type="button" className="secondary-button" onClick={onCancel}>
            Cancel
          </button>
        </div>
      </fieldset>
      {uncertain && (
        <p className="error" role="alert">
          Save outcome is unknown. Do not submit again. Keep these details and
          verify the roster before another save.
        </p>
      )}
    </form>
  );
}
