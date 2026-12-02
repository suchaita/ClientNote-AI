import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze_medal_dataset as analysis
import medal_retrieval_baseline as baseline
import train_medal_sft as training


def fixture(root: Path):
    for name, rows in {
        "train.csv": [["1", "alpha", "A"], ["2", "shared", "B"], ["3", "conflict", "C"], ["4", "conflict", "D"]],
        "validation.csv": [["5", "alpha", "A"], ["6", "novel", "X"]],
        "test.csv": [["7", "shared", "B"], ["8", "unknown", "X"]],
    }.items():
        with (root / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["ABSTRACT_ID", "TEXT", "LABEL"]); w.writerows(rows)


class MedalAnalysisTests(unittest.TestCase):
    def setUp(self): self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name); fixture(self.root)
    def tearDown(self): self.temp.cleanup()

    def test_analysis_reports_counts_label_coverage_and_absent_labels(self):
        result = analysis.analyze(self.root)
        self.assertEqual([result["splits"][s]["records"] for s in ("train", "validation", "test")], [4, 2, 2])
        self.assertEqual(result["columns"], {"label": "LABEL", "id": "ABSTRACT_ID", "text": "TEXT"})
        self.assertEqual(result["validation_test_labels_absent_from_training"], ["X"])
        self.assertEqual(result["labels_absent_from_training_by_split"]["test"], ["X"])
        self.assertEqual(result["test_coverage"]["record_coverage"], .5)
        self.assertTrue(result["read_only"])

    def test_baseline_uses_only_training_exact_text_and_leaves_unseen_unresolved(self):
        result = baseline.evaluate(self.root, method="exact_text")
        self.assertEqual(result["conflicting_training_texts_excluded"], 1)
        self.assertEqual(result["results"]["validation"]["correct"], 1)
        self.assertEqual(result["results"]["validation"]["unresolved"], 1)
        self.assertEqual(result["results"]["test"]["correct"], 1)
        self.assertEqual(result["results"]["test"]["unresolved"], 1)
        self.assertEqual(result["results"]["test"]["exact_match_accuracy"], .5)

    def test_bm25_does_not_retrieve_conflicting_training_text(self):
        with (self.root / "validation.csv").open("a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(["9", "conflict", "C"])
        result = baseline.evaluate(self.root, method="bm25")
        validation_errors = result["results"]["validation"]["error_examples"]
        conflict = next(item for item in validation_errors if item["text_excerpt"] == "conflict")
        self.assertIsNone(conflict["prediction"])
        self.assertEqual(conflict["reason"], "no lexical training match")

    def test_training_loader_schema_and_exact_overlap_gate(self):
        self.assertEqual(len(training.load_rows(self.root / "train.csv", "TEXT", "LABEL")), 4)
        # First use disjoint text across all splits, then exercise rejection.
        with (self.root / "validation.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["ABSTRACT_ID", "TEXT", "LABEL"]); w.writerows([["5", "other", "A"], ["6", "novel", "X"]])
        with (self.root / "test.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["ABSTRACT_ID", "TEXT", "LABEL"]); w.writerows([["7", "more", "B"], ["8", "unknown", "X"]])
        config = {"dataset_dir_env": "TEMP_MEDAL_TEST", "columns": {"text": "TEXT", "label": "LABEL"},
                  "splits": {"train": "train.csv", "validation": "validation.csv", "test": "test.csv"}}
        import os
        os.environ["TEMP_MEDAL_TEST"] = str(self.root)
        try:
            result = training.validate_inputs(config)
            self.assertEqual(result["counts"], {"train": 4, "validation": 2, "test": 2})
            with self.assertRaisesRegex(ValueError, "overlap"):
                # validation now contains a train-identical row
                with (self.root / "validation.csv").open("a", encoding="utf-8") as f: f.write("9,alpha,A\n")
                training.validate_inputs(config)
        finally:
            os.environ.pop("TEMP_MEDAL_TEST", None)


if __name__ == "__main__": unittest.main()
