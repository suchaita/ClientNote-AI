"""Create non-destructive Task A/Task B v1.0.0 migration candidates.

The migration preserves old text and metadata. It deliberately abstains from
unverified Task A expansions and leaves Task B reviews/fact inventories pending.
It never writes to seed or pilot files and refuses to overwrite any output.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = {
    "seed_a": ROOT / "datasets/raw/abbreviation_verified_seeds.jsonl",
    "pilot_a": ROOT / "datasets/generated/abbreviation_pilot.jsonl",
    "seed_b": ROOT / "datasets/raw/discharge_instruction_seeds.jsonl",
    "pilot_b": ROOT / "datasets/generated/discharge_pilot.jsonl",
    "out_a": ROOT / "data/candidates/task_a_v1_migrated.jsonl",
    "out_b": ROOT / "data/candidates/task_b_v1_migrated.jsonl",
    "queue": ROOT / "reports/milestone_7_manual_review_queue.csv",
}
MOHFW_SOURCE_ID = "ref-mohfw-mdds-seed-link"
PROJECT_SOURCE_ID = "src-project-authored-synthetic-pilot"


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"Expected JSON object at {path}:{line_number}")
        rows.append(value)
    return rows


def source_a(old: dict[str, Any]) -> dict[str, Any]:
    legacy = old.get("source") if isinstance(old.get("source"), dict) else {}
    return {
        "source_id": MOHFW_SOURCE_ID,
        "title": str(legacy.get("name") or "Unverified legacy source title"),
        "publisher": "MoHFW (as identified by legacy title; publisher not independently verified)",
        "url": legacy.get("url") if isinstance(legacy.get("url"), str) else None,
        "access_date": legacy.get("accessed_at") if isinstance(legacy.get("accessed_at"), str) else None,
        "section_or_page": None,
        "version_or_date": None,
        "license_or_terms": str(legacy.get("license_or_terms") or "Not recorded in original record; rights unresolved"),
        "license_url": None,
        "reuse_status": "unknown",
        "source_type": "public_reference",
    }


def migrate_task_a(record: dict[str, Any]) -> dict[str, Any]:
    context = record.get("context")
    abbreviation = record.get("abbreviation")
    seed_id = record.get("seed_id")
    if not all(isinstance(x, str) and x.strip() for x in (context, abbreviation, seed_id, record.get("example_id"))):
        raise ValueError(f"Task A legacy record has missing ID/context/abbreviation: {record.get('example_id')}")
    locations = [match.start() for match in re.finditer(re.escape(abbreviation), context)]
    if len(locations) != 1:
        raise ValueError(f"Task A record {record['example_id']} has {len(locations)} exact target occurrences; manual span review required")
    start = locations[0]
    claimed_meaning = record.get("target_expansion") or record.get("verified_meaning")
    candidate_meanings = []
    if isinstance(claimed_meaning, str) and claimed_meaning.strip():
        candidate_meanings = [{"meaning": claimed_meaning, "source_ids": [MOHFW_SOURCE_ID]}]
    generation = record.get("generation") if isinstance(record.get("generation"), dict) else {}
    return {
        "schema_version": "1.0.0",
        "example_id": record["example_id"],
        "task": "abbreviation_resolution",
        "context": context,
        "abbreviation": abbreviation,
        "abbreviation_span": {"start": start, "end": start + len(abbreviation)},
        "verified_meaning": None,
        "candidate_meanings": candidate_meanings,
        "original_source_label": None,
        "original_source_label_source_id": None,
        "resolved_instruction": None,
        "ambiguity_status": "unverified",
        "resolution_status": "abstain_for_human_review",
        "source": [source_a(record)],
        "source_lineage": {"dataset": "legacy_abbreviation_pilot_v0", "record_id": record["example_id"]},
        "generation_metadata": {
            "method": "seed_pilot" if generation.get("method") == "seed_pilot" else "curated_pilot",
            "model_id": generation.get("model") if isinstance(generation.get("model"), str) else None,
            "model_revision": None,
            "prompt_version": None,
            "generated_at": None,
            "seed_ids": [seed_id],
        },
        "validation_status": "pending_human_validation",
        "review": {"reviewer_role": None, "reviewed_at": None, "notes": []},
        "duplicate_group_id": None,
        "issue_flags": ["unverified_source", "source_rights_unresolved", "legacy_expansion_not_verified"],
    }


def source_b(record: dict[str, Any]) -> dict[str, Any]:
    legacy = record.get("source") if isinstance(record.get("source"), dict) else {}
    return {
        "source_id": PROJECT_SOURCE_ID,
        "title": str(legacy.get("name") or "Project-authored synthetic pilot instruction"),
        "publisher": "ClinicalNote AI project (as identified in legacy source metadata)",
        "url": None,
        "access_date": None,
        "section_or_page": None,
        "version_or_date": "legacy pilot seed; exact revision not recorded",
        "license_or_terms": str(legacy.get("terms") or "Terms not recorded in original source metadata"),
        "license_url": None,
        "reuse_status": "unknown",
        "source_type": "project_authored_synthetic",
    }


def migrate_task_b(record: dict[str, Any]) -> dict[str, Any]:
    seed_id = record.get("seed_id")
    source_text = record.get("source_instruction")
    english = record.get("simple_english")
    bengali = record.get("bengali")
    if not isinstance(record.get("example_id"), str) or not isinstance(seed_id, str) or not isinstance(source_text, str) or not source_text.strip():
        raise ValueError(f"Task B legacy record has missing ID/seed/source text: {record.get('example_id')}")
    generation = record.get("generation") if isinstance(record.get("generation"), dict) else {}
    statuses = record.get("language_validation_status") if isinstance(record.get("language_validation_status"), dict) else {}
    # Legacy status labels do not carry v1 review evidence or reviewer metadata.
    # Preserve old values in trace notes; migration itself never promotes a review.
    old_review_status = record.get("validation_status")
    review_status = "pending_human_validation"
    english_status = "pending_human_validation"
    bengali_status = "pending_human_validation"
    issue_flags = ["missing_fact", "source_rights_unresolved"]
    if not isinstance(english, str) or not english.strip():
        english = None
    if not isinstance(bengali, str) or not bengali.strip():
        bengali = None
    return {
        "schema_version": "1.0.0",
        "example_id": record["example_id"],
        "task": "medical_text_simplification",
        "text_type": "discharge_instruction",
        "source_text": source_text,
        "simple_english": english,
        "bengali": bengali,
        "critical_clinical_facts": [],
        "fact_inventory_status": "pending_human_validation",
        "source": [source_b(record)],
        "generation_metadata": {
            "method": "curated_pilot" if generation.get("method") == "curated_pilot" else "seed_pilot",
            "model_id": generation.get("model") if isinstance(generation.get("model"), str) else None,
            "model_revision": None,
            "prompt_version": None,
            "generated_at": None,
            "seed_ids": [seed_id],
        },
        "issue_flags": issue_flags,
        "clinical_validation_status": review_status,
        "english_validation_status": english_status,
        "bengali_validation_status": bengali_status,
        "review": {
            "clinical_reviewer_role": None,
            "english_reviewer_role": None,
            "bengali_reviewer_role": None,
            "reviewed_at": None,
            "notes": [f"Legacy clinical status preserved for audit only: {old_review_status!r}; no v1 reviewer evidence migrated."],
        },
        "duplicate_group_id": None,
    }


def manual_queue(task_a: list[dict[str, Any]], task_b: list[dict[str, Any]]) -> list[dict[str, str]]:
    rows = []
    for record in task_a:
        rows.append({
            "task": "Task A", "example_id": record["example_id"], "review_area": "source and abbreviation meaning",
            "priority": "blocking", "status": "pending_human_validation",
            "reason": "Historical MoHFW URL unavailable; expansion retained only as an unverified candidate; source label is not a benchmark label; abstention required until evidence is restored and reviewed.",
        })
    for record in task_b:
        rows.append({
            "task": "Task B", "example_id": record["example_id"], "review_area": "clinical facts, English, Bengali, provenance",
            "priority": "blocking", "status": "pending_human_validation",
            "reason": "Fact inventory is intentionally empty pending itemized clinical review; source reuse permission and independent clinical/English/Bengali reviews are undocumented.",
        })
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-a", type=Path, default=DEFAULTS["seed_a"])
    parser.add_argument("--pilot-a", type=Path, default=DEFAULTS["pilot_a"])
    parser.add_argument("--seed-b", type=Path, default=DEFAULTS["seed_b"])
    parser.add_argument("--pilot-b", type=Path, default=DEFAULTS["pilot_b"])
    parser.add_argument("--out-a", type=Path, default=DEFAULTS["out_a"])
    parser.add_argument("--out-b", type=Path, default=DEFAULTS["out_b"])
    parser.add_argument("--review-queue", type=Path, default=DEFAULTS["queue"])
    args = parser.parse_args(argv)
    outputs = (args.out_a, args.out_b, args.review_queue)
    existing = [path for path in outputs if path.exists()]
    if existing:
        parser.error("Refusing to overwrite existing outputs: " + ", ".join(map(str, existing)))

    seeds_a = {row.get("seed_id"): row for row in read_jsonl(args.seed_a)}
    seeds_b = {row.get("seed_id"): row for row in read_jsonl(args.seed_b)}
    pilots_a = read_jsonl(args.pilot_a)
    pilots_b = read_jsonl(args.pilot_b)
    migrated_a = [migrate_task_a(row) for row in pilots_a]
    migrated_b = [migrate_task_b(row) for row in pilots_b]

    # The corresponding raw seed is required for provenance cross-checking;
    # preserve raw files while using only identifiers to ensure linkage.
    seed_ids_a, seed_ids_b = set(seeds_a), set(seeds_b)
    for record in migrated_a:
        seed_id = record["generation_metadata"]["seed_ids"][0]
        if seed_id not in seed_ids_a:
            record["issue_flags"].append("raw_seed_link_missing")
    for record in migrated_b:
        seed_id = record["generation_metadata"]["seed_ids"][0]
        if seed_id not in seed_ids_b:
            record["issue_flags"].append("incomplete_source")

    queue = manual_queue(migrated_a, migrated_b)
    write_jsonl(args.out_a, migrated_a)
    write_jsonl(args.out_b, migrated_b)
    args.review_queue.parent.mkdir(parents=True, exist_ok=True)
    with args.review_queue.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["task", "example_id", "review_area", "priority", "status", "reason"])
        writer.writeheader()
        writer.writerows(queue)
    print(f"Created {len(migrated_a)} Task A and {len(migrated_b)} Task B migration candidates; all remain pending/blocked for review.")
    print(f"Manual review queue: {args.review_queue} ({len(queue)} rows). Original inputs were read-only.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
