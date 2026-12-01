"""Read-only schema and status audit for raw Qwen generation attempt JSONL."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/task_b_qwen_raw_v1.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT / "scripts"))
import validate_datasets  # noqa: E402


def audit(path: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    attempts = []
    attempt_ids: set[str] = set()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_no}: malformed JSON ({exc.msg})")
            continue
        if not isinstance(row, dict):
            errors.append(f"line {line_no}: expected JSON object")
            continue
        attempts.append(row)
        for _, message in validate_datasets.validate_against_schema(row, SCHEMA, SCHEMA):
            errors.append(f"line {line_no}: {message}")
        attempt_id = row.get("attempt_id")
        if attempt_id in attempt_ids:
            errors.append(f"line {line_no}: duplicate attempt_id {attempt_id!r}")
        if isinstance(attempt_id, str):
            attempt_ids.add(attempt_id)
        if row.get("generation_status") == "generation_failed" and row.get("parsed_output") is not None:
            errors.append(f"line {line_no}: failed generation cannot have parsed_output")
        if row.get("generation_status") == "draft_generated" and not isinstance(row.get("parsed_output"), dict):
            errors.append(f"line {line_no}: draft_generated requires parsed_output")
        statuses = row.get("review_statuses", {})
        if any(status != "pending_human_validation" for status in statuses.values()):
            errors.append(f"line {line_no}: generation cannot approve or resolve human review")
        if row.get("generation_status") != "draft_generated":
            warnings.append(f"line {line_no}: generation failed; retain for debugging and retry only after review")
    return {"attempts": len(attempts), "generation_statuses": dict(Counter(row.get("generation_status", "missing") for row in attempts)), "errors": errors, "warnings": warnings, "training_eligible": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.input)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
