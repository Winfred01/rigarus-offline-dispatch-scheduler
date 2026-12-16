"""Pure preset planning checks. No database or API is opened."""

from dataclasses import FrozenInstanceError
import unittest

from rigarus_backend.employee_foundation import (
    SkillPreset,
    SkillTag,
    apply_preset,
    prepare_skill_preset,
)


class SkillPresetPlanningTests(unittest.TestCase):
    def setUp(self):
        self.tags = (
            SkillTag(1, "Tower"),
            SkillTag(2, "Driver training"),
            SkillTag(3, "Retired", active=False),
        )
        self.presets = (SkillPreset(10, "Café crew", 4, (1,)),)

    def plan(self, name, members, **kwargs):
        return prepare_skill_preset(name, members, self.tags, self.presets, **kwargs)

    def test_create_normalizes_name_and_preserves_explicit_members(self):
        plan = self.plan("  Straße\u00a0 team  ", (2, 1))
        self.assertIsNone(plan.preset_id)
        self.assertIsNone(plan.expected_revision)
        self.assertEqual((plan.name, plan.name_key), ("Straße team", "strasse team"))
        self.assertEqual(plan.tag_ids, (2, 1))
        with self.assertRaises(FrozenInstanceError):
            plan.name = "Changed"

    def test_equivalent_names_conflict_without_merging_languages(self):
        for name in ("CAFE\u0301  CREW", " café crew "):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.plan(name, (1,))
        self.assertEqual(self.plan("塔工", (1,)).name, "塔工")

    def test_invalid_names_are_rejected(self):
        for name in ("", "  ", "a|b", "a\nb", "a\u202eb", "x" * 65):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.plan(name, (1,))

    def test_edit_requires_exact_existing_revision(self):
        plan = self.plan("Café crew", (2,), preset_id=10, expected_revision=4)
        self.assertEqual((plan.preset_id, plan.expected_revision), (10, 4))
        for kwargs in (
            {"preset_id": 10},
            {"preset_id": 10, "expected_revision": 3},
            {"preset_id": 11, "expected_revision": 4},
            {"preset_id": True, "expected_revision": 4},
            {"expected_revision": 4},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.plan("Renamed", (1,), **kwargs)

    def test_edit_cannot_take_another_preset_name(self):
        presets = self.presets + (SkillPreset(11, "Other", 1, (2,)),)
        with self.assertRaises(ValueError):
            prepare_skill_preset(
                " OTHER ", (1,), self.tags, presets, preset_id=10, expected_revision=4
            )

    def test_members_must_be_distinct_active_positive_ids(self):
        for members in ((0,), (-1,), (True,), (3,), (99,), (1, 1)):
            with self.subTest(members=members), self.assertRaises(ValueError):
                self.plan("New", members)
        tags = tuple(SkillTag(i, f"Skill {i}") for i in range(1, 52))
        self.assertEqual(
            len(prepare_skill_preset("New", tuple(range(1, 51)), tags, ()).tag_ids), 50
        )
        with self.assertRaises(ValueError):
            prepare_skill_preset("New", tuple(range(1, 52)), tags, ())

    def test_edit_does_not_change_existing_preset_or_employee_selection(self):
        original = self.presets[0]
        employee = apply_preset((2,), original, self.tags)
        plan = self.plan("Renamed", (2,), preset_id=10, expected_revision=4)
        self.assertEqual(original, SkillPreset(10, "Café crew", 4, (1,)))
        self.assertEqual(employee, (2, 1))
        self.assertEqual(plan.tag_ids, (2,))

    def test_invalid_or_ambiguous_preset_catalogue_is_rejected(self):
        for presets in (
            self.presets + (SkillPreset(10, "Other", 1, ()),),
            self.presets + (SkillPreset(11, "CAFE\u0301 CREW", 1, ()),),
            (SkillPreset(0, "Other", 1, ()),),
            (SkillPreset(11, "Other", 0, ()),),
        ):
            with self.subTest(presets=presets), self.assertRaises(ValueError):
                prepare_skill_preset("New", (1,), self.tags, presets)


if __name__ == "__main__":
    unittest.main()
