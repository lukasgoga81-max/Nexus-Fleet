import json
from pathlib import Path
import unittest
from civil import eligible


class CivilTests(unittest.TestCase):
    def test_scope(self):
        for maker, model, expected in [
            ("Liebherr Group", "Liebherr R 912", True),
            ("Volvo CE", "Volvo L120H", True),
            ("JCB", "JCB 3CX", True),
            ("Caterpillar Inc.", "Caterpillar 330 armored", False),
            ("Caterpillar Inc.", "D7G", False),
            ("ST Kinetics", "Spider Light Strike Vehicle", False),
            ("Mowag", "Mowag W300", False),
            ("Komatsu", "Q12345", False),
        ]:
            self.assertEqual(eligible(dict(manufacturer_candidate=maker, model_candidate=model)), expected)

    def test_snapshots(self):
        for name in ("discovery.json", "open_measurements.json"):
            for row in json.loads(Path(__file__).with_name(name).read_text(encoding="utf-8")):
                self.assertTrue(eligible(row), row)

    def test_model_index(self):
        import sqlite3
        from model_index import refresh
        root = Path(__file__).resolve().parent
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript((root / "schema.sql").read_text())
        count = refresh(db, root)
        self.assertGreaterEqual(count, 55)
        self.assertEqual(refresh(db, root), count)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM civil_review_queue WHERE model='TB216'").fetchone()[0], 1)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM measurements").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT DISTINCT status FROM civil_review_queue").fetchall(),
                         [("needs_transport_data",)])
