"""Pure metadata/classifier/AST tests. Never instantiate Native or launch."""

import ast
import copy
import ctypes
from pathlib import Path
import unittest
from types import SimpleNamespace

import launch_identity_p1 as p1


class IdentityTests(unittest.TestCase):
    def setUp(self):
        def node(pid, created, sha):
            return dict(pid=pid, created=created, image_sha=sha * 64, alive=True)

        root, launcher, child = (
            node(100, 1000, "a"),
            node(200, 2000, "b"),
            node(300, 3000, "a"),
        )
        self.a = dict(
            token="12345678-1234-4234-8234-123456789abc",
            root=root,
            requested_sha="b" * 64,
            source="c" * 40,
            script_sha="d" * 64,
        )
        self.l = dict(popen=launcher)
        self.c = dict(
            received_token=self.a["token"],
            self=child,
            root=copy.deepcopy(root),
            launcher=copy.deepcopy(launcher),
            ppid=200,
            edges={"200": 100, "300": 200},
            source=self.a["source"],
            script_sha=self.a["script_sha"],
        )
        self.o = dict(
            root=copy.deepcopy(root),
            popen=copy.deepcopy(launcher),
            child=copy.deepcopy(child),
            edges=copy.deepcopy(self.c["edges"]),
        )

    def result(self):
        return p1.classify(self.a, self.l, self.c, self.o)

    def test_matching_token_exact_owned_launcher_chain(self):
        self.assertEqual(self.result(), ("PASS", "EXACT_OWNED_VENV_REDIRECTOR"))

    def test_token_mismatch_refuses(self):
        self.c["received_token"] = "truncated"
        self.assertEqual(self.result(), ("FAIL", "TOKEN_MISMATCH"))

    def test_direct_parent_equal_direct_child_case(self):
        self.l["popen"] = copy.deepcopy(self.c["self"])
        self.a["requested_sha"] = "a" * 64
        self.c["launcher"] = copy.deepcopy(self.c["self"])
        self.c["ppid"] = 100
        self.c["edges"] = {"300": 100}
        self.o["popen"] = copy.deepcopy(self.c["self"])
        self.o["edges"] = {"300": 100}
        self.assertEqual(self.result(), ("PASS", "DIRECT"))

    def test_unexpected_parent_refuses(self):
        self.c["ppid"] = 999
        self.assertEqual(self.result()[0], "FAIL")

    def test_popen_pid_different_from_actual_child_is_explicit(self):
        self.assertNotEqual(self.l["popen"]["pid"], self.c["self"]["pid"])
        self.assertEqual(self.result()[1], "EXACT_OWNED_VENV_REDIRECTOR")

    def test_arbitrary_extra_ancestor_not_allowed(self):
        self.c["edges"]["300"] = 250
        self.o["edges"]["300"] = 250
        self.c["ppid"] = 250
        self.assertEqual(self.result(), ("FAIL", "UNKNOWN_PARENT_CHAIN"))

    def test_parent_exited_refuses(self):
        self.o["root"]["alive"] = False
        self.assertEqual(self.result(), ("FAIL", "PROCESS_NOT_LIVE"))

    def test_reused_root_pid_creation_mismatch_refuses(self):
        self.c["root"]["created"] += 1
        self.assertEqual(self.result(), ("FAIL", "ROOT_GENERATION_MISMATCH"))

    def test_reused_child_pid_creation_mismatch_refuses(self):
        self.o["child"]["created"] += 1
        self.assertEqual(self.result(), ("FAIL", "CHILD_GENERATION_MISMATCH"))

    def test_launcher_creation_mismatch_refuses(self):
        self.c["launcher"]["created"] += 1
        self.assertEqual(self.result(), ("FAIL", "POPEN_GENERATION_MISMATCH"))

    def test_missing_node_unknown(self):
        del self.c["launcher"]
        self.assertEqual(self.result()[0], "INCONCLUSIVE")

    def test_missing_chain_unknown(self):
        del self.o["edges"]["300"]
        self.assertEqual(self.result()[0], "INCONCLUSIVE")

    def test_missing_creation_unknown(self):
        self.c["self"]["created"] = 0
        self.assertEqual(self.result()[0], "INCONCLUSIVE")

    def test_unknown_liveness_is_not_success(self):
        self.o["root"]["alive"] = None
        self.assertEqual(self.result()[0], "INCONCLUSIVE")

    def test_image_mismatch_refuses(self):
        self.a["requested_sha"] = "e" * 64
        self.assertEqual(self.result(), ("FAIL", "IMAGE_MISMATCH"))

    def test_missing_token_unknown(self):
        self.a["token"] = None
        self.assertEqual(self.result()[0], "INCONCLUSIVE")

    def test_source_mismatch_refuses(self):
        self.c["source"] = "e" * 40
        self.assertEqual(self.result(), ("FAIL", "SOURCE_MISMATCH"))

    def test_snapshot_disagreement_refuses(self):
        self.o["edges"]["200"] = 999
        self.assertEqual(self.result(), ("FAIL", "POPEN_PARENT_MISMATCH"))

    def test_helper_no_pipe_backend_or_extra_launch(self):
        tree = ast.parse(Path(p1.__file__).read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        popens = [
            n
            for n in calls
            if isinstance(n.func, ast.Attribute) and n.func.attr == "Popen"
        ]
        self.assertEqual(len(popens), 1)
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        self.assertFalse(
            attrs
            & {
                "PIPE",
                "pipe",
                "CreatePipe",
                "WriteFile",
                "CancelSynchronousIo",
                "check_output",
                "run",
            }
        )
        imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        self.assertFalse(
            any(
                x and (x.startswith("rigarus_backend") or x.startswith("native_pipe_a"))
                for x in imports
            )
        )
        kw = {x.arg: ast.unparse(x.value) for x in popens[0].keywords}
        self.assertEqual(kw["stdin"], "subprocess.DEVNULL")
        self.assertEqual(kw["stdout"], "stdout")
        self.assertEqual(kw["stderr"], "stderr")

    def test_native_snapshot_abi_windows_x64(self):
        self.assertEqual(ctypes.sizeof(p1.Entry), 568)

    def test_postexit_state_does_not_query_an_unloaded_image(self):
        native = object.__new__(p1.Native)

        def times(handle, created, exited, kernel, user):
            created._obj.dwLowDateTime = 123
            return 1

        def exit_code(handle, code):
            code._obj.value = 0
            return 1

        native.k = SimpleNamespace(
            GetProcessTimes=times,
            WaitForSingleObject=lambda h, t: 0,
            GetExitCodeProcess=exit_code,
            GetProcessId=lambda h: 77,
        )
        self.assertEqual(
            native.state(1), dict(pid=77, created=123, alive=False, exit_code=0)
        )

    def test_postexit_generation_matches_held_identity(self):
        self.assertTrue(
            p1.exited_generation(
                dict(pid=77, created=123),
                dict(pid=77, created=123, alive=False, exit_code=0),
            )
        )

    def test_postexit_pid_reuse_cannot_become_success(self):
        self.assertFalse(
            p1.exited_generation(
                dict(pid=77, created=123),
                dict(pid=77, created=124, alive=False, exit_code=0),
            )
        )


if __name__ == "__main__":
    unittest.main()
