"""Bounded seeded properties of actual pure employee rules (no native/storage).
Literal contract oracles are independent of the product implementation.
No Hypothesis/shrinking or exhaustive historical-defect claim. P06 needs PR 218.
"""

import random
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
VECTORS = (
    ("Tower", "Tower", "tower"),
    ("Cafe\u0301", "Café", "café"),
    ("Straße", "Straße", "strasse"),
    ("塔工", "塔工", "塔工"),
    ("Ωmega", "Ωmega", "ωmega"),
    ("Ｔower", "Ｔower", "ｔower"),
)
EQUIVALENTS = (("Cafe\u0301", "CAFÉ"), ("Straße", "STRASSE"), ("Ωmega", "ωMEGA"))
APPROVED_BIDI = (
    "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)


def ordered_first_mentions(selected, members):
    expected = []
    for value in selected:
        if value not in expected:
            expected.append(value)
    for value in members:
        if value not in expected:
            expected.append(value)
    return tuple(expected)


class EmployeeFoundationProperties(unittest.TestCase):
    def test_normalization_independent_display_key_oracle(self):
        for seed in SEEDS:
            rng = random.Random(seed)
            words = [rng.choice(VECTORS) for _ in range(rng.randint(1, 4))]
            raw = (
                " " * rng.randint(0, 4)
                + (" " * rng.randint(1, 4)).join(word[0] for word in words)
                + " " * rng.randint(0, 4)
            )
            expected = (" ".join(w[1] for w in words), " ".join(w[2] for w in words))
            with self.subTest(seed=seed):
                self.assertEqual(skill_name(raw), expected)
                self.assertEqual(skill_name(expected[0]), expected)

    def test_unicode_duplicate_names_refused(self):
        for seed in SEEDS:
            left, right = EQUIVALENTS[seed % len(EQUIVALENTS)]
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                prepare_skills(
                    (), (left + str(seed), " " + right + str(seed) + " "), ()
                )

    def test_unicode_active_reuse_and_inactive_refusal(self):
        for seed in SEEDS:
            left, right = EQUIVALENTS[seed % len(EQUIVALENTS)]
            tag = SkillTag(seed + 1, left)
            catalogue, names = (tag,), (" " + right + " ",)
            snapshot = (catalogue, names, tag.id, tag.name, tag.active)
            with self.subTest(seed=seed):
                self.assertEqual(
                    prepare_skills((), names, catalogue),
                    {"tag_ids": [seed + 1], "new_tags": [], "normalizer": NORMALIZER},
                )
                self.assertEqual(
                    snapshot, (catalogue, names, tag.id, tag.name, tag.active)
                )
                self.assertIs(catalogue[0], tag)
                with self.assertRaises(ValueError):
                    prepare_skills((), names, (SkillTag(tag.id, left, False),))

    def test_width_distinct_names_stay_distinct(self):
        self.assertEqual(
            prepare_skills((), ("Tower", "Ｔower"), ()),
            {
                "tag_ids": [],
                "new_tags": [
                    {"name": "Tower", "key": "tower"},
                    {"name": "Ｔower", "key": "ｔower"},
                ],
                "normalizer": NORMALIZER,
            },
        )

    def test_preset_union_independent_oracle_and_input_invariance(self):
        catalogue = tuple(SkillTag(i, f"Skill {i}") for i in range(1, 51))
        for seed in SEEDS:
            rng = random.Random(seed)
            selected = tuple(rng.choices(range(1, 51), k=rng.randint(0, 30)))
            ids = tuple(rng.choices(range(1, 51), k=rng.randint(0, 30)))
            preset = SkillPreset(1, "Synthetic", 1, ids)
            before = (
                tuple(selected),
                preset.id,
                preset.name,
                preset.revision,
                tuple(preset.tag_ids),
                tuple((t.id, t.name, t.active) for t in catalogue),
            )
            with self.subTest(seed=seed):
                result = apply_preset(selected, preset, catalogue)
                self.assertEqual(result, ordered_first_mentions(selected, ids))
                self.assertEqual(apply_preset(result, preset, catalogue), result)
                self.assertEqual(
                    before,
                    (
                        selected,
                        preset.id,
                        preset.name,
                        preset.revision,
                        preset.tag_ids,
                        tuple((t.id, t.name, t.active) for t in catalogue),
                    ),
                )
                self.assertIs(preset.tag_ids, ids)

    def test_raw_aliases_never_hidden_by_deduplication(self):
        for alias in (True, 1.0):
            for selected, members in (
                ((1,), (alias,)),
                ((alias,), (1,)),
                ((1, alias), ()),
                ((), (1, alias)),
            ):
                with self.subTest(
                    alias=repr(alias), selected=selected, members=members
                ):
                    with self.assertRaises(ValueError):
                        apply_preset(
                            selected,
                            SkillPreset(1, "Synthetic", 1, members),
                            (SkillTag(1, "One"),),
                        )

    def test_invalid_unknown_and_inactive_preset_members_refused(self):
        for seed in SEEDS:
            i = seed + 1
            catalogue = (SkillTag(i, "Valid"), SkillTag(i + 1000, "Inactive", False))
            for bad in (0, -i, True, float(i), i + 1000, i + 5000, 2**53):
                with (
                    self.subTest(seed=seed, bad=repr(bad)),
                    self.assertRaises(ValueError),
                ):
                    apply_preset((), SkillPreset(1, "Synthetic", 1, (bad,)), catalogue)

    def test_49_50_accepted_51_refused_for_both_selection_and_preset(self):
        catalogue = tuple(SkillTag(i, f"Skill {i}") for i in range(1, 52))
        for count in (49, 50):
            ids = tuple(range(1, count + 1))
            names = tuple(f"New {i}" for i in ids)
            with self.subTest(count=count):
                self.assertEqual(
                    prepare_skills(ids, (), catalogue)["tag_ids"], list(ids)
                )
                self.assertEqual(
                    prepare_skills((), names, ())["new_tags"],
                    [{"name": f"New {i}", "key": f"new {i}"} for i in ids],
                )
                self.assertEqual(
                    apply_preset(
                        ids[:20], SkillPreset(1, "Synthetic", 1, ids[20:]), catalogue
                    ),
                    ids,
                )
        for selected, names in (
            (tuple(range(1, 52)), ()),
            ((), tuple(f"New {i}" for i in range(51))),
            (tuple(range(1, 51)), ("New",)),
        ):
            with (
                self.subTest(counts=(len(selected), len(names))),
                self.assertRaises(ValueError),
            ):
                prepare_skills(selected, names, catalogue)
        with self.assertRaises(ValueError):
            apply_preset(
                tuple(range(1, 51)), SkillPreset(1, "Synthetic", 1, (51,)), catalogue
            )
        self.assertEqual(
            apply_preset(
                (1,) * 100, SkillPreset(1, "Synthetic", 1, (2,) * 100), catalogue
            ),
            (1, 2),
        )

    def test_employee_number_independent_display_and_key(self):
        for seed in SEEDS:
            raw = f"  {seed:06d}  Ab{seed % 100:02d}  "
            expected = (
                f"{seed:06d}  Ab{seed % 100:02d}",
                f"{seed:06d}  ab{seed % 100:02d}",
            )
            with self.subTest(seed=seed):
                self.assertEqual(employee_number(raw), expected)
                self.assertEqual(employee_number(expected[0]), expected)
        for raw, display, key in VECTORS:
            self.assertEqual(employee_number(" " + raw + " "), (display, key))
        for blank in (None, "", " ", "\u2003"):
            self.assertEqual(employee_number(blank), (None, None))

    def test_search_mixed_catalogue_and_99_100_101_150_active_matches(self):
        for count in (99, 100, 101, 150):
            for seed in range(16):
                matching = [SkillTag(i + 1, f"Tower {i}") for i in range(count)]
                noise = [SkillTag(1000 + i, f"Other {i}") for i in range(151)]
                inactive = [
                    SkillTag(2000 + i, f"Tower inactive {i}", False) for i in range(101)
                ]
                catalogue = matching + noise + inactive
                random.Random(seed).shuffle(catalogue)
                matching_ids = {t.id for t in matching}
                expected = []
                for tag in catalogue:
                    if tag.id in matching_ids and len(expected) < 100:
                        expected.append(tag)
                frozen = tuple(catalogue)
                with self.subTest(seed=seed, active_matches=count):
                    actual = search_skills("  TOWER ", frozen)
                    self.assertEqual(actual, tuple(expected))
                    self.assertEqual(len(actual), min(count, 100))
                    self.assertEqual(tuple(catalogue), frozen)
                    for returned, original in zip(actual, expected):
                        self.assertIs(returned, original)

    def test_search_unicode_nonmatches_and_length(self):
        catalogue = (
            SkillTag(1, "Other"),
            SkillTag(2, "Café"),
            SkillTag(3, "CAFÉ", False),
        )
        self.assertEqual(search_skills("CAFE\u0301", catalogue), (catalogue[1],))
        self.assertEqual(search_skills("unknown", catalogue), ())
        with self.assertRaises(ValueError):
            search_skills("x" * 101, catalogue)

    def test_all_approved_bidi_and_cc_characters_refused(self):
        controls = tuple(chr(i) for i in (*range(32), *range(127, 160)))
        for bad in (*controls, *APPROVED_BIDI):
            for prefix in ("", "Ab", "A" * 63):
                with self.subTest(codepoint=hex(ord(bad)), position=len(prefix)):
                    with self.assertRaises(ValueError):
                        skill_name(prefix + bad + "Z")
                    with self.assertRaises(ValueError):
                        employee_number(prefix + bad + "Z")
        with self.assertRaises(ValueError):
            skill_name("Rigger|Driver")
        self.assertEqual(employee_number("AB|12"), ("AB|12", "ab|12"))

    def test_text_boundaries_and_invalid_types(self):
        for length in (1, 63, 64):
            self.assertEqual(skill_name("A" * length), ("A" * length, "a" * length))
            self.assertEqual(
                employee_number("A" * length), ("A" * length, "a" * length)
            )
        for bad in ("A" * 65, 1, True, [], {}, b"text"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    skill_name(bad)
                with self.assertRaises(ValueError):
                    employee_number(bad)
        for blank in ("", " ", "\u2003"):
            with self.assertRaises(ValueError):
                skill_name(blank)

    def test_preview_gates_closed_and_lists_independent(self):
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
        status["tags"].append("synthetic")
        self.assertEqual(foundation_status()["tags"], [])


if __name__ == "__main__":
    unittest.main()
