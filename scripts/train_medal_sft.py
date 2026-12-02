"""Prepare, train, validate, and evaluate a local-only MeDAL QLoRA model.

Training is opt-in, requires a local model cache and explicit data-rights
confirmation, and is never started by the repository verification workflow.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
from pathlib import Path
from typing import Any


def load_rows(path: Path, text_col: str, label_col: str, abbreviation_col: str | None = None, limit: int | None = None) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or text_col not in reader.fieldnames or label_col not in reader.fieldnames:
            raise ValueError(f"{path}: requires columns {text_col!r} and {label_col!r}; found {reader.fieldnames!r}")
        if abbreviation_col is not None and abbreviation_col not in reader.fieldnames:
            raise ValueError(f"{path}: requires target abbreviation column {abbreviation_col!r}")
        rows = []
        for line, row in enumerate(reader, start=2):
            if None in row: raise ValueError(f"{path}:{line}: fields exceed header")
            text, label = row.get(text_col) or "", row.get(label_col) or ""
            if not text.strip() or not label.strip(): raise ValueError(f"{path}:{line}: empty training input/label")
            abbreviation = (row.get(abbreviation_col) or "").strip() if abbreviation_col else ""
            if abbreviation_col and not abbreviation:
                raise ValueError(f"{path}:{line}: empty target abbreviation")
            rows.append({"text": text, "label": label, "abbreviation": abbreviation})
            if limit is not None and len(rows) >= limit:
                break
    if not rows: raise ValueError(f"{path}: split is empty")
    return rows


def load_config(path: Path) -> dict[str, Any]:
    config = json.loads(path.read_text(encoding="utf-8"))
    data_dir = os.environ.get(config["dataset_dir_env"])
    model_dir = os.environ.get(config["model"]["local_path_env"])
    if not data_dir: raise ValueError(f"Set {config['dataset_dir_env']} to the verified dataset directory")
    if not model_dir: raise ValueError(f"Set {config['model']['local_path_env']} to an already-downloaded local model directory")
    return config


def validate_inputs(config: dict[str, Any], *, eval_only: bool = False, max_train_samples: int | None = None, max_eval_samples: int | None = None) -> dict[str, Any]:
    root = Path(os.environ[config["dataset_dir_env"]])
    text_col, label_col = config["columns"]["text"], config["columns"]["label"]
    abbreviation_col = config["columns"].get("abbreviation")
    limits = {"train": max_train_samples, "validation": max_eval_samples, "test": max_eval_samples}
    splits = {name: load_rows(root / filename, text_col, label_col, abbreviation_col, limit=limits.get(name))
              for name, filename in config["splits"].items()}
    if len({(r["text"], r["label"]) for r in splits["test"]}) == 0:
        raise ValueError("Test split is empty")
    # Ensure no row-identical example crosses from train into held-out splits.
    train_texts = {r["text"] for r in splits["train"]}
    overlaps = {name: len(train_texts & {r["text"] for r in splits[name]})
                for name in ("validation", "test")}
    if overlaps["validation"] or overlaps["test"]:
        raise ValueError(f"Exact text/label train overlap detected: {overlaps}")
    return {"dataset_dir": str(root), "counts": {k: len(v) for k, v in splits.items()},
            "columns": config["columns"], "train_exact_pair_overlap": overlaps,
            "validation_rows": splits["validation"], "test_rows": splits["test"]}


def _prompt(row: dict[str, str]) -> str:
    text = row["text"]
    abbreviation = row.get("abbreviation", "")
    target = f" Resolve the abbreviation {abbreviation!r} using context." if abbreviation else " Resolve the target label using context."
    return f"Resolve the target MeDAL expansion.{target} Return only the expansion.\nSentence: {text}\nExpansion:"


def _exact_accuracy(model: Any, tokenizer: Any, rows: list[dict[str, str]], max_length: int) -> dict[str, Any]:
    import torch
    device = next(model.parameters()).device
    correct = 0
    examples = []
    for row in rows:
        prompt = _prompt(row)
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=max_length).to(device)
        with torch.inference_mode():
            out = model.generate(**inputs, max_new_tokens=32, do_sample=False,
                                 pad_token_id=tokenizer.eos_token_id)
        generated = tokenizer.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        pred = generated.splitlines()[0].strip().strip('"\'` .')
        hit = pred.casefold() == row["label"].strip().casefold()
        correct += int(hit)
        if len(examples) < 25 and not hit:
            examples.append({"gold": row["label"], "prediction": pred, "text_excerpt": row["text"][:200]})
    return {"examples": len(rows), "correct": correct, "incorrect": len(rows)-correct,
            "exact_match_accuracy": correct/len(rows) if rows else None, "error_examples": examples}


def run_training(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    max_train_samples = getattr(args, "max_train_samples", None)
    max_eval_samples = getattr(args, "max_eval_samples", None)
    data = validate_inputs(config, max_train_samples=max_train_samples, max_eval_samples=max_eval_samples)
    if not args.train:
        print(json.dumps({"status": "inputs_validated_training_not_started", "counts": data["counts"],
                          "model_path": os.environ[config["model"]["local_path_env"]]}, indent=2))
        return 0
    if not args.confirm_data_rights_cleared:
        raise ValueError("Training requires --confirm-data-rights-cleared after documented rights approval")
    if not config["training"].get("enabled", False):
        raise ValueError("Training config enabled is false; update a copied, reviewed config explicitly")
    try:
        import torch
        from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
                                  Trainer, TrainingArguments, set_seed)
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    except ImportError as exc:
        raise RuntimeError("Install requirements-medal-colab.txt in a supported CUDA environment") from exc
    if not torch.cuda.is_available(): raise RuntimeError("Training requires a CUDA GPU; use Colab/Kaggle if needed")
    model_path = os.environ[config["model"]["local_path_env"]]
    if not Path(model_path).is_dir(): raise FileNotFoundError(f"Local model directory missing: {model_path}")
    out = Path(config["training"]["output_dir"])
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"Training output directory is not empty; use a fresh output path: {out}")
    set_seed(config["training"]["seed"])
    random.seed(config["training"]["seed"])
    tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True,
                                              trust_remote_code=False)
    if tokenizer.pad_token is None: tokenizer.pad_token = tokenizer.eos_token
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_use_double_quant=True,
                             bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16)
    model = AutoModelForCausalLM.from_pretrained(model_path, quantization_config=bnb,
                                                  device_map="auto", local_files_only=True,
                                                  trust_remote_code=False)
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model)
    model = get_peft_model(model, LoraConfig(r=config["training"]["lora_rank"],
                            lora_alpha=config["training"]["lora_alpha"], lora_dropout=0.05,
                            bias="none", task_type="CAUSAL_LM", target_modules="all-linear"))
    max_len = getattr(args, "max_length", None) or config["training"]["max_length"]
    def tokenize(row: dict[str, str]) -> dict[str, Any]:
        prompt = _prompt(row)
        p = tokenizer(prompt, truncation=True, max_length=max_len-48, add_special_tokens=True)
        answer = tokenizer(row["label"] + tokenizer.eos_token, add_special_tokens=False)
        ids = (p["input_ids"] + answer["input_ids"])[:max_len]
        return {"input_ids": ids, "attention_mask": [1]*len(ids),
                "labels": [-100]*min(len(p["input_ids"]), len(ids)) + answer["input_ids"][:max(0, max_len-len(p["input_ids"]))]}
    train = [tokenize(r) for r in data["validation_rows"]] if args.validation_smoke else [tokenize(r) for r in load_rows(Path(data["dataset_dir"])/config["splits"]["train"], config["columns"]["text"], config["columns"]["label"], config["columns"].get("abbreviation"), limit=max_train_samples)]
    valid = [tokenize(r) for r in data["validation_rows"]]
    class Collator:
        def __call__(self, features):
            width = max(len(x["input_ids"]) for x in features)
            pad = tokenizer.pad_token_id
            return {"input_ids": torch.tensor([x["input_ids"]+[pad]*(width-len(x["input_ids"])) for x in features]),
                    "attention_mask": torch.tensor([x["attention_mask"]+[0]*(width-len(x["attention_mask"])) for x in features]),
                    "labels": torch.tensor([x["labels"]+[-100]*(width-len(x["labels"])) for x in features])}
    max_steps = getattr(args, "max_steps", -1)
    if max_steps is None:
        max_steps = -1
    training_args = TrainingArguments(output_dir=str(out), num_train_epochs=config["training"]["epochs"],
        max_steps=max_steps,
        learning_rate=config["training"]["learning_rate"], per_device_train_batch_size=config["training"]["per_device_train_batch_size"],
        per_device_eval_batch_size=1, gradient_accumulation_steps=config["training"]["gradient_accumulation_steps"],
        gradient_checkpointing=True, eval_strategy="epoch", save_strategy="epoch", load_best_model_at_end=True,
        metric_for_best_model="eval_loss", logging_strategy="steps", logging_steps=10,
        report_to="none", fp16=not torch.cuda.is_bf16_supported(), bf16=torch.cuda.is_bf16_supported(),
        seed=config["training"]["seed"], data_seed=config["training"]["seed"])
    trainer = Trainer(model=model, args=training_args, train_dataset=train, eval_dataset=valid,
                      data_collator=Collator(), processing_class=tokenizer)
    trainer.train()
    trainer.save_model(str(out / "adapter")); tokenizer.save_pretrained(out / "adapter")
    model.config.use_cache = True
    record = {"seed": config["training"]["seed"], "base_model": config["model"]["id"],
              "local_model_path": model_path, "data_counts": data["counts"],
              "validation_metrics": trainer.evaluate(),
              "cuda_device": torch.cuda.get_device_name(0),
              "peak_allocated_gpu_bytes": torch.cuda.max_memory_allocated(),
              "test_access": "deferred_to_evaluation_script", "offline_local_files_only": True}
    out.mkdir(parents=True, exist_ok=True)
    (out/"experiment.json").write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/medal_sft.example.json"))
    parser.add_argument("--data-dir", type=Path, help="Override the configured dataset path")
    parser.add_argument("--model-dir", type=Path, help="Override the configured local model directory")
    parser.add_argument("--train", action="store_true", help="Explicitly start training after rights and config gates pass")
    parser.add_argument("--confirm-data-rights-cleared", action="store_true")
    parser.add_argument("--max-train-samples", type=int, default=None, help="Optional cap on training rows loaded")
    parser.add_argument("--max-eval-samples", type=int, default=None, help="Optional cap on validation/test rows loaded")
    parser.add_argument("--max-steps", type=int, default=-1, help="Optional cap on optimizer steps")
    parser.add_argument("--max-length", type=int, default=None, help="Optional override for sequence length")
    parser.add_argument("--validation-smoke", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    # CLI paths override environment/config references for portable Colab/Kaggle runs.
    try:
        path_config = json.loads(args.config.read_text(encoding="utf-8"))
        if args.data_dir: os.environ[path_config["dataset_dir_env"]] = str(args.data_dir)
        if args.model_dir: os.environ[path_config["model"]["local_path_env"]] = str(args.model_dir)
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        parser.error(str(exc))
    try: return run_training(args)
    except (OSError, ValueError, RuntimeError, KeyError, json.JSONDecodeError) as exc: parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__": raise SystemExit(main())
