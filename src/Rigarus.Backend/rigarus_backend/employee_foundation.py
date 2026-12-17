"""Employee/skill business validation. No database, schema or dispatch authority."""

from dataclasses import dataclass
import unicodedata

from .roster import EmployeeDraft

NORMALIZER = "employee-skills-nfc-casefold-v1"
BIDI = frozenset(
    "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)


def clean_text(value: str, label: str, limit: int, *, collapse=False) -> str:
    if type(value) is not str or any(
        unicodedata.category(c) == "Cc" or c in BIDI for c in value
    ):
        raise ValueError(f"{label} cannot contain control or direction characters.")
    if any(0xD800 <= ord(c) <= 0xDFFF for c in value):
        raise ValueError(f"{label} must contain valid Unicode.")
    text = unicodedata.normalize("NFC", value).strip()
    if collapse:
        text = " ".join(text.split())
    if not text or len(text) > limit:
        raise ValueError(f"{label} must contain 1 to {limit} characters.")
    return text


def employee_number(value: str | None) -> tuple[str | None, str | None]:
    if value is None or value == "":
        return None, None
    if (
        type(value) is str
        and value.isspace()
        and not any(unicodedata.category(c) == "Cc" or c in BIDI for c in value)
    ):
        return None, None
    display = clean_text(value, "Employee number", 64)
    return display, unicodedata.normalize("NFC", display.casefold())


def skill_name(value: str) -> tuple[str, str]:
    display = clean_text(value, "Skill name", 64, collapse=True)
    if "|" in display:
        raise ValueError("Skill name cannot contain the import separator |.")
    return display, unicodedata.normalize("NFC", display.casefold())


def search_skills(
    term: str, catalogue: tuple["SkillTag", ...]
) -> tuple["SkillTag", ...]:
    key = unicodedata.normalize("NFC", term.strip().casefold())
    if len(key) > 100:
        raise ValueError("Search skills with up to 100 characters.")
    return tuple(
        tag for tag in catalogue if tag.active and key in skill_name(tag.name)[1]
    )[:100]


@dataclass(frozen=True)
class SkillTag:
    id: int
    name: str
    active: bool = True


@dataclass(frozen=True)
class SkillPreset:
    id: int
    name: str
    revision: int
    tag_ids: tuple[int, ...]


def positive_id(value):
    return type(value) is int and 0 < value <= 9_007_199_254_740_991


def apply_preset(
    selected: tuple[int, ...], preset: SkillPreset, catalogue: tuple[SkillTag, ...]
) -> tuple[int, ...]:
    """Copy union, never bind an employee to mutable preset membership."""
    known = {tag.id for tag in catalogue if tag.active}
    members = (*selected, *preset.tag_ids)
    if any(not positive_id(i) or i not in known for i in members):
        raise ValueError("Select up to 50 existing active skills.")
    merged = tuple(dict.fromkeys(members))
    if len(merged) > 50:
        raise ValueError("Select up to 50 existing active skills.")
    if not positive_id(preset.id) or not positive_id(preset.revision):
        raise ValueError("Reload the skill preset before applying it.")
    return merged


def prepare_skills(
    selected: tuple[int, ...], names: tuple[str, ...], catalogue: tuple[SkillTag, ...]
) -> dict:
    if len(selected) + len(names) > 50 or len(set(selected)) != len(selected):
        raise ValueError("Select up to 50 skills without duplicate selections.")
    tags = {tag.id: tag for tag in catalogue}
    if len(tags) != len(catalogue):
        raise ValueError(
            "The skill catalogue contains duplicate identities. Reload it."
        )
    by_key = {}
    for tag in catalogue:
        key = skill_name(tag.name)[1]
        if key in by_key or not positive_id(tag.id):
            raise ValueError("The skill catalogue needs review. Reload it.")
        by_key[key] = tag
    if any(not positive_id(i) or i not in tags or not tags[i].active for i in selected):
        raise ValueError("Select existing active skills. Reload the catalogue.")
    ids = list(selected)
    pending = {}
    for value in names:
        display, key = skill_name(value)
        if key in by_key:
            tag = by_key[key]
            if not tag.active:
                raise ValueError("This skill is inactive. Review the catalogue.")
            if tag.id not in ids:
                ids.append(tag.id)
        elif key in pending:
            raise ValueError("Two new skill names normalize to the same skill.")
        else:
            pending[key] = display
    return {
        "tag_ids": ids,
        "new_tags": [{"name": display, "key": key} for key, display in pending.items()],
        "normalizer": NORMALIZER,
    }


def preset_name(value: str) -> tuple[str, str]:
    display = clean_text(value, "Preset name", 64, collapse=True)
    if "|" in display:
        raise ValueError("Preset name cannot contain the import separator |.")
    return display, unicodedata.normalize("NFC", display.casefold())


@dataclass(frozen=True)
class SkillPresetPlan:
    preset_id: int | None
    expected_revision: int | None
    name: str
    name_key: str
    tag_ids: tuple[int, ...]


def prepare_skill_preset(
    name: str,
    selected: tuple[int, ...],
    tags: tuple[SkillTag, ...],
    presets: tuple[SkillPreset, ...],
    *,
    preset_id: int | None = None,
    expected_revision: int | None = None,
) -> SkillPresetPlan:
    """Prepare an immutable change. Storage must recheck it in its transaction."""
    display, key = preset_name(name)
    if type(selected) is not tuple or any(not positive_id(i) for i in selected):
        raise ValueError("Select up to 50 existing active skills.")
    members = prepare_skills(selected, (), tags)["tag_ids"]
    by_id = {}
    by_key = {}
    for preset in presets:
        if type(preset) is not SkillPreset or not (
            positive_id(preset.id) and positive_id(preset.revision)
        ):
            raise ValueError("The preset catalogue needs review. Reload it.")
        _, existing_key = preset_name(preset.name)
        if preset.id in by_id or existing_key in by_key:
            raise ValueError("The preset catalogue needs review. Reload it.")
        by_id[preset.id] = preset
        by_key[existing_key] = preset.id
    if preset_id is None:
        if expected_revision is not None:
            raise ValueError("A new preset cannot have an existing revision.")
    elif (
        not positive_id(preset_id)
        or not positive_id(expected_revision)
        or preset_id not in by_id
        or by_id[preset_id].revision != expected_revision
    ):
        raise ValueError("This preset changed or is unavailable. Reload it.")
    if key in by_key and by_key[key] != preset_id:
        raise ValueError("A preset with this name already exists.")
    return SkillPresetPlan(preset_id, expected_revision, display, key, tuple(members))


@dataclass(frozen=True)
class EmployeeIdentity:
    id: int
    revision: int
    number: str | None
    active: bool


@dataclass(frozen=True)
class EmployeeChangePlan:
    employee_id: int | None
    expected_revision: int | None
    draft: EmployeeDraft
    number: str | None
    number_key: str | None
    tag_ids: tuple[int, ...]
    new_tags: tuple[tuple[str, str], ...]
    normalizer: str


def prepare_employee_change(
    draft: EmployeeDraft,
    number: str | None,
    selected: tuple[int, ...],
    new_names: tuple[str, ...],
    tags: tuple[SkillTag, ...],
    crew_ids: tuple[int, ...],
    employees: tuple[EmployeeIdentity, ...],
    *,
    employee_id: int | None = None,
    expected_revision: int | None = None,
) -> EmployeeChangePlan:
    """Plan one explicit change. The saving transaction must recheck its inputs."""
    if (
        type(draft) is not EmployeeDraft
        or type(draft.foreman_eligible) is not bool
        or type(draft.active) is not bool
    ):
        raise ValueError("Employee fields and flags must be valid.")
    if (
        type(crew_ids) is not tuple
        or any(not positive_id(i) for i in crew_ids)
        or len(set(crew_ids)) != len(crew_ids)
    ):
        raise ValueError("The Crew catalogue needs review. Reload it.")
    if draft.home_crew_id is not None and draft.home_crew_id not in crew_ids:
        raise ValueError("Select an existing home crew or Unassigned.")
    if (
        type(tags) is not tuple
        or any(
            type(tag) is not SkillTag
            or not positive_id(tag.id)
            or type(tag.active) is not bool
            for tag in tags
        )
        or type(selected) is not tuple
        or any(not positive_id(i) for i in selected)
        or type(new_names) is not tuple
    ):
        raise ValueError("Select valid skills and reload the catalogue.")
    skills = prepare_skills(selected, new_names, tags)
    display, key = employee_number(number)
    if type(employees) is not tuple:
        raise ValueError("The employee identities need review. Reload them.")
    by_id = {}
    by_number = {}
    for person in employees:
        if (
            type(person) is not EmployeeIdentity
            or not positive_id(person.id)
            or not positive_id(person.revision)
            or type(person.active) is not bool
            or person.id in by_id
        ):
            raise ValueError("The employee identities need review. Reload them.")
        _, existing_key = employee_number(person.number)
        if existing_key is not None and existing_key in by_number:
            raise ValueError("Employee numbers need review. Reload the identities.")
        by_id[person.id] = person
        if existing_key is not None:
            by_number[existing_key] = person.id
    if employee_id is None:
        if expected_revision is not None:
            raise ValueError("A new employee cannot have an existing revision.")
    elif (
        not positive_id(employee_id)
        or not positive_id(expected_revision)
        or employee_id not in by_id
        or by_id[employee_id].revision != expected_revision
    ):
        raise ValueError("This employee changed or is unavailable. Reload it.")
    if key is not None and key in by_number and by_number[key] != employee_id:
        raise ValueError("This employee number is already in use.")
    return EmployeeChangePlan(
        employee_id,
        expected_revision,
        draft,
        display,
        key,
        tuple(skills["tag_ids"]),
        tuple((tag["name"], tag["key"]) for tag in skills["new_tags"]),
        NORMALIZER,
    )


def foundation_status() -> dict:
    # Only schema21 is registered. Do not infer permission from table presence.
    return {
        "format": "employee-foundation-preview-v1",
        "status": "UpgradeRequired",
        "nullable_home_crew": False,
        "employee_numbers": False,
        "skill_tags": False,
        "skill_presets": False,
        "tags": [],
        "presets": [],
        "reason": "Unassigned employees, employee numbers and saved skills require the approved employee storage upgrade.",
        "migration_allowed": False,
        "preparation_allowed": False,
        "verified_quiescent": False,
    }
