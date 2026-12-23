from pathlib import Path
import sqlite3
import unittest
from references import load_references

ROOT = Path(__file__).resolve().parent


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript((ROOT / "schema.sql").read_text())
        with self.db:
            load_references(self.db, ROOT / "tb2023.csv")

    def test_isolated_repeatable_snapshot(self):
        with self.db:
            load_references(self.db, ROOT / "tb2023.csv")
        self.assertEqual(self.db.execute(
            "SELECT count(*), count(distinct model), sum(engineering_ready) FROM reference_candidates"
        ).fetchone(), (65, 29, 0))
        self.assertEqual(self.db.execute("SELECT count(*) FROM measurements").fetchone()[0], 0)

    def test_conversion(self):
        self.assertEqual(self.db.execute(
            "SELECT page, model, length_mm, width_mm, height_mm, mass_kg FROM reference_candidates WHERE lin_index='W83529-61'"
        ).fetchone(), ("D-24", "D7G", 6934, 3658, 3353, 22725))

    def test_bad_snapshot_rollback(self):
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute("UPDATE reference_candidates SET engineering_ready=1")
        self.assertEqual(self.db.execute("SELECT sum(engineering_ready) FROM reference_candidates").fetchone()[0], 0)
