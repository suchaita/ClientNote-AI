import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
import score_task_b_review as scorer


class TaskBReviewMetricTests(unittest.TestCase):
    def test_readability_proxy_and_human_fact_denominators(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            predictions = root / "predictions.jsonl"
            predictions.write_text(json.dumps({"system_id": "model", "parsed_output": {"simple_english": "Take your medicine. Call the clinic."}})+"\n", encoding="utf-8")
            review = root / "facts.csv"
            with review.open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["example_id", "system_id", "language", "fact_id", "category", "judgment"])
                w.writerow(["e1", "model", "simple_english", "f1", "medication_name", "preserved"])
                w.writerow(["e1", "model", "simple_english", "f2", "warning_sign", "omitted"])
                w.writerow(["e1", "model", "simple_english", "f3", "other", "changed"])
                w.writerow(["e1", "model", "simple_english", "f4", "follow_up", "unassessable"])
            result = scorer.score(predictions, review)["systems"]["model"]
            english = result["human_review"]["simple_english"]
            self.assertEqual(english["assessed_fact_denominator"], 3)
            self.assertAlmostEqual(english["human_fact_consistency_percent"], 100/3)
            self.assertEqual(english["important_fact_denominator"], 2)
            self.assertEqual(english["important_instruction_omission_rate"], .5)
            self.assertEqual(result["english_readability_flesch_kincaid_grade_proxy"]["n"], 1)

    def test_empty_english_or_unreviewed_facts_does_not_make_up_scores(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); p = root / "p.jsonl"; fpath = root / "f.csv"
            p.write_text(json.dumps({"system_id": "x", "parsed_output": None})+"\n", encoding="utf-8")
            with fpath.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["example_id", "system_id", "language", "fact_id", "category", "judgment"])
            result = scorer.score(p, fpath)["systems"]["x"]
            self.assertIsNone(result["english_readability_flesch_kincaid_grade_proxy"]["mean"])
            self.assertIsNone(result["human_review"]["simple_english"]["human_fact_consistency_percent"])


if __name__ == "__main__": unittest.main()
