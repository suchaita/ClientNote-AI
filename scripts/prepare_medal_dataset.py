"""Build a compact, reproducible MeDAL dataset from the recovered cleaned JSONL.

Large inputs and outputs stay under the external dataset root. Inputs are never
modified. Exact normalized-sentence overlap is assigned test > validation >
train so a source sentence cannot occur in more than one split.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sqlite3
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_ROOT = os.environ.get("CLINICALNOTE_DATA_ROOT")
SOURCE_RELATIVE = Path("ClinicalNoteAI_cleaned/pretrain_subset_2026-12-01")
SPLITS = ("test", "validation", "train")  # holdout-first decontamination order
RATIOS = {"train": 0.80, "validation": 0.10, "test": 0.10}
OUTPUT_COLUMNS = ("abstract_id", "text", "abbreviation", "label", "original_split", "source_row_number")


def norm(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def digest(value: str) -> bytes:
    return hashlib.sha256(value.encode("utf-8")).digest()


def item_hash(seed: int, split: str, text_hash: bytes, pair_key: str, record_id: str) -> bytes:
    return hashlib.sha256(f"{seed}\0{split}\0{pair_key}\0{record_id}\0".encode() + text_hash).digest()


def allocate_quotas(counts: dict[str, int], budget: int) -> dict[str, int]:
    """Give every observed pair one slot, then allocate by sqrt frequency."""
    if budget < 0:
        raise ValueError("budget must be non-negative")
    if len(counts) > budget:
        # Maximize rare-label coverage deterministically if a requested split
        # cannot hold every pair. Rare pairs win; ties are stable.
        keep = sorted(counts, key=lambda key: (counts[key], key))[:budget]
        counts = {key: counts[key] for key in keep}
    quotas = {key: min(1, count) for key, count in counts.items()}
    remaining = min(budget, sum(counts.values())) - sum(quotas.values())
    while remaining > 0:
        active = [key for key, count in counts.items() if quotas[key] < count]
        if not active:
            break
        weights = {key: math.sqrt(counts[key]) for key in active}
        total = sum(weights.values())
        proposed = {key: remaining * weights[key] / total for key in active}
        progressed = 0
        for key in active:
            add = min(counts[key] - quotas[key], int(proposed[key]))
            quotas[key] += add
            progressed += add
        remaining -= progressed
        if remaining <= 0:
            break
        ranked = sorted(active, key=lambda key: (-(proposed[key] % 1), key))
        for key in ranked:
            if remaining == 0:
                break
            if quotas[key] < counts[key]:
                quotas[key] += 1
                remaining -= 1
        if progressed == 0 and not ranked:
            break
    return quotas


def source_dir(data_root: Path) -> Path:
    candidates = (
        data_root / SOURCE_RELATIVE,
        data_root / "ClinicalNoteAI_cleaned" / "pretrain_subset_2026-12-01",
        data_root / "pretrain_subset_2026-12-01",
    )
    for candidate in candidates:
        if all((candidate / f"{split}.jsonl").is_file() for split in ("train", "validation", "test")):
            return candidate
    raise FileNotFoundError(
        "Could not find cleaned train.jsonl, validation.jsonl, and test.jsonl under "
        f"{data_root}. Expected {candidates[0]}"
    )


def open_db(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=OFF")
    db.execute("PRAGMA synchronous=OFF")
    db.execute("PRAGMA temp_store=FILE")
    db.execute("PRAGMA cache_size=-65536")
    db.execute("CREATE TABLE seen_ids (key BLOB PRIMARY KEY, split TEXT) WITHOUT ROWID")
    db.execute("CREATE TABLE seen_text (key BLOB PRIMARY KEY, split TEXT) WITHOUT ROWID")
    db.execute("CREATE TABLE annotations (text_key BLOB, abbr TEXT, label TEXT, PRIMARY KEY(text_key,abbr,label)) WITHOUT ROWID")
    db.execute("""CREATE TABLE items (
        split TEXT NOT NULL, id TEXT NOT NULL, text TEXT NOT NULL,
        text_key BLOB NOT NULL, abbreviation TEXT NOT NULL, abbr_norm TEXT NOT NULL,
        label TEXT NOT NULL, label_norm TEXT NOT NULL, pair_key TEXT NOT NULL,
        source_row_number INTEGER, rank BLOB NOT NULL,
        UNIQUE(split,text_key,pair_key)
    )""")
    return db


def extract_item(record: dict[str, Any], split: str, line: int, seed: int) -> tuple[Any, ...]:
    text = record.get("text")
    locations = record.get("location")
    labels = record.get("label")
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{split}.jsonl:{line}: empty text")
    if not isinstance(locations, list) or len(locations) != 1 or not isinstance(locations[0], int):
        raise ValueError(f"{split}.jsonl:{line}: expected exactly one integer location")
    if not isinstance(labels, list) or len(labels) != 1 or not isinstance(labels[0], str) or not labels[0].strip():
        raise ValueError(f"{split}.jsonl:{line}: expected exactly one non-empty label")
    tokens = text.split()
    loc = locations[0]
    if loc < 0 or loc >= len(tokens):
        raise ValueError(f"{split}.jsonl:{line}: location {loc} is outside {len(tokens)} tokens")
    abbreviation = tokens[loc].strip(".,;:()[]{}\"'“”‘’")
    label = labels[0].strip()
    if not abbreviation:
        raise ValueError(f"{split}.jsonl:{line}: target abbreviation is empty")
    abstract_id = str(record.get("abstract_id", "")).strip()
    if not abstract_id:
        raise ValueError(f"{split}.jsonl:{line}: missing abstract_id")
    text_norm = norm(text)
    abbr_norm, label_norm = norm(abbreviation), norm(label)
    text_key = digest(text_norm)
    pair_key = json.dumps([abbr_norm, label_norm], ensure_ascii=False, separators=(",", ":"))
    source_row = record.get("source_row_number")
    return (abstract_id, text, text_key, abbreviation, abbr_norm, label, label_norm,
            pair_key, source_row if isinstance(source_row, int) else None,
            digest(f"{seed}\0{split}\0{pair_key}\0{abstract_id}\0" + text_key.hex()))


def ingest(db: sqlite3.Connection, src: Path, seed: int) -> dict[str, Any]:
    stats: dict[str, Any] = {s: {"input": 0, "kept_before_conflicts": 0, "removed_cross_split_or_id": 0,
                                   "removed_duplicate_target": 0} for s in SPLITS}
    expected_hashes: dict[str, str] = {}
    manifest_path = src / "manifest.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected_hashes = {split: item["sha256"] for split, item in manifest.get("outputs", {}).items()
                           if split in {"train.jsonl", "validation.jsonl", "test.jsonl"}}
        expected_hashes = {Path(name).stem: value for name, value in expected_hashes.items()}
    actual_hashes: dict[str, str] = {}
    for split in SPLITS:
        path = src / f"{split}.jsonl"
        source_hash = hashlib.sha256()
        with path.open("rb") as stream:
            for line_number, raw_line in enumerate(stream, 1):
                source_hash.update(raw_line)
                if not raw_line.strip():
                    continue
                stats[split]["input"] += 1
                if stats[split]["input"] % 100_000 == 0:
                    print(f"{split}: read {stats[split]['input']:,} rows", flush=True)
                record = json.loads(raw_line.decode("utf-8-sig"))
                if not isinstance(record, dict):
                    raise ValueError(f"{path}:{line_number}: expected a JSON object")
                row = extract_item(record, split, line_number, seed)
                abstract_id, text, text_key, abbreviation, abbr_norm, label, label_norm, pair_key, source_row, rank = row
                db.execute("INSERT OR IGNORE INTO annotations VALUES (?,?,?)", (text_key, abbr_norm, label_norm))
                id_key = digest(norm(abstract_id))
                id_seen = db.execute("SELECT split FROM seen_ids WHERE key=?", (id_key,)).fetchone()
                text_seen = db.execute("SELECT split FROM seen_text WHERE key=?", (text_key,)).fetchone()
                if id_seen:
                    stats[split]["removed_cross_split_or_id" if id_seen[0] != split else "removed_duplicate_target"] += 1
                    continue
                if text_seen and text_seen[0] != split:
                    stats[split]["removed_cross_split_or_id"] += 1
                    continue
                db.execute("INSERT INTO seen_ids VALUES (?,?)", (id_key, split))
                db.execute("INSERT OR IGNORE INTO seen_text VALUES (?,?)", (text_key, split))
                cur = db.execute("""INSERT OR IGNORE INTO items
                    (split,id,text,text_key,abbreviation,abbr_norm,label,label_norm,pair_key,source_row_number,rank)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (split, abstract_id, text, text_key, abbreviation, abbr_norm, label, label_norm,
                     pair_key, source_row, rank))
                if cur.rowcount:
                    stats[split]["kept_before_conflicts"] += 1
                else:
                    stats[split]["removed_duplicate_target"] += 1
        db.commit()
        actual_hashes[split] = source_hash.hexdigest()
        expected = expected_hashes.get(split)
        if expected and expected != actual_hashes[split]:
            raise ValueError(f"{path}: SHA-256 differs from the existing cleaning manifest")
    stats["cleaned_source_sha256"] = actual_hashes
    db.execute("CREATE TABLE conflicts (text_key BLOB, abbr TEXT, PRIMARY KEY(text_key,abbr)) WITHOUT ROWID")
    db.execute("""INSERT INTO conflicts
        SELECT text_key,abbr FROM annotations GROUP BY text_key,abbr HAVING COUNT(DISTINCT label)>1""")
    db.execute("CREATE INDEX items_split_pair_rank ON items(split,pair_key,rank)")
    db.execute("CREATE INDEX items_conflict ON items(text_key,abbr_norm)")
    conflict_rows = db.execute("""SELECT COUNT(*) FROM items i JOIN conflicts c
        ON i.text_key=c.text_key AND i.abbr_norm=c.abbr""").fetchone()[0]
    stats["conflicting_sentence_abbreviation_groups"] = db.execute("SELECT COUNT(*) FROM conflicts").fetchone()[0]
    stats["conflicting_rows_excluded"] = conflict_rows
    return stats


def build(data_root: Path, output_dir: Path, *, total_rows: int = 250_000, seed: int = 42,
          overwrite: bool = False, source_path: Path | None = None) -> dict[str, Any]:
    if total_rows < 3:
        raise ValueError("total_rows must be at least 3")
    if output_dir.exists():
        if not overwrite:
            raise FileExistsError(f"Output exists; refusing to overwrite: {output_dir}")
        raise ValueError("--overwrite is intentionally unsupported; choose a new versioned output directory")
    src = source_path or source_dir(data_root)
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir()
    db_path = output_dir / ".prepare_medal.sqlite"
    try:
        db = open_db(db_path)
        ingestion = ingest(db, src, seed)
        # The default 80/10/10 budget grows only when needed to allow at least
        # one example of every observed pair in each source split.
        source_pair_counts = {
            split: db.execute("""SELECT COUNT(DISTINCT i.pair_key) FROM items i
                LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr
                WHERE i.split=? AND c.text_key IS NULL""", (split,)).fetchone()[0]
            for split in RATIOS
        }
        effective_total = max(total_rows, *(math.ceil(source_pair_counts[s] / RATIOS[s]) for s in RATIOS))
        budgets = {s: int(effective_total * RATIOS[s]) for s in RATIOS}
        # Assign rounding remainder to training.
        budgets["train"] += effective_total - sum(budgets.values())
        quota_by_split: dict[str, dict[str, int]] = {}
        count_by_split: dict[str, dict[str, int]] = {}
        for split in RATIOS:
            count_by_split[split] = {pair: count for pair, count in db.execute("""SELECT i.pair_key,COUNT(*)
                FROM items i LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr
                WHERE i.split=? AND c.text_key IS NULL GROUP BY i.pair_key""", (split,))}
            quota_by_split[split] = allocate_quotas(count_by_split[split], budgets[split])
        headers = OUTPUT_COLUMNS
        selected_counts = Counter()
        label_dist: dict[tuple[str, str], Counter[str]] = {}
        manifest_path = output_dir / "split_manifest.csv"
        with manifest_path.open("w", encoding="utf-8", newline="") as mf:
            mw = csv.writer(mf)
            mw.writerow(("abstract_id", "split", "original_split", "abbreviation", "label", "normalized_text_sha256"))
            for split in ("train", "validation", "test"):
                quotas = quota_by_split[split]
                current_pair = None
                used_for_pair = 0
                with (output_dir / f"{split}.csv").open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.writer(stream, lineterminator="\n")
                    writer.writerow(headers)
                    query = """SELECT i.id,i.text,i.abbreviation,i.label,i.split,i.source_row_number,
                        i.text_key,i.pair_key,i.abbr_norm,i.label_norm
                        FROM items i LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr
                        WHERE i.split=? AND c.text_key IS NULL ORDER BY i.pair_key,i.rank"""
                    for rec in db.execute(query, (split,)):
                        idv, text, abbr, label, original_split, source_row, text_key, pair, anorm, lnorm = rec
                        if pair != current_pair:
                            current_pair, used_for_pair = pair, 0
                        quota = quotas.get(pair, 0)
                        if used_for_pair >= quota:
                            continue
                        writer.writerow((idv, text, abbr, label, original_split, source_row))
                        mw.writerow((idv, split, original_split, abbr, label, text_key.hex()))
                        used_for_pair += 1
                        selected_counts[split] += 1
                        label_dist.setdefault((abbr, label), Counter())[split] += 1
        # Per-pair distribution based on selected rows.
        with (output_dir / "label_distribution.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("abbreviation", "expansion", "train", "validation", "test"))
            for (abbr, label), counts in sorted(label_dist.items(), key=lambda x: (norm(x[0][0]), norm(x[0][1]))):
                writer.writerow((abbr, label, counts["train"], counts["validation"], counts["test"]))
        def coverage(split: str) -> dict[str, int]:
            return {"labels": db.execute("""SELECT COUNT(DISTINCT i.label_norm) FROM items i
                LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr
                WHERE i.split=? AND c.text_key IS NULL""", (split,)).fetchone()[0],
                "abbreviation_expansion_pairs": db.execute("""SELECT COUNT(DISTINCT i.pair_key) FROM items i
                LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr
                WHERE i.split=? AND c.text_key IS NULL""", (split,)).fetchone()[0]}
        candidate_counts = {s: db.execute("""SELECT COUNT(*) FROM items i LEFT JOIN conflicts c
            ON i.text_key=c.text_key AND i.abbr_norm=c.abbr WHERE i.split=? AND c.text_key IS NULL""", (s,)).fetchone()[0]
            for s in RATIOS}
        coverage_stats = {s: coverage(s) for s in RATIOS}
        stats = {
            "dataset": "MeDAL", "created_utc": datetime.now(timezone.utc).isoformat(),
            "source_dir": str(src), "source_files": {s: str(src / f"{s}.jsonl") for s in RATIOS},
            "source_cleaning_manifest": str(src / "manifest.json"), "seed": seed,
            "sampling": "deterministic pair-aware square-root allocation; one-per-pair floor where feasible",
            "split_ratio_target": RATIOS, "requested_total_rows": total_rows,
            "effective_total_rows": effective_total, "split_budgets": budgets,
            "input_audit": ingestion, "post_decontamination_pair_counts": source_pair_counts,
            "eligible_candidate_rows": candidate_counts, "selected_rows": dict(selected_counts),
            "selected_label_coverage": coverage_stats,
            "unique_abbreviations": db.execute("""SELECT COUNT(DISTINCT i.abbr_norm) FROM items i
                LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr WHERE c.text_key IS NULL""").fetchone()[0],
            "unique_expansions": db.execute("""SELECT COUNT(DISTINCT i.label_norm) FROM items i
                LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr WHERE c.text_key IS NULL""").fetchone()[0],
            "unique_abbreviation_expansion_pairs": db.execute("""SELECT COUNT(DISTINCT i.pair_key) FROM items i
                LEFT JOIN conflicts c ON i.text_key=c.text_key AND i.abbr_norm=c.abbr WHERE c.text_key IS NULL""").fetchone()[0],
            "conflict_excluded_pairs": ingestion["conflicting_sentence_abbreviation_groups"],
            "exact_sentence_normalization": "Unicode NFC, casefold, collapse whitespace; punctuation preserved",
            "cross_split_priority": ["test", "validation", "train"],
            "rights_status": "unresolved; structural preparation only, training use still requires documented source approval",
            "clinical_review": "MeDAL labels retained from source; no independent clinical review performed",
            "files": {p.name: p.stat().st_size for p in output_dir.iterdir() if p.is_file() and not p.name.startswith(".")},
        }
        (output_dir / "dataset_statistics.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        cleaning = ["# MeDAL preparation cleaning audit", "", f"Source: `{src}`", "",
                    "Original cleaned JSONL files were read-only inputs. Cross-split sentence/ID overlaps were removed with test > validation > train priority. Text identity uses Unicode NFC, case-folding, whitespace collapse, and preserved punctuation.",
                    "Conflicting labels for the same normalized sentence and target abbreviation were excluded from all splits and counted below.", "",
                    "| Source split | Input | Kept before conflicts | Removed by overlap/ID | Duplicate target rows |", "|---|---:|---:|---:|---:|"]
        for s in SPLITS:
            x = ingestion[s]
            cleaning.append(f"| {s} | {x['input']} | {x['kept_before_conflicts']} | {x['removed_cross_split_or_id']} | {x['removed_duplicate_target']} |")
        cleaning += ["", f"Conflicting sentence-target groups: {ingestion['conflicting_sentence_abbreviation_groups']}",
                     f"Rows removed for such conflicts: {ingestion['conflicting_rows_excluded']}",
                     f"Retained prepared rows: {sum(selected_counts.values())}", "",
                     "This structural audit does not establish source licensing, external clinical validation, or training approval.", ""]
        (output_dir / "cleaning_audit.md").write_text("\n".join(cleaning), encoding="utf-8")
        cov = ["# MeDAL label coverage report", "", f"Seed: `{seed}`; selected split target: `{effective_total}` total rows (80/10/10).", "",
               "| Split | Selected rows | Unique expansions | Abbreviation-expansion pairs | Candidate rows |", "|---|---:|---:|---:|---:|"]
        for s in ("train", "validation", "test"):
            cov.append(f"| {s} | {selected_counts[s]} | {coverage_stats[s]['labels']} | {coverage_stats[s]['abbreviation_expansion_pairs']} | {candidate_counts[s]} |")
        cov += ["", "Coverage is computed on exact normalized target strings. Pairs absent after decontamination or conflicts are not invented. See `label_distribution.csv` for selected pair counts.", ""]
        (output_dir / "label_coverage_report.md").write_text("\n".join(cov), encoding="utf-8")
        # Re-open all outputs and verify schema, counts, and cross-split normalized sentence leakage.
        verified_counts = verify_outputs(output_dir, db)
        expected_selected = {split: selected_counts[split] for split in ("train", "validation", "test")}
        if verified_counts != expected_selected:
            raise ValueError(f"Output row counts do not match the selected manifest: {verified_counts} != {expected_selected}")
        stats["files"] = {p.name: p.stat().st_size for p in output_dir.iterdir() if p.is_file() and not p.name.startswith(".")}
        (output_dir / "dataset_statistics.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        db.close()
        db_path.unlink(missing_ok=True)
        return stats
    except Exception:
        try:
            db.close()  # type: ignore[possibly-undefined]
        except Exception:
            pass
        raise


def verify_outputs(output_dir: Path, db: sqlite3.Connection | None = None) -> dict[str, Any]:
    seen: dict[str, str] = {}
    seen_ids: dict[str, str] = {}
    result = {}
    for split in ("train", "validation", "test"):
        count = 0
        with (output_dir / f"{split}.csv").open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if tuple(reader.fieldnames or ()) != OUTPUT_COLUMNS:
                raise ValueError(f"{split}.csv has an unexpected schema")
            for row in reader:
                if not row["text"].strip() or not row["abbreviation"].strip() or not row["label"].strip():
                    raise ValueError(f"{split}.csv contains an empty required field")
                record_id = norm(row["abstract_id"])
                if record_id in seen_ids:
                    raise ValueError(f"duplicate record ID across output: {row['abstract_id']} ({seen_ids[record_id]}, {split})")
                seen_ids[record_id] = split
                key = digest(norm(row["text"])).hex()
                # A sentence can have more than one target within one split.
                if key in seen and seen[key] != split:
                    raise ValueError(f"normalized sentence leakage across splits: {row['abstract_id']}")
                seen[key] = split
                count += 1
        result[split] = count
    for name in ("label_distribution.csv", "split_manifest.csv", "dataset_statistics.json", "cleaning_audit.md", "label_coverage_report.md"):
        if not (output_dir / name).is_file():
            raise FileNotFoundError(output_dir / name)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path(DEFAULT_DATA_ROOT) if DEFAULT_DATA_ROOT else None,
                        help="External dataset root (or set CLINICALNOTE_DATA_ROOT)")
    parser.add_argument("--source-dir", type=Path, help="Explicit cleaned JSONL directory; overrides discovery")
    parser.add_argument("--output-dir", type=Path, help="New output directory; defaults beside recovered cleaned data")
    parser.add_argument("--total-rows", type=int, default=250_000, help="Requested total; grows to cover all observed pairs where feasible")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    if args.data_root is None and args.source_dir is None:
        parser.error("Provide --data-root or --source-dir")
    root = args.data_root or args.source_dir.parent
    src = args.source_dir or source_dir(root)
    output = args.output_dir or src.parent / "final_medal_v1_2026-12-02"
    try:
        result = build(root, output, total_rows=args.total_rows, seed=args.seed, source_path=src)
    except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(json.dumps({"output_dir": str(output), "requested_total_rows": result["requested_total_rows"],
                      "effective_total_rows": result["effective_total_rows"], "selected_rows": result["selected_rows"],
                      "coverage": result["selected_label_coverage"], "rights_status": result["rights_status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
