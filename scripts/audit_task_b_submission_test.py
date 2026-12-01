"""Read-only check of independent Task B test data and train/validation leakage."""

from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/task_b_submission_test_v1.json"
sys.path.insert(0, str(ROOT / "scripts"))
import validate_datasets  # noqa: E402


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def load(path: Path) -> list[dict[str, Any]]:
    values = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        obj = json.loads(line)
        if not isinstance(obj, dict):
            raise ValueError(f"{path}:{line_no}: expected JSON object")
        values.append(obj)
    return values


def audit(test_path: Path, train_paths: list[Path], validation_paths: list[Path], threshold: float = 0.92) -> dict[str, Any]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    tests = load(test_path)
    errors, warnings = [], []
    ids: set[str] = set()
    normalized_test_texts: dict[str, str] = {}
    fully_reviewed = 0
    source_approved = 0
    registry_text = (ROOT / "reports/source_registry.md").read_text(encoding="utf-8")
    decisions = {row["source_id"]: (row["decision"], row["training_permission"]) for row in check_registry(registry_text)}
    for i, item in enumerate(tests, 1):
        errors.extend(f"test line {i}: {msg}" for _, msg in validate_datasets.validate_against_schema(item, schema, schema))
        if item.get("example_id") in ids:
            errors.append(f"test line {i}: duplicate example_id {item.get('example_id')!r}")
        ids.add(item.get("example_id"))
        statuses = ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")
        if any(item.get(key) != "human_validated" for key in statuses):
            warnings.append(f"{item.get('example_id')}: at least one human review is pending")
        if item.get("provenance_status") != "complete":
            warnings.append(f"{item.get('example_id')}: provenance incomplete/blocked")
        if all(item.get(key) == "human_validated" for key in ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")):
            fully_reviewed += 1
            review = item.get("review", {})
            if not all(isinstance(review.get(key), str) and review[key].strip() for key in ("clinical_reviewer_role", "english_reviewer_role", "bengali_reviewer_role", "fact_inventory_reviewer_role", "reviewed_at")):
                errors.append(f"{item.get('example_id')}: human-validated statuses require reviewer roles and date")
        normalized = norm(item.get("source_text", ""))
        if normalized in normalized_test_texts:
            errors.append(f"{item.get('example_id')}: exact duplicate source text with {normalized_test_texts[normalized]!r}")
        else:
            normalized_test_texts[normalized] = item.get("example_id", "<missing-id>")
        facts = item.get("critical_clinical_facts", [])
        for fact in facts if isinstance(facts, list) else []:
            span = fact.get("source_span", {}) if isinstance(fact, dict) else {}
            start, end = span.get("start"), span.get("end")
            if isinstance(start, int) and isinstance(end, int) and (start < 0 or end <= start or end > len(item.get("source_text", "")) or item["source_text"][start:end] != span.get("text")):
                errors.append(f"{item.get('example_id')}: invalid clinical fact span {fact.get('fact_id')}")
        sources = item.get("source")
        sources_permitted = isinstance(sources, list) and bool(sources)
        for source in sources if isinstance(sources, list) else []:
            source_id = source.get("source_id") if isinstance(source, dict) else None
            if not isinstance(source, dict) or source.get("reuse_status") != "permitted" or decisions.get(source_id) != ("approved", "approved"):
                warnings.append(f"{item.get('example_id')}: source permission not explicitly permitted")
                sources_permitted = False
        if sources_permitted and item.get("provenance_status") == "complete":
            source_approved += 1

    held_out = []
    for path in train_paths + validation_paths:
        for row in load(path):
            text = row.get("source_text") or row.get("context")
            if isinstance(text, str) and text.strip():
                held_out.append((path.as_posix(), row.get("example_id"), norm(text)))
    collisions = []
    if not train_paths or not validation_paths:
        warnings.append("both train and validation files are required to complete the cross-split contamination check")
    for test in tests:
        text = test.get("source_text")
        if not isinstance(text, str) or not text.strip():
            continue
        normalized = norm(text)
        for path, other_id, other in held_out:
            score = 1.0 if normalized == other else SequenceMatcher(None, normalized, other, autojunk=False).ratio()
            if score == 1.0 or min(len(normalized), len(other)) >= 30 and score >= threshold:
                collisions.append({"test_id": test.get("example_id"), "other_id": other_id, "other_file": path, "similarity": round(score, 3)})
    if collisions:
        errors.append(f"{len(collisions)} exact/near-duplicate train/validation collision(s); hold affected test records for human adjudication")
    internal_near_pairs = []
    test_items = list(normalized_test_texts.items())
    for i, (left_text, left_id) in enumerate(test_items):
        for right_text, right_id in test_items[i + 1:]:
            score = SequenceMatcher(None, left_text, right_text, autojunk=False).ratio()
            if min(len(left_text), len(right_text)) >= 30 and score >= threshold:
                internal_near_pairs.append({"left_id": left_id, "right_id": right_id, "similarity": round(score, 3)})
    if internal_near_pairs:
        warnings.append(f"{len(internal_near_pairs)} within-test near-duplicate pair(s) require adjudication")
    return {
        "test_records": len(tests), "target_records": 100, "test_count_met": len(tests) >= 100,
        "fully_reviewed_records": fully_reviewed, "source_approved_records": source_approved,
        "train_records_compared": sum(len(load(p)) for p in train_paths),
        "validation_records_compared": sum(len(load(p)) for p in validation_paths),
        "errors": errors, "warnings": warnings, "cross_split_collisions": collisions, "within_test_near_duplicates": internal_near_pairs,
        "test_set_ready": len(tests) >= 100 and len(errors) == 0 and fully_reviewed == len(tests) and source_approved == len(tests) and not internal_near_pairs and bool(train_paths) and bool(validation_paths),
        "training_eligible_from_audit": False,
        "note": "Structural, licensing-field and text-overlap checks do not establish clinical correctness or lawfulness.",
    }


def check_registry(text: str) -> list[dict[str, str]]:
    heading = "### Current decision table"
    start = text.find(heading)
    if start < 0:
        return []
    section = text[start:].split("\n### ", 1)[0]
    rows = []
    for line in section.splitlines():
        if not line.strip().startswith("|") or line.lstrip().startswith("|---"):
            continue
        cells = [part.strip().strip("`") for part in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0] != "source_id":
            rows.append({"source_id": cells[0], "decision": cells[1], "training_permission": cells[2]})
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--train", type=Path, action="append", default=[])
    parser.add_argument("--validation", type=Path, action="append", default=[])
    args = parser.parse_args()
    result = audit(args.test, args.train, args.validation)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["errors"] or not result["test_count_met"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
