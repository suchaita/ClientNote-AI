"""Evaluate local untrained, 7B-baseline, and fine-tuned Task A models on MeDAL and India-100."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.train_medal_sft import _exact_accuracy, load_config, load_rows


def load_india_rows(path: Path, *, include_unreviewed: bool = False) -> list[dict[str, str]]:
    """Load India abbreviation curation JSONL into Task A evaluation rows."""
    rows: list[dict[str, str]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict):
            raise ValueError(f"{path}:{line_no}: expected JSON object")
        if not include_unreviewed and item.get("human_review_status") != "human_validated":
            raise ValueError(
                f"{path}:{line_no}: record {item.get('example_id')} is not human_validated "
                "(pass --include-unreviewed-india only for unverified draft benchmarking)"
            )
        expansion = item.get("verified_expansion")
        if not isinstance(expansion, str) or not expansion.strip():
            raise ValueError(f"{path}:{line_no}: missing verified_expansion")
        rows.append({
            "text": str(item.get("context", "")),
            "label": expansion.strip(),
            "abbreviation": str(item.get("abbreviation", "")).strip(),
        })
    if not rows:
        raise ValueError(f"{path}: India evaluation set is empty")
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/medal_sft.example.json"))
    parser.add_argument("--data-dir", type=Path, help="Override the configured MeDAL dataset path")
    parser.add_argument("--model-dir", type=Path, help="Override the configured local model directory (or use with 7B baseline)")
    parser.add_argument("--model-name", help="Optional display name/ID when evaluating a non-config model (e.g. Qwen/Qwen2.5-7B-Instruct)")
    parser.add_argument("--adapter-dir", type=Path, default=None, help="Optional local PEFT adapter directory")
    parser.add_argument("--india-input", type=Path, default=None, help="Optional India abbreviation JSONL to score separately")
    parser.add_argument("--include-unreviewed-india", action="store_true", help="Allow scoring unreviewed India draft records (marked unverified)")
    parser.add_argument("--max-examples", type=int, default=None, help="Optional cap on test rows per dataset")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error(f"Refusing to overwrite: {args.output}")
    if args.adapter_dir is not None and not args.adapter_dir.is_dir():
        parser.error(f"Adapter directory not found: {args.adapter_dir}")
    try:
        path_config = json.loads(args.config.read_text(encoding="utf-8"))
        if args.data_dir:
            os.environ[path_config["dataset_dir_env"]] = str(args.data_dir)
        if args.model_dir:
            os.environ[path_config["model"]["local_path_env"]] = str(args.model_dir)
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        parser.error(str(exc))
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from peft import PeftModel
        config = load_config(args.config)
        if not torch.cuda.is_available():
            raise RuntimeError("Evaluation requires a CUDA GPU")
        model_path = os.environ[config["model"]["local_path_env"]]
        data_dir = Path(os.environ[config["dataset_dir_env"]])
        rows = load_rows(
            data_dir / config["splits"]["test"],
            config["columns"]["text"],
            config["columns"]["label"],
            config["columns"].get("abbreviation"),
        )
        india_rows = (
            load_india_rows(args.india_input, include_unreviewed=args.include_unreviewed_india)
            if args.india_input is not None
            else None
        )
        if args.max_examples is not None:
            rows = rows[:args.max_examples]
            if india_rows is not None:
                india_rows = india_rows[:args.max_examples]

        tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True, trust_remote_code=False)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        quant = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16,
        )
        base = AutoModelForCausalLM.from_pretrained(
            model_path,
            quantization_config=quant,
            device_map="auto",
            local_files_only=True,
            trust_remote_code=False,
        )
        torch.cuda.reset_peak_memory_stats()
        base_metrics = _exact_accuracy(base, tokenizer, rows, config["training"]["max_length"])
        india_base_metrics = (
            _exact_accuracy(base, tokenizer, india_rows, config["training"]["max_length"])
            if india_rows is not None
            else None
        )
        fine_metrics: dict[str, Any] | None = None
        india_fine_metrics: dict[str, Any] | None = None
        if args.adapter_dir is not None:
            fine = PeftModel.from_pretrained(base, args.adapter_dir, local_files_only=True)
            fine_metrics = _exact_accuracy(fine, tokenizer, rows, config["training"]["max_length"])
            if india_rows is not None:
                india_fine_metrics = _exact_accuracy(fine, tokenizer, india_rows, config["training"]["max_length"])

        result: dict[str, Any] = {
            "test_rows": len(rows),
            "base_model": args.model_name or config["model"]["id"],
            "base_model_exact_match": base_metrics,
            "fine_tuned_exact_match": fine_metrics,
            "peak_allocated_gpu_bytes": torch.cuda.max_memory_allocated(),
            "runtime_model_loading": "local_files_only",
            "human_safety_evaluation": "not performed",
        }
        if india_rows is not None:
            result["india_abbreviations"] = {
                "rows": len(india_rows),
                "unreviewed_draft_included": args.include_unreviewed_india,
                "base_model_exact_match": india_base_metrics,
                "fine_tuned_exact_match": india_fine_metrics,
            }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ImportError, OSError, ValueError, RuntimeError, KeyError) as exc:
        parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
