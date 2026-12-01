"""Create a deterministic, eligibility-gated split manifest (never a data export)."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_datasets  # noqa: E402

DEFAULT_A = ROOT / "data/candidates/task_a_v1_migrated.jsonl"
DEFAULT_B = ROOT / "data/candidates/task_b_v1_migrated.jsonl"
DEFAULT_FIXTURES = ROOT / "data/development_fixtures/task_b_synthetic_development_v1.jsonl"
DEFAULT_MANIFEST = ROOT / "data/splits/milestone_7_split_manifest_v1.jsonl"
DEFAULT_REPORT = ROOT / "reports/milestone_7_leakage_and_split_audit.md"
SPLIT_RATIOS = {"train": 0.70, "validation": 0.15, "test": 0.15}
NEAR_DUPLICATE_THRESHOLD = 0.92


def read_jsonl(path: Path, task_kind: str) -> list[dict[str, Any]]:
    result = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        record = json.loads(line)
        if not isinstance(record, dict):
            raise ValueError(f"Expected JSON object at {path}:{line_number}")
        result.append(record)
    return result


def normalize_text(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def source_group(record: dict[str, Any], task: str) -> str:
    duplicate_group = record.get("duplicate_group_id")
    if isinstance(duplicate_group, str) and duplicate_group.strip():
        return f"{task}:duplicate:{duplicate_group}"
    generation = record.get("generation_metadata")
    if task == "task-b" and isinstance(generation, dict):
        seeds = generation.get("seed_ids")
        if isinstance(seeds, list) and len(seeds) == 1 and isinstance(seeds[0], str) and seeds[0]:
            return f"{task}:source-record:{seeds[0]}"
    sources = record.get("source")
    source_ids = sorted(
        source.get("source_id") for source in sources
        if isinstance(sources, list) and isinstance(source, dict) and isinstance(source.get("source_id"), str)
    ) if isinstance(sources, list) else []
    if source_ids:
        return f"{task}:source-document:{'|'.join(source_ids)}"
    return f"{task}:record:{record.get('example_id', '<missing-id>')}"


def near_duplicate_clusters(records: list[dict[str, Any]], task_by_id: dict[str, str]) -> tuple[dict[str, str], list[tuple[str, str, float]]]:
    ids = [record.get("example_id", "") for record in records]
    parent = {example_id: example_id for example_id in ids}

    def find(item: str) -> str:
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    def union(left: str, right: str) -> None:
        root_left, root_right = find(left), find(right)
        if root_left != root_right:
            parent[max(root_left, root_right)] = min(root_left, root_right)

    values: dict[str, str] = {}
    for record in records:
        example_id = record.get("example_id")
        source_text = record.get("context") if task_by_id.get(example_id) == "task-a" else record.get("source_text")
        if isinstance(example_id, str) and isinstance(source_text, str):
            values[example_id] = normalize_text(source_text)
    pairs: list[tuple[str, str, float]] = []
    all_ids = list(values)
    for index, left in enumerate(all_ids):
        for right in all_ids[index + 1:]:
            if task_by_id.get(left) != task_by_id.get(right):
                continue
            ltext, rtext = values[left], values[right]
            if not ltext or not rtext:
                continue
            ratio = 1.0 if ltext == rtext else SequenceMatcher(None, ltext, rtext, autojunk=False).ratio()
            exact = ratio == 1.0
            if exact or (min(len(ltext), len(rtext)) >= 30 and ratio >= NEAR_DUPLICATE_THRESHOLD):
                pairs.append((left, right, ratio))
                union(left, right)
    clusters = {example_id: f"near:{find(example_id)}" for example_id in values if sum(find(other) == find(example_id) for other in values) > 1}
    return clusters, pairs


def eligibility_reasons(record: dict[str, Any], task: str, schema_errors: list[str], source_decisions: dict[str, tuple[str, str]]) -> list[str]:
    reasons = []
    if schema_errors:
        reasons.append("schema_invalid")
    source = record.get("source")
    if not isinstance(source, list) or not source:
        reasons.append("missing_provenance")
    else:
        for item in source:
            if not isinstance(item, dict):
                reasons.append("invalid_provenance")
                continue
            source_id = item.get("source_id")
            decision, permission = source_decisions.get(source_id, ("missing_registry_decision", "unresolved"))
            if item.get("reuse_status") != "permitted" or decision != "approved" or permission != "approved":
                reasons.append(f"source_not_approved:{source_id}:{decision}:{permission}")
    if task == "task-a":
        if record.get("validation_status") != "human_validated":
            reasons.append("clinical_abbreviation_review_pending")
        review = record.get("review") if isinstance(record.get("review"), dict) else {}
        if not review.get("reviewer_role") or not review.get("reviewed_at"):
            reasons.append("reviewer_metadata_incomplete")
        if record.get("resolution_status") != "resolved" or record.get("ambiguity_status") != "clear_in_context":
            reasons.append("abbreviation_unresolved_or_abstained")
    else:
        required_statuses = (
            "clinical_validation_status", "english_validation_status",
            "bengali_validation_status", "fact_inventory_status",
        )
        for name in required_statuses:
            if record.get(name) != "human_validated":
                reasons.append(f"{name}_pending")
        review = record.get("review") if isinstance(record.get("review"), dict) else {}
        for name in ("clinical_reviewer_role", "english_reviewer_role", "bengali_reviewer_role", "reviewed_at"):
            if not review.get(name):
                reasons.append("reviewer_metadata_incomplete")
                break
        if not isinstance(record.get("simple_english"), str) or not record["simple_english"].strip():
            reasons.append("simple_english_missing")
        if not isinstance(record.get("bengali"), str) or not record["bengali"].strip():
            reasons.append("bengali_missing")
    flags = record.get("issue_flags")
    if not isinstance(flags, list) or flags:
        reasons.append("unresolved_annotation_flags")
    return sorted(set(reasons))


def assign_group_splits(group_ids: list[str], seed: int) -> dict[str, str]:
    if len(group_ids) < 3:
        return {}
    shuffled = list(sorted(group_ids))
    random.Random(seed).shuffle(shuffled)
    count = len(shuffled)
    targets = {name: count * ratio for name, ratio in SPLIT_RATIOS.items()}
    sizes = {name: int(targets[name]) for name in SPLIT_RATIOS}
    remainder = count - sum(sizes.values())
    for name in sorted(SPLIT_RATIOS, key=lambda item: targets[item] - sizes[item], reverse=True)[:remainder]:
        sizes[name] += 1
    # Ensure a held-out validation and test group whenever there are at least
    # three groups, moving any required group from train if rounding omitted it.
    for required in ("validation", "test"):
        if sizes[required] == 0:
            sizes[required] = 1
            sizes["train"] -= 1
    result = {}
    cursor = 0
    for name in ("train", "validation", "test"):
        for group_id in shuffled[cursor:cursor + sizes[name]]:
            result[group_id] = name
        cursor += sizes[name]
    return result


def read_source_decisions(path: Path) -> dict[str, tuple[str, str]]:
    module_path = ROOT / "scripts/check_annotation_readiness.py"
    if str(ROOT / "scripts") not in sys.path:
        sys.path.insert(0, str(ROOT / "scripts"))
    import check_annotation_readiness
    rows = check_annotation_readiness.parse_decisions(path.read_text(encoding="utf-8"))
    return {item["source_id"]: (item["decision"], item["training_permission"]) for item in rows}


def prepare_manifest(task_a_files: list[Path], task_b_files: list[Path], source_registry: Path, seed: int = 2026, generated_at: str | None = None) -> tuple[list[dict[str, Any]], list[tuple[str, str, float]]]:
    records: list[dict[str, Any]] = []
    task_by_id: dict[str, str] = {}
    input_pairs: list[tuple[Path, str]] = []
    for path in task_a_files:
        records.extend(read_jsonl(path, "task-a"))
        input_pairs.append((path, "task-a"))
    for path in task_b_files:
        records.extend(read_jsonl(path, "task-b"))
        input_pairs.append((path, "task-b"))
    for path, task in input_pairs:
        for record in read_jsonl(path, task):
            task_by_id[record.get("example_id", "")] = task
    audit = validate_datasets.audit_files(input_pairs)
    schema_errors_by_id: dict[str, list[str]] = defaultdict(list)
    for finding in audit.findings:
        if finding.severity == "error" and finding.example_id:
            schema_errors_by_id[finding.example_id].append(finding.category)
    decisions = read_source_decisions(source_registry)
    near_groups, near_pairs = near_duplicate_clusters(records, task_by_id)
    reasons_by_id: dict[str, list[str]] = {}
    group_by_id: dict[str, str] = {}
    task_records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        example_id = record.get("example_id", "")
        task = task_by_id.get(example_id, "task-b")
        task_records[task].append(record)
        reasons_by_id[example_id] = eligibility_reasons(record, task, schema_errors_by_id.get(example_id, []), decisions)
        group_by_id[example_id] = source_group(record, task)
        if example_id in near_groups:
            group_by_id[example_id] = near_groups[example_id]

    split_by_group: dict[str, str] = {}
    for task, items in task_records.items():
        eligible_groups = sorted({group_by_id[item.get("example_id", "")] for item in items if not reasons_by_id[item.get("example_id", "")]})
        split_by_group.update(assign_group_splits(eligible_groups, seed))
    if generated_at is None:
        generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    output = []
    for record in records:
        example_id = record.get("example_id", "")
        task = task_by_id.get(example_id, "task-b")
        reasons = reasons_by_id[example_id]
        group = group_by_id[example_id]
        assigned = split_by_group.get(group) if not reasons else None
        if not reasons and not assigned:
            reasons = ["fewer_than_three_eligible_independent_groups_for_task_split"]
        status = "assigned" if assigned else "excluded" if reasons else "eligible_unsplit"
        encoded = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        source_ids = [s.get("source_id") for s in record.get("source", []) if isinstance(s, dict)] if isinstance(record.get("source"), list) else []
        output.append({
            "manifest_version": "1.0.0",
            "dataset_version": "clinicalnote-milestone7-candidates-v1",
            "split_policy_version": "milestone7-grouped-v1",
            "generated_at": generated_at,
            "random_seed": seed,
            "task": task,
            "example_id": example_id,
            "source_group_id": group,
            "source_ids": source_ids,
            "duplicate_group_id": record.get("duplicate_group_id"),
            "near_duplicate_cluster_id": near_groups.get(example_id),
            "schema_status": "invalid" if schema_errors_by_id.get(example_id) else "valid",
            "split": assigned,
            "eligibility_status": status,
            "exclusion_reasons": reasons,
            "record_sha256": hashlib.sha256(encoded).hexdigest(),
        })
    return output, near_pairs


def render_audit(manifest: list[dict[str, Any]], near_pairs: list[tuple[str, str, float]], seed: int) -> str:
    counts = Counter((item["task"], item["eligibility_status"]) for item in manifest)
    reasons = Counter((item["task"], reason) for item in manifest for reason in item["exclusion_reasons"])
    lines = [
        "# Milestone 7 — Leakage and Split Audit",
        "",
        "This is a manifest audit, not a training-data export. Excluded records remain outside train/validation/test partitions.",
        "",
        f"- Manifest version: `1.0.0`.",
        f"- Split policy: `milestone7-grouped-v1`; seed: `{seed}`.",
        f"- Records inspected: **{len(manifest)}**; assignments: **{sum(item['eligibility_status'] == 'assigned' for item in manifest)}**.",
        f"- Exact/near-duplicate pairs flagged across candidate inputs: **{len(near_pairs)}** (source-text similarity threshold {NEAR_DUPLICATE_THRESHOLD:.2f}; automatic flag only).",
        "",
        "## Task-specific manifest results",
        "",
        "| Task | Assigned | Excluded | Eligible but unsplit |", "|---|---:|---:|---:|",
    ]
    for task in ("task-a", "task-b"):
        lines.append(f"| {task} | {counts[(task, 'assigned')]} | {counts[(task, 'excluded')]} | {counts[(task, 'eligible_unsplit')]} |")
    lines.extend(["", "## Exclusion reasons", "", "| Task | Reason | Records |", "|---|---|---:|"])
    lines.extend(f"| {task} | `{reason}` | {count} |" for (task, reason), count in sorted(reasons.items()))
    lines.extend(["", "## Near-duplicate pairs", ""])
    if near_pairs:
        lines.extend(f"- `{left}` ↔ `{right}` (similarity {score:.3f}); kept in the same group." for left, right, score in near_pairs)
    else:
        lines.append("No exact or near-duplicate source-text pairs detected by this conservative check.")
    lines.extend(["", "Automated text similarity can miss paraphrases and can flag short generic text. Human review remains necessary. No record becomes eligible solely because a split was assigned.", ""])
    return "\n".join(lines)


def write_jsonl_new(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-a", action="append", type=Path, default=[], help="Task A v1.0.0 candidates; repeat for more inputs")
    parser.add_argument("--task-b", action="append", type=Path, default=[], help="Task B v1.0.0 candidates; repeat for more inputs")
    parser.add_argument("--include-development-fixtures", action="store_true", help="Audit placeholder-only development fixtures; they remain ineligible while pending/unknown-rights")
    parser.add_argument("--source-registry", type=Path, default=ROOT / "reports/source_registry.md")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)
    if not args.task_a and not args.task_b:
        if DEFAULT_A.exists():
            args.task_a.append(DEFAULT_A)
        if DEFAULT_B.exists():
            args.task_b.append(DEFAULT_B)
        if args.include_development_fixtures and DEFAULT_FIXTURES.exists():
            args.task_b.append(DEFAULT_FIXTURES)
    elif args.include_development_fixtures and DEFAULT_FIXTURES.exists():
        args.task_b.append(DEFAULT_FIXTURES)
    missing = [path for path in [*args.task_a, *args.task_b, args.source_registry] if not path.is_file()]
    if missing:
        parser.error("Input file missing: " + ", ".join(map(str, missing)))
    if args.manifest.exists() or args.report.exists():
        parser.error("Refusing to overwrite existing outputs; choose new manifest/report paths")
    manifest, pairs = prepare_manifest(args.task_a, args.task_b, args.source_registry, args.seed)
    report = render_audit(manifest, pairs, args.seed)
    write_jsonl_new(args.manifest, manifest)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(report)
    assigned = sum(row["eligibility_status"] == "assigned" for row in manifest)
    print(f"Wrote split manifest for {len(manifest)} candidates; assigned {assigned}; flagged {len(pairs)} near-duplicate pairs.")
    print(f"Manifest: {args.manifest}\nAudit: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
