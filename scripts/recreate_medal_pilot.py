"""Recreate the original Colab's sampled and deduplicated MeDAL pilot subset."""
from __future__ import annotations

import argparse
import csv
import json
import random
import tempfile
import zipfile
from pathlib import Path

from analyze_medal_split_leakage import analyze
from clean_medal_dataset import SPLITS, clean_dataset

# These source lengths are recorded in Cell 6's saved DatasetDict output.
SOURCE_LENGTHS = {"train": 3_000_000, "validation": 1_000_000, "test": 1_000_000}
PILOT_SIZES = {"train": 10_000, "validation": 1_000, "test": 1_000}
OUTPUT_NAMES = {"train": "train.csv", "validation": "validation.csv", "test": "test.csv"}


def sample_indices(source_length: int, sample_size: int, rng: random.Random) -> list[int]:
    """Match Cell 10: random.sample(range(n), k), then sort to restore row order."""
    return sorted(rng.sample(range(source_length), sample_size))


def extract_sample(source: Path, target: Path, source_length: int,
                   indices: list[int]) -> None:
    selected = iter(indices)
    next_index = next(selected, None)
    count = 0
    with source.open("r", encoding="utf-8-sig", newline="") as src, \
            target.open("w", encoding="utf-8", newline="") as dst:
        reader = csv.reader(src, strict=True)
        writer = csv.writer(dst, lineterminator="\n")
        header = next(reader, None)
        if header is None or len(header) != len(set(header)):
            raise ValueError(f"{source}: missing or invalid CSV header")
        if not {"ABSTRACT_ID", "TEXT", "LOCATION", "LABEL"}.issubset(header):
            raise ValueError(f"{source}: expected the original MeDAL columns")
        writer.writerow(header)
        for row in reader:
            if not row:  # Hugging Face's CSV loader skips blank lines.
                continue
            if len(row) > len(header):
                raise ValueError(f"{source}: row {count + 2} has extra fields")
            if count == next_index:
                writer.writerow(row)
                next_index = next(selected, None)
            count += 1
    if count != source_length:
        raise ValueError(f"{source}: expected {source_length} records from notebook, found {count}")
    if next_index is not None:
        raise ValueError(f"{source}: sampling index {next_index} was not present")


def recreate(input_dir: Path, output_dir: Path) -> dict:
    if output_dir.exists():
        raise FileExistsError(f"Output directory exists; refusing to overwrite: {output_dir}")
    rng = random.Random(42)
    indices = {split: sample_indices(SOURCE_LENGTHS[split], PILOT_SIZES[split], rng)
               for split in ("train", "validation", "test")}
    with tempfile.TemporaryDirectory(prefix="medal_pilot_sample_") as stage_name:
        stage = Path(stage_name)
        for split, source_name in SPLITS.items():
            sample_name = "valid.csv" if split == "validation" else source_name
            extract_sample(input_dir / source_name, stage / sample_name,
                           SOURCE_LENGTHS[split], indices[split])

        manifest = clean_dataset(stage, output_dir, create_zip=False)
        leakage_report = output_dir / "leakage_analysis.md"
        leakage_result = analyze(output_dir, leakage_report)

    # Keep the cleaner's established valid.csv input/output convention internally,
    # while providing the requested validation.csv deliverable.
    (output_dir / "valid.csv").replace(output_dir / "validation.csv")
    data = json.loads((output_dir / "manifest.json").read_text(encoding="utf-8"))
    data["outputs"]["validation.csv"] = data["outputs"].pop("valid.csv")
    data["pilot_sampling"] = {
        "reference_notebook": "ClinicalNote_AI_Task_A(demo).ipynb, Cell 10",
        "method": "random.seed(42); sorted(random.sample(range(len(split)), k))",
        "python_random_runtime": "local runtime; verified against saved train_small[0] example",
        "split_order": ["train", "validation", "test"],
        "source_records": SOURCE_LENGTHS,
        "sampled_records": PILOT_SIZES,
        "sampled_source_rows_zero_based": indices,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with zipfile.ZipFile(output_dir / "cleaned_medal.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for name in ("train.csv", "validation.csv", "test.csv", "manifest.json",
                     "audit.md", "leakage_analysis.md"):
            archive.write(output_dir / name, arcname=name)
    return {"manifest": data, "leakage": leakage_result}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True,
                        help="Original directory containing train.csv, valid.csv, and test.csv")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="New output directory; it must not already exist")
    args = parser.parse_args()
    result = recreate(args.input_dir, args.output_dir)
    print(json.dumps({"output_dir": str(args.output_dir),
                      "sampled_counts": result["manifest"]["pilot_sampling"]["sampled_records"],
                      "cleaned_counts": {k: v["retained_records"] for k, v in result["manifest"]["splits"].items()},
                      "pairwise_overlaps": result["leakage"]["pairwise_overlaps"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
