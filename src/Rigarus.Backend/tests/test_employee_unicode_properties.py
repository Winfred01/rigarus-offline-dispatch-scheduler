"""Invalid Unicode must not reach employee persistence or JSON responses."""

import json
import unittest

from rigarus_backend.employee_foundation import employee_number, preset_name, skill_name
from rigarus_backend.roster import EmployeeDraft


class EmployeeUnicodeProperties(unittest.TestCase):
    def test_every_surrogate_is_rejected_in_each_employee_text_field(self):
        validators = (
            ("employee name", lambda value: EmployeeDraft(value, None, 2)),
            ("employee number", employee_number),
            ("skill name", skill_name),
            ("preset name", preset_name),
        )
        for code in range(0xD800, 0xE000):
            value = "Synthetic" + chr(code) + "Name"
            for label, validate in validators:
                with (
                    self.subTest(code=hex(code), field=label),
                    self.assertRaises(ValueError),
                ):
                    validate(value)

    def test_json_escaped_lone_surrogate_is_rejected(self):
        value = json.loads('"Synthetic' + chr(92) + 'ud800"')
        with self.assertRaises(ValueError):
            employee_number(value)
        with self.assertRaises(ValueError):
            EmployeeDraft(value, None, 2)

    def test_valid_unicode_scalars_still_encode_and_normalize(self):
        for code in (0xD7FF, 0xE000, 0x10000, 0x1F680, 0x10FFFF):
            value = "Synthetic" + chr(code)
            with self.subTest(code=hex(code)):
                self.assertEqual(EmployeeDraft(value, None, 2).name, value)
                for validate in (employee_number, skill_name, preset_name):
                    display, key = validate(value)
                    self.assertEqual(display, value)
                    display.encode("utf-8", "strict")
                    key.encode("utf-8", "strict")


if __name__ == "__main__":
    unittest.main()
