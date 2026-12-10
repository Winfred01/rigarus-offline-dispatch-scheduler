"""Employee/skill business validation. No database, schema or dispatch authority."""

from dataclasses import dataclass
import unicodedata

NORMALIZER = "employee-skills-nfc-casefold-v1"
BIDI = frozenset(
    "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)


def clean_text(value: str, label: str, limit: int, *, collapse=False) -> str:
    if type(value) is not str or any(
        unicodedata.category(c) == "Cc" or c in BIDI for c in value
    ):
        raise ValueError(f"{label} cannot contain control or direction characters.")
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
