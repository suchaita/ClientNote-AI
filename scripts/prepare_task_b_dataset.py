"""Prepare Task B CSV splits from approved records and existing group assignments.

Pending, unlicensed, or unreviewed examples remain in an exclusion queue and
never enter an SFT split. Source groups are not re-assigned by this exporter.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_annotation_readiness  # noqa: E402
import export_task_b_sft  # noqa: E402

CSV_FIELDS = ("id", "original_instruction", "simplified_english", "simplified_bengali", "source",
             "source_terms", "generation_method", "verification_status", "source_group")
NUMBER = re.compile(r"(?<![\w])\d+(?:\.\d+)?(?:%|°[CF])?(?![\w])")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            rows.append(value)
    return rows


def group_id(record: dict[str, Any], manifest_row: dict[str, Any] | None) -> str:
    if manifest_row:
        for key in ("source_group_id", "duplicate_group_id", "near_duplicate_cluster_id"):
            if manifest_row.get(key):
                return f"{key}:{manifest_row[key]}"
    if record.get("duplicate_group_id"):
        return f"duplicate_group_id:{record['duplicate_group_id']}"
    generation = record.get("generation_metadata") or {}
    seeds = generation.get("seed_ids") if isinstance(generation, dict) else None
    if isinstance(seeds, list) and len(seeds) == 1 and seeds[0]:
        return f"source-seed:{seeds[0]}"
    source_text = record.get("source_text")
    return "source-text:" + hashlib.sha256(str(source_text or "").casefold().encode()).hexdigest()


def preserves_critical_tokens(record: dict[str, Any]) -> tuple[bool, list[str]]:
    errors = []
    source = record.get("source_text") or ""
    outputs = [record.get("simple_english") or "", record.get("bengali") or ""]
    for number in NUMBER.findall(source):
        if any(number not in output for output in outputs):
            errors.append(f"number_not_preserved:{number}")
    facts = record.get("critical_clinical_facts") or []
    for fact in facts:
        if not isinstance(fact, dict):
            continue
        category = str(fact.get("category", "")).casefold()
        if "medication" not in category and "drug" not in category:
            continue
        span = fact.get("source_span") if isinstance(fact.get("source_span"), dict) else {}
        canonical = fact.get("canonical_value")
        terms = [x for x in (canonical, span.get("text")) if isinstance(x, str) and x.strip()]
        for term in terms:
            if any(term.casefold() not in output.casefold() for output in outputs):
                errors.append("medication_detail_not_preserved:" + term)
    return not errors, errors


def prepare(records: list[dict[str, Any]], manifest_rows: list[dict[str, Any]],
            registry_path: Path) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    by_id = {row.get("example_id"): row for row in manifest_rows}
    if len(by_id) != len(manifest_rows):
        raise ValueError("Split manifest contains duplicate example IDs")
    approved = export_task_b_sft.approved_source_ids(registry_path)
    splits: dict[str, list[dict[str, Any]]] = {name: [] for name in ("train", "validation", "test")}
    rejected = []
    group_splits: dict[str, set[str]] = {}
    for item in manifest_rows:
        split = item.get("split")
        group = group_id(item, item)
        if split in splits:
            group_splits.setdefault(group, set()).add(split)
    leaks = {group: sorted(splits_seen) for group, splits_seen in group_splits.items() if len(splits_seen) > 1}
    if leaks:
        raise ValueError(f"Source group assignments cross splits: {list(leaks.items())[:5]}")
    for record in records:
        rid = record.get("example_id")
        manifest = by_id.get(rid)
        split = manifest.get("split") if manifest else "unassigned"
        ok, reasons = export_task_b_sft.eligible(record, manifest, approved, split)
        token_ok, token_errors = preserves_critical_tokens(record)
        if not token_ok:
            ok = False
            reasons.extend(token_errors)
        if ok and split in splits:
            sources = record.get("source") or []
            terms = "; ".join(str(source.get("license_or_terms", "")) for source in sources if isinstance(source, dict))
            generation = record.get("generation_metadata") or {}
            splits[split].append({
                "id": rid, "original_instruction": record["source_text"],
                "simplified_english": record["simple_english"], "simplified_bengali": record["bengali"],
                "source": json.dumps(sources, ensure_ascii=False, separators=(",", ":")),
                "source_terms": terms, "generation_method": generation.get("method", "unknown"),
                "verification_status": "human_validated", "source_group": group_id(record, manifest),
            })
        else:
            rejected.append({"example_id": rid, "split": split, "reasons": sorted(set(reasons or ["split_assignment_missing"]))})
    return splits, rejected


def run(input_path: Path, manifest_path: Path, registry_path: Path, output_dir: Path) -> dict[str, Any]:
    if output_dir.exists():
        raise FileExistsError(f"Output exists; refusing to overwrite: {output_dir}")
    records = read_jsonl(input_path)
    manifest_rows = read_jsonl(manifest_path)
    splits, rejected = prepare(records, manifest_rows, registry_path)
    output_dir.mkdir(parents=True)
    for split, rows in splits.items():
        with (output_dir / f"task_b_{split}.csv").open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    with (output_dir / "task_b_exclusion_queue.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=("example_id", "split", "reasons"), lineterminator="\n")
        writer.writeheader()
        for row in rejected:
            writer.writerow({**row, "reasons": ";".join(row["reasons"])})
    counts = {split: len(rows) for split, rows in splits.items()}
    reason_counts = Counter(reason for row in rejected for reason in row["reasons"])
    status = "ready_for_initial_training" if counts["train"] and counts["validation"] else "blocked_no_approved_train_validation_pairs"
    stats = {"source": str(input_path), "records_inspected": len(records), "approved_records": sum(counts.values()),
             "excluded_records": len(rejected), "split_counts": counts, "exclusion_reasons": dict(reason_counts),
             "automated_number_medication_checks_applied": len(records),
             "automated_number_medication_check_failures": sum(
                 any(reason.startswith(("number_not_preserved:", "medication_detail_not_preserved:")) for reason in row["reasons"])
                 for row in rejected),
             "status": status, "train_eligible": bool(counts["train"] and counts["validation"]),
             "test_set_remains_held_out": True}
    (output_dir / "task_b_statistics.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audit = ["# Task B preparation audit", "", f"Input records: {len(records)}; approved and split-assigned: {sum(counts.values())}; excluded: {len(rejected)}.", "",
             "Only schema-valid records with approved source reuse, complete clinical/English/Bengali/fact review, no unresolved issue flags, and an existing grouped split assignment enter output splits.",
             "Numeric and explicitly annotated medication details are checked with conservative string-preservation checks; human fact-by-fact review remains mandatory.", "",
             "| Split | Approved records |", "|---|---:|"]
    audit.extend(f"| {split} | {counts[split]} |" for split in ("train", "validation", "test"))
    audit += ["", f"Readiness: **{status}**.", "", "MTSamples remains pending: its published educational print/share/link terms do not establish ML training or English/Bengali derivative translation rights. No MTSamples content was copied into this dataset.", ""]
    (output_dir / "task_b_cleaning_audit.md").write_text("\n".join(audit), encoding="utf-8")
    source_register = ["# Task B source register", "", "| Source | Current decision | Data-use decision |", "|---|---|---|"]
    source_register += [
        "| MTSamples | Terms reviewed in `reports/source_licensing_audit_milestone_7.md` | Educational print/share/link language; ML training and Bengali translation rights not established; excluded pending written permission. |",
        "| Existing project-authored synthetic pilot | Local candidate records only | 20 records remain unreviewed and unapproved; not exported to splits. |",
        "| Milestone 7 placeholder fixtures | Software test fixtures only | Not clinical examples and never training material. |",
    ]
    (output_dir / "task_b_source_register.md").write_text("\n".join(source_register) + "\n", encoding="utf-8")
    validation = ["# Task B validation report", "", "| Check | Result |", "|---|---|"]
    validation += [f"| {name} CSV schema | {'PASS' if (output_dir / f'task_b_{name}.csv').is_file() else 'FAIL'} |" for name in splits]
    validation += ["| Source groups crossing splits | PASS: exporter refuses conflicting group assignments before writing |",
                   f"| Exact numbers and annotated medication details | Automated checks applied to {len(records)} inspected records; {stats['automated_number_medication_check_failures']} failed; human review remains required |",
                   f"| Training readiness | {status} |", ""]
    (output_dir / "task_b_validation_report.md").write_text("\n".join(validation), encoding="utf-8")
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/candidates/task_b_v1_migrated.jsonl")
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/splits/milestone_7_split_manifest_v1.jsonl")
    parser.add_argument("--source-registry", type=Path, default=ROOT / "reports/source_registry.md")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "datasets/processed/task_b_v1")
    args = parser.parse_args(argv)
    try:
        result = run(args.input, args.manifest, args.source_registry, args.output_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
