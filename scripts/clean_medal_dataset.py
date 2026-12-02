"""Deduplicate source-defined MeDAL CSV splits using train/validation/test priority."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import sqlite3
import tempfile
import contextlib
from decimal import Decimal, InvalidOperation
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

SPLITS = {"train": "train.csv", "validation": "valid.csv", "test": "test.csv"}
REQUIRED_OUTPUTS = ("train.csv", "valid.csv", "test.csv", "manifest.json", "audit.md")
LOG = logging.getLogger("clean_medal_dataset")
# pandas.read_csv defaults used by the notebook's datasets CSV loader.
PANDAS_MISSING = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan",
                  "1.#IND", "1.#QNAN", "N/A", "NA", "NULL", "NaN", "None", "n/a", "nan", "null", "<NA>"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _id_key(value: str) -> bytes:
    # Cell 6 loads ABSTRACT_ID as an integer through datasets.load_dataset("csv").
    # Keep the original CSV field in output, but compare using the loaded integer value.
    if value in PANDAS_MISSING:
        return b"\x00"  # Missing values compare as None in the loaded Dataset.
    try:
        number = Decimal(value)
        if number.is_finite() and number == number.to_integral_value():
            return b"\x01" + str(int(number)).encode("ascii")
        if number.is_finite():
            return b"\x03" + float(number).hex().encode("ascii")
    except (InvalidOperation, ValueError, OverflowError):
        pass
    return b"\x02" + value.encode("utf-8")


def _text_key(value: str) -> bytes:
    # Mirror pandas CSV missing markers; all non-missing text remains exact and case-sensitive.
    return b"\x00" if value in PANDAS_MISSING else b"\x01" + value.encode("utf-8")


def _check_header(path: Path, header: list[str] | None) -> list[str]:
    if header is None:
        raise ValueError(f"{path}: missing CSV header")
    if len(header) != len(set(header)) or not {"ABSTRACT_ID", "TEXT"}.issubset(header):
        raise ValueError(f"{path}: expected unique, case-sensitive columns including ABSTRACT_ID and TEXT; got {header!r}")
    return header


def clean_dataset(input_dir: Path, output_dir: Path, *, create_zip: bool = False,
                  overwrite: bool = False) -> dict[str, Any]:
    """Keep first records by exact ID and TEXT, in train then validation then test order.

    CSV field values and all source columns are preserved. A temporary SQLite index
    bounds memory use while retaining exact string comparisons.
    """
    if output_dir.exists() and not overwrite:
        raise FileExistsError(f"Output directory already exists; refusing to overwrite: {output_dir} (use --overwrite)")
    if output_dir.exists() and not output_dir.is_dir():
        raise NotADirectoryError(output_dir)
    allowed = set(REQUIRED_OUTPUTS) | {"cleaned_medal.zip"} | {f"{name}.tmp" for name in REQUIRED_OUTPUTS}
    if output_dir.exists() and any(output_dir.iterdir()) and overwrite:
        unrelated = [p.name for p in output_dir.iterdir() if p.name not in allowed]
        if unrelated:
            raise FileExistsError(f"Output directory contains unrelated files; refusing to overwrite: {unrelated}")
    missing = [str(input_dir / filename) for filename in SPLITS.values()
               if not (input_dir / filename).is_file()]
    if missing:
        raise FileNotFoundError("Missing required input CSVs: " + ", ".join(missing))
    output_dir.mkdir(parents=True, exist_ok=True)
    input_hashes = {split: sha256(input_dir / filename) for split, filename in SPLITS.items()}
    audits: dict[str, dict[str, Any]] = {}
    output_hashes: dict[str, dict[str, str]] = {}
    temps: list[Path] = []
    db_file = tempfile.NamedTemporaryFile(prefix="medal_seen_", suffix=".sqlite", dir=output_dir, delete=False)
    db_file.close()
    db_path = Path(db_file.name)
    try:
        with contextlib.closing(sqlite3.connect(db_path)) as db:
            db.execute("PRAGMA journal_mode=OFF")
            db.execute("PRAGMA synchronous=OFF")
            db.execute("PRAGMA temp_store=FILE")
            db.execute("PRAGMA cache_size=-32768")
            db.execute("CREATE TABLE seen_ids (value BLOB PRIMARY KEY, first_split TEXT NOT NULL) WITHOUT ROWID")
            db.execute("CREATE TABLE seen_texts (value BLOB PRIMARY KEY, first_split TEXT NOT NULL) WITHOUT ROWID")
            for split, filename in SPLITS.items():
                source = input_dir / filename
                target = output_dir / filename
                temp = output_dir / f"{filename}.tmp"
                if temp.exists():
                    if not overwrite:
                        raise FileExistsError(f"Temporary output exists; refusing to overwrite: {temp}")
                    temp.unlink()
                temps.append(temp)
                reasons: Counter[str] = Counter()
                original = retained = removed = 0
                with source.open("r", encoding="utf-8-sig", newline="") as src, \
                     temp.open("w", encoding="utf-8", newline="") as dst:
                    reader = csv.reader(src, strict=True)
                    writer = csv.writer(dst, lineterminator="\n")
                    header = _check_header(source, next(reader, None))
                    id_index = header.index("ABSTRACT_ID")
                    text_index = header.index("TEXT")
                    writer.writerow(header)
                    for row_number, row in enumerate(reader, start=2):
                        # Match pandas CSV import defaults: blank physical lines are skipped;
                        # omitted trailing fields become missing values in the loaded record.
                        if not row:
                            continue
                        if len(row) > len(header):
                            raise ValueError(f"{source} row {row_number}: expected at most {len(header)} columns, got {len(row)}")
                        row.extend([""] * (len(header) - len(row)))
                        original += 1
                        record_id, text = row[id_index], row[text_index]
                        id_key, text_key = _id_key(record_id), _text_key(text)
                        id_match = db.execute("SELECT first_split FROM seen_ids WHERE value=?", (id_key,)).fetchone()
                        text_match = db.execute("SELECT first_split FROM seen_texts WHERE value=?", (text_key,)).fetchone()
                        row_reasons = []
                        if id_match:
                            row_reasons.append("duplicate_id_within_split" if id_match[0] == split else "duplicate_id_previous_split")
                        if text_match:
                            row_reasons.append("duplicate_text_within_split" if text_match[0] == split else "duplicate_text_previous_split")
                        if row_reasons:
                            removed += 1
                            reasons.update(row_reasons)
                            continue
                        db.execute("INSERT INTO seen_ids VALUES (?, ?)", (id_key, split))
                        db.execute("INSERT INTO seen_texts VALUES (?, ?)", (text_key, split))
                        writer.writerow(row)
                        retained += 1
                db.commit()
                audits[split] = {"original_records": original, "retained_records": retained,
                                 "removed_records": removed, "removal_reason_record_hits": dict(sorted(reasons.items()))}
                LOG.info("%s: %d source, %d retained, %d removed", split, original, retained, removed)
            for filename in SPLITS.values():
                temp = output_dir / f"{filename}.tmp"
                target = output_dir / filename
                temp.replace(target)
                output_hashes[target.name] = {"sha256": sha256(target)}
        manifest = {"dataset": "MeDAL", "input_format": "CSV", "output_format": "CSV",
                    "split_priority": ["train", "validation", "test"],
                    "duplicate_keys": ["ABSTRACT_ID as loaded integer; blank as missing", "TEXT exact case-sensitive Unicode value; pandas CSV missing markers as missing"],
                    "cleaning_method": "one-pass first occurrence; duplicate ID OR duplicate exact TEXT is removed; records are accepted only if neither key has appeared in a higher-priority split or earlier in this split",
                    "preservation": "all source columns and raw CSV field values retained; comparison keys match Colab-loaded values; source row order retained",
                    "input_files": dict(SPLITS), "input_sha256": input_hashes, "outputs": output_hashes,
                    "splits": audits,
                    "total_original_records": sum(v["original_records"] for v in audits.values()),
                    "total_retained_records": sum(v["retained_records"] for v in audits.values()),
                    "total_removed_records": sum(v["removed_records"] for v in audits.values()),
                    "clinical_review": "not assessed", "licensing_approval": "not established",
                    "near_duplicate_or_semantic_leakage": "not assessed"}
        manifest_path = output_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lines = ["# MeDAL duplicate-removal audit", "",
                 "Exact-match data preparation only. This is not a clinical, licensing, near-duplicate, or semantic-leakage approval.",
                 "Priority: train → validation → test. First occurrence wins. A row is removed if its exact ABSTRACT_ID or exact TEXT has already been retained.", "",
                 "| Split | Original | Retained | Removed | Removal reason hits |", "|---|---:|---:|---:|---|"]
        for split, info in audits.items():
            lines.append(f"| {split} | {info['original_records']} | {info['retained_records']} | {info['removed_records']} | `{json.dumps(info['removal_reason_record_hits'], sort_keys=True)}` |")
        lines += ["", f"**Total:** {manifest['total_original_records']} original; {manifest['total_retained_records']} retained; {manifest['total_removed_records']} removed.",
                  "", "See `manifest.json` for raw and output SHA-256 hashes. Run the independent split leakage analyzer on the cleaned output before describing it as free of exact overlap.", ""]
        (output_dir / "audit.md").write_text("\n".join(lines), encoding="utf-8")
        if create_zip:
            archive_path = output_dir / "cleaned_medal.zip"
            with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for name in REQUIRED_OUTPUTS:
                    archive.write(output_dir / name, arcname=name)
        LOG.info("Wrote cleaned splits to %s", output_dir)
        return manifest
    finally:
        for temp in temps:
            if temp.exists():
                temp.unlink()
        if db_path.exists():
            db_path.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True, help="Directory containing train.csv, valid.csv, and test.csv")
    parser.add_argument("--output-dir", type=Path, required=True, help="New, separate output directory")
    parser.add_argument("--create-zip", action="store_true", help="Package cleaned CSVs and reports into cleaned_medal.zip")
    parser.add_argument("--overwrite", action="store_true", help="Replace known outputs in the output directory")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    try:
        result = clean_dataset(args.input_dir, args.output_dir, create_zip=args.create_zip, overwrite=args.overwrite)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(json.dumps({"output_dir": str(args.output_dir), "splits": result["splits"],
                      "total_retained_records": result["total_retained_records"],
                      "total_removed_records": result["total_removed_records"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
