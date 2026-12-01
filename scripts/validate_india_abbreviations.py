"""Read-only structural and curation-gate audit for Indian abbreviation JSONL."""

from __future__ import annotations

import argparse
from datetime import date
import json
import sys
import unicodedata
from urllib.parse import urlparse
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas/india_abbreviation_curation_v1.json"
sys.path.insert(0, str(ROOT / "scripts"))
import validate_datasets  # noqa: E402


def normalize(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def audit(path: Path) -> dict[str, Any]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    fingerprints: dict[tuple[str, str, str], str] = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_no}: malformed JSON ({exc.msg})")
            continue
        if not isinstance(item, dict):
            errors.append(f"line {line_no}: record must be a JSON object")
            continue
        records.append(item)
        item_id = item.get("example_id")
        if isinstance(item_id, str) and item_id in seen_ids:
            errors.append(f"line {line_no}: duplicate example_id {item_id!r}")
        if isinstance(item_id, str):
            seen_ids.add(item_id)
        errors.extend(f"line {line_no}: {message}" for _, message in validate_datasets.validate_against_schema(item, schema, schema))
        abbreviation, meaning, context = item.get("abbreviation"), item.get("verified_expansion"), item.get("context")
        if all(isinstance(v, str) and v.strip() for v in (abbreviation, meaning, context)):
            key = (normalize(abbreviation), normalize(meaning), normalize(context))
            if key in fingerprints:
                errors.append(f"line {line_no}: duplicate curation fingerprint for {item_id!r} and {fingerprints[key]!r}")
            else:
                fingerprints[key] = str(item_id)
        refs = item.get("source_references")
        if not isinstance(refs, list) or not refs:
            warnings.append(f"line {line_no}: no source references; record cannot be verified/eligible")
        elif any(not isinstance(ref, dict) or ref.get("reuse_status") != "permitted" for ref in refs):
            warnings.append(f"line {line_no}: source reuse permission is not explicitly permitted")
        ref_ids = {ref.get("reference_id") for ref in refs if isinstance(ref, dict)} if isinstance(refs, list) else set()
        if isinstance(refs, list):
            for ref in refs:
                if not isinstance(ref, dict):
                    continue
                url = ref.get("url")
                if url not in (None, ""):
                    parsed = urlparse(url) if isinstance(url, str) else None
                    if not parsed or parsed.scheme not in {"http", "https"} or not parsed.netloc:
                        errors.append(f"line {line_no}: invalid source URL")
                access_date = ref.get("access_date")
                if access_date not in (None, ""):
                    try:
                        date.fromisoformat(access_date)
                    except (TypeError, ValueError):
                        errors.append(f"line {line_no}: access_date must be YYYY-MM-DD or null")
                if item.get("verification_status") in {"source_verified", "expert_verified"} and ref.get("reuse_status") != "permitted":
                    errors.append(f"line {line_no}: verified status requires explicitly permitted reuse for every source")
        for alternative in item.get("alternative_meanings", []) if isinstance(item.get("alternative_meanings"), list) else []:
            if isinstance(alternative, dict) and any(ref_id not in ref_ids for ref_id in alternative.get("source_reference_ids", [])):
                errors.append(f"line {line_no}: alternative meaning references a missing source reference")
        if item.get("verification_status") not in {"source_verified", "expert_verified"} or item.get("human_review_status") != "human_validated":
            warnings.append(f"line {line_no}: verification or human review is pending/blocked")
        review = item.get("reviewer_role"), item.get("reviewed_at")
        if item.get("human_review_status") == "human_validated" and not all(isinstance(v, str) and v.strip() for v in review):
            errors.append(f"line {line_no}: human_validated requires reviewer_role and reviewed_at")
        if item.get("verification_status") == "ambiguous" and meaning:
            errors.append(f"line {line_no}: ambiguous record must not assert a verified expansion")
        if item.get("verification_status") == "ambiguous" and not item.get("ambiguity_flags"):
            errors.append(f"line {line_no}: ambiguous record requires an explicit ambiguity flag")

    near_pairs = []
    for i, left in enumerate(records):
        for right in records[i + 1:]:
            a, b = left.get("context"), right.get("context")
            if (left.get("abbreviation", "").casefold() == right.get("abbreviation", "").casefold()
                    and isinstance(a, str) and isinstance(b, str) and min(len(a), len(b)) >= 30):
                score = SequenceMatcher(None, normalize(a), normalize(b), autojunk=False).ratio()
                if score >= 0.92:
                    near_pairs.append((left.get("example_id"), right.get("example_id"), round(score, 3)))
    for a, b, score in near_pairs:
        warnings.append(f"near-duplicate context: {a!r} / {b!r}, similarity={score}")
    eligible_ids = {
        item.get("example_id") for item in records if
        item.get("verification_status") in {"source_verified", "expert_verified"}
        and item.get("human_review_status") == "human_validated"
        and isinstance(item.get("india_usage_basis"), str) and bool(item["india_usage_basis"].strip())
        and item.get("context_provenance") != "unknown"
        and isinstance(item.get("source_references"), list) and bool(item["source_references"])
        and all(isinstance(ref, dict) and ref.get("reuse_status") == "permitted" for ref in item.get("source_references", []))
        and bool(item.get("verified_expansion")) and not item.get("ambiguity_flags")
        and item.get("example_id") not in {row.get("example_id") for row in records if any("duplicate curation fingerprint" in err and repr(row.get("example_id")) in err for err in errors)}
    }
    near_duplicate_ids = {example_id for pair in near_pairs for example_id in pair[:2]}
    independent_eligible = eligible_ids - near_duplicate_ids
    return {"records": len(records), "unique_ids": len(seen_ids), "eligible_by_recorded_gates": len(eligible_ids), "independent_eligible_after_near_duplicate_flags": len(independent_eligible), "errors": errors, "warnings": warnings, "near_duplicate_pairs": near_pairs, "target_reached": len(independent_eligible) >= 100}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Curation JSONL; never modified")
    args = parser.parse_args()
    result = audit(args.input)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["errors"] or not result["target_reached"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
