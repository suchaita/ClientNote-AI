"""Software-only tests for Milestone 7; never run a model or alter source files."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_synthetic_development_fixtures as fixtures  # noqa: E402
import migrate_pilot_datasets as migration  # noqa: E402
import prepare_dataset_splits as splits  # noqa: E402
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


if __name__ == "__main__":
    unittest.main()
