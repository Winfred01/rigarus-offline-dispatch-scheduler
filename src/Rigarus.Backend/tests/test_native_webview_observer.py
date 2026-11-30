import json
import unittest
from unittest.mock import patch

from native_webview_observer import SCRIPT, diagnostic_socket, observe, owned_listener


class DiagnosticSocketTests(unittest.TestCase):
    def test_foreman_contract_is_explicit_and_passive(self):
        with patch("native_webview_observer.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = '{"pid":1,"browser":[2]}'
            self.assertEqual(
                owned_listener(11, "synthetic.exe", 49431, "foreman-employee")["pid"],
                1,
            )
            command = run.call_args.args[0][-1]
            self.assertIn("Test-TauriForemanHome.ps1", command)
            self.assertIn("ObserveChoice", command)
            self.assertIn("ParentProcessId=11", command)
            self.assertNotIn("Test-TauriProjectReopen.ps1", command)
        self.assertIn("optionEvidence", SCRIPT)
        for forbidden in ("dispatchEvent", ".click(", ".value=", "fetch("):
            self.assertNotIn(forbidden, SCRIPT)

    def test_observer_rejects_unknown_target_before_io(self):
        with patch("pathlib.Path.resolve") as resolve:
            with self.assertRaises(ValueError):
                observe(1, "synthetic.exe", 49431, "unused", "other-field")
            resolve.assert_not_called()

    def target(self, socket="ws://127.0.0.1:58986/devtools/page/synthetic"):
        return {
            "type": "page",
            "url": "http://tauri.localhost/",
            "webSocketDebuggerUrl": socket,
        }

    def test_exact_local_target_is_retained(self):
        self.assertEqual(
            diagnostic_socket(json.dumps([self.target()]).encode(), 58986),
            self.target()["webSocketDebuggerUrl"],
        )

    def test_unowned_authority_or_channel_is_rejected(self):
        for socket in (
            "ws://example.com:58986/devtools/page/x",
            "ws://127.0.0.1:58987/devtools/page/x",
            "wss://127.0.0.1:58986/devtools/page/x",
            "ws://user@127.0.0.1:58986/devtools/page/x",
            "ws://127.0.0.1:58986/arbitrary",
            "ws://127.0.0.1:58986/devtools/page/x?secret=x",
        ):
            with self.subTest(socket=socket), self.assertRaises(ValueError):
                diagnostic_socket(json.dumps([self.target(socket)]).encode(), 58986)

    def test_ambiguous_missing_and_oversize_are_rejected(self):
        for raw in (
            b"[]",
            json.dumps([self.target(), self.target()]).encode(),
            b" " * 262145,
        ):
            with self.assertRaises(ValueError):
                diagnostic_socket(raw, 58986)
