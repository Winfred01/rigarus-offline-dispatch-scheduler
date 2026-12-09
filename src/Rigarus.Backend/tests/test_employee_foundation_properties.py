"""#216: bounded generated-input regression properties for actual pure product rules.

No SQLite, HTTP, native worker, filesystem fixture, execution gate or external
property-testing dependency. This is a deterministic stdlib PBT pilot: it does
not claim Hypothesis shrinking, production persistence or Windows qualification.
Failures report a stable case seed for reproduction. Based on merged PR #209.
"""

import random
import unicodedata
import unittest

from rigarus_backend.employee_foundation import (
    NORMALIZER,
    SkillPreset,
    SkillTag,
    apply_preset,
    employee_number,
    foundation_status,
    prepare_skills,
    search_skills,
    skill_name,
)


SEEDS = range(256)
WORDS = ("Tower", "Crew", "Cafe\u0301", "Straße", "塔工", "Ωmega", "Rig", "Level")


class EmployeeFoundationProperties(unittest.TestCase):
    def test_skill_normalization_idempotent_and_nfc_casefold(self):
        """BUG-209-NORMALIZE: canonical display/key may not drift on second pass."""
        for seed in SEEDS:
            rng = random.Random(seed)
            words = [rng.choice(WORDS) for _ in range(rng.randint(1, 4))]
            raw = (
                " " * rng.randint(0, 4)
                + (" " * rng.randint(1, 4)).join(words)
                + " " * rng.randint(0, 4)
            )
            with self.subTest(seed=seed, raw=repr(raw)):
                display, key = skill_name(raw)
                self.assertEqual(skill_name(display), (display, key))
                self.assertEqual(unicodedata.normalize("NFC", display), display)
                self.assertEqual(key, unicodedata.normalize("NFC", display.casefold()))
                self.assertNotIn("  ", display)
                self.assertLessEqual(len(display), 64)

    def test_duplicate_new_skill_names_always_rejected_after_casefold(self):
        """BUG-209-DUPLICATE: distinct raw spellings cannot create a second key."""
        for seed in SEEDS:
            name = f"Skill {seed:03d}"
            with self.subTest(seed=seed):
                self.assertEqual(
                    skill_name(name)[1], skill_name(f" {name.upper()} ")[1]
                )
                with self.assertRaises(ValueError):
                    prepare_skills((), (name, f" {name.upper()} "), ())

    def test_active_catalogue_reused_instead_of_duplicate_creation(self):
        """BUG-209-REUSE: canonical name points to the existing active tag."""
        for seed in SEEDS:
            name = f"Skill {seed:03d}"
            tag = SkillTag(seed + 1, name)
            with self.subTest(seed=seed):
                result = prepare_skills((), (f" {name.upper()} ",), (tag,))
                self.assertEqual(
                    result,
                    {"tag_ids": [seed + 1], "new_tags": [], "normalizer": NORMALIZER},
                )

    def test_inactive_catalogue_never_reactivated_by_name(self):
        """BUG-209-INACTIVE: matching an inactive key must reject, not create."""
        for seed in SEEDS:
            name = f"Skill {seed:03d}"
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                prepare_skills((), (name.upper(),), (SkillTag(seed + 1, name, False),))

    def test_preset_union_order_and_idempotence(self):
        """BUG-209-PRESET: union is a value-copy, ordered and idempotent."""
        catalogue = tuple(SkillTag(i, f"Skill {i}") for i in range(1, 51))
        universe = list(range(1, 51))
        for seed in SEEDS:
            rng = random.Random(seed)
            selected = tuple(rng.sample(universe, rng.randint(0, 22)))
            ids = tuple(rng.sample(universe, rng.randint(0, 22)))
            preset = SkillPreset(1, "Synthetic", 1, ids)
            with self.subTest(seed=seed):
                expected = tuple(dict.fromkeys((*selected, *ids)))
                merged = apply_preset(selected, preset, catalogue)
                self.assertEqual(merged, expected)
                self.assertEqual(apply_preset(merged, preset, catalogue), merged)
                self.assertEqual(selected, tuple(selected))
                self.assertLessEqual(len(merged), 50)

    def test_invalid_or_inactive_preset_member_fails_closed(self):
        """BUG-209-PRESET-GATE: no nonpositive, bool, inactive or unknown IDs."""
        for seed in SEEDS:
            i = seed + 1
            catalogue = (
                SkillTag(i, f"Valid {i}"),
                SkillTag(i + 1000, f"Inactive {i}", False),
            )
            for bad in (0, -i, True, i + 1000, i + 5000, 2**53):
                with (
                    self.subTest(seed=seed, bad=repr(bad)),
                    self.assertRaises(ValueError),
                ):
                    apply_preset((), SkillPreset(1, "Synthetic", 1, (bad,)), catalogue)

    def test_selection_limit_fails_closed_at_51(self):
        """BUG-209-LIMIT: both new-tag input and preset union enforce 50."""
        names = tuple(f"Skill {i}" for i in range(51))
        catalogue = tuple(SkillTag(i + 1, name) for i, name in enumerate(names))
        with self.assertRaises(ValueError):
            prepare_skills((), names, ())
        with self.assertRaises(ValueError):
            apply_preset(
                tuple(range(1, 51)), SkillPreset(1, "Synthetic", 1, (51,)), catalogue
            )

    def test_employee_number_keeps_leading_zeroes_and_internal_spaces(self):
        """BUG-209-NUMBER: display remains distinct from numeric ID parsing."""
        for seed in SEEDS:
            raw = f"  {seed:06d}  {seed % 100:02d}  "
            with self.subTest(seed=seed):
                display, key = employee_number(raw)
                self.assertEqual(display, f"{seed:06d}  {seed % 100:02d}")
                self.assertEqual(employee_number(display), (display, key))
                self.assertNotEqual(employee_number(f"{seed}")[1], key)

    def test_search_returns_ordered_active_prefix_at_most_100(self):
        """BUG-209-SEARCH: filter active before truncating and retain order."""
        for seed in SEEDS:
            rng = random.Random(seed)
            catalogue = tuple(
                SkillTag(i + 1, f"Tower {i:03d}", rng.choice((True, False)))
                for i in range(150)
            )
            term = rng.choice(("tower", "TOWER", "Tower"))
            with self.subTest(seed=seed):
                expected = tuple(t for t in catalogue if t.active)[:100]
                self.assertEqual(search_skills(term, catalogue), expected)
                self.assertLessEqual(len(search_skills(term, catalogue)), 100)

    def test_control_bidi_and_separator_always_rejected(self):
        """BUG-209-INPUT: unsafe direction/control symbols never enter keys."""
        controls = ("\x00", "\x01", "\n", "\r", "\t", "\u202e", "\u2066", "\u061c", "|")
        for seed in SEEDS:
            rng = random.Random(seed)
            value = f"Skill {seed}"
            bad = rng.choice(controls)
            with (
                self.subTest(seed=seed, bad=repr(bad)),
                self.assertRaises(ValueError),
            ):
                skill_name(value[:3] + bad + value[3:])
            if bad != "|":
                with (
                    self.subTest(seed=seed, number_bad=repr(bad)),
                    self.assertRaises(ValueError),
                ):
                    employee_number(value[:3] + bad + value[3:])

    def test_preview_cannot_claim_storage_authority(self):
        """BUG-169-GATE: deterministic property over all unavailable capabilities."""
        status = foundation_status()
        for field in (
            "nullable_home_crew",
            "employee_numbers",
            "skill_tags",
            "skill_presets",
            "migration_allowed",
            "preparation_allowed",
            "verified_quiescent",
        ):
            with self.subTest(field=field):
                self.assertIs(status[field], False)
        self.assertEqual(status["tags"], [])
        self.assertEqual(status["presets"], [])
        self.assertEqual(status["status"], "UpgradeRequired")


if __name__ == "__main__":
    unittest.main()
