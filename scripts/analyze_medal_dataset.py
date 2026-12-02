"""Read-only schema-aware analysis of a cleaned MeDAL split directory."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

SPLITS = {"train": "train.csv", "validation": "validation.csv", "test": "test.csv"}


def _resolve_split_path(dataset_dir: Path, split: str) -> Path:
    primary = dataset_dir / SPLITS[split]
    if primary.is_file() or split != "validation":
        return primary
    fallback = dataset_dir / "valid.csv"
    return fallback if fallback.is_file() else primary


def _norm(name: str) -> str:
    return "".join(ch for ch in name.casefold() if ch.isalnum())


def _column(header: list[str], candidates: tuple[str, ...], purpose: str, required: bool = True) -> str | None:
    by_norm: dict[str, str] = {}
    for name in header:
        key = _norm(name)
        if key in by_norm:
            raise ValueError(f"Ambiguous {purpose} columns after case/format normalization: {by_norm[key]!r}, {name!r}")
        by_norm[key] = name
    for item in candidates:
        if _norm(item) in by_norm:
            return by_norm[_norm(item)]
    if required:
        raise ValueError(f"Cannot identify {purpose} column from schema {header!r}; pass an explicit column option")
    return None


def _load(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path}: missing or duplicate CSV columns")
        rows = []
        for line, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}:{line}: extra fields beyond header")
            rows.append({k: (v if v is not None else "") for k, v in row.items()})
    return list(reader.fieldnames), rows


def _infer_dtype(values: list[str]) -> str:
    present = [value.strip() for value in values if value.strip()]
    if not present: return "empty"
    if all(re.fullmatch(r"[+-]?\d+", value) for value in present): return "integer-like"
    try:
        for value in present: Decimal(value)
        return "numeric"
    except InvalidOperation:
        return "string"


def analyze(dataset_dir: Path, *, label_column: str | None = None,
            id_column: str | None = None, text_column: str | None = None,
            rare_threshold: int = 5) -> dict[str, Any]:
    """Inspect all splits without changing data; infer standard MeDAL columns."""
    loaded = {split: _load(_resolve_split_path(dataset_dir, split)) for split in SPLITS}
    header = loaded["train"][0]
    if any(cols != header for cols, _ in loaded.values()):
        raise ValueError("CSV columns/order differ between splits")
    label = label_column or _column(header, ("LABEL", "label", "target", "concept"), "label")
    record_id = id_column or _column(header, ("ABSTRACT_ID", "id", "record_id"), "record ID", False)
    text = text_column or _column(header, ("TEXT", "text", "abstract", "input"), "text", False)
    if label not in header or (record_id and record_id not in header) or (text and text not in header):
        raise ValueError("Specified column is absent from the CSV header")
    split_rows = {split: rows for split, (_, rows) in loaded.items()}
    label_counts = {s: Counter(r[label] for r in rows if r[label].strip()) for s, rows in split_rows.items()}
    train_labels = set(label_counts["train"])
    all_labels = set().union(*(set(c) for c in label_counts.values()))
    coverage_labels = set(label_counts["test"]) & train_labels
    test_total = len(split_rows["test"])
    covered_records = sum(n for name, n in label_counts["test"].items() if name in train_labels)
    splits: dict[str, Any] = {}
    for s, (cols, rows) in loaded.items():
        missing = {col: sum(not r[col].strip() for r in rows) for col in cols}
        dtypes = {col: _infer_dtype([r[col] for r in rows]) for col in cols}
        ids = [r[record_id] for r in rows if record_id and r[record_id].strip()]
        texts = [r[text] for r in rows if text and r[text].strip()]
        splits[s] = {
            "records": len(rows), "columns": cols,
            "dtypes": dtypes, "missing_values": missing,
            "duplicate_id_rows": len(ids) - len(set(ids)) if record_id else None,
            "duplicate_text_rows": len(texts) - len(set(texts)) if text else None,
            "label_distribution": dict(label_counts[s].most_common()),
        }
    absent_by_split = {s: sorted(set(label_counts[s]) - train_labels) for s in ("validation", "test")}
    unseen = sorted(set(absent_by_split["validation"]) | set(absent_by_split["test"]))
    rare = sorted(name for name, n in Counter({k: sum(c[k] for c in label_counts.values()) for k in all_labels}).items() if n <= rare_threshold)
    total_counts = Counter()
    for counts in label_counts.values():
        total_counts.update(counts)
    result = {
        "dataset_dir": str(dataset_dir), "read_only": True,
        "columns": {"label": label, "id": record_id, "text": text},
        "splits": splits, "most_frequent_labels": total_counts.most_common(20),
        "rare_labels": [{"label": k, "count": total_counts[k]} for k in rare],
        "labels_by_split": {s: dict(c.most_common()) for s, c in label_counts.items()},
        "validation_test_labels_absent_from_training": unseen,
        "labels_absent_from_training_by_split": absent_by_split,
        "rare_label_fraction": len(rare) / len(all_labels) if all_labels else None,
        "test_coverage": {"distinct_labels_in_test": len(label_counts["test"]),
                          "distinct_test_labels_seen_in_train": len(coverage_labels),
                          "distinct_label_coverage": len(coverage_labels) / len(label_counts["test"]) if label_counts["test"] else None,
                          "test_records_with_train_label": covered_records,
                          "record_coverage": covered_records / test_total if test_total else None},
        "limitations": ["CSV fields are reported as strings; semantic types are not inferred.",
                        "Exact duplicate counts use raw non-empty ID/TEXT values; no normalization or near-duplicate detection.",
                        "Label coverage measures presence in training, not whether examples are learnable or clinically correct.",
                        "Rare-label threshold is configurable and is a descriptive flag, not a data exclusion rule."],
    }
    concerns = []
    if absent_by_split["validation"]: concerns.append(f"{len(absent_by_split['validation'])} validation labels do not occur in training")
    if absent_by_split["test"]: concerns.append(f"{len(absent_by_split['test'])} test labels do not occur in training")
    if result["rare_label_fraction"] is not None and result["rare_label_fraction"] > 0.5:
        concerns.append(f"{len(rare)} of {len(all_labels)} distinct labels have at most {rare_threshold} records (long-tail label distribution)")
    for s, data in splits.items():
        if any(data["missing_values"].values()): concerns.append(f"{s} has missing values")
        if data["duplicate_id_rows"]: concerns.append(f"{s} has duplicate IDs")
        if data["duplicate_text_rows"]: concerns.append(f"{s} has duplicate TEXT values")
    result["data_quality_concerns"] = concerns or ["No missing values or exact within-split duplicate IDs/TEXT were detected by these checks."]
    return result


def render(result: dict[str, Any]) -> str:
    cols = result["columns"]
    lines = ["# MeDAL cleaned pilot analysis", "", f"Dataset: `{result['dataset_dir']}`", "",
             "Read-only descriptive analysis. No data were changed. CSV values are treated as strings.", "",
             f"Detected columns: label `{cols['label']}`, ID `{cols['id']}`, text `{cols['text']}`.", "",
             "## Splits", "", "| Split | Records | Columns | Missing values | Duplicate IDs | Duplicate TEXT |", "|---|---:|---:|---:|---:|---:|"]
    for s, x in result["splits"].items():
        missing = sum(x["missing_values"].values())
        lines.append(f"| {s} | {x['records']} | {', '.join(x['columns'])} | {missing} | {x['duplicate_id_rows']} | {x['duplicate_text_rows']} |")
    lines += ["", "## Schema and label distribution", "", "Column types are inferred from values; they are not clinical semantic types.", "",
              "| Column | Inferred type | Missing in train |", "|---|---|---:|"]
    lines += [f"| {col} | {kind} | {result['splits']['train']['missing_values'][col]} |"
              for col, kind in result["splits"]["train"]["dtypes"].items()]
    lines += ["",
              f"Most frequent labels (top 20): `{json.dumps(result['most_frequent_labels'], ensure_ascii=False)}`.", "",
              f"Rare labels (count ≤ configured threshold): `{json.dumps(result['rare_labels'], ensure_ascii=False)}`.", "",
              "### Label counts by split", ""]
    for s, dist in result["labels_by_split"].items():
        lines += [f"#### {s}", "", "| Label | Count |", "|---|---:|"]
        lines += [f"| {k} | {v} |" for k, v in dist.items()]
        lines.append("")
    lines += ["## Training label coverage", "", f"Labels in validation/test but absent from training: `{json.dumps(result['labels_absent_from_training_by_split'], ensure_ascii=False)}`.", "",
              f"Test-set coverage: `{json.dumps(result['test_coverage'], ensure_ascii=False)}`.", "",
              "## Data quality concerns", ""]
    lines += [f"- {x}" for x in result["data_quality_concerns"]]
    lines += ["", "## Limitations", ""] + [f"- {x}" for x in result["limitations"]] + [""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True, help="Directory containing train.csv, validation.csv, test.csv")
    parser.add_argument("--report", type=Path, help="Optional new Markdown report path (existing files protected)")
    parser.add_argument("--label-column")
    parser.add_argument("--id-column")
    parser.add_argument("--text-column")
    parser.add_argument("--rare-threshold", type=int, default=5)
    args = parser.parse_args(argv)
    if args.rare_threshold < 1: parser.error("--rare-threshold must be positive")
    try:
        result = analyze(args.data_dir, label_column=args.label_column, id_column=args.id_column,
                         text_column=args.text_column, rare_threshold=args.rare_threshold)
        report = render(result)
        if args.report:
            with args.report.open("x", encoding="utf-8", newline="\n") as stream: stream.write(report)
            print(f"Report: {args.report}")
        else: print(report)
    except (OSError, ValueError, csv.Error) as exc: parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
