"""Prepare synthetic dev splits and run a local offline QLoRA training smoke/dev run.

This helper is strictly for local developer/hardware verification using
project-authored synthetic data (never for clinical use or approved releases).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import demo  # noqa: E402


def find_cached_qwen_snapshot(model_name: str) -> Path | None:
    hub_dir = Path.home() / ".cache" / "huggingface" / "hub"
    slug = f"models--{model_name.replace('/', '--')}"
    snapshots_dir = hub_dir / slug / "snapshots"
    if not snapshots_dir.is_dir():
        return None
    candidates = sorted(p for p in snapshots_dir.iterdir() if p.is_dir())
    return candidates[-1] if candidates else None


def prepare_task_a_dev_csvs(src_jsonl: Path, out_dir: Path) -> Path:
    rows = [json.loads(line) for line in src_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) < 10:
        raise ValueError(f"Expected at least 10 records in {src_jsonl}")

    n_total = len(rows)
    n_train = int(n_total * 0.7)
    n_val = int(n_total * 0.15)
    splits = {
        "train.csv": rows[:n_train],
        "validation.csv": rows[n_train : n_train + n_val],
        "test.csv": rows[n_train + n_val :],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, subset in splits.items():
        with (out_dir / filename).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["text", "abbreviation", "label"])
            writer.writeheader()
            for r in subset:
                writer.writerow({
                    "text": r["context"],
                    "abbreviation": r["abbreviation"],
                    "label": r["verified_expansion"],
                })
    return out_dir


def prepare_task_b_dev_jsonl(src_jsonl: Path, out_dir: Path) -> tuple[Path, Path]:
    rows = [json.loads(line) for line in src_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) < 10:
        raise ValueError(f"Expected at least 10 records in {src_jsonl}")

    split_idx = int(len(rows) * 0.8)
    train_rows, val_rows = rows[:split_idx], rows[split_idx:]
    out_dir.mkdir(parents=True, exist_ok=True)
    train_path = out_dir / "task_b_dev_train.jsonl"
    val_path = out_dir / "task_b_dev_validation.jsonl"
    for path, subset in ((train_path, train_rows), (val_path, val_rows)):
        with path.open("w", encoding="utf-8", newline="\n") as f:
            for r in subset:
                msg = {
                    "messages": [
                        {"role": "user", "content": demo.build_task_b_prompt(r["source_text"])},
                        {
                            "role": "assistant",
                            "content": json.dumps(
                                {"simple_english": r["simple_english"], "bengali": r["bengali"]},
                                ensure_ascii=False,
                            ),
                        },
                    ]
                }
                f.write(json.dumps(msg, ensure_ascii=False) + "\n")
    return train_path, val_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=("a", "b"), default="a")
    parser.add_argument("--model-dir", type=Path, default=None, help="Local HF snapshot directory")
    parser.add_argument("--max-steps", type=int, default=20, help="Max steps for Task B dev run")
    parser.add_argument("--max-seq-length", type=int, default=512, help="Sequence length cap (512 fits 4 GB VRAM)")
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    default_model_id = "Qwen/Qwen2.5-0.5B-Instruct" if args.task == "a" else "Qwen/Qwen2.5-0.5B-Instruct"
    model_dir = args.model_dir or find_cached_qwen_snapshot(default_model_id)
    if model_dir is None or not model_dir.is_dir():
        parser.error(f"Local cached snapshot for {default_model_id} not found; pass --model-dir explicitly.")

    if args.task == "a":
        data_dir = prepare_task_a_dev_csvs(
            ROOT / "datasets/curation/india_abbreviations_v1.jsonl",
            ROOT / "outputs/dev_smoke_data/task_a",
        )
        out_dir = args.output_dir or (ROOT / "outputs/local_dev_task_a_lora")
        cfg_path = ROOT / "outputs/dev_smoke_data/task_a_dev_config.json"
        cfg: dict[str, Any] = json.loads((ROOT / "configs/medal_sft.example.json").read_text(encoding="utf-8"))
        cfg["training"]["enabled"] = True
        cfg["training"]["max_length"] = min(cfg["training"]["max_length"], args.max_seq_length)
        cfg["training"]["output_dir"] = str(out_dir)
        cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

        cmd = [
            sys.executable,
            str(ROOT / "scripts/train_medal_sft.py"),
            "--config", str(cfg_path),
            "--data-dir", str(data_dir),
            "--model-dir", str(model_dir),
            "--train",
            "--confirm-data-rights-cleared",
        ]
    else:
        train_path, val_path = prepare_task_b_dev_jsonl(
            ROOT / "data/candidates/task_b_synthetic_corpus_v1.jsonl",
            ROOT / "outputs/dev_smoke_data/task_b",
        )
        out_dir = args.output_dir or (ROOT / "outputs/local_dev_task_b_lora")
        cmd = [
            sys.executable,
            str(ROOT / "scripts/train_task_b_sft.py"),
            "--train", str(train_path),
            "--validation", str(val_path),
            "--model", str(model_dir),
            "--local-files-only",
            "--output", str(out_dir),
            "--max-steps", str(args.max_steps),
            "--max-seq-length", str(args.max_seq_length),
        ]

    print("Running synthetic dev training (non-clinical):", " ".join(cmd))
    env = os.environ.copy()
    env["TOKENIZERS_PARALLELISM"] = "false"
    proc = subprocess.run(cmd, cwd=ROOT, env=env, check=False)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
