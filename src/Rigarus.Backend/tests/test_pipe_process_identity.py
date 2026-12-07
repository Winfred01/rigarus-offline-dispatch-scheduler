"""Pure A-P2 contracts. No Native(), child, Pipe, backend or DB execution."""

import ast
import copy
import hashlib
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import native_pipe_a as driver
import native_pipe_a_authorization as approval
import pipe_process_identity as identity


def node(pid, created, image):
    return dict(
        pid=pid, created=created, image_sha=image * 64, alive=True, exit_code=None
    )


def fixture(direct=False):
    d = node(100, 1000, "a")
    p = node(200, 2000, "a" if direct else "b")
    c = copy.deepcopy(p) if direct else node(300, 3000, "a")
    edges = {"100": 99, "200": 100}
    if not direct:
        edges["300"] = 200
    attempt = dict(
        execution="12345678-1234-4234-8234-123456789abc",
        source="c" * 40,
        driver=d,
        interpreter_sha="a" * 64,
        requested_sha=p["image_sha"],
        manifest={
            k: "d" * 64 for k in ("driver", "identity", "native", "original", "product")
        },
    )
    launch = dict(popen=p, popen_pid=200)
    child = dict(
        execution=attempt["execution"],
        source=attempt["source"],
        manifest=copy.deepcopy(attempt["manifest"]),
        self=c,
        driver=copy.deepcopy(d),
        launcher=copy.deepcopy(p),
        ppid=100 if direct else 200,
        edges=edges,
    )
    observed = dict(
        driver=copy.deepcopy(d),
        popen=copy.deepcopy(p),
        child=copy.deepcopy(c),
        edges=copy.deepcopy(edges),
    )
    return attempt, launch, child, observed


class FakeHandle(int):
    closed = False
    fail = False

    def Close(self):
        if self.fail:
            raise OSError("synthetic close failure")
        self.closed = True


class FakeNative:
    def __init__(self, values):
        self.values = copy.deepcopy(values)
        self.owned, self.closed, self.calls = [], [], []
        self.fail_close = False
        self.exited = False

    def open(self, pid):
        handle = {100: 1000, 200: 2000, 300: 3000}[pid]
        self.owned.append(handle)
        return handle

    def info(self, handle):
        self.calls.append(("info", handle))
        if self.exited:
            raise OSError("image unavailable after exit")
        role = {1000: "driver", 2000: "popen", 3000: "child"}[handle]
        return copy.deepcopy(self.values[role])

    def edges(self, wanted):
        self.calls.append(("snapshot", tuple(sorted(wanted))))
        return {int(k): v for k, v in self.values["edges"].items()}

    def state(self, handle):
        self.calls.append(("state", handle))
        role = {1000: "driver", 2000: "popen", 3000: "child"}[handle]
        n = self.values[role]
        return dict(pid=n["pid"], created=n["created"], alive=False, exit_code=0)

    def close(self):
        self.closed.extend(not self.fail_close for _ in self.owned)
        self.owned.clear()


class StrictIdentityTests(unittest.TestCase):
    def setUp(self):
        self.a, self.l, self.c, self.o = fixture()

    def result(self):
        return identity.classify(self.a, self.l, self.c, self.o)

    def denied(self):
        self.assertNotEqual(self.result()[0], "PASS")

    def test_01_direct_exact_owned_child(self):
        self.assertEqual(identity.classify(*fixture(True)), ("PASS", "DIRECT"))

    def test_02_exact_owned_venv_chain(self):
        self.assertEqual(self.result(), ("PASS", "EXACT_OWNED_VENV_REDIRECTOR"))

    def test_03_execution_token_mismatch(self):
        self.c["execution"] = "wrong"
        self.denied()

    def test_04_popen_handle_pid_mismatch(self):
        self.l["popen_pid"] = 201
        self.denied()

    def test_05_launcher_creation_changed(self):
        self.o["popen"]["created"] += 1
        self.denied()

    def test_06_child_creation_changed(self):
        self.o["child"]["created"] += 1
        self.denied()

    def test_07_pid_reused_same_image(self):
        self.c["self"]["created"] += 10000
        self.denied()

    def test_08_launcher_image_mismatch(self):
        self.a["requested_sha"] = "e" * 64
        self.denied()

    def test_09_child_image_mismatch(self):
        self.c["self"]["image_sha"] = self.o["child"]["image_sha"] = "e" * 64
        self.denied()

    def test_10_driver_generation_changed(self):
        self.o["driver"]["created"] += 1
        self.denied()

    def test_11_real_child_parent_not_launcher(self):
        self.o["edges"]["300"] = 100
        self.denied()

    def test_12_real_launcher_parent_not_driver(self):
        self.o["edges"]["200"] = 99
        self.denied()

    def test_13_unknown_intermediate(self):
        for edges in (self.o["edges"], self.c["edges"]):
            edges.update({"300": 250, "250": 200})
        self.c["ppid"] = 250
        self.denied()

    def test_14_forged_ancestor_does_not_replace_immediate_edge(self):
        self.o["edges"].update({"200": 150, "150": 100})
        self.denied()

    def test_15_parent_early_exit(self):
        self.o["driver"].update(alive=False, exit_code=0)
        self.denied()

    def test_16_native_handle_failure_prevents_release(self):
        chain, api, _ = self.chain()
        release = Mock()
        with patch.object(api, "info", side_effect=OSError("invalid handle")):
            with self.assertRaises(OSError):
                identity.admitted_action(chain, self.a, self.c, release)
        release.assert_not_called()

    def test_17_incomplete_snapshot(self):
        del self.o["edges"]["300"]
        self.denied()

    def test_18_contradictory_native_observers(self):
        self.c["launcher"]["pid"] = 201
        self.denied()

    def test_19_token_or_source_missing(self):
        for field in ("execution", "source", "manifest"):
            with self.subTest(field=field):
                a = copy.deepcopy(self.a)
                del a[field]
                self.assertNotEqual(
                    identity.classify(a, self.l, self.c, self.o)[0], "PASS"
                )

    def test_20_incomplete_exit_not_complete(self):
        self.assertFalse(identity.terminal_complete({}, {}, []))

    def test_21_exited_image_query_not_repeated(self):
        chain, api, process = self.chain()
        chain.admit(self.a, self.c)
        api.exited = True
        with self.assertRaises(OSError):
            api.info(3000)  # Deliberately unavailable; finish must not ask again.
        api.calls.clear()
        result = chain.finish(8, lambda: 0)
        self.assertEqual(
            result, dict(child_exit=0, popen_exit=0, owned_live_residual=0)
        )
        self.assertFalse(any(k == "info" for k, _ in api.calls))
        process.wait.assert_called_once_with(timeout=8)

    def test_22_close_handle_failure_never_terminal_success(self):
        chain, api, process = self.chain()
        api.fail_close = True
        process._handle.fail = True
        closed = chain.close()
        self.assertEqual(
            closed, dict(query_handles_closed=False, popen_handle_closed=False)
        )
        self.assertFalse(
            identity.terminal_complete(
                dict(child_exit=0, popen_exit=0, owned_live_residual=0),
                closed,
                [True] * 3,
            )
        )

    def test_23_identity_rejection_never_releases_full_pipe(self):
        chain, _, _ = self.chain()
        self.c["execution"] = "forged"
        enter = Mock()
        with self.assertRaises(identity.IdentityRefused):
            identity.admitted_action(chain, self.a, self.c, enter)
        enter.assert_not_called()
        self.assertIsNone(chain.proof)

    def test_24_no_new_authorization_parent_and_child_closed(self):
        with (
            patch.object(
                approval, "common_root", return_value=Path("synthetic-common")
            ),
            patch.object(
                approval,
                "records",
                side_effect=approval.ReleaseRefused("A_P2_NATIVE_NOT_AUTHORIZED"),
            ),
            patch.object(driver, "Native") as native,
            patch.object(driver, "_authorized_parent") as parent,
            patch.object(driver, "_authorized_child") as child,
        ):
            for entry, args in ((driver.run_once, ()), (driver.child, ("token",))):
                with self.assertRaisesRegex(RuntimeError, "A_P2_NATIVE_NOT_AUTHORIZED"):
                    entry(*args)
            native.assert_not_called()
            parent.assert_not_called()
            child.assert_not_called()

    def chain(self):
        api = FakeNative(self.o)
        process = SimpleNamespace(
            pid=200, _handle=FakeHandle(2000), wait=Mock(return_value=0)
        )
        chain = identity.OwnedChain(api, 100, "a" * 64)
        chain.register(process, "b" * 64)
        return chain, api, process

    def test_driver_independently_reads_exact_popen_handle(self):
        chain, api, _ = self.chain()
        release = Mock()
        identity.admitted_action(chain, self.a, self.c, release)
        self.assertGreaterEqual(api.calls.count(("info", 2000)), 3)
        self.assertIn(("snapshot", (100, 200, 300)), api.calls)
        self.assertNotIn(2000, api.owned)  # Actual Popen owns it, not a child claim.
        self.assertEqual(chain.observed["edges"], self.o["edges"])
        release.assert_called_once_with(chain.proof)

    def test_popen_pid_cannot_be_taken_from_child_json(self):
        api = FakeNative(self.o)
        process = SimpleNamespace(pid=201, _handle=FakeHandle(2000))
        chain = identity.OwnedChain(api, 100, "a" * 64)
        with self.assertRaisesRegex(identity.IdentityRefused, "POPEN_HANDLE_PID"):
            chain.register(process, "b" * 64)

    def test_two_parent_reads_reject_generation_race(self):
        chain, api, _ = self.chain()
        edges = api.edges

        def changed(wanted):
            value = edges(wanted)
            api.values["child"]["created"] += 1
            return value

        with patch.object(api, "edges", changed):
            with self.assertRaisesRegex(
                identity.IdentityRefused, "LIVE_GENERATION_CHANGED"
            ):
                chain.admit(self.a, self.c)

    def test_driver_anchor_cannot_be_replaced_by_attempt(self):
        chain, _, _ = self.chain()
        self.a["driver"]["created"] += 1
        with self.assertRaisesRegex(identity.IdentityRefused, "DRIVER_ANCHOR_CHANGED"):
            chain.admit(self.a, self.c)

    def test_bad_hex_or_missing_image_or_script_refused(self):
        for field, value in (
            ("requested_sha", "z" * 64),
            ("interpreter_sha", None),
            ("source", ""),
        ):
            with self.subTest(field=field):
                a = copy.deepcopy(self.a)
                a[field] = value
                self.assertNotEqual(
                    identity.classify(a, self.l, self.c, self.o)[0], "PASS"
                )
        del self.a["manifest"]["driver"]
        self.denied()

    def test_child_script_change_refused(self):
        self.c["manifest"]["driver"] = "e" * 64
        self.denied()

    def test_direct_same_pid_but_different_generation_refused(self):
        a, launch, c, o = fixture(True)
        c["self"]["created"] += 1
        o["child"]["created"] += 1
        self.assertNotEqual(identity.classify(a, launch, c, o)[0], "PASS")

    def test_exit_pid_reuse_and_wait_disagreement_refused(self):
        chain, api, process = self.chain()
        chain.admit(self.a, self.c)
        api.values["child"]["created"] += 1
        with self.assertRaisesRegex(identity.IdentityRefused, "CHILD_EXIT_UNPROVEN"):
            chain.finish(8, lambda: 0)
        chain, api, process = self.chain()
        chain.admit(self.a, self.c)
        process.wait.return_value = 1
        with self.assertRaisesRegex(identity.IdentityRefused, "WAIT_EXIT_MISMATCH"):
            chain.finish(8, lambda: 0)

    def test_close_revokes_proof_and_old_handle_cannot_admit(self):
        chain, _, _ = self.chain()
        chain.admit(self.a, self.c)
        closed = chain.close()
        self.assertTrue(all(closed.values()))
        self.assertIsNone(chain.proof)
        with self.assertRaises(identity.IdentityRefused):
            chain.finish(8, lambda: 0)

    def test_query_close_exception_does_not_skip_popen_close(self):
        chain, api, process = self.chain()
        with patch.object(api, "close", side_effect=OSError("close")):
            self.assertFalse(chain.close()["query_handles_closed"])
        self.assertTrue(process._handle.closed)

    def test_exit_timeout_not_forged_completed(self):
        chain, _, process = self.chain()
        chain.admit(self.a, self.c)
        process.wait.side_effect = TimeoutError("owned timeout")
        with self.assertRaises(TimeoutError):
            chain.finish(8, lambda: 0)

    def test_gate_has_no_environment_or_cli_activation(self):
        source = Path(driver.__file__).read_text(encoding="utf-8")
        tree = ast.parse(source)
        gate = next(
            n
            for n in tree.body
            if isinstance(n, ast.FunctionDef) and n.name == "native_authorization"
        )
        calls = [ast.unparse(n.func) for n in ast.walk(gate) if isinstance(n, ast.Call)]
        self.assertIn("approval.records", calls)
        self.assertIn("approval.authorize", calls)
        self.assertNotIn("subprocess.Popen", calls)
        self.assertFalse(any(isinstance(n, ast.arg) for n in ast.walk(gate.args)))
        self.assertIsNone(driver.LabOutput)
        self.assertIsNone(driver.original)

    def test_original_native_assertions_file_is_byte_preserved(self):
        original = Path(driver.__file__).with_name("test_offline_lab_output.py")
        self.assertEqual(
            hashlib.sha256(original.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "fc16e28bf97b8988984bac23a27081533cedd7f362516f5e420d538ea488eae5",
        )

    def test_real_popen_anchor_direct_case_uses_same_retained_handle(self):
        attempt, _, child, observed = fixture(True)
        api = FakeNative(observed)
        process = SimpleNamespace(
            pid=200, _handle=FakeHandle(2000), wait=Mock(return_value=0)
        )
        chain = identity.OwnedChain(api, 100, "a" * 64)
        chain.register(process, "a" * 64)
        self.assertEqual(chain.admit(attempt, child)["topology"], "DIRECT")
        self.assertEqual(chain.handles["child"], chain.handles["popen"])
        self.assertEqual(api.owned, [1000])
        self.assertEqual(chain.finish(8, lambda: 0)["child_exit"], 0)
        self.assertTrue(all(chain.close().values()))

    def test_source_version_mismatch_is_not_success(self):
        self.c["source"] = "f" * 40
        self.denied()

    def test_closed_popen_handle_not_registered(self):
        api = FakeNative(self.o)
        handle = FakeHandle(2000)
        handle.closed = True
        chain = identity.OwnedChain(api, 100, "a" * 64)
        with self.assertRaisesRegex(identity.IdentityRefused, "POPEN_HANDLE_CLOSED"):
            chain.register(SimpleNamespace(pid=200, _handle=handle), "b" * 64)

    def test_missing_liveness_or_nonpositive_creation_refused(self):
        for value in (None, False, "true"):
            o = copy.deepcopy(self.o)
            o["child"]["alive"] = value
            self.assertNotEqual(identity.classify(self.a, self.l, self.c, o)[0], "PASS")
        self.c["self"]["created"] = 0
        self.denied()

    def test_expired_deadline_does_not_wait_or_claim_exit(self):
        chain, _, process = self.chain()
        chain.admit(self.a, self.c)
        with self.assertRaisesRegex(identity.IdentityRefused, "EXIT_DEADLINE"):
            chain.finish(0, lambda: 0)
        process.wait.assert_not_called()

    def test_successful_exit_does_not_imply_handle_close(self):
        exit_observed = dict(child_exit=0, popen_exit=0, owned_live_residual=0)
        self.assertFalse(
            identity.terminal_complete(
                exit_observed,
                dict(query_handles_closed=True, popen_handle_closed=False),
                [True] * 3,
            )
        )
        self.assertFalse(
            identity.terminal_complete(
                exit_observed,
                dict(query_handles_closed=True, popen_handle_closed=True),
                [True, False, True],
            )
        )

    def test_rejected_child_token_never_reaches_native_or_full_pipe(self):
        # Drive the real child-side token boundary with file/JSON fakes only.
        root = Mock()
        root.__truediv__ = Mock(return_value=Mock(read_bytes=Mock(return_value=b"{}")))
        with (
            patch.object(
                driver.json,
                "loads",
                return_value=dict(execution="expected", parent_pid=100),
            ),
            patch.object(driver, "sealed"),
            patch.object(driver, "Native") as native,
            patch.object(driver, "_full_pipe_body") as full,
        ):
            with self.assertRaisesRegex(identity.IdentityRefused, "TOKEN_MISMATCH"):
                driver._authorized_child("wrong", dict(root=root))
            native.assert_not_called()
            full.assert_not_called()

    def test_failed_admission_cannot_retry_different_child(self):
        chain, _, _ = self.chain()
        wrong = copy.deepcopy(self.c)
        wrong["execution"] = "wrong"
        with self.assertRaises(identity.IdentityRefused):
            chain.admit(self.a, wrong)
        with self.assertRaisesRegex(identity.IdentityRefused, "CHAIN_STATE"):
            chain.admit(self.a, self.c)

    def test_failed_exit_observation_cannot_wait_again(self):
        chain, _, process = self.chain()
        chain.admit(self.a, self.c)
        process.wait.side_effect = TimeoutError("owned timeout")
        with self.assertRaises(TimeoutError):
            chain.finish(8, lambda: 0)
        with self.assertRaisesRegex(identity.IdentityRefused, "NO_LIVE_PROOF"):
            chain.finish(8, lambda: 0)
        process.wait.assert_called_once()

    def test_lost_popen_handle_is_not_a_proven_cleanup(self):
        chain, _, process = self.chain()
        process._handle.closed = True
        self.assertFalse(chain.close()["popen_handle_closed"])


if __name__ == "__main__":
    unittest.main()
