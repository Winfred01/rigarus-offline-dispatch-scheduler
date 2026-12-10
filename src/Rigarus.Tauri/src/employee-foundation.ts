export type EmployeeDraft = {
  name: string;
  home_crew_id: number | null;
  skill_level: number;
  foreman_eligible: boolean;
  active: boolean;
  employee_number: string;
  tag_ids: number[];
  new_tag_names: string[];
};
export type Employee = Pick<
  EmployeeDraft,
  "name" | "home_crew_id" | "skill_level" | "foreman_eligible" | "active"
> & {
  id: number;
  driver_status: "Unverified";
};
export type SkillTag = { id: number; name: string; active: boolean };
export type SkillPreset = {
  id: number;
  name: string;
  revision: number;
  tag_ids: number[];
};
export type Foundation = {
  format: "employee-foundation-preview-v1";
  status: "UpgradeRequired";
  nullable_home_crew: false;
  employee_numbers: false;
  skill_tags: false;
  skill_presets: false;
  tags: SkillTag[];
  presets: SkillPreset[];
  reason: string;
};

export function emptyEmployee(): EmployeeDraft {
  return {
    name: "",
    home_crew_id: null,
    skill_level: 0,
    foreman_eligible: false,
    active: true,
    employee_number: "",
    tag_ids: [],
    new_tag_names: [],
  };
}
export function readFoundation(value: unknown): Foundation {
  const v = value as Record<string, unknown> | null;
  if (
    !v ||
    v.format !== "employee-foundation-preview-v1" ||
    v.status !== "UpgradeRequired" ||
    ![
      "nullable_home_crew",
      "employee_numbers",
      "skill_tags",
      "skill_presets",
      "migration_allowed",
      "preparation_allowed",
      "verified_quiescent",
    ].every((k) => v[k] === false) ||
    !Array.isArray(v.tags) ||
    v.tags.length !== 0 ||
    !Array.isArray(v.presets) ||
    v.presets.length !== 0 ||
    typeof v.reason !== "string" ||
    !v.reason
  )
    throw Error(
      "Employee storage status is unavailable or unsupported. Reload before saving.",
    );
  return value as Foundation;
}
export function homeCrewLabel(
  id: number | null,
  crews: { id: number; name: string }[],
) {
  return id === null
    ? "Unassigned"
    : (crews.find((c) => c.id === id)?.name ?? `Crew #${id}`);
}
export function employeeErrors(draft: EmployeeDraft): string[] {
  const errors = [];
  if (
    !draft.name.trim() ||
    [...draft.name.trim()].length > 100 ||
    draft.name.includes("\0")
  )
    errors.push("Enter an employee name of 1 to 100 characters.");
  if (
    draft.home_crew_id !== null &&
    (!Number.isSafeInteger(draft.home_crew_id) || draft.home_crew_id <= 0)
  )
    errors.push("Select a home crew or Unassigned.");
  if (![1, 2, 3].includes(draft.skill_level))
    errors.push("Select a skill level from 1 to 3.");
  if (draft.tag_ids.length + draft.new_tag_names.length > 50)
    errors.push("Select up to 50 skills.");
  return errors;
}
export function storageBlock(draft: EmployeeDraft, foundation?: Foundation) {
  if (!foundation)
    return "Employee storage status must be loaded before saving.";
  return draft.home_crew_id === null ||
    draft.employee_number.trim() ||
    draft.tag_ids.length ||
    draft.new_tag_names.length
    ? foundation.reason
    : "";
}
// Search is advisory; Python's versioned NFC/casefold policy is authoritative.
export function searchSkills(term: string, tags: SkillTag[]) {
  const key = term.normalize("NFC").trim().toLowerCase();
  return tags
    .filter(
      (t) => t.active && t.name.normalize("NFC").toLowerCase().includes(key),
    )
    .slice(0, 100);
}
export function applySkillPreset(
  selected: number[],
  preset: SkillPreset,
  tags: SkillTag[],
) {
  const active = new Set(tags.filter((t) => t.active).map((t) => t.id));
  const members = [...selected, ...preset.tag_ids];
  if (
    !Number.isSafeInteger(preset.id) ||
    preset.id <= 0 ||
    !Number.isSafeInteger(preset.revision) ||
    preset.revision <= 0 ||
    members.some(
      (id) => !Number.isSafeInteger(id) || id <= 0 || !active.has(id),
    )
  )
    throw Error("Reload the preset and select up to 50 active skills.");
  const result = [...new Set(members)];
  if (result.length > 50)
    throw Error("Reload the preset and select up to 50 active skills.");
  return result;
}
export function legacyEmployeeInput(
  draft: EmployeeDraft,
  foundation: Foundation,
) {
  const errors = employeeErrors(draft);
  if (errors.length) throw Error(errors.join(" "));
  const blocked = storageBlock(draft, foundation);
  if (blocked) throw Error(blocked);
  return {
    name: draft.name.trim(),
    home_crew_id: draft.home_crew_id,
    skill_level: draft.skill_level,
    foreman_eligible: draft.foreman_eligible,
    active: draft.active,
  };
}

export function readSavedEmployee(
  value: unknown,
  input: ReturnType<typeof legacyEmployeeInput>,
  expectedId: number | null,
): Employee {
  const row = value as Employee | null;
  if (
    !row ||
    !Number.isSafeInteger(row.id) ||
    row.id <= 0 ||
    (expectedId !== null && row.id !== expectedId) ||
    row.name !== input.name ||
    row.home_crew_id !== input.home_crew_id ||
    row.skill_level !== input.skill_level ||
    row.foreman_eligible !== input.foreman_eligible ||
    row.active !== input.active ||
    row.driver_status !== "Unverified"
  )
    throw Error(
      "The saved employee response has the wrong identity or contents. Verify the roster; do not submit again.",
    );
  return row;
}
