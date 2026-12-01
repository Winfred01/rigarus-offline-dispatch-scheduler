import json
import pathlib
import shutil
import tempfile
import time
import unittest
import uuid
from contextlib import contextmanager
from unittest.mock import patch

from foreman_choice_fixture import seed
from native_foreman_buffer import DRAIN, INSTALL, fixture_root, wait_file
from native_webview_observer import owned_listener


@contextmanager
def new_smoke():
    root = pathlib.Path(tempfile.gettempdir()) / (
        "rigarus-tauri-smoke-" + uuid.uuid4().hex
    )
    root.mkdir()
    try:
        yield root
    finally:
        assert root.parent == pathlib.Path(tempfile.gettempdir())
        assert len(root.name) == len("rigarus-tauri-smoke-") + 32
        shutil.rmtree(root)


class ForemanCausalTests(unittest.TestCase):
    def test_equal_business_fixture_independent_profile_and_complete_proof(self):
        with new_smoke() as first, new_smoke() as second:
            seed(first)
            seed(second)
            a = json.loads((first / "choice-fixture.local.json").read_text())
            b = json.loads((second / "choice-fixture.local.json").read_text())
            self.assertEqual(a["business_sha256"], b["business_sha256"])
            self.assertNotEqual(a["proof"]["profile_id"], b["proof"]["profile_id"])
            self.assertEqual(a["facts"]["foreman"]["employee_id"], 1)
            self.assertEqual(len(a["facts"]["foreman"]["history"]), 1)
            self.assertEqual(fixture_root(first), first.resolve())

    def test_nonempty_fixture_and_wrong_database_identity_rejected(self):
        with new_smoke() as root:
            seed(root)
            with self.assertRaises(ValueError):
                seed(root)
            record = json.loads((root / "choice-fixture.local.json").read_text())
            record["proof"]["profile_id"] = str(uuid.uuid4())
            (root / "choice-fixture.local.json").write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                fixture_root(root)

    def test_buffer_is_passive_target_only_and_bounded(self):
        self.assertIn("foreman-employee", INSTALL)
        self.assertIn("o.events.length>=512", INSTALL)
        self.assertIn("passive:true", INSTALL)
        self.assertIn("performance.timeOrigin", INSTALL)
        for forbidden in (
            "dispatchEvent",
            ".click(",
            ".value=",
            "fetch(",
            "setInterval",
        ):
            self.assertNotIn(forbidden, INSTALL + DRAIN)

    def test_file_handshake_stops_on_abort_and_never_requires_renderer_polling(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            abort = root / "abort"
            abort.write_text("{}")
            self.assertFalse(wait_file(root / "missing", time.monotonic() + 1, abort))
            present = root / "done"
            present.write_text("{}")
            self.assertTrue(wait_file(present, time.monotonic() + 1, abort))

    def test_causal_listener_requires_exact_verifier_mode_and_owned_child(self):
        with patch("native_webview_observer.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = '{"pid":1,"browser":[2]}'
            owned_listener(11, "synthetic.exe", 49501, "foreman-causal")
            command = run.call_args.args[0][-1]
            self.assertIn("Test-TauriForemanCausal.ps1", command)
            self.assertIn("RendererTracePort", command)
            self.assertIn("ParentProcessId=11", command)
            self.assertIn("OwningProcess", command)


if __name__ == "__main__":
    unittest.main()
