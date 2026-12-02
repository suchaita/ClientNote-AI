from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import prepare_task_b_dataset as prep  # noqa: E402


class TaskBPreparationTests(unittest.TestCase):
    def test_numeric_and_medication_details_are_checked_in_both_languages(self) -> None:
        record = {
            "source_text": "Take DrugX 5 mg BD for 7 days.",
            "simple_english": "Take DrugX 5 mg twice daily for 7 days.",
            "bengali": "DrugX 5 mg দিনে দুইবার 7 দিন নিন।",
            "critical_clinical_facts": [{"category": "medication_name", "canonical_value": "DrugX",
                                         "source_span": {"text": "DrugX"}}],
        }
        ok, errors = prep.preserves_critical_tokens(record)
        self.assertTrue(ok, errors)
        record["bengali"] = "DrugX দিনে দুইবার 7 দিন নিন।"
        ok, errors = prep.preserves_critical_tokens(record)
        self.assertFalse(ok)
        self.assertTrue(any(error.startswith("number_not_preserved:5") for error in errors))

    def test_source_group_cannot_cross_splits(self) -> None:
        manifest = [
            {"example_id": "a", "task": "task-b", "split": "train", "source_group_id": "doc-1",
             "eligibility_status": "assigned"},
            {"example_id": "b", "task": "task-b", "split": "test", "source_group_id": "doc-1",
             "eligibility_status": "assigned"},
        ]
        with self.assertRaisesRegex(ValueError, "cross splits"):
            prep.prepare([], manifest, ROOT / "reports/source_registry.md")


if __name__ == "__main__":
    unittest.main()
