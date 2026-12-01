"""Software-only tests for Milestone 7; never run a model or alter source files."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_synthetic_development_fixtures as fixtures  # noqa: E402
import audit_task_b_submission_test as test_audit  # noqa: E402
import export_task_b_sft as sft_export  # noqa: E402
import generate_task_b_qwen as qwen_pipeline  # noqa: E402
import generate_abbreviation_examples as legacy_task_a  # noqa: E402
import generate_discharge_examples as legacy_task_b  # noqa: E402
import migrate_pilot_datasets as migration  # noqa: E402
import prepare_dataset_splits as splits  # noqa: E402
import validate_india_abbreviations as india_audit  # noqa: E402
import validate_task_b_qwen_raw as raw_audit  # noqa: E402
import check_annotation_readiness as readiness  # noqa: E402
import validate_datasets  # noqa: E402


class Milestone7PipelineTests(unittest.TestCase):
    def test_migration_candidates_pass_structure_but_remain_unreviewed(self):
        a = [migration.migrate_task_a(row) for row in migration.read_jsonl(migration.DEFAULTS["pilot_a"])]
        b = [migration.migrate_task_b(row) for row in migration.read_jsonl(migration.DEFAULTS["pilot_b"])]
        self.assertEqual(len(a), 20)
        self.assertEqual(len(b), 20)
        self.assertTrue(all(row["resolution_status"] == "abstain_for_human_review" and row["verified_meaning"] is None for row in a))
        self.assertTrue(all(row["validation_status"] == "pending_human_validation" for row in a))
        self.assertTrue(all(row[key] == "pending_human_validation" for row in b for key in ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")))
        for row in a:
            self.assertEqual(validate_datasets.validate_against_schema(row, validate_datasets.TASK_SCHEMAS["task-a"], validate_datasets.TASK_SCHEMAS["task-a"]), [])
        for row in b:
            self.assertEqual(validate_datasets.validate_against_schema(row, validate_datasets.TASK_SCHEMAS["task-b"], validate_datasets.TASK_SCHEMAS["task-b"]), [])

    def test_fixture_set_is_placeholder_only_and_schema_valid(self):
        rows = fixtures.build_records()
        self.assertEqual(len(rows), 10)
        for row in rows:
            self.assertEqual(validate_datasets.validate_against_schema(row, validate_datasets.TASK_SCHEMAS["task-b"], validate_datasets.TASK_SCHEMAS["task-b"]), [])
            self.assertEqual(row["source"][0]["reuse_status"], "unknown")
            self.assertTrue(all(row[key] == "pending_human_validation" for key in ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")))
            self.assertIn("[", row["source_text"])

    def test_split_is_reproducible_and_related_text_is_clustered(self):
        first = splits.assign_group_splits([f"g-{i}" for i in range(20)], 2026)
        second = splits.assign_group_splits([f"g-{i}" for i in range(20)], 2026)
        self.assertEqual(first, second)
        items = [
            {"example_id": "one", "context": "The fictional medication instruction lists one tablet OD."},
            {"example_id": "two", "context": "The fictional medication instruction lists one tablet BD."},
        ]
        clusters, pairs = splits.near_duplicate_clusters(items, {"one": "task-a", "two": "task-a"})
        self.assertEqual(len(pairs), 1)
        self.assertEqual(clusters["one"], clusters["two"])

    def test_migration_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            output_a = Path(folder) / "a.jsonl"
            output_b = Path(folder) / "b.jsonl"
            queue = Path(folder) / "queue.csv"
            migration.main(["--out-a", str(output_a), "--out-b", str(output_b), "--review-queue", str(queue)])
            first = output_a.read_bytes(), output_b.read_bytes(), queue.read_bytes()
            with self.assertRaises(SystemExit):
                migration.main(["--out-a", str(output_a), "--out-b", str(output_b), "--review-queue", str(queue)])
            self.assertEqual(first, (output_a.read_bytes(), output_b.read_bytes(), queue.read_bytes()))

    def test_qwen_plan_blocks_unapproved_registry_and_held_out_text(self):
        row = {
            "source_record_id": "software-test-row", "task": "medical_text_simplification",
            "text_type": "discharge_instruction", "source_text": "Software-only placeholder text.",
            "dataset_split": "train", "privacy_status": "synthetic",
            "source_permission_status": "approved", "qwen_processing_permission": "approved",
            "translation_permission": "approved", "permission_evidence": "software test only",
            "source": {"source_id": "fixture", "title": "Fixture", "publisher": "Test", "url": None,
                       "version_or_date": None, "access_date": None, "section_or_page": None,
                       "license_or_terms": "software fixture", "reuse_status": "permitted"},
        }
        with tempfile.TemporaryDirectory() as folder:
            registry = Path(folder) / "registry.md"
            registry.write_text("### Current decision table\n\n| source_id | final_decision | training_permission | note |\n|---|---|---|---|\n| `fixture` | `pending_verification` | `unresolved` | test |\n", encoding="utf-8")
            self.assertEqual(qwen_pipeline.source_block_reason(row, registry), "source_id_not_approved_for_training_in_registry")
            registry.write_text(registry.read_text(encoding="utf-8").replace("pending_verification", "approved").replace("unresolved", "approved"), encoding="utf-8")
            self.assertIsNone(qwen_pipeline.source_block_reason(row, registry))
        row["dataset_split"] = "test"
        self.assertEqual(qwen_pipeline.source_block_reason(row, registry), "held_out_data_must_not_be_sent_to_qwen")

    def test_legacy_qwen_modes_are_disabled_before_loading_or_writing(self):
        for module in (legacy_task_a, legacy_task_b):
            with self.subTest(script=module.__name__), tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "source.jsonl"
                output = Path(folder) / "out.jsonl"
                with patch.object(sys, "argv", [module.__name__, "--input", str(source), "--output", str(output), "--generate"]):
                    with self.assertRaises(SystemExit):
                        module.main()
                self.assertFalse(output.exists())

    def test_legacy_generators_refuse_overwrite_even_when_flag_is_supplied(self):
        for module in (legacy_task_a, legacy_task_b):
            with self.subTest(script=module.__name__), tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "source.jsonl"
                output = Path(folder) / "existing.jsonl"
                output.write_text("do not overwrite\n", encoding="utf-8")
                with patch.object(sys, "argv", [module.__name__, "--input", str(source), "--output", str(output), "--overwrite"]):
                    with self.assertRaises(SystemExit):
                        module.main()
                self.assertEqual(output.read_text(encoding="utf-8"), "do not overwrite\n")

    def test_qwen_response_parser_and_numeric_heuristic(self):
        valid = {"simple_english": "Fixture text 12 mg.", "bengali": "পরীক্ষামূলক লেখা 12 mg।", "review_flags": [], "uncertainties": []}
        parsed = qwen_pipeline.parse_response(json.dumps(valid, ensure_ascii=False))
        self.assertFalse(qwen_pipeline.preservation_warnings("Fixture text 12 mg.", parsed))
        parsed["bengali"] = "পরীক্ষামূলক লেখা 10 mg।"
        self.assertTrue(qwen_pipeline.preservation_warnings("Fixture text 12 mg.", parsed))
        with self.assertRaises((json.JSONDecodeError, ValueError)):
            qwen_pipeline.parse_response("not json")

    def test_indian_collection_is_empty_not_claimed_complete(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            result = india_audit.audit(path)
        self.assertEqual(result["records"], 0)
        self.assertFalse(result["target_reached"])

    def test_raw_qwen_audit_does_not_approve_generation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "raw.jsonl"
            row = {
                "schema_version": "1.0.0", "attempt_id": "software-attempt-1", "source_record_id": "software-row-1",
                "task": "medical_text_simplification", "text_type": "discharge_instruction", "source_text": "Fixture only.",
                "source": {}, "source_permission_status": "approved", "qwen_processing_permission": "approved",
                "translation_permission": "approved", "permission_evidence": "software fixture only",
                "generation": {}, "raw_response": None, "parsed_output": None, "automated_warnings": [], "error_message": "software test failure",
                "generation_status": "generation_failed",
                "review_statuses": {"clinical": "pending_human_validation", "simple_english": "pending_human_validation", "bengali": "pending_human_validation"},
                "created_at": "software fixture",
            }
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            result = raw_audit.audit(path)
        self.assertFalse(result["errors"])
        self.assertFalse(result["training_eligible"])
        self.assertEqual(result["generation_statuses"], {"generation_failed": 1})

    def test_submission_test_audit_does_not_count_abbreviation_records(self):
        self.assertTrue(test_audit.check_registry((ROOT / "reports/source_registry.md").read_text(encoding="utf-8")))
        self.assertFalse(sft_export.approved_source_ids(ROOT / "reports/source_registry.md"))

    def test_submission_test_schema_is_separate_and_statuses_stay_pending(self):
        schema = json.loads((ROOT / "schemas/task_b_submission_test_v1.json").read_text(encoding="utf-8"))
        row = {
            "schema_version": "1.0.0", "test_set_version": "software-fixture-v1", "example_id": "test-template-fixture", "task": "medical_text_simplification",
            "text_type": "discharge_instruction", "source_text": "Fixture source text.",
            "reference_simple_english": "Fixture plain English.", "reference_bengali": "পরীক্ষামূলক লেখা।",
            "critical_clinical_facts": [],
            "source": [{"source_id": "software-test-source", "title": "Fixture", "publisher": "Test", "url": None,
                        "access_date": None, "section_or_page": None, "version_or_date": None,
                        "license_or_terms": "Test only", "license_url": None, "reuse_status": "unknown", "source_type": "other"}],
            "generation_metadata": {"method": "human_authored", "created_at": None, "source_record_id": None},
            "provenance_status": "incomplete", "clinical_validation_status": "pending_human_validation",
            "english_validation_status": "pending_human_validation", "bengali_validation_status": "pending_human_validation",
            "fact_inventory_status": "pending_human_validation",
            "review": {"clinical_reviewer_role": None, "english_reviewer_role": None, "bengali_reviewer_role": None,
                       "fact_inventory_reviewer_role": None, "reviewed_at": None, "notes": []},
            "duplicate_group_id": None, "issue_flags": ["software_test_only"],
        }
        self.assertEqual(validate_datasets.validate_against_schema(row, schema, schema), [])
        self.assertFalse(readiness.audit_readiness()["submission_test_set"]["target_met"])


if __name__ == "__main__":
    unittest.main()
