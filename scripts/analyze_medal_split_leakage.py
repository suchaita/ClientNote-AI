"""Read-only exact duplicate and cross-split leakage analysis for MeDAL CSVs."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

SPLITS = {"train": "train.csv", "validation": "valid.csv", "test": "test.csv"}
PANDAS_MISSING = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan",
                  "1.#IND", "1.#QNAN", "N/A", "NA", "NULL", "NaN", "None", "n/a", "nan", "null", "<NA>"}


def _header(path: Path, header: list[str] | None) -> tuple[int, int]:
    if header is None:
        raise ValueError(f"{path}: missing CSV header")
    if len(header) != len(set(header)) or not {"ABSTRACT_ID", "TEXT"}.issubset(header):
        raise ValueError(f"{path}: expected unique, case-sensitive columns including ABSTRACT_ID and TEXT; got {header!r}")
    return header.index("ABSTRACT_ID"), header.index("TEXT")


def _id_value(value: str) -> Any:
    # Cell 6 shows integer ABSTRACT_ID values; retain Python numeric equality.
    if value in PANDAS_MISSING:
        return None
    try:
        number = Decimal(value)
        if number.is_finite() and number == number.to_integral_value():
            return int(number)
        if number.is_finite():
            return float(number)
    except (InvalidOperation, ValueError, OverflowError):
        pass
    return value


def _text_value(value: str) -> str | None:
    return None if value in PANDAS_MISSING else value


def analyze(input_dir: Path, report: Path) -> dict[str, Any]:
    """Read source CSVs and compare loaded values with Python set equality."""
    if report.exists():
        raise FileExistsError(f"Report exists; refusing to overwrite: {report}")
    missing = [str(input_dir / name) for name in SPLITS.values() if not (input_dir / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing required input CSVs: " + ", ".join(missing))
    counts: dict[str, dict[str, int]] = {}
    ids: dict[str, set[Any]] = {}
    texts: dict[str, set[str | None]] = {}
    pairs: dict[str, set[tuple[Any, str | None]]] = {}
    for split, filename in SPLITS.items():
        path = input_dir / filename
        id_values: set[Any] = set()
        text_values: set[str | None] = set()
        record_values: set[tuple[Any, str | None]] = set()
        records = 0
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader, None)
            id_index, text_index = _header(path, header)
            assert header is not None
            for row_number, row in enumerate(reader, start=2):
                # Match pandas CSV defaults: skip blank lines and pad absent trailing fields.
                if not row:
                    continue
                if len(row) > len(header):
                    raise ValueError(f"{path} row {row_number}: extra fields beyond the CSV header")
                row.extend([""] * (len(header) - len(row)))
                record_id, text = _id_value(row[id_index]), _text_value(row[text_index])
                id_values.add(record_id)
                text_values.add(text)
                record_values.add((record_id, text))
                records += 1
        ids[split], texts[split], pairs[split] = id_values, text_values, record_values
        counts[split] = {"records": records, "unique_ids": len(id_values),
                         "duplicate_id_rows": records-len(id_values),
                         "unique_texts": len(text_values), "duplicate_text_rows": records-len(text_values),
                         "unique_records_id_text": len(record_values)}
    overlaps: dict[str, dict[str, int]] = {}
    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        overlaps[f"{left}-{right}"] = {"unique_id_overlap": len(ids[left] & ids[right]),
                                      "exact_text_overlap": len(texts[left] & texts[right])}
    result = {"input_dir": str(input_dir), "split_counts": counts, "pairwise_overlaps": overlaps,
              "read_only": True, "comparison": "Python set equality on Colab-loaded ID and TEXT values; no text normalization"}
    lines = ["# MeDAL split leakage analysis", "", "Read-only structural analysis. Source rows are not modified.",
             "IDs use the integer comparison type shown by the original notebook; TEXT uses exact, case-sensitive Unicode values without normalization. The CSV loader uses pandas default missing markers; these are treated as the same missing value. Near-duplicate and semantic leakage are not assessed.", "",
             "## Split counts", "", "| Split | Records | Unique IDs | Duplicate ID rows | Unique TEXT | Duplicate TEXT rows | Unique (ID,TEXT) records |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for split, stat in counts.items():
        lines.append(f"| {split} | {stat['records']} | {stat['unique_ids']} | {stat['duplicate_id_rows']} | {stat['unique_texts']} | {stat['duplicate_text_rows']} | {stat['unique_records_id_text']} |")
    lines += ["", "## Pairwise split overlaps", "", "| Pair | Shared unique IDs | Shared exact TEXT values |", "|---|---:|---:|"]
    for pair, stat in overlaps.items():
        lines.append(f"| {pair} | {stat['unique_id_overlap']} | {stat['exact_text_overlap']} |")
    lines += ["", "## Interpretation", "", "These counts describe exact-value matches only. They do not prove absence of near-duplicate, paraphrase, or semantic leakage, and do not establish clinical correctness, licensing, or training eligibility.", ""]
    report.parent.mkdir(parents=True, exist_ok=True)
    with report.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(lines))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True, help="Directory containing train.csv, valid.csv, and test.csv")
    parser.add_argument("--report", type=Path, required=True, help="New Markdown report path; existing reports are protected")
    args = parser.parse_args(argv)
    try:
        result = analyze(args.input_dir, args.report)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(f"Analyzed {sum(x['records'] for x in result['split_counts'].values()):,} records. Report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

