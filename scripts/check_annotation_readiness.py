"""Read-only audit of source and annotation readiness; does not approve data."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_HEADING = "### Current decision table"
REQUIRED_DOCS = {
    "Source registry": "reports/source_registry.md",
    "Source approval matrix": "reports/source_approval_matrix.md",
    "Task A annotation guidelines": "docs/task_a_annotation_guidelines.md",
    "Task B annotation guidelines": "docs/task_b_annotation_guidelines.md",
    "Human-review workflow": "docs/human_review_workflow.md",
    "Dataset split policy": "docs/dataset_split_policy.md",
    "Annotation metadata template": "docs/annotation_metadata_template.md",
    "Task A schema": "schemas/task_a_v1.json",
    "Task B schema": "schemas/task_b_v1.json",
    "Dataset validator": "scripts/validate_datasets.py",
    "Pilot dataset audit": "reports/dataset_validation_audit_2026-12-01.md",
    "Milestone 8 assignment/readiness report": "reports/milestone_8_assignment_and_readiness.md",
    "India abbreviation curation guide": "docs/india_abbreviation_curation.md",
    "Independent submission test protocol": "docs/submission_test_set_protocol.md",
    "Qwen teacher generation guide": "docs/task_b_qwen_generation.md",
    "Evaluation protocol": "docs/milestone_8_evaluation_protocol.md",
    "Versioned Qwen prompt": "prompts/task_b_simplify_translate_v1.0.0.txt",
    "India abbreviation schema": "schemas/india_abbreviation_curation_v1.json",
    "Submission test schema": "schemas/task_b_submission_test_v1.json",
    "Qwen raw-attempt schema": "schemas/task_b_qwen_raw_v1.json",
    "Qwen raw validator": "scripts/validate_task_b_qwen_raw.py",
    "Gemma SFT exporter": "scripts/export_task_b_sft.py",
}
PILOTS = {
    "Task A abbreviation pilot": "datasets/generated/abbreviation_pilot.jsonl",
    "Task B simplification pilot": "datasets/generated/discharge_pilot.jsonl",
}
UNRESOLVED_TRAINING = {"unresolved", "not_approved", "blocked"}


def parse_decisions(registry_text: str) -> list[dict[str, str]]:
    """Read only the explicitly labelled Milestone 6 decision table."""
    start = registry_text.find(REGISTRY_HEADING)
    if start < 0:
        return []
    section = registry_text[start:].split("\n### ", 1)[0]
    rows: list[dict[str, str]] = []
    for line in section.splitlines():
        if not line.strip().startswith("|") or re.match(r"^\|\s*:?-+", line.strip()):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0] != "source_id" and cells[0]:
            rows.append({"source_id": cells[0], "decision": cells[1], "training_permission": cells[2]})
    return rows


def summarize_pilot(path: Path) -> dict[str, Any]:
    """Collect status counts without returning or printing source text."""
    counts: Counter[str] = Counter()
    records = 0
    malformed = 0
    schema_v1 = 0
    provenance_complete = 0
    issue_free = 0
    human_review_metadata_complete = 0
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {"records": 0, "malformed": 0, "statuses": {}, "schema_v1_records": 0, "provenance_complete_records": 0, "missing": True}
    for line in lines:
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            malformed += 1
            continue
        if not isinstance(record, dict):
            malformed += 1
            continue
        records += 1
        statuses = [record.get("validation_status")]
        language = record.get("language_validation_status")
        if isinstance(language, dict):
            statuses.extend(language.values())
        statuses.extend(record.get(key) for key in (
            "clinical_validation_status", "english_validation_status",
            "bengali_validation_status", "fact_inventory_status",
        ) if key in record)
        if not statuses:
            counts["missing_status"] += 1
        else:
            for status in statuses:
                counts[str(status) if status is not None else "missing_status"] += 1
        if record.get("schema_version") == "1.0.0":
            schema_v1 += 1
        sources = record.get("source")
        source_required = {
            "source_id", "title", "publisher", "url", "access_date", "section_or_page",
            "version_or_date", "license_or_terms", "license_url", "reuse_status", "source_type",
        }
        if isinstance(sources, list) and sources and all(
            isinstance(source, dict)
            and source_required.issubset(source)
            and source.get("source_id")
            and source.get("reuse_status") == "permitted"
            for source in sources
        ):
            provenance_complete += 1
        flags = record.get("issue_flags")
        resolution_ok = record.get("task") != "abbreviation_resolution" or (
            record.get("ambiguity_status") == "clear_in_context"
            and record.get("resolution_status") == "resolved"
        )
        if isinstance(flags, list) and not flags and resolution_ok:
            issue_free += 1
        review = record.get("review")
        review_fields = ("reviewer_role", "reviewed_at") if record.get("task") == "abbreviation_resolution" else (
            "clinical_reviewer_role", "english_reviewer_role", "bengali_reviewer_role", "reviewed_at"
        )
        if isinstance(review, dict) and all(isinstance(review.get(key), str) and review.get(key).strip() for key in review_fields):
            human_review_metadata_complete += 1
    return {
        "records": records,
        "malformed": malformed,
        "statuses": dict(counts),
        "schema_v1_records": schema_v1,
        "provenance_complete_records": provenance_complete,
        "issue_free_records": issue_free,
        "human_review_metadata_complete_records": human_review_metadata_complete,
        "missing": False,
    }


def audit_readiness(root: Path = ROOT) -> dict[str, Any]:
    registry_path = root / "reports/source_registry.md"
    registry_text = registry_path.read_text(encoding="utf-8") if registry_path.exists() else ""
    decisions = parse_decisions(registry_text)
    docs = {label: (root / relative).is_file() for label, relative in REQUIRED_DOCS.items()}
    pilots = {label: summarize_pilot(root / relative) for label, relative in PILOTS.items()}
    split_manifest = root / "data/splits/milestone_7_split_manifest_v1.jsonl"

    # Candidate readiness is task-specific and read-only. Schema validity is
    # evaluated independently from permissions, review, flags and split status.
    sys.path.insert(0, str(root / "scripts"))
    import validate_datasets
    candidates = {
        "Task A — abbreviation resolution": ([root / "data/candidates/task_a_v1_migrated.jsonl"], "task-a"),
        "Task B — simplification (PRIMARY)": ([root / "data/candidates/task_b_v1_migrated.jsonl", root / "data/development_fixtures/task_b_synthetic_development_v1.jsonl"], "task-b"),
    }
    task_readiness: dict[str, dict[str, Any]] = {}
    for label, (paths, kind) in candidates.items():
        existing_paths = [path for path in paths if path.is_file()]
        if not existing_paths:
            task_readiness[label] = {"records": 0, "schema_valid": 0, "provenance_complete": 0, "reviews_complete": 0, "flags_resolved": 0, "training_eligible": False, "blockers": ["candidate_file_missing"]}
            continue
        audit = validate_datasets.audit_files([(path, kind) for path in existing_paths])
        errors_by_id: dict[str, bool] = {}
        for finding in audit.findings:
            if finding.severity == "error" and finding.example_id:
                errors_by_id[finding.example_id] = True
        rows = []
        for path in existing_paths:
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        value = json.loads(line)
                        if isinstance(value, dict): rows.append(value)
                    except json.JSONDecodeError:
                        pass
        schema_valid = sum(not errors_by_id.get(row.get("example_id", ""), False) for row in rows)
        provenance = sum(bool(row.get("source")) and all(isinstance(s, dict) and s.get("source_id") and s.get("title") and s.get("publisher") and s.get("license_or_terms") for s in row.get("source", [])) for row in rows)
        source_approved = sum(bool(row.get("source")) and all(
            isinstance(s, dict) and s.get("reuse_status") == "permitted"
            and next((d["decision"] == "approved" and d["training_permission"] == "approved" for d in decisions if d["source_id"] == s.get("source_id")), False)
            for s in row.get("source", [])
        ) for row in rows)
        if kind == "task-a":
            reviews = sum(row.get("validation_status") == "human_validated" and bool((row.get("review") or {}).get("reviewer_role")) and bool((row.get("review") or {}).get("reviewed_at")) for row in rows)
        else:
            status_keys = ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")
            reviews = sum(all(row.get(key) == "human_validated" for key in status_keys) and all((row.get("review") or {}).get(key) for key in ("clinical_reviewer_role", "english_reviewer_role", "bengali_reviewer_role", "reviewed_at")) for row in rows)
        flags_clear = sum(not row.get("issue_flags") and (kind != "task-a" or row.get("resolution_status") == "resolved") for row in rows)
        manifest_rows = []
        if split_manifest.is_file():
            for line in split_manifest.read_text(encoding="utf-8").splitlines():
                try:
                    item = json.loads(line)
                    if item.get("task") == kind: manifest_rows.append(item)
                except (json.JSONDecodeError, AttributeError):
                    pass
        assigned = sum(item.get("eligibility_status") == "assigned" and item.get("split") in {"train", "validation", "test"} for item in manifest_rows)
        blockers = []
        for condition, passed in (("schema_validity", schema_valid == len(rows) and bool(rows)), ("complete_provenance", provenance == len(rows) and bool(rows)), ("source_training_permission", source_approved == len(rows) and bool(rows)), ("independent_human_reviews", reviews == len(rows) and bool(rows)), ("resolved_issue_flags", flags_clear == len(rows) and bool(rows)), ("valid_split_assignment", assigned == len(rows) and bool(rows))):
            if not passed: blockers.append(condition)
        task_readiness[label] = {"records": len(rows), "schema_valid": schema_valid, "provenance_complete": provenance, "source_approved": source_approved, "reviews_complete": reviews, "flags_resolved": flags_clear, "split_assigned": assigned, "training_eligible": bool(rows) and not blockers, "blockers": blockers}

    india_path = root / "datasets/curation/india_abbreviations_v1.jsonl"
    test_path = root / "data/evaluation/submission_test_task_b_v1.jsonl"
    india_rows, test_rows = [], []
    for target, destination in ((india_path, india_rows), (test_path, test_rows)):
        if target.is_file():
            for line in target.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        value = json.loads(line)
                        if isinstance(value, dict): destination.append(value)
                    except json.JSONDecodeError:
                        pass
    india_unique = len({(str(row.get("abbreviation", "")).casefold(), str(row.get("verified_expansion", "")).casefold(), " ".join(str(row.get("context", "")).casefold().split())) for row in india_rows})
    india_verified = sum(row.get("verification_status") in {"source_verified", "expert_verified"} and row.get("human_review_status") == "human_validated" for row in india_rows)
    test_reviewed = sum(all(row.get(key) == "human_validated" for key in ("clinical_validation_status", "english_validation_status", "bengali_validation_status", "fact_inventory_status")) for row in test_rows)

    approved_training_sources = [
        item for item in decisions
        if item["decision"] == "approved" and item["training_permission"] == "approved"
    ]
    all_pilots_schema_v1 = all(item["records"] > 0 and item["schema_v1_records"] == item["records"] for item in pilots.values())
    all_pilots_provenance = all(item["records"] > 0 and item["provenance_complete_records"] == item["records"] for item in pilots.values())
    all_pilots_issue_free = all(item["records"] > 0 and item["issue_free_records"] == item["records"] for item in pilots.values())
    all_review_metadata_complete = all(item["records"] > 0 and item["human_review_metadata_complete_records"] == item["records"] for item in pilots.values())
    all_pilots_human_reviewed = all(
        item["records"] > 0
        and item["malformed"] == 0
        and item["statuses"]
        and set(item["statuses"]) == {"human_validated"}
        for item in pilots.values()
    )
    required_docs_present = all(docs.values())
    criteria = {
        "Required governance documentation present": required_docs_present,
        "At least one source explicitly approved for training": bool(approved_training_sources),
        "Pilot records conform to v1.0.0 schemas": all_pilots_schema_v1,
        "Pilot source provenance/reuse status complete": all_pilots_provenance,
        "No unresolved annotation issue flags": all_pilots_issue_free,
        "Required pilot human reviews complete": all_pilots_human_reviewed,
        "Required reviewer roles and dates recorded": all_review_metadata_complete,
        "Versioned approved split manifest exists": split_manifest.is_file(),
    }
    return {
        "decisions": decisions,
        "docs": docs,
        "pilots": pilots,
        "task_readiness": task_readiness,
        "india_collection": {"records": len(india_rows), "unique_curated_keys": india_unique, "verified_and_reviewed": india_verified, "target": 100, "target_met": india_unique >= 100 and india_verified >= 100},
        "submission_test_set": {"records": len(test_rows), "target": 100, "fully_reviewed": test_reviewed, "target_met": len(test_rows) >= 100 and test_reviewed >= 100},
        "criteria": criteria,
        "training_ready": all(criteria.values()),
        "split_manifest": split_manifest.relative_to(root).as_posix(),
    }


def render_report(result: dict[str, Any]) -> str:
    decisions = result["decisions"]
    counts = Counter(item["decision"] for item in decisions)
    unresolved = [item for item in decisions if item["training_permission"] in UNRESOLVED_TRAINING]
    lines = [
        "# Annotation Readiness Check",
        "",
        "Read-only status report. The checker does not grant permissions, approve records, or establish clinical safety.",
        "",
        "## Source decisions",
        "",
        f"Decision rows read: **{len(decisions)}**. Pending: **{counts.get('pending_verification', 0)}**; blocked: **{counts.get('blocked', 0)}**; conditional: **{counts.get('conditional', 0)}**; approved reference-only: **{counts.get('approved_reference_only', 0)}**; approved: **{counts.get('approved', 0)}**.",
        "",
        "### Training permission unresolved or not approved",
        "",
    ]
    lines.extend(f"- `{item['source_id']}` — {item['training_permission']} ({item['decision']})" for item in unresolved)
    if not unresolved:
        lines.append("- None listed in the explicit decision table.")
    lines.extend(["", "### Reference-only sources", ""])
    reference_only = [item for item in decisions if item["decision"] == "approved_reference_only"]
    lines.extend(f"- `{item['source_id']}`" for item in reference_only) if reference_only else lines.append("- None")
    lines.extend(["", "### Pending or blocked sources", ""])
    pending_or_blocked = [item for item in decisions if item["decision"] in {"pending_verification", "blocked"}]
    lines.extend(f"- `{item['source_id']}` — {item['decision']}" for item in pending_or_blocked) if pending_or_blocked else lines.append("- None")
    lines.extend(["", "### Conditional sources", ""])
    conditional = [item for item in decisions if item["decision"] == "conditional"]
    lines.extend(f"- `{item['source_id']}`" for item in conditional) if conditional else lines.append("- None")
    lines.extend(["", "### Required documentation", "", "| Item | Present |", "|---|---|"])
    lines.extend(f"| {label} | {'yes' if present else '**missing**'} |" for label, present in result["docs"].items())
    lines.extend(["", "### Existing pilot record status", ""])
    for label, summary in result["pilots"].items():
        if summary["missing"]:
            lines.append(f"- **{label}: missing file.**")
        else:
            pending = {key: value for key, value in summary["statuses"].items() if key != "human_validated"}
            lines.append(f"- **{label}:** {summary['records']} records; {summary['schema_v1_records']} have `schema_version=1.0.0`; {summary['provenance_complete_records']} have required source metadata and `reuse_status=permitted`; {summary['issue_free_records']} have no issue flags; {summary['human_review_metadata_complete_records']} have reviewer roles/dates; statuses: `{summary['statuses']}`; non-human-validated/pending status counts: `{pending}`.")
    lines.extend(["", "### Candidate readiness by task", "", "Task B is the primary objective. Structural validity does not mean clinical validation or training approval.", "", "| Task | Records | Schema-valid | Provenance complete | Source approved | All reviews complete | No flags | Split-assigned | Training eligible | Blockers |", "|---|---:|---:|---:|---:|---:|---:|---:|---|---|"])
    for label, item in result.get("task_readiness", {}).items():
        lines.append(f"| {label} | {item['records']} | {item['schema_valid']} | {item['provenance_complete']} | {item['source_approved']} | {item['reviews_complete']} | {item['flags_resolved']} | {item.get('split_assigned', 0)} | {'yes' if item['training_eligible'] else '**no**'} | {', '.join(item['blockers']) or 'none'} |")
    india, submission = result.get("india_collection", {}), result.get("submission_test_set", {})
    lines.extend(["", "### Independent assignment dataset obligations", "", f"- Indian abbreviation collection: {india.get('records', 0)} records; {india.get('unique_curated_keys', 0)} distinct abbreviation/meaning/context keys; {india.get('verified_and_reviewed', 0)} source/expert verified and human-reviewed; target 100 met: **{'yes' if india.get('target_met') else 'no'}**.", f"- Separate submission test set (current Task B candidate; assignment task coverage is unspecified): {submission.get('records', 0)} records; {submission.get('fully_reviewed', 0)} fully reviewed; target 100 met: **{'yes' if submission.get('target_met') else 'no'}**. Do not claim this candidate satisfies the assignment test-set requirement until task coverage is confirmed or a documented cross-task design is adopted."])
    lines.extend(["", "### Training readiness criteria", "", "| Criterion | Met |", "|---|---|"])
    lines.extend(f"| {label} | {'yes' if met else '**not met**'} |" for label, met in result["criteria"].items())
    lines.extend([
        "",
        f"**Training readiness established: {'yes' if result['training_ready'] else 'no'}.** A schema check or this tool's output is not a clinical safety approval.",
        "",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (defaults to this script's repository)")
    args = parser.parse_args(argv)
    result = audit_readiness(args.root.resolve())
    print(render_report(result))
    return 0 if result["training_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
