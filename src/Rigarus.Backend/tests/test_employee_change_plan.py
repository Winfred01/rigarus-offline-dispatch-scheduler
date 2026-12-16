import unittest
from dataclasses import FrozenInstanceError

from rigarus_backend.employee_foundation import (
    EmployeeIdentity,
    SkillTag,
    prepare_employee_change,
)
from rigarus_backend.roster import EmployeeDraft


class EmployeeChangePlanTests(unittest.TestCase):
    def setUp(self):
        self.draft = EmployeeDraft(" Synthetic Person ", None, 2)
        self.tags = (
            SkillTag(1, "Tower"),
            SkillTag(2, "Civil"),
            SkillTag(3, "Old", False),
        )
        self.people = (
            EmployeeIdentity(10, 4, " 00A1 ", True),
            EmployeeIdentity(11, 2, "B2", False),
        )

    def plan(self, **changes):
        args = {
            "draft": self.draft,
            "number": None,
            "selected": (1,),
            "new_names": (" New  Skill ",),
            "tags": self.tags,
            "crew_ids": (5,),
            "employees": self.people,
        }
        return prepare_employee_change(**{**args, **changes})

    def test_create_unassigned_and_explicit_skills_are_immutable(self):
        plan = self.plan(number=" 0007 ")
        self.assertIsNone(plan.employee_id)
        self.assertIsNone(plan.expected_revision)
        self.assertIsNone(plan.draft.home_crew_id)
        self.assertEqual((plan.number, plan.number_key), ("0007", "0007"))
        self.assertEqual(plan.tag_ids, (1,))
        self.assertEqual(plan.new_tags, (("New Skill", "new skill"),))
        with self.assertRaises(FrozenInstanceError):
            plan.number = "changed"

    def test_edit_keeps_own_number_and_reuses_existing_tag(self):
        plan = self.plan(
            number="00a1",
            employee_id=10,
            expected_revision=4,
            selected=(2,),
            new_names=("tower",),
            draft=EmployeeDraft("Synthetic", 5, 3, True, False),
        )
        self.assertEqual((plan.employee_id, plan.expected_revision), (10, 4))
        self.assertEqual(plan.tag_ids, (2, 1))
        self.assertEqual(plan.new_tags, ())
        self.assertFalse(plan.draft.active)
        self.assertEqual(self.people[0].number, " 00A1 ")

    def test_number_conflicts_include_inactive_and_casefold(self):
        for number in (" b2 ", "00a1"):
            with (
                self.subTest(number=number),
                self.assertRaisesRegex(ValueError, "number"),
            ):
                self.plan(number=number)
        self.assertEqual(self.plan(number="7").number, "7")

    def test_edit_requires_exact_existing_identity_and_revision(self):
        for employee_id, revision in (
            (10, None),
            (10, 3),
            (99, 1),
            (True, 4),
            (None, 1),
        ):
            with self.subTest(employee_id=employee_id, revision=revision):
                with self.assertRaises(ValueError):
                    self.plan(employee_id=employee_id, expected_revision=revision)

    def test_invalid_or_ambiguous_identity_snapshot_is_refused(self):
        for people in (
            (EmployeeIdentity(10, 0, None, True),),
            (EmployeeIdentity(10, 1, "A", True), EmployeeIdentity(10, 2, "B", True)),
            (EmployeeIdentity(10, 1, "A", True), EmployeeIdentity(11, 1, "a", False)),
            (EmployeeIdentity(True, 1, None, True),),
        ):
            with self.subTest(people=people), self.assertRaises(ValueError):
                self.plan(employees=people)

    def test_crew_must_exist_and_flags_must_be_boolean(self):
        for draft in (
            EmployeeDraft("Synthetic", 6, 1),
            EmployeeDraft("Synthetic", None, 1, 1, True),
            EmployeeDraft("Synthetic", None, 1, False, 1),
        ):
            with self.subTest(draft=draft), self.assertRaises(ValueError):
                self.plan(draft=draft)
        with self.assertRaises(ValueError):
            self.plan(crew_ids=(5, 5))

    def test_skills_and_new_names_are_validated_without_mutation(self):
        for changes in (
            {"selected": (3,)},
            {"selected": (True,)},
            {"selected": (1, 1)},
            {"new_names": ("Old",)},
            {"new_names": ("X", " x ")},
            {"new_names": ("A|B",)},
            {"selected": (1,) * 51},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.plan(**changes)
        self.assertEqual(self.tags[2], SkillTag(3, "Old", False))

    def test_edit_cannot_take_another_employees_number(self):
        with self.assertRaisesRegex(ValueError, "number"):
            self.plan(number=" b2 ", employee_id=10, expected_revision=4)
        for revision in (True, 0, -1, "4", 9_007_199_254_740_992):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                self.plan(employee_id=10, expected_revision=revision)

    def test_empty_catalogues_and_skill_limit(self):
        plan = self.plan(
            number=None, selected=(), new_names=(), tags=(), crew_ids=(), employees=()
        )
        self.assertEqual((plan.tag_ids, plan.new_tags), ((), ()))
        names = tuple(f"Synthetic {i}" for i in range(50))
        self.assertEqual(len(self.plan(selected=(), new_names=names).new_tags), 50)
        with self.assertRaises(ValueError):
            self.plan(selected=(1,), new_names=names)

    def test_number_normalization_preserves_leading_zeroes_and_internal_spaces(self):
        people = (EmployeeIdentity(12, 1, " 00 Straße ", False),)
        with self.assertRaisesRegex(ValueError, "number"):
            self.plan(number="00 STRASSE", employees=people)
        self.assertEqual(self.plan(number="00 1", employees=people).number, "00 1")
        for number in ("A\nB", "A\u202eB", "x" * 65):
            with self.subTest(number=number), self.assertRaises(ValueError):
                self.plan(number=number)


if __name__ == "__main__":
    unittest.main()
