from pathlib import Path
import unittest
import json
from civil import eligible


class Road(unittest.TestCase):
    def test_reference(self):
        rows = json.loads(Path(__file__).with_name("road-reference.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), len({(r["brand"],r["model"]) for r in rows}))
        for r in rows:
            self.assertTrue(r["source"].startswith("https://"))
            if "min" in r:
                self.assertLess(r["min"],r["max"])
                self.assertNotIn("transport",r)
            if "operatingCE" in r:
                self.assertNotIn("transport",r)
                self.assertNotIn("width",r)
        for brand, model in [("Wirtgen","W 210 Fi"),("Dynapac","PL 600 S"),("Kleemann","MC 110(i) EVO2")]:
            self.assertTrue(eligible(dict(manufacturer_candidate=brand,model_candidate=model)))
