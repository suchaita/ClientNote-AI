"""Software-only tests for the read-only annotation readiness checker."""

import sys
import unittest
import json
import re
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_annotation_readiness as readiness  # noqa: E402


class AnnotationReadinessTests(unittest.TestCase):
    def test_current_registry_decisions_are_machine_readable(self):
        registry = (readiness.ROOT / "reports/source_registry.md").read_text(encoding="utf-8")
        decisions = readiness.parse_decisions(registry)
        self.assertGreaterEqual(len(decisions), 10)
        self.assertIn("pending_verification", {item["decision"] for item in decisions})
        self.assertIn("approved_reference_only", {item["decision"] for item in decisions})
        self.assertTrue(all(item["training_permission"] != "approved" for item in decisions))

    def test_checker_reports_current_pilots_not_training_ready(self):
        result = readiness.audit_readiness()
        self.assertFalse(result["training_ready"])
        self.assertFalse(result["criteria"]["At least one source explicitly approved for training"])
        self.assertFalse(result["criteria"]["Pilot records conform to v1.0.0 schemas"])
        self.assertTrue(result["docs"]["Task A annotation guidelines"])
        self.assertTrue(result["docs"]["Task B annotation guidelines"])
        for summary in result["pilots"].values():
            self.assertGreater(summary["records"], 0)
            self.assertEqual(summary["schema_v1_records"], 0)

    def test_report_says_not_training_ready_and_warns_about_safety(self):
        report = readiness.render_report(readiness.audit_readiness())
        self.assertIn("Training readiness established: no", report)
        self.assertIn("does not grant permissions", report)
        self.assertIn("approved_reference_only", report)
        self.assertIn("assignment task coverage is unspecified", report)

    def test_missing_documentation_is_not_ready(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            result = readiness.audit_readiness(Path(temp_dir))
        self.assertFalse(result["training_ready"])
        self.assertFalse(result["criteria"]["Required governance documentation present"])
        self.assertTrue(all(not present for present in result["docs"].values()))

    def test_documented_json_templates_match_v1_schemas(self):
        template = (readiness.ROOT / "docs/annotation_metadata_template.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```json\s*(.*?)\s*```", template, flags=re.DOTALL)
        self.assertEqual(len(blocks), 2)
        records = [json.loads(block) for block in blocks]
        schemas = [
            json.loads((readiness.ROOT / "schemas/task_a_v1.json").read_text(encoding="utf-8")),
            json.loads((readiness.ROOT / "schemas/task_b_v1.json").read_text(encoding="utf-8")),
        ]
        for record, schema in zip(records, schemas):
            errors = __import__("validate_datasets").validate_against_schema(record, schema, schema)
            self.assertEqual(errors, [])
        validator = __import__("validate_datasets")
        with tempfile.TemporaryDirectory() as temp_dir:
            for record, kind in zip(records, ("task-a", "task-b")):
                path = Path(temp_dir) / f"{kind}.jsonl"
                path.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
                audit = validator.audit_files([(path, kind)])
                self.assertFalse([finding for finding in audit.findings if finding.severity == "error"])


if __name__ == "__main__":
    unittest.main()
