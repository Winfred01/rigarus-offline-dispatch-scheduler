"""In-process employee validation with storage unavailable by construction."""

import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from rigarus_backend.roster_api import employee_router


class EmployeeUnicodeApiTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(employee_router(Path("unused-synthetic.db")))
        self.client = TestClient(app, raise_server_exceptions=False)
        self.client.__enter__()
        self.addCleanup(self.client.__exit__, None, None, None)
        for target in (
            "rigarus_backend.roster_store.connect",
            "rigarus_backend.roster_api.connect",
            "rigarus_backend.roster_store.EmployeeStore.save",
        ):
            guard = patch(target, side_effect=AssertionError("Storage must not run"))
            mock = guard.start()
            self.addCleanup(guard.stop)
            self.addCleanup(mock.assert_not_called)

    def post(self, path, changes):
        data = {"name": "Synthetic", "home_crew_id": 1, "skill_level": 2, **changes}
        return self.client.post(
            path,
            content=json.dumps(data, ensure_ascii=True).encode("ascii"),
            headers={"content-type": "application/json"},
        )

    def test_unpaired_surrogates_return_safe_validation_errors(self):
        bad = chr(0xD800)
        cases = (
            ("/employees", {"name": bad}),
            ("/employees/foundation/preview", {"name": bad}),
            ("/employees/foundation/preview", {"employee_number": bad}),
            ("/employees/foundation/preview", {"new_tag_names": [bad]}),
            ("/employees/foundation/preview", {bad: "Synthetic"}),
        )
        for path, changes in cases:
            with self.subTest(path=path, field=ascii(next(iter(changes)))):
                response = self.post(path, changes)
                self.assertEqual(response.status_code, 422)
                json.dumps(response.json(), ensure_ascii=False).encode(
                    "utf-8", "strict"
                )

    def test_other_validation_errors_keep_standard_details(self):
        response = self.post("/employees/foundation/preview", {"skill_level": "bad"})
        self.assertEqual(response.status_code, 422)
        self.assertIsInstance(response.json()["detail"], list)

    def test_valid_supplementary_text_reaches_readonly_preview(self):
        connection = MagicMock()
        connection.execute.return_value.fetchone.return_value = (1,)
        connection.execute.return_value.fetchall.return_value = []
        with patch(
            "rigarus_backend.roster_api.connect", return_value=connection
        ) as read:
            response = self.post(
                "/employees/foundation/preview", {"name": "Synthetic \U0001f680"}
            )
            self.assertEqual(response.status_code, 200)
            read.assert_called_once_with(Path("unused-synthetic.db"), read_only=True)
            connection.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
