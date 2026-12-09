"""P06: every raw preset member must be validated before equality deduplication.

Pure generated-input regressions against the real product module. No API,
SQLite, filesystem fixture, subprocess, migration or storage authority.
"""

from decimal import Decimal
from fractions import Fraction
import random
import unittest

from rigarus_backend.employee_foundation import SkillPreset, SkillTag, apply_preset


ERROR = "Select up to 50 existing active skills."


class IntAlias(int):
    """Must not satisfy the existing exact-int identity contract."""


class UnhashableInt(int):
    __hash__ = None


def ordered_reference(first, second):
    result = []
    for value in (*first, *second):
        if not any(value == existing for existing in result):
            result.append(value)
    return tuple(result)


class PresetRawValidation(unittest.TestCase):
    def assert_invalid(self, selected, members, catalogue=None):
        if catalogue is None:
            catalogue = (SkillTag(1, "Synthetic"),)
        with self.assertRaisesRegex(
            ValueError, r"^Select up to 50 existing active skills\.$"
        ):
            apply_preset(selected, SkillPreset(1, "Synthetic", 1, members), catalogue)

    def test_boolean_hidden_behind_integer_rejected(self):
        self.assert_invalid((1,), (True,))

    def test_float_hidden_behind_integer_rejected(self):
        self.assert_invalid((1,), (1.0,))

    def test_reverse_boolean_and_float_rejected(self):
        for alias in (True, 1.0):
            with self.subTest(alias=repr(alias)):
                self.assert_invalid((alias,), (1,))

    def test_aliases_within_each_source_rejected(self):
        for alias in (True, 1.0, Decimal(1), Fraction(1), IntAlias(1)):
            for selected, members in (((1, alias), ()), ((), (1, alias))):
                with self.subTest(alias=repr(alias), selected=selected):
                    self.assert_invalid(selected, members)

    def test_all_equal_noninteger_aliases_across_sources_rejected(self):
        for alias in (True, 1.0, Decimal(1), Fraction(1), IntAlias(1)):
            for first, second in (((1,), (alias,)), ((alias,), (1,))):
                with self.subTest(type=type(alias).__name__, first=first):
                    self.assert_invalid(first, second)

    def test_generated_float_and_subclass_collisions_rejected(self):
        for seed in range(128):
            identity = random.Random(seed).randint(1, 10000)
            catalogue = (SkillTag(identity, "Synthetic"),)
            for alias in (float(identity), IntAlias(identity)):
                with self.subTest(seed=seed, type=type(alias).__name__):
                    self.assert_invalid((identity,), (alias,), catalogue)

    def test_unhashable_member_is_validation_error_not_hash_error(self):
        for bad in ([], {}, {1}, UnhashableInt(1)):
            for selected, members in (((1,), (bad,)), ((bad,), (1,))):
                with self.subTest(type=type(bad).__name__):
                    self.assert_invalid(selected, members)

    def test_unknown_inactive_and_invalid_members_rejected(self):
        catalogue = (SkillTag(1, "Active"), SkillTag(2, "Inactive", False))
        for bad in (0, -1, False, 2, 3, "1", None, 2**53, float("nan"), float("inf")):
            with self.subTest(bad=repr(bad)):
                self.assert_invalid((1,), (bad,), catalogue)

    def test_unique_limits_49_50_accept_and_51_reject(self):
        catalogue = tuple(SkillTag(i, f"Synthetic {i}") for i in range(1, 52))
        for size in (49, 50):
            ids = tuple(range(1, size + 1))
            self.assertEqual(
                apply_preset(ids[:-1], SkillPreset(1, "X", 1, ids[-1:]), catalogue), ids
            )
        self.assert_invalid(tuple(range(1, 51)), (51,), catalogue)

    def test_repeated_raw_mentions_do_not_consume_unique_limit(self):
        catalogue = (SkillTag(1, "One"), SkillTag(2, "Two"))
        self.assertEqual(
            apply_preset((1,) * 100, SkillPreset(1, "X", 1, (2,) * 100), catalogue),
            (1, 2),
        )

    def test_generated_union_order_idempotence_and_inputs_preserved(self):
        catalogue = tuple(SkillTag(i, f"Synthetic {i}") for i in range(1, 51))
        before_catalogue = [(tag.id, tag.name, tag.active) for tag in catalogue]
        for seed in range(256):
            rng = random.Random(seed)
            selected = tuple(rng.choices(range(1, 51), k=rng.randrange(40)))
            ids = tuple(rng.choices(range(1, 51), k=rng.randrange(40)))
            selected_values, member_values = list(selected), list(ids)
            preset = SkillPreset(1, "Synthetic", 1, ids)
            with self.subTest(seed=seed):
                merged = apply_preset(selected, preset, catalogue)
                self.assertEqual(merged, ordered_reference(selected, ids))
                self.assertEqual(apply_preset(merged, preset, catalogue), merged)
                self.assertEqual(list(selected), selected_values)
                self.assertEqual(list(preset.tag_ids), member_values)
                self.assertIs(preset.tag_ids, ids)
                self.assertEqual(
                    [(tag.id, tag.name, tag.active) for tag in catalogue],
                    before_catalogue,
                )

    def test_strict_preset_identity_and_revision_preserved(self):
        catalogue = (SkillTag(1, "One"),)
        for bad in (True, 1.0, 0, -1, 2**53):
            for identity, revision in ((bad, 1), (1, bad)):
                with (
                    self.subTest(identity=repr(identity), revision=repr(revision)),
                    self.assertRaisesRegex(ValueError, "Reload the skill preset"),
                ):
                    apply_preset(
                        (1,), SkillPreset(identity, "X", revision, ()), catalogue
                    )

    def test_safe_integer_boundaries_accept(self):
        maximum = 9_007_199_254_740_991
        ids = (1, maximum)
        catalogue = tuple(SkillTag(i, f"Synthetic {n}") for n, i in enumerate(ids))
        self.assertEqual(
            apply_preset(
                (1,), SkillPreset(maximum, "X", maximum, (maximum,)), catalogue
            ),
            ids,
        )

    def test_empty_valid_preset_stays_empty(self):
        self.assertEqual(apply_preset((), SkillPreset(1, "X", 1, ()), ()), ())

    def test_invalid_member_retains_original_failure_priority(self):
        with self.assertRaisesRegex(
            ValueError, r"^Select up to 50 existing active skills\.$"
        ):
            apply_preset((0,), SkillPreset(0, "X", 0, ()), ())


if __name__ == "__main__":
    unittest.main()
