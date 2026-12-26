import gzip
import json
import tempfile
import unittest
from pathlib import Path
from genomeintel.references import DEFAULT, parse_fasta, source_url, verify
from genomeintel.coffee import load_panel, rank, normalize, DEFAULT as COFFEE
class ReferenceTests(unittest.TestCase):
    def test_real_plastome_archives(self):
        result=verify(DEFAULT)
        self.assertEqual(result["records"],12)
        self.assertEqual(result["bases"],1868162)
        self.assertEqual(result["failures"],0)
    def test_accession_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            parse_fasta(b">NC_123456.1 Coffea arabica chloroplast\nACGT\n","NC_123457.1",4,"Coffea arabica")
    def test_length_and_invalid_bases(self):
        with self.assertRaises(ValueError):
            parse_fasta(b">NC_123456.1 Coffea arabica chloroplast\nACGTX\n","NC_123456.1",5,"Coffea arabica")
    def test_version_required(self):
        with self.assertRaises(ValueError): source_url("NC_008535")
    def test_corrupt_archive_detected(self):
        manifest=json.loads((DEFAULT/"manifest.json").read_text())
        r=manifest["records"][0]
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"manifest.json").write_text(json.dumps({"records":[r],"failures":[]}))
            (p/r["filename"]).write_bytes(b"corrupt")
            with self.assertRaises(ValueError): verify(p)
    def test_nuclear_metadata_not_confused_with_sequences(self):
        d=json.loads((DEFAULT.parent/"nuclear/assemblies.json").read_text())
        self.assertEqual(sum(r["assembly_status"]=="current" for r in d["records"]),12)
        self.assertEqual(sum(r["assembly_status"]=="suppressed" for r in d["records"]),6)
        self.assertTrue(all(not r["sequence_downloaded"] for r in d["records"]))
        self.assertFalse(d["additional_external_reference"][0]["sequence_downloaded"])

class CoffeeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.markers,cls.rows=load_panel()
    def test_real_panel(self):
        self.assertEqual(len(self.rows),1420)
        self.assertEqual(len(self.markers),45)
        self.assertEqual(len({r["num"] for r in self.rows}),1390)
        self.assertEqual(len({r["Variety"] for r in self.rows}),24)
    def test_duplicate_labels_visible(self):
        repeats=[r for r in self.rows if r["num"]=="S1579"]
        self.assertEqual({r["Variety"] for r in repeats},{"Bourbon","Catigua MG2"})
        self.assertTrue(all(r["_id_repeated"] for r in repeats))
    def test_missing_calls_not_matches(self):
        self.assertEqual(rank({},self.markers,self.rows)["status"],"no_comparable_markers")
    def test_reference_self_match_real_data(self):
        r=self.rows[0]
        result=rank({m:r[m] for m in self.markers},self.markers,self.rows)
        self.assertEqual(result["status"],"exploratory_reference_similarity")
        self.assertTrue(any(x["sample_id"]==r["num"] and x["concordance"]==1.0 for x in result["top_reference_samples"]))
    def test_exclusion_uses_raw_id(self):
        r=next(x for x in self.rows if x["num"]=="S1579")
        result=rank({m:r[m] for m in self.markers},self.markers,self.rows,exclude_id=r["num"])
        self.assertTrue(all(x["sample_id"]!=r["num"] for x in result["top_reference_samples"]))
    def test_unordered_alleles(self):
        self.assertEqual(normalize("T:C"),"C:T")
    def test_unknown_marker(self):
        with self.assertRaises(ValueError): rank({"not-a-marker":"A:A"},self.markers,self.rows)
    def test_no_bad_alleles(self):
        with self.assertRaises(ValueError): normalize("X:X")
if __name__=="__main__": unittest.main()
