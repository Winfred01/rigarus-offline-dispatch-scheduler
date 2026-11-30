import json
import unittest

from native_webview_observer import diagnostic_socket


class DiagnosticSocketTests(unittest.TestCase):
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
