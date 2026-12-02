"""Export existing Task B candidates as a human review packet, never a split."""
from __future__ import annotations
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/candidates/task_b_v1_migrated.jsonl"
OUT = ROOT / "datasets/processed/task_b_v1/task_b_review_queue.csv"

def main() -> None:
    fields = ["example_id", "source_text", "simple_english", "bengali", "critical_clinical_facts",
              "source_type", "reuse_status", "clinical_validation_status", "english_validation_status",
              "bengali_validation_status", "fact_inventory_status", "issue_flags", "review_state"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with SRC.open(encoding="utf-8") as source, OUT.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        for line_no, line in enumerate(source, 1):
            row = json.loads(line)
            writer.writerow({
                "example_id": row.get("example_id"), "source_text": row.get("source_text"),
                "simple_english": row.get("simple_english"), "bengali": row.get("bengali"),
                "critical_clinical_facts": json.dumps(row.get("critical_clinical_facts", []), ensure_ascii=False),
                "source_type": ";".join(x.get("source_type", "unknown") for x in row.get("source", []) if isinstance(x, dict)),
                "reuse_status": ";".join(x.get("reuse_status", "unknown") for x in row.get("source", []) if isinstance(x, dict)),
                "clinical_validation_status": row.get("clinical_validation_status"),
                "english_validation_status": row.get("english_validation_status"),
                "bengali_validation_status": row.get("bengali_validation_status"),
                "fact_inventory_status": row.get("fact_inventory_status"),
                "issue_flags": ";".join(row.get("issue_flags", [])),
                "review_state": "NOT TRAINING READY - obtain rights and complete independent clinical, English, Bengali, and fact-preservation review",
            })
    print(f"Wrote review-only queue from {SRC} to {OUT}")

if __name__ == "__main__":
    main()
