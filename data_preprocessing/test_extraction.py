"""Run with python3 -m unittest data_preprocessing.test_extraction."""

import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from data_preprocessing.utils.extraction import extract
from data_preprocessing.utils.tables import PEPTIDE, restore
from data_preprocessing.utils.validation import check_tables, fingerprint


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        sandbox = TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.records = self.root / "raw" / "records"
        self.records.mkdir(parents=True)
        self.out = self.root / "extracted"
        self.reports = self.root / "reports" / "00_extraction"

    def record(self, number=1, **fields):
        data = {"id": number, "dbaaspId": f"TEST_{number}", **fields}
        (self.records / f"{number}.json").write_text(json.dumps(data), encoding="utf-8")
        return data

    def rows(self, table):
        with (self.out / f"{table}.csv").open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def test_preserves_repeated_rows_and_original_labels(self):
        test = dict(id=21, peptideId=1, activity=0.0, unit={"name": "µM"},
                    concentration=">32", targetSpecies={"name": "Species A strain 1"},
                    activityMeasureGroup={"name": "MIC"}, activityMeasureValue="MBC",
                    note='quoted "text", with\nnew line')
        self.record(sequence="aXgG", NTerminus={"name": "test"},
                    unusualAminoAcids=[{"position": 2}], targetActivities=[test, test],
                    intrachainBonds=[{"position1": 0, "position2": 0}],
                    hemoliticCytotoxicActivities=[{"activity": 0, "targetCell": {"name": "cell"},
                                                  "activityMeasureForLysisValue": "original"}])
        result = extract(self.root)
        self.assertEqual(result["review_counts"], {"mic_label_disagreement": 2, "zero_bond_position": 1})
        peptide, = self.rows("peptides")
        self.assertEqual(peptide["sequence_original"], "aXgG")
        self.assertEqual(peptide["n_terminus"], "test")
        labels = self.rows("target_activities")
        self.assertEqual([row["activity_index"] for row in labels], ["1", "2"])
        self.assertEqual([labels[0][field] for field in (
            "measure_group", "measure_value", "activity_raw", "concentration_raw", "unit_raw", "note"
        )], ["MIC", "MBC", "0.0", ">32", "µM", test["note"]])
        hemo, = self.rows("hemolytic_cytotoxic_activities")
        self.assertEqual((hemo["target_cell"], hemo["measure_value"], hemo["activity_raw"]),
                         ("cell", "original", "0"))

    def test_no_filtering_and_stable_output(self):
        self.record(3, sequence="", targetActivities=[], newField={"nested": [0, False, None]})
        self.record(1, sequence=None, monomers=[{"id": 3, "dbaaspId": "TEST_3",
                    "targetActivities": [{"id": 99}]}], physicoChemicalProperties=None)
        self.record(2)
        manifest = extract(self.root)
        self.assertEqual(manifest, extract(self.root))
        rows = [restore(row, PEPTIDE) for row in self.rows("peptides")]
        self.assertIsNone(rows[0]["sequence"])
        self.assertNotIn("sequence", rows[1])
        self.assertEqual(rows[2]["sequence"], "")
        self.assertEqual(rows[2]["newField"]["nested"], [0, False, None])
        self.assertEqual(self.rows("target_activities"), [])
        self.assertEqual(self.rows("peptide_components")[0]["component_dbaasp_id"], "TEST_3")
        with (self.reports / "field_inventory.csv").open(newline="") as f:
            seq = next(row for row in csv.DictReader(f) if row["source_key"] == "sequence")
        self.assertEqual([seq[k] for k in ("absent", "empty_string", "null")], ["1", "1", "1"])

    def test_structure_resolution(self):
        pdb = self.root / "raw" / "pdb"
        pdb.mkdir()
        (pdb / "1ABC.cif").write_text("data_1ABC")
        self.record(pdbs=[{"name": "1ABC_2"}, {"name": "2NOV", "pdbUrl": "/structure/2N0V"},
                          {"name": "CZD"}, {"name": "2XYZ"}],
                    opms=[{"name": "1ABC"}], structureModel={"protocolId": 42})
        result = extract(self.root)
        self.assertEqual(result["review_counts"], {
            "conflicting_pdb_ids": 1, "unresolved_pdb_id": 1, "missing_cif": 1})
        tables = self.rows("structures")
        self.assertEqual(tables[0]["local_path"], "raw/pdb/1ABC.cif")
        self.assertEqual(tables[1]["pdb_id"], "")
        self.assertEqual(tables[3]["file_available"], "False")
        self.assertEqual([r["structure_type"] for r in tables[-2:]], ["OPM", "DBAASP_model"])
        self.assertTrue(all(not r["local_path"] for r in tables[1:]))

    def test_invalid_source_cannot_replace_previous_export(self):
        self.record(name="original")
        extract(self.root)
        previous = (self.out / "peptides.csv").read_bytes()
        self.record(2, dbaaspId="TEST_1")
        with self.assertRaisesRegex(ValueError, "duplicate DBAASP ID"):
            extract(self.root)
        (self.records / "2.json").write_text('{"id":2,"id":2}')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON"):
            extract(self.root)
        self.assertEqual((self.out / "peptides.csv").read_bytes(), previous)

    def test_readback_rejects_missing_children(self):
        data = self.record(targetActivities=[{"concentration": "≤8"}])
        extract(self.root)
        path = self.out / "target_activities.csv"
        path.write_text(path.read_text().splitlines()[0] + "\n")
        with self.assertRaisesRegex(ValueError, "Reconstructed JSON"):
            check_tables(self.out, {"TEST_1": fingerprint(data)})


if __name__ == "__main__":
    unittest.main()
