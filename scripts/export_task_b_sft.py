"""Create a Gemma chat-SFT JSONL export only from fully approved split records."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_annotation_readiness  # noqa: E402
import validate_datasets  # noqa: E402


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        obj = json.loads(line)
        if not isinstance(obj, dict):
            raise ValueError(f"{path}:{line_no}: expected object")
        rows.append(obj)
    return rows


def approved_source_ids(registry_path: Path) -> set[str]:
    return {row["source_id"] for row in check_annotation_readiness.parse_decisions(registry_path.read_text(encoding="utf-8")) if row["decision"] == "approved" and row["training_permission"] == "approved"}


def eligible(record: dict[str, Any], manifest: dict[str, Any] | None, registry_ids: set[str], split: str) -> tuple[bool, list[str]]:
    reasons = []
    errors = validate_datasets.validate_against_schema(record, validate_datasets.TASK_SCHEMAS["task-b"], validate_datasets.TASK_SCHEMAS["task-b"])
    if errors: reasons.append("schema_invalid")
    if record.get("task") != "medical_text_simplification": reasons.append("wrong_task")
    required = ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")
    if any(record.get(key) != "human_validated" for key in required): reasons.append("human_review_incomplete")
    review = record.get("review") if isinstance(record.get("review"), dict) else {}
    if any(not (isinstance(review.get(key), str) and review[key].strip()) for key in ("clinical_reviewer_role", "english_reviewer_role", "bengali_reviewer_role", "reviewed_at")):
        reasons.append("reviewer_metadata_incomplete")
    if record.get("issue_flags"): reasons.append("issue_flags_unresolved")
    sources = record.get("source")
    if not isinstance(sources, list) or not sources: reasons.append("provenance_missing")
    elif any(not isinstance(s, dict) or s.get("reuse_status") != "permitted" or s.get("source_id") not in registry_ids for s in sources): reasons.append("source_permission_missing")
    if manifest is None or manifest.get("task") != "task-b" or manifest.get("split") != split or manifest.get("eligibility_status") != "assigned":
        reasons.append("approved_split_assignment_missing")
    if manifest and manifest.get("example_id") != record.get("example_id"): reasons.append("manifest_id_mismatch")
    for key in ("source_text", "simple_english", "bengali"):
        if not isinstance(record.get(key), str) or not record[key].strip(): reasons.append(f"{key}_missing")
    return not reasons, reasons


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/splits/milestone_7_split_manifest_v1.jsonl")
    parser.add_argument("--source-registry", type=Path, default=ROOT / "reports/source_registry.md")
    parser.add_argument("--split", choices=("train", "validation"), required=True, help="Test data cannot be exported for SFT")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists(): parser.error(f"Refusing to overwrite existing export: {args.output}")
    records = read_jsonl(args.input)
    manifest_rows = read_jsonl(args.manifest)
    by_id = {row.get("example_id"): row for row in manifest_rows}
    if len(by_id) != len(manifest_rows): parser.error("manifest has duplicate IDs")
    group_splits: dict[tuple[str, str], set[str]] = {}
    for item in manifest_rows:
        split_name = item.get("split")
        for group_key in ("source_group_id", "duplicate_group_id", "near_duplicate_cluster_id"):
            group_value = item.get(group_key)
            if split_name in {"train", "validation", "test"} and group_value:
                group_splits.setdefault((group_key, str(group_value)), set()).add(split_name)
    leaked_groups = {key: sorted(value) for key, value in group_splits.items() if len(value) > 1}
    if leaked_groups:
        parser.error(f"manifest has duplicate/source groups crossing splits: {leaked_groups}")
    registry = approved_source_ids(args.source_registry)
    accepted, excluded = [], []
    for record in records:
        ok, reasons = eligible(record, by_id.get(record.get("example_id")), registry, args.split)
        if ok:
            accepted.append({"messages": [
                {"role": "user", "content": "Rewrite this medical instruction in simple English and natural Bengali. Preserve its meaning without adding advice.\n\n" + record["source_text"]},
                {"role": "assistant", "content": json.dumps({"simple_english": record["simple_english"], "bengali": record["bengali"]}, ensure_ascii=False)},
            ]})
        else: excluded.append({"example_id": record.get("example_id"), "reasons": reasons})
    print(f"Task B records inspected: {len(records)}; eligible for {args.split} SFT: {len(accepted)}; excluded: {len(excluded)}")
    if excluded:
        from collections import Counter
        print("Exclusion counts:", json.dumps(dict(Counter(reason for row in excluded for reason in row["reasons"])), sort_keys=True))
    if not accepted:
        print("No SFT export written; there are no fully approved records.")
        return 2
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        for row in accepted: stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"Wrote {len(accepted)} examples to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
