import json
import re
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from foreman_clear_fixture import seed, table_hashes


class ForemanClearFixtureTests(unittest.TestCase):
    def root(self):
        root = Path(tempfile.gettempdir()).resolve() / (
            "rigarus-tauri-smoke-" + uuid4().hex
        )
        root.mkdir()

        def cleanup():
            self.assertEqual(root.parent, Path(tempfile.gettempdir()).resolve())
            self.assertRegex(root.name, r"^rigarus-tauri-smoke-[0-9a-f]{32}$")
            self.assertFalse(root.is_symlink())
            shutil.rmtree(root)

        self.addCleanup(cleanup)
        return root

    def test_nonempty_root_is_rejected_before_creating_database(self):
        root = self.root()
        (root / "sentinel.txt").write_text("Synthetic keep", encoding="utf-8")
        with self.assertRaises(ValueError):
            seed(root)
        self.assertFalse((root / "data").exists())
        self.assertEqual((root / "sentinel.txt").read_text(), "Synthetic keep")

    def test_unowned_name_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="rigarus-unowned-fixture-") as path:
            with self.assertRaises(ValueError):
                seed(path)
            self.assertEqual(list(Path(path).iterdir()), [])

    def test_seeded_history_proof_and_readonly_repeat(self):
        root = self.root()
        seed(root)
        proof = json.loads((root / "foreman-fixture.local.json").read_text())
        db = root / "data" / "rigarus.db"
        self.assertEqual(proof["table_hashes"], table_hashes(db))
        with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as connection:
            self.assertEqual(
                connection.execute("PRAGMA integrity_check").fetchall(), [("ok",)]
            )
            self.assertEqual(
                connection.execute("PRAGMA foreign_key_check").fetchall(), []
            )
            self.assertEqual(
                connection.execute(
                    "SELECT EmployeeId FROM ForemanChanges ORDER BY Id"
                ).fetchall(),
                [(1,), (2,)],
            )
        self.assertFalse(proof["foreman"]["employee_active"])
        self.assertFalse(proof["foreman"]["employee_eligible"])
        self.assertTrue(
            re.fullmatch(r"[0-9a-f]{64}", next(iter(proof["table_hashes"].values())))
        )
