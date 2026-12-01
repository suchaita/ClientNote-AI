"""Fetch a bounded, reproducible MeDAL pilot from official split CSVs.

The script reads only a prefix of each uncompressed split and closes the
connection after the requested row count. It never calls the legacy HF dataset
builder or downloads either multi-gigabyte ZIP archive. This sample is for
research inspection only while MeDAL reuse terms remain unresolved.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

URLS = {
    "train": "https://zenodo.org/records/4482922/files/train.csv",
    "validation": "https://zenodo.org/records/4482922/files/valid.csv",
    "test": "https://zenodo.org/records/4482922/files/test.csv",
}
EXPECTED_COLUMNS = ["abstract_id", "text", "location", "label"]


def fetch_prefix(split: str, limit: int, timeout: int = 45) -> list[dict[str, Any]]:
    request = urllib.request.Request(URLS[split], headers={"User-Agent": "ClinicalNoteAI-bounded-sampler/1.0"})
    rows: list[dict[str, Any]] = []
    with urllib.request.urlopen(request, timeout=timeout) as response:
        # The server may ignore Range; reading is still bounded because we stop
        # after `limit` parsed CSV records and immediately close the response.
        text_stream = io.TextIOWrapper(response, encoding="utf-8", newline="")
        reader = csv.reader(text_stream)
        header = next(reader, None)
        if header != EXPECTED_COLUMNS:
            raise ValueError(f"Unexpected {split} CSV header: {header!r}")
        for row_num, row in enumerate(reader, start=2):
            if len(row) != 4:
                raise ValueError(f"{split} row {row_num}: expected 4 columns, got {len(row)}")
            abstract_id, source_text, location_raw, label_raw = row
            if not abstract_id.strip() or not source_text.strip() or not location_raw.strip() or not label_raw.strip():
                raise ValueError(f"{split} row {row_num}: missing required value")
            try:
                locations = [int(value) for value in location_raw.split("|")]
            except ValueError as exc:
                raise ValueError(f"{split} row {row_num}: invalid location {location_raw!r}") from exc
            labels = label_raw.split("|")
            if not labels or any(not label.strip() for label in labels):
                raise ValueError(f"{split} row {row_num}: invalid label")
            rows.append({
                "abstract_id": int(abstract_id), "text": source_text,
                "location": locations, "label": labels, "original_split": split,
                "source_row_number": row_num,
            })
            if len(rows) >= limit:
                break
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("datasets/research/medal/medal_pilot_v1.jsonl"))
    parser.add_argument("--train", type=int, default=2000)
    parser.add_argument("--validation", type=int, default=500)
    parser.add_argument("--test", type=int, default=500)
    parser.add_argument("--manifest", type=Path, default=None)
    args = parser.parse_args()
    if min(args.train, args.validation, args.test) <= 0:
        parser.error("All split counts must be positive")
    if args.output.exists():
        parser.error(f"Refusing to overwrite existing file: {args.output}")
    manifest_path = args.manifest or args.output.with_suffix(".manifest.json")
    if manifest_path.exists():
        parser.error(f"Refusing to overwrite existing manifest: {manifest_path}")

    split_rows = {
        "train": fetch_prefix("train", args.train),
        "validation": fetch_prefix("validation", args.validation),
        "test": fetch_prefix("test", args.test),
    }
    all_rows = [row for split in ("train", "validation", "test") for row in split_rows[split]]
    fingerprints: set[tuple[int, str]] = set()
    for row in all_rows:
        key = (row["abstract_id"], row["text"])
        if key in fingerprints:
            raise ValueError(f"Duplicate source record within/across source splits: abstract_id={row['abstract_id']}")
        fingerprints.add(key)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        for row in all_rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    digest = hashlib.sha256(args.output.read_bytes()).hexdigest()
    manifest = {
        "dataset": "MeDAL", "dataset_version": "Zenodo record 4482922, v4",
        "source_url": "https://zenodo.org/records/4482922",
        "source_files": URLS, "access_date": date.today().isoformat(),
        "sampling_method": "deterministic bounded prefix from each source-defined split; no cross-split reassignment",
        "requested_counts": {"train": args.train, "validation": args.validation, "test": args.test},
        "actual_counts": {split: len(rows) for split, rows in split_rows.items()},
        "fields_preserved": EXPECTED_COLUMNS + ["original_split", "source_row_number"],
        "duplicates": 0, "missing_values": 0,
        "reuse_status": "unknown", "training_eligibility": "blocked_pending_rights_review",
        "attribution": "Courtesy of the U.S. National Library of Medicine",
        "license_note": "MeDAL dataset card lists license unknown; underlying PubMed abstracts may be copyrighted.",
        "sample_sha256": digest,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "manifest": str(manifest_path), "records": len(all_rows), "splits": manifest["actual_counts"], "sha256": digest, "reuse_status": "unknown; research-only"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
