import copy
import json
import subprocess
import sys
import unittest
from genomeintel.__main__ import load, select, validate

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.rows = load()
        self.data = {"schema_version": 1, "sources": copy.deepcopy(self.rows)}

    def test_no_duplicates(self):
        self.assertEqual(len(self.rows), len({x["id"] for x in self.rows}))

    def test_cacao_matches(self):
        self.assertIn("icgd", {x["id"] for x in select(self.rows, "cacao")})

    def test_accent_insensitivity(self):
        self.assertEqual(select(self.rows, "plátano"), select(self.rows, "PLATANO"))

    def test_kind_filter(self):
        self.assertEqual(["wcr-snp"], [r["id"] for r in select(self.rows, "cafe", "huella_genetica")])

    def test_worldwide_catalog(self):
        self.assertIn("genesys", {x["id"] for x in select(self.rows, "otro cultivo")})

    def test_duplicate_rejected(self):
        self.data["sources"].append(self.data["sources"][0])
        with self.assertRaises(ValueError): validate(self.data)

    def test_invalid_url(self):
        self.data["sources"][0]["url"] = "file:///tmp/data"
        with self.assertRaises(ValueError): validate(self.data)

    def test_claim_ingestion_rejected(self):
        self.data["sources"][0]["ingestion_status"] = "descargado"
        with self.assertRaises(ValueError): validate(self.data)

    def test_unverified_license_rejected(self):
        self.data["sources"][0]["terms_status"] = "libre"
        with self.assertRaises(ValueError): validate(self.data)

    def test_cli(self):
        p = subprocess.run([sys.executable, "-m", "genomeintel", "validate"], capture_output=True, text=True, check=True)
        self.assertEqual(len(self.rows), json.loads(p.stdout)["sources"])

if __name__ == "__main__":
    unittest.main()
