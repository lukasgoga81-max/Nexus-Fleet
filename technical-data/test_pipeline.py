import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest
from unittest.mock import MagicMock
from urllib.error import HTTPError

import collector
import download
import extract
import quality
from units import normalize


class Pipeline(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copy(collector.ROOT / "schema.sql", self.root)
        (self.root / "documents").mkdir()
        (self.root / "incoming").mkdir()
        self.source = dict(url="company://test", manufacturer="Test",
                           permission_status="approved", permission_evidence="Synthetic fixture")
        self.save("sources", [self.source])

    def save(self, name, data):
        (self.root / (name + ".json")).write_text(json.dumps(data), encoding="utf-8")

    def test_table(self):
        meta = dict(source_url=self.source["url"], manufacturer="Liebherr", model="TEST",
                    category="test", file="test.html", revision="R1", decimal=",",
                    columns=[dict(configuration="A"), dict(configuration="B")])
        self.save("documents", [meta])
        (self.root / "documents/test.html").write_text(
            "<table><tr><th>Transporthöhe</th><td>2,750 m</td><td>3 m</td></tr></table>", encoding="utf-8")
        download.main(self.root)
        extract.main(self.root)
        self.assertEqual(collector.main(self.root)["added"], 2)
        self.assertEqual(collector.main(self.root)["duplicates"], 2)
        meta["revision"] = "R2"
        self.save("documents", [meta])
        extract.main(self.root)
        self.assertEqual(collector.main(self.root)["added"], 2)
        with sqlite3.connect(self.root / "catalog.sqlite") as db:
            self.assertEqual(db.execute("SELECT DISTINCT configuration,value FROM measurements ORDER BY configuration").fetchall(),
                             [("A", 2750), ("B", 3000)])
            self.assertEqual(db.execute("SELECT count(*) FROM document_versions").fetchone()[0], 2)
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())

    def test_field_conflict_and_revocation(self):
        path = self.root / "incoming/field.csv"
        header = (collector.ROOT / "field-template.csv").read_text()
        line = "company://test;Test;X;V;test;A;ticket;1;row 1;transport_mass;24,5;t;,\n"
        path.write_text(header + line + line.replace("24,5", "25"))
        self.assertEqual(collector.main(self.root)["added"], 2)
        with sqlite3.connect(self.root / "catalog.sqlite") as db:
            rows = db.execute("SELECT machine_id,configuration,parameter,value,review_status FROM measurements")
            self.assertEqual(quality.assess(rows)[0]["conflicts"], ["transport_mass"])
            self.save("sources", [])
            self.assertEqual(collector.main(self.root)["skipped"], 2)
            self.assertFalse(db.execute("SELECT id FROM sources WHERE permission_status='approved'").fetchall())

    def test_profiles(self):
        for brand, line, expected in [("Caterpillar", "Shipping weight 12 t", 12000),
                                      ("Volvo CE", "Overall transport length 6 m", 6000)]:
            row, = extract.extract(line, 2, {"manufacturer": brand})
            self.assertEqual(row["value"], expected)
            self.assertIn("page 2", row["document_location"])

    def test_force(self):
        self.assertEqual(normalize("rated_lashing_force", "1.5", "kN"), (1500, "N"))
        for bad in ["NaN", "1-3", "-5", "0"]:
            with self.assertRaises(ValueError):
                normalize("transport_mass", bad, "kg")

    def test_download(self):
        url = "https://example.org/doc.pdf"
        with self.assertRaises(ValueError):
            download.check("https://other.example/doc.pdf", url)
        opener = MagicMock()
        response = opener.open.return_value
        response.geturl.return_value = url
        response.read.return_value = b"fixture"
        response.headers = {"ETag": "test"}
        target = self.root / "test.pdf"
        download.fetch(url, target, opener)
        opener.open.side_effect = HTTPError(url, 304, "", {}, None)
        download.fetch(url, target, opener)
        self.assertIn("test", opener.open.call_args.args[0].headers.values())
        self.assertEqual(target.read_bytes(), b"fixture")
