"""Software-only tests for the read-only dataset audit validator."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_datasets  # noqa: E402


def source(reuse_status="unknown"):
    return {
        "source_id": "fixture-source",
        "title": "Software fixture source",
        "publisher": "Test fixture",
        "url": "https://example.invalid/fixture",
        "access_date": None,
        "section_or_page": None,
        "version_or_date": None,
        "license_or_terms": "Software test fixture only; no reuse claim.",
        "license_url": None,
        "reuse_status": reuse_status,
        "source_type": "public_reference",
    }


def task_a(example_id="a-1", ambiguous=False):
    context = "Placeholder [TAG] context."
    abbreviation = "[TAG]"
    start = context.index(abbreviation)
    return {
        "schema_version": "1.0.0",
        "example_id": example_id,
        "task": "abbreviation_resolution",
        "context": context,
        "abbreviation": abbreviation,
        "abbreviation_span": {"start": start, "end": start + len(abbreviation)},
        "candidate_meanings": [
            {"meaning": "Fixture expansion A", "source_ids": ["fixture-source"]},
            *([{"meaning": "Fixture expansion B", "source_ids": ["fixture-source"]}] if ambiguous else []),
        ],
        "original_source_label": None,
        "original_source_label_source_id": None,
        "verified_meaning": None if ambiguous else "Fixture expansion A",
        "resolved_instruction": None if ambiguous else context.replace(abbreviation, "Fixture expansion A"),
        "ambiguity_status": "ambiguous_in_context" if ambiguous else "clear_in_context",
        "resolution_status": "abstain_for_human_review" if ambiguous else "resolved",
        "source": [source()],
        "source_lineage": {"dataset": "software_test_fixture", "record_id": example_id},
        "generation_metadata": {"method": "human_curated", "model_id": None, "model_revision": None, "prompt_version": None, "generated_at": None, "seed_ids": []},
        "validation_status": "pending_human_validation",
        "review": {"reviewer_role": None, "reviewed_at": None, "notes": []},
        "duplicate_group_id": None,
        "issue_flags": [],
    }


def task_b(example_id="b-1", source_text="Placeholder source text."):
    return {
        "schema_version": "1.0.0",
        "example_id": example_id,
        "task": "medical_text_simplification",
        "text_type": "postoperative_instruction",
        "source_text": source_text,
        "simple_english": "Placeholder plain text.",
        "bengali": "পরীক্ষামূলক লেখা।",
        "critical_clinical_facts": [],
        "source": [source("unknown")],
        "generation_metadata": {"method": "human_curated", "model_id": None, "model_revision": None, "prompt_version": None, "generated_at": None, "seed_ids": []},
        "clinical_validation_status": "pending_human_validation",
        "english_validation_status": "pending_human_validation",
        "bengali_validation_status": "pending_human_validation",
        "fact_inventory_status": "pending_human_validation",
        "review": {"clinical_reviewer_role": None, "english_reviewer_role": None, "bengali_reviewer_role": None, "reviewed_at": None, "notes": []},
        "issue_flags": [],
        "duplicate_group_id": None,
    }


class DatasetValidatorTests(unittest.TestCase):
    def audit(self, records):
        with tempfile.TemporaryDirectory() as temp_dir:
            inputs = []
            for name, kind, payload in records:
                path = Path(temp_dir) / name
                path.write_text(payload, encoding="utf-8")
                inputs.append((path, kind))
            return validate_datasets.audit_files(inputs)

    @staticmethod
    def jsonl(record):
        return json.dumps(record, ensure_ascii=False) + "\n"

    def categories(self, result):
        return {finding.category for finding in result.findings}

    def test_valid_task_a_record(self):
        result = self.audit([("a.jsonl", "task-a", self.jsonl(task_a()))])
        self.assertEqual(result.valid_records, 1)
        self.assertNotIn("invalid_span", self.categories(result))

    def test_ambiguous_task_a_abstains(self):
        result = self.audit([("a.jsonl", "task-a", self.jsonl(task_a(ambiguous=True)))])
        self.assertNotIn("unsafe_abbreviation_resolution", self.categories(result))
        self.assertIn("review_pending", self.categories(result))

    def test_valid_task_b_record(self):
        result = self.audit([("b.jsonl", "task-b", self.jsonl(task_b()))])
        self.assertEqual(result.valid_records, 1)

    def test_uninventoried_numeric_fact_is_flagged(self):
        result = self.audit([("b.jsonl", "task-b", self.jsonl(task_b(source_text="Placeholder value 42 units.")))])
        self.assertIn("possible_missing_fact", self.categories(result))

    def test_malformed_json_is_reported(self):
        result = self.audit([("bad.jsonl", "task-a", '{"broken":\n')])
        self.assertIn("malformed_json", self.categories(result))
        self.assertEqual(result.invalid_records, 1)

    def test_duplicate_ids_are_reported_across_tasks(self):
        result = self.audit([("a.jsonl", "task-a", self.jsonl(task_a("same-id"))), ("b.jsonl", "task-b", self.jsonl(task_b("same-id")))])
        self.assertIn("duplicate_id", self.categories(result))

    def test_missing_provenance_is_reported(self):
        record = task_a()
        record["source"] = []
        result = self.audit([("a.jsonl", "task-a", self.jsonl(record))])
        self.assertIn("missing_or_empty", self.categories(result))

    def test_unknown_reuse_status_blocks_training_eligibility(self):
        result = self.audit([("a.jsonl", "task-a", self.jsonl(task_a()))])
        self.assertIn("provenance_blocked", self.categories(result))
        self.assertFalse(result.valid_records and not result.findings)


if __name__ == "__main__":
    unittest.main()
