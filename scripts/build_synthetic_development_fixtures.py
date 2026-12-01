"""Build deterministic, placeholder-only Task B v1.0.0 development fixtures.

These are software fixtures, not clinical examples or treatment instructions.
Every medical-looking value is a placeholder. Records stay pending and have
unknown reuse status; this script never makes a clinical or licensing decision.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data/development_fixtures/task_b_synthetic_development_v1.jsonl"
SOURCE_ID = "src-project-authored-synthetic-fixtures-m7"
PLACEHOLDER = re.compile(r"\[[A-Z0-9_]+\]")
CATEGORY_BY_SLOT = {
    "PROCEDURE": "procedure_step", "FINDING": "other", "SIDE": "anatomy_or_laterality",
    "CARE_INSTRUCTION": "procedure_step", "DIAGNOSIS": "other", "DISCHARGE_STATUS": "other",
    "MEDICATION": "medication_name", "DOSE": "dose", "UNIT": "unit", "ROUTE": "route",
    "FREQUENCY": "frequency", "DURATION": "duration", "WARNING_SIGN": "warning_sign",
    "EMERGENCY_ACTION": "emergency_action", "THRESHOLD": "other", "DATE": "follow_up",
    "TIME": "timing", "LOCATION": "follow_up", "WOUND_SITE": "procedure_step",
    "WOUND_CARE_TEXT": "procedure_step", "ACTIVITY": "restriction", "RESTRICTION": "restriction",
    "ENDPOINT": "duration", "MEAL_INSTRUCTION": "meal_instruction", "MEAL_TIMING": "timing",
    "MEDICAL_TERM": "other", "SOURCE_DEFINED_MEANING": "other",
}

TEMPLATES = [
    {
        "key": "surgical_report_fixture", "text_type": "surgical_report",
        "source_text": "Fixture report fields: procedure=[PROCEDURE]; finding=[FINDING]; side=[SIDE].",
        "simple_english": "The fixture report lists procedure [PROCEDURE], finding [FINDING], and side [SIDE].",
        "bengali": "পরীক্ষামূলক প্রতিবেদনে প্রক্রিয়া [PROCEDURE], ফাইন্ডিং [FINDING], এবং দিক [SIDE] উল্লেখ আছে।",
    },
    {
        "key": "postoperative_care_fixture", "text_type": "postoperative_instruction",
        "source_text": "Fixture postoperative instruction: [CARE_INSTRUCTION].",
        "simple_english": "The fixture instruction says: [CARE_INSTRUCTION].",
        "bengali": "পরীক্ষামূলক নির্দেশে বলা হয়েছে: [CARE_INSTRUCTION]।",
    },
    {
        "key": "discharge_summary_fixture", "text_type": "discharge_summary",
        "source_text": "Fixture discharge summary: diagnosis=[DIAGNOSIS]; procedure=[PROCEDURE]; status=[DISCHARGE_STATUS].",
        "simple_english": "The fixture summary lists diagnosis [DIAGNOSIS], procedure [PROCEDURE], and discharge status [DISCHARGE_STATUS].",
        "bengali": "পরীক্ষামূলক সারাংশে রোগনির্ণয় [DIAGNOSIS], প্রক্রিয়া [PROCEDURE], এবং ছাড়পত্রের অবস্থা [DISCHARGE_STATUS] উল্লেখ আছে।",
    },
    {
        "key": "medication_fields_fixture", "text_type": "discharge_instruction",
        "source_text": "Fixture medication fields: medicine=[MEDICATION]; dose=[DOSE] [UNIT]; route=[ROUTE]; frequency=[FREQUENCY]; duration=[DURATION].",
        "simple_english": "The fixture lists [MEDICATION], dose [DOSE] [UNIT], route [ROUTE], frequency [FREQUENCY], and duration [DURATION].",
        "bengali": "পরীক্ষামূলক নথিতে [MEDICATION], মাত্রা [DOSE] [UNIT], প্রয়োগের পথ [ROUTE], ব্যবহারের হার [FREQUENCY], এবং সময়কাল [DURATION] উল্লেখ আছে।",
    },
    {
        "key": "warning_fields_fixture", "text_type": "discharge_instruction",
        "source_text": "Fixture warning fields: sign=[WARNING_SIGN]; action=[EMERGENCY_ACTION]; threshold=[THRESHOLD].",
        "simple_english": "The fixture lists warning sign [WARNING_SIGN], action [EMERGENCY_ACTION], and threshold [THRESHOLD].",
        "bengali": "পরীক্ষামূলক নথিতে সতর্কতার লক্ষণ [WARNING_SIGN], করণীয় [EMERGENCY_ACTION], এবং সীমা [THRESHOLD] উল্লেখ আছে।",
    },
    {
        "key": "follow_up_fixture", "text_type": "discharge_instruction",
        "source_text": "Fixture follow-up fields: date=[DATE]; time=[TIME]; location=[LOCATION].",
        "simple_english": "The fixture lists follow-up date [DATE], time [TIME], and location [LOCATION].",
        "bengali": "পরীক্ষামূলক নথিতে ফলো-আপের তারিখ [DATE], সময় [TIME], এবং স্থান [LOCATION] উল্লেখ আছে।",
    },
    {
        "key": "wound_care_fixture", "text_type": "postoperative_instruction",
        "source_text": "Fixture wound-care fields: site=[WOUND_SITE]; instruction=[WOUND_CARE_TEXT].",
        "simple_english": "The fixture lists wound site [WOUND_SITE] and care instruction [WOUND_CARE_TEXT].",
        "bengali": "পরীক্ষামূলক নথিতে ক্ষতস্থানের জায়গা [WOUND_SITE] এবং যত্নের নির্দেশ [WOUND_CARE_TEXT] উল্লেখ আছে।",
    },
    {
        "key": "activity_restriction_fixture", "text_type": "postoperative_instruction",
        "source_text": "Fixture activity fields: activity=[ACTIVITY]; restriction=[RESTRICTION]; endpoint=[ENDPOINT].",
        "simple_english": "The fixture lists activity [ACTIVITY], restriction [RESTRICTION], and endpoint [ENDPOINT].",
        "bengali": "পরীক্ষামূলক নথিতে কাজ [ACTIVITY], সীমাবদ্ধতা [RESTRICTION], এবং শেষ হওয়ার শর্ত [ENDPOINT] উল্লেখ আছে।",
    },
    {
        "key": "diet_fields_fixture", "text_type": "discharge_instruction",
        "source_text": "Fixture meal fields: instruction=[MEAL_INSTRUCTION]; timing=[MEAL_TIMING].",
        "simple_english": "The fixture lists meal instruction [MEAL_INSTRUCTION] and timing [MEAL_TIMING].",
        "bengali": "পরীক্ষামূলক নথিতে খাবারের নির্দেশ [MEAL_INSTRUCTION] এবং সময় [MEAL_TIMING] উল্লেখ আছে।",
    },
    {
        "key": "terminology_fixture", "text_type": "discharge_summary",
        "source_text": "Fixture terminology fields: term=[MEDICAL_TERM]; source-defined meaning=[SOURCE_DEFINED_MEANING].",
        "simple_english": "The fixture pairs term [MEDICAL_TERM] with the meaning defined by its source: [SOURCE_DEFINED_MEANING].",
        "bengali": "পরীক্ষামূলক নথিতে [MEDICAL_TERM] শব্দটির উৎসে দেওয়া অর্থ [SOURCE_DEFINED_MEANING] উল্লেখ আছে।",
    },
]


def make_facts(source_text: str) -> list[dict[str, Any]]:
    facts = []
    for index, match in enumerate(PLACEHOLDER.finditer(source_text), start=1):
        slot = match.group(0)[1:-1]
        facts.append({
            "fact_id": f"slot-{index:02d}",
            "category": CATEGORY_BY_SLOT[slot],
            "source_span": {"start": match.start(), "end": match.end(), "text": match.group(0)},
            "canonical_value": None,
            "required_in_outputs": ["simple_english", "bengali"],
        })
    return facts


def build_records() -> list[dict[str, Any]]:
    records = []
    source = {
        "source_id": SOURCE_ID,
        "title": "ClinicalNote AI Milestone 7 placeholder-only development fixtures",
        "publisher": "ClinicalNote AI project",
        "url": None,
        "access_date": None,
        "section_or_page": None,
        "version_or_date": "template-set-v1",
        "license_or_terms": "Authored at user request as placeholder-only software fixtures; no clinical authority, training permission, or redistribution licence asserted.",
        "license_url": None,
        "reuse_status": "unknown",
        "source_type": "project_authored_synthetic",
    }
    for template in TEMPLATES:
        records.append({
            "schema_version": "1.0.0",
            "example_id": f"taskb-m7-{template['key']}",
            "task": "medical_text_simplification",
            "text_type": template["text_type"],
            "source_text": template["source_text"],
            "simple_english": template["simple_english"],
            "bengali": template["bengali"],
            "critical_clinical_facts": make_facts(template["source_text"]),
            "fact_inventory_status": "pending_human_validation",
            "source": [source.copy()],
            "generation_metadata": {
                "method": "human_curated", "model_id": None, "model_revision": None,
                "prompt_version": None, "generated_at": None, "seed_ids": [],
            },
            "issue_flags": ["source_rights_unresolved", "other"],
            "clinical_validation_status": "pending_human_validation",
            "english_validation_status": "pending_human_validation",
            "bengali_validation_status": "pending_human_validation",
            "review": {
                "clinical_reviewer_role": None, "english_reviewer_role": None,
                "bengali_reviewer_role": None, "reviewed_at": None,
                "notes": ["Placeholder-only development fixture; not patient advice or clinically validated."],
            },
            "duplicate_group_id": None,
        })
    return records


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error(f"Refusing to overwrite existing output: {args.output}")
    rows = build_records()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"Wrote {len(rows)} placeholder-only development fixtures. All review and source-reuse statuses remain pending/unknown.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
