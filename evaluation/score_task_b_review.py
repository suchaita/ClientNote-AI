"""Summarize English readability and human fact-review annotations for Task B."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from typing import Any

IMPORTANT = {"medication_name", "dose", "unit", "quantity", "frequency", "duration", "route",
             "timing", "meal_instruction", "negation", "restriction", "warning_sign",
             "emergency_action", "follow_up"}
JUDGMENTS = {"preserved", "omitted", "changed", "contradicted", "unassessable"}


def _syllables(word: str) -> int:
    word = re.sub(r"[^a-z]", "", word.casefold())
    if not word: return 0
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and count > 1: count -= 1
    return max(1, count)


def flesch_kincaid_grade(text: str) -> float | None:
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"\b[\w'-]+\b", text)
    if not sentences or not words: return None
    syllables = sum(_syllables(w) for w in words)
    return round(0.39 * (len(words) / len(sentences)) + 11.8 * (syllables / len(words)) - 15.59, 3)


def read_predictions(path: Path) -> list[dict[str, Any]]:
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        row = json.loads(line)
        if not isinstance(row, dict): raise ValueError(f"{path}:{n}: expected a JSON object")
        rows.append(row)
    return rows


def score(prediction_path: Path, fact_review_path: Path) -> dict[str, Any]:
    predictions = read_predictions(prediction_path)
    if not predictions: raise ValueError("No predictions provided")
    groups: dict[str, list[float]] = defaultdict(list)
    systems_seen: set[str] = set()
    for row in predictions:
        systems_seen.add(str(row.get("system_id", "unknown")))
        parsed = row.get("parsed_output") or {}
        english = parsed.get("simple_english") if isinstance(parsed, dict) else None
        if english:
            grade = flesch_kincaid_grade(english)
            if grade is not None: groups[str(row.get("system_id", "unknown"))].append(grade)
    judgments: dict[str, Counter[str]] = defaultdict(Counter)
    with fact_review_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"example_id", "system_id", "language", "fact_id", "category", "judgment"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Fact review CSV must contain columns {sorted(required)}")
        for line, row in enumerate(reader, 2):
            if row["judgment"] not in JUDGMENTS: raise ValueError(f"{fact_review_path}:{line}: invalid judgment")
            if row["language"] not in {"simple_english", "bengali"}: raise ValueError(f"{fact_review_path}:{line}: invalid language")
            key = f"{row['system_id']}|{row['language']}"
            judgments[key][row["judgment"]] += 1
            judgments[key]["important_total"] += int(row["category"] in IMPORTANT)
            judgments[key]["important_omitted"] += int(row["category"] in IMPORTANT and row["judgment"] == "omitted")
    systems = systems_seen | set(groups) | {key.split("|", 1)[0] for key in judgments}
    report = {}
    for system in sorted(systems):
        english_reviews = judgments.get(f"{system}|simple_english", Counter())
        bengali_reviews = judgments.get(f"{system}|bengali", Counter())
        lang = {}
        for name, counts in (("simple_english", english_reviews), ("bengali", bengali_reviews)):
            assessed = sum(counts[k] for k in ("preserved", "omitted", "changed", "contradicted"))
            important_assessed = counts["important_total"] - counts["unassessable"]
            lang[name] = {"human_fact_consistency_percent": 100*counts["preserved"]/assessed if assessed else None,
                          "preserved": counts["preserved"], "omitted": counts["omitted"],
                          "changed": counts["changed"], "contradicted": counts["contradicted"],
                          "unassessable": counts["unassessable"], "assessed_fact_denominator": assessed,
                          "important_instruction_omission_rate": counts["important_omitted"]/important_assessed if important_assessed else None,
                          "important_fact_denominator": important_assessed}
        grades = groups.get(system, [])
        report[system] = {"english_readability_flesch_kincaid_grade_proxy": {
                              "n": len(grades), "mean": sum(grades)/len(grades) if grades else None,
                              "median": median(grades) if grades else None,
                              "interpretation_limit": "Heuristic English-only proxy, not a validated clinical readability result."},
                          "human_review": lang}
    return {"systems": report,
            "limitations": ["No quality result is evidence of clinical safety.",
                            "Fact metrics are only as reliable as completed clinician/language judgments and the source fact inventory.",
                            "Flesch-Kincaid is reported for English only; no Bengali readability method is assumed.",
                            "Unassessable fact judgments are excluded from assessed denominators and reported separately."]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--fact-review", type=Path, required=True, help="Clinician/language-reviewed fact-level CSV")
    parser.add_argument("--output", type=Path, required=True, help="New JSON report path; existing files protected")
    args = parser.parse_args(argv)
    try:
        result = score(args.predictions, args.fact_review)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8", newline="\n") as f: json.dump(result, f, ensure_ascii=False, indent=2); f.write("\n")
        print(f"Scored reviewed data: {args.output}")
    except (OSError, ValueError, csv.Error, json.JSONDecodeError) as exc: parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__": raise SystemExit(main())
