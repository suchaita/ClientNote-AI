"""Guarded Colab QLoRA trainer for the approved-only Task B SFT export.

This script refuses pending/raw pilot data. It does not change the selected
Gemma model. Current project data has no approved training rows, so a run is
expected to stop at the preflight until the existing approval gates pass.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            item = json.loads(line)
            if not isinstance(item, dict) or not isinstance(item.get("messages"), list):
                raise ValueError(f"{path}:{line_no}: expected chat JSONL with messages")
            rows.append(item)
    return rows


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--train", type=Path, default=Path("data/exports/task_b_train_sft.jsonl"))
    p.add_argument("--validation", type=Path, default=Path("data/exports/task_b_validation_sft.jsonl"))
    p.add_argument("--model", default="google/gemma-4-E2B-it")
    p.add_argument("--revision", required=True, help="Pinned model commit hash")
    p.add_argument("--output", type=Path, default=Path("outputs/gemma_task_b_lora"))
    p.add_argument("--max-steps", type=int, default=100)
    args = p.parse_args()
    if not args.revision or len(args.revision) < 7:
        p.error("Supply a pinned revision, not a floating branch")
    if args.output.exists() and any(args.output.iterdir()):
        p.error(f"Refusing to write into non-empty output directory: {args.output}")
    for path in (args.train, args.validation):
        if not path.is_file() or path.stat().st_size == 0:
            p.error(f"Required approved-only SFT export is missing or empty: {path}. Run scripts/export_task_b_sft.py after data passes review gates.")
    train_rows, valid_rows = read_rows(args.train), read_rows(args.validation)
    if not train_rows or not valid_rows:
        p.error("Training and validation exports must both contain records")

    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from transformers import (AutoModelForMultimodalLM, AutoProcessor, BitsAndBytesConfig,
                                  DataCollatorForSeq2Seq, Trainer, TrainingArguments)
    except ImportError as exc:
        p.error(f"Install the Colab training dependencies first: {exc}")
    if not torch.cuda.is_available():
        p.error("CUDA GPU required for this QLoRA run; use a Colab GPU runtime")
    device_name = torch.cuda.get_device_name(0)
    vram_gib = torch.cuda.get_device_properties(0).total_memory / 1024**3
    if vram_gib > 8.5:
        print(f"GPU: {device_name}, {vram_gib:.1f} GiB. This run targets a free-Colab-sized GPU; still record measured peak usage.")
    print(f"Preflight: {len(train_rows)} train, {len(valid_rows)} validation; model={args.model}@{args.revision}; GPU={device_name} ({vram_gib:.2f} GiB)")

    processor = AutoProcessor.from_pretrained(args.model, revision=args.revision)
    tokenizer = processor.tokenizer
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForMultimodalLM.from_pretrained(args.model, revision=args.revision, quantization_config=quant, device_map="auto", torch_dtype=torch.float16)
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM", target_modules=target_modules, exclude_modules=r"model\.(vision_tower|audio_tower)\..*"))

    def encode(row: dict[str, Any]) -> dict[str, Any]:
        messages = row["messages"]
        if not messages or any(m.get("role") not in {"user", "assistant", "system"} for m in messages):
            raise ValueError("Invalid chat messages")
        prompt_ids = tokenizer.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        full_ids = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=False, enable_thinking=False)
        if full_ids[:len(prompt_ids)] != prompt_ids:
            raise ValueError("Tokenizer chat template does not preserve prompt prefix; refusing incorrect label masking")
        full_ids = full_ids[:2048]
        labels = [-100] * min(len(prompt_ids), len(full_ids)) + full_ids[len(prompt_ids):]
        return {"input_ids": full_ids, "attention_mask": [1] * len(full_ids), "labels": labels}

    train_ds = Dataset.from_list(train_rows).map(encode, remove_columns=["messages"])
    valid_ds = Dataset.from_list(valid_rows).map(encode, remove_columns=["messages"])
    args.output.mkdir(parents=True, exist_ok=True)
    targs = TrainingArguments(output_dir=str(args.output), num_train_epochs=1, max_steps=args.max_steps,
        per_device_train_batch_size=1, per_device_eval_batch_size=1, gradient_accumulation_steps=8,
        learning_rate=1e-4, warmup_ratio=0.03, weight_decay=0.0, logging_steps=5,
        eval_strategy="steps", eval_steps=25, save_strategy="steps", save_steps=25,
        save_total_limit=2, gradient_checkpointing=True, fp16=True, bf16=False,
        report_to="tensorboard", load_best_model_at_end=False, dataloader_pin_memory=True)
    collator = DataCollatorForSeq2Seq(tokenizer=tokenizer, padding=True, label_pad_token_id=-100)
    trainer = Trainer(model=model, args=targs, train_dataset=train_ds, eval_dataset=valid_ds, data_collator=collator)
    trainer.train(resume_from_checkpoint=True if any(args.output.glob("checkpoint-*")) else None)
    trainer.save_model(str(args.output / "adapter"))
    processor.save_pretrained(str(args.output / "adapter"))
    metrics = trainer.evaluate()
    metrics["peak_gpu_memory_gib"] = round(torch.cuda.max_memory_allocated() / 1024**3, 3)
    metrics["saved_adapter_bytes"] = sum(path.stat().st_size for path in (args.output / "adapter").rglob("*") if path.is_file())
    metrics.update({"model_id": args.model, "revision": args.revision, "gpu": device_name, "gpu_total_memory_gib": round(vram_gib, 3), "train_records": len(train_rows), "validation_records": len(valid_rows)})
    (args.output / "run_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    torch.cuda.synchronize()
    print(json.dumps(metrics, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
