"""Pure fake-metadata diagnosis. No filesystem, SQLite, WinDLL or child process.

The fake API deliberately does NOT emulate Windows share-mode enforcement.
Modeled replacement tests are not native replacement/reparse qualification.
"""

import ast
import ctypes
from ctypes import wintypes
import hashlib
from contextlib import contextmanager, ExitStack
from itertools import product
import stat
from textwrap import dedent
from types import SimpleNamespace
import unittest

import s3_identity_reference as reference


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


class FakePath:
    def __init__(self, name, number, parent=None, directory=True):
        self.name = name
        self.parents = () if parent is None else (parent, *parent.parents)
        self.directory = directory
        self.object = SimpleNamespace(
            volume=11, file_id=number, size=0, attrs=0, links=1
        )

    def __str__(self):
        return self.name

    def is_dir(self):
        return self.directory

    def lstat(self):
        return SimpleNamespace(
            st_dev=self.object.volume,
            st_ino=self.object.file_id,
            st_size=self.object.size,
            st_mode=stat.S_IFDIR if self.directory else stat.S_IFREG,
            st_file_attributes=self.object.attrs,
            st_nlink=self.object.links,
        )


class FakeApi:
    def __init__(self, paths):
        self.paths = {str(p): p for p in paths}
        self.handles = {}
        self.opens = []
        self.reads = []

    def CreateFileW(self, name, access, share, security, creation, flags, template):
        handle = len(self.opens) + 1
        self.opens.append((name, access, share, creation, flags))
        self.handles[handle] = self.paths[name].object
        return handle

    def CloseHandle(self, handle):
        self.handles.pop(handle, None)

    def GetFileInformationByHandle(self, handle, pointer):
        self.reads.append(handle)
        value = self.handles.get(handle)
        if value is None:
            return 0
        info = pointer._obj
        info.attrs, info.volume, info.links = value.attrs, value.volume, value.links
        info.index_high, info.index_low = (
            value.file_id >> 32,
            value.file_id & 0xFFFFFFFF,
        )
        info.size_high, info.size_low = value.size >> 32, value.size & 0xFFFFFFFF
        return 1


class IdentityDiagnosisTests(unittest.TestCase):
    def setUp(self):
        self.root = FakePath("synthetic-root", 1)
        self.container = FakePath("container", 2, self.root)
        self.db = FakePath("database", 3, self.container, directory=False)
        self.api = FakeApi([self.root, self.container, self.db])
        self.ns = dict(
            require=require,
            os=SimpleNamespace(name="nt"),
            api=lambda: self.api,
            ctypes=ctypes,
            w=wintypes,
            stat=stat,
            SimpleNamespace=SimpleNamespace,
            contextmanager=contextmanager,
            ExitStack=ExitStack,
        )
        for name in ("ORDINARY", "PHYSICAL", "FILE_ID"):
            exec(
                compile(dedent(getattr(reference, name)), "<frozen-identity>", "exec"),
                self.ns,
            )
        self.ns["Image"] = SimpleNamespace(file_id=self.ns["file_id"])
        exec(compile(reference.PINS, "<frozen-pins>", "exec"), self.ns)

    def test_reference_hashes_and_effect_boundary(self):
        for name in ("PINS", "FILE_ID", "PHYSICAL", "ORDINARY"):
            source = getattr(reference, name)
            self.assertEqual(
                hashlib.sha256(source.encode()).hexdigest(),
                getattr(reference, name + "_SHA256"),
            )
            tree = ast.parse(dedent(source))
            self.assertFalse(
                any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(tree))
            )
            names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
            self.assertFalse(
                names & {"sqlite3", "subprocess", "WinDLL", "CDLL", "open"}
            )

    def test_unchanged_identity_and_size_pass(self):
        with self.ns["pins"](self.db) as held:
            self.assertTrue(held())
        self.assertFalse(self.api.handles)

    def test_directory_size_alone_rejects_original_comparator(self):
        with self.ns["pins"](self.container) as held:
            self.container.object.size = 4096
            self.assertFalse(held())
            self.assertEqual(
                self.ns["physical"](self.container, directory=True), [11, 2]
            )

    def test_database_size_alone_rejects_original_comparator(self):
        with self.ns["pins"](self.db) as held:
            self.db.object.size = 8192
            self.assertFalse(held())
            self.assertEqual(self.ns["physical"](self.db), [11, 3])

    def test_ancestor_size_can_fail_before_leaf_is_sampled(self):
        with self.ns["pins"](self.db) as held:
            self.root.object.size = 4096
            self.api.reads.clear()
            self.assertFalse(held())
            self.assertEqual(self.api.reads, [1])

    def test_volume_change_rejects(self):
        with self.ns["pins"](self.db) as held:
            self.db.object.volume = 12
            self.assertFalse(held())

    def test_file_id_change_rejects(self):
        with self.ns["pins"](self.db) as held:
            self.db.object.file_id = (1 << 40) + 33
            self.assertFalse(held())

    def test_closed_handle_is_error_not_boolean_mismatch(self):
        with self.ns["pins"](self.db) as held:
            self.api.CloseHandle(3)
            with self.assertRaisesRegex(ValueError, "^FILE_ID_UNAVAILABLE$"):
                held()

    def test_handle_reparse_and_hardlink_refuse(self):
        for field, value in (("attrs", 0x400), ("links", 2)):
            with self.subTest(field=field):
                self.setUp()
                with self.ns["pins"](self.db) as held:
                    setattr(self.db.object, field, value)
                    with self.assertRaisesRegex(ValueError, "^PATH_UNSAFE$"):
                        held()

    def test_initial_path_reparse_refuses_before_open(self):
        self.container.object.attrs = 0x400
        with self.assertRaisesRegex(ValueError, "^PATH_UNSAFE$"):
            with self.ns["pins"](self.db):
                self.fail("must not yield")
        self.assertFalse(self.api.handles)
        self.assertEqual([x[0] for x in self.api.opens], ["synthetic-root"])

    def test_initial_database_multiple_links_refuses(self):
        self.db.object.links = 2
        with self.assertRaisesRegex(ValueError, "^PATH_UNSAFE$"):
            with self.ns["pins"](self.db):
                self.fail("must not yield")
        self.assertFalse(self.api.handles)

    def test_modeled_file_replacement_needs_path_check_as_well_as_handle(self):
        before = self.ns["physical"](self.db)
        with self.ns["pins"](self.db) as held:
            self.db.object = SimpleNamespace(
                volume=11, file_id=44, size=0, attrs=0, links=1
            )
            self.assertTrue(held())  # fake has no kernel sharing enforcement
            self.assertNotEqual(self.ns["physical"](self.db), before)

    def test_modeled_directory_replacement_requires_parent_binding(self):
        before = self.ns["physical"](self.container, directory=True)
        with self.ns["pins"](self.db) as held:
            self.container.object = SimpleNamespace(
                volume=11, file_id=45, size=0, attrs=0, links=1
            )
            self.assertTrue(held())  # not proof a real Windows replacement is possible
            self.assertNotEqual(
                self.ns["physical"](self.container, directory=True), before
            )

    def test_size_and_identity_do_not_prove_content(self):
        original, changed = b"AAAA", b"BBBB"
        with self.ns["pins"](self.db) as held:
            self.assertTrue(held())
            self.assertEqual(len(original), len(changed))
            self.assertNotEqual(
                hashlib.sha256(original).digest(), hashlib.sha256(changed).digest()
            )

    def test_proposed_stable_projection_is_not_content_admission(self):
        original = dict(volume=11, file_id=3, size=0)
        grown = dict(volume=11, file_id=3, size=8192)

        def stable(x):
            return x["volume"], x["file_id"]

        self.assertEqual(stable(original), stable(grown))
        self.assertNotEqual(original, grown)  # sealed-image contract must still refuse
        for changed in (dict(grown, volume=12), dict(grown, file_id=4)):
            self.assertNotEqual(stable(original), stable(changed))

    def test_original_outer_short_circuit_for_all_boolean_cases(self):
        for a, b, c in product((False, True), repeat=3):
            with self.subTest(a=a, b=b, c=c):
                calls = []

                def observe(role, result):
                    calls.append(role)
                    return result

                scope = dict(
                    container_held=lambda: observe("container", a),
                    source_held=lambda: observe("source", b),
                    physical=lambda _: observe("path", [11, 3] if c else [11, 4]),
                    db=None,
                    db_id=[11, 3],
                )
                self.assertEqual(eval(reference.AGGREGATE, scope), a and b and c)
                expected = ["container"]
                if a:
                    expected += ["source"]
                if a and b:
                    expected += ["path"]
                self.assertEqual(calls, expected)

    def test_exception_does_not_masquerade_as_later_mismatch(self):
        def missing_handle():
            raise ValueError("FILE_ID_UNAVAILABLE")

        scope = dict(container_held=missing_handle)
        with self.assertRaisesRegex(ValueError, "^FILE_ID_UNAVAILABLE$"):
            eval(reference.AGGREGATE, scope)

    def test_original_open_order_flags_and_cleanup(self):
        with self.ns["pins"](self.db):
            self.assertEqual(
                [x[0] for x in self.api.opens],
                ["synthetic-root", "container", "database"],
            )
            for name, access, share, creation, flags in self.api.opens:
                self.assertEqual((access, share, creation), (0x80000000, 3, 3))
                self.assertTrue(flags & 0x200000)
                self.assertEqual(bool(flags & 0x2000000), name != "database")
        self.assertFalse(self.api.handles)


if __name__ == "__main__":
    unittest.main()
