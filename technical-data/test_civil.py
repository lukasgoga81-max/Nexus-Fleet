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
