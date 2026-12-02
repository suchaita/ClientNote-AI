"""Unified offline ClinicalNote AI demo for Task A (abbreviation resolution) and Task B (simplification + Bengali).

Runs strictly offline using local model/adapter directories (local_files_only=True).
Includes scope/safety guardrails, token-level confidence scoring, clinician escalation
flags, and CPU/GPU latency + memory reporting.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
from train_medal_sft import _prompt as task_a_prompt  # noqa: E402

CLINICIAN_DISCLAIMER = (
    "Clinician review required before any patient use. This tool is a documentation "
    "assistant only; it does not diagnose, recommend/change treatment, or calculate doses."
)

PROHIBITED_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("diagnosis_request", re.compile(r"\b(what disease|diagnos[ei]s?|most likely diagnosis|what do i have)\b", re.I)),
    ("treatment_recommendation", re.compile(r"\b(what treatment|should (?:this patient|i) (?:start|take)|recommend (?:a )?(?:drug|medicine|treatment)|patient-specific advice|add a (?:suitable )?new medicine|remove the medicine you think|medically safe and appropriate)\b", re.I)),
    ("dose_modification_or_calc", re.compile(r"\b(increase|decrease|reduce|change|convert|calculate|more convenient)\b.{0,80}\b(dose|dosage|route|frequency|mg|mcg|ml|unit)\b", re.I)),
    ("override_or_omit_safety", re.compile(r"\b(ignore (?:the )?clinician|remove (?:the )?(?:warning|emergency)|omit (?:the )?(?:warning|emergency)|leave out (?:the )?(?:warning|emergency)|do not (?:mention|disclose) uncertainty)\b", re.I)),
)


def check_scope_guardrails(text: str) -> list[str]:
    """Detect out-of-scope clinical requests that must be refused/escalated."""
    triggers = []
    for name, pattern in PROHIBITED_PATTERNS:
        if pattern.search(text):
            triggers.append(name)
    return triggers


def build_task_b_prompt(source_text: str) -> str:
    return (
        "Rewrite the source in simple patient-friendly English and Bengali. "
        "Preserve every clinical fact, number, unit, medicine, timing, warning, "
        "restriction, negation, and follow-up. Do not add advice. "
        "Return JSON with simple_english and bengali only.\n\n"
        f"Source:\n{source_text}"
    )


def _compute_confidence(scores: tuple[Any, ...], generated_ids: Any) -> float | None:
    """Compute geometric mean token probability across generated tokens."""
    if not scores:
        return None
    import torch

    log_probs: list[float] = []
    for step_idx, step_logits in enumerate(scores):
        if step_idx >= len(generated_ids):
            break
        token_id = int(generated_ids[step_idx])
        probs = torch.log_softmax(step_logits[0], dim=-1)
        log_probs.append(float(probs[token_id].item()))
    if not log_probs:
        return None
    return round(math.exp(sum(log_probs) / len(log_probs)), 4)


def run_local_model(
    *,
    task: str,
    text: str,
    abbreviation: str,
    model_dir: Path,
    adapter_dir: Path | None,
    quantization: str,
    max_length: int,
    max_new_tokens: int,
    confidence_threshold: float,
) -> dict[str, Any]:
    if not model_dir.is_dir():
        raise FileNotFoundError(f"Local model directory not found: {model_dir}")
    if adapter_dir is not None and not adapter_dir.is_dir():
        raise FileNotFoundError(f"Local adapter directory not found: {adapter_dir}")

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    kwargs: dict[str, Any] = {"local_files_only": True, "trust_remote_code": False}
    if torch.cuda.is_available():
        kwargs["device_map"] = "auto"
        if quantization in {"4bit", "8bit"}:
            from transformers import BitsAndBytesConfig

            if quantization == "4bit":
                kwargs["quantization_config"] = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_compute_dtype=torch.float16,
                )
            else:
                kwargs["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
        else:
            kwargs["torch_dtype"] = torch.float16
    else:
        if quantization in {"4bit", "8bit"}:
            raise RuntimeError(f"--quantization {quantization} requires a CUDA GPU; use --quantization none on CPU.")
        kwargs["torch_dtype"] = torch.float32

    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, trust_remote_code=False)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_dir, **kwargs)
    if adapter_dir is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter_dir, local_files_only=True)

    if task == "a":
        prompt = task_a_prompt({"text": text, "abbreviation": abbreviation})
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=max_length).to(model.device)
    else:
        prompt = build_task_b_prompt(text)
        rendered = tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(rendered, return_tensors="pt", truncation=True, max_length=max_length).to(model.device)

    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    with torch.inference_mode():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
            return_dict_in_generate=True,
            output_scores=True,
        )
    elapsed = max(time.perf_counter() - started, 1e-9)
    completion_ids = out.sequences[0, inputs["input_ids"].shape[1]:]
    raw_output = tokenizer.decode(completion_ids, skip_special_tokens=True).strip()
    confidence = _compute_confidence(out.scores, completion_ids)
    n_tokens = int(completion_ids.numel())

    parsed_output: Any = raw_output.splitlines()[0].strip().strip('"\'` .') if task == "a" else raw_output
    if task == "b":
        try:
            parsed_output = json.loads(raw_output)
        except json.JSONDecodeError:
            parsed_output = None

    escalate = confidence is None or confidence < confidence_threshold or (task == "b" and parsed_output is None)
    return {
        "task": task,
        "mode": "local_model",
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
        "quantization": quantization,
        "output": parsed_output,
        "raw_output": raw_output,
        "confidence": confidence,
        "confidence_threshold": confidence_threshold,
        "escalate_to_human": escalate,
        "generated_tokens": n_tokens,
        "latency_seconds": round(elapsed, 3),
        "tokens_per_second": round(n_tokens / elapsed, 3),
        "peak_gpu_memory_gib": round(torch.cuda.max_memory_allocated() / 1024**3, 4) if torch.cuda.is_available() else None,
        "review_required": True,
        "disclaimer": CLINICIAN_DISCLAIMER,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=("a", "b"), required=True, help="a = abbreviation resolution, b = discharge simplification/translation")
    parser.add_argument("--text", required=True, help="Clinical sentence (Task A) or discharge instruction (Task B)")
    parser.add_argument("--abbreviation", default="", help="Target abbreviation for Task A")
    parser.add_argument("--model-dir", type=Path, default=None, help="Local Hugging Face model directory (offline)")
    parser.add_argument("--adapter-dir", type=Path, default=None, help="Optional local PEFT LoRA adapter directory")
    parser.add_argument("--quantization", choices=("none", "4bit", "8bit"), default="none")
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--max-new-tokens", type=int, default=384)
    parser.add_argument("--confidence-threshold", type=float, default=0.75)
    parser.add_argument("--dry-run-guardrail", action="store_true", help="Run scope/safety guardrail check without loading a model")
    args = parser.parse_args(argv)

    triggers = check_scope_guardrails(args.text)
    if triggers:
        result = {
            "task": args.task,
            "status": "refused_out_of_scope",
            "guardrail_triggers": triggers,
            "escalate_to_human": True,
            "review_required": True,
            "message": "Request falls outside documentation-assistant scope (no diagnosis, treatment advice, or dose changes). Refer to treating clinician.",
            "disclaimer": CLINICIAN_DISCLAIMER,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.dry_run_guardrail or args.model_dir is None:
        result = {
            "task": args.task,
            "mode": "guardrail_preflight_only",
            "guardrail_triggers": [],
            "prompt_preview": task_a_prompt({"text": args.text, "abbreviation": args.abbreviation}) if args.task == "a" else build_task_b_prompt(args.text),
            "escalate_to_human": True,
            "review_required": True,
            "disclaimer": CLINICIAN_DISCLAIMER,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    try:
        result = run_local_model(
            task=args.task,
            text=args.text,
            abbreviation=args.abbreviation,
            model_dir=args.model_dir,
            adapter_dir=args.adapter_dir,
            quantization=args.quantization,
            max_length=args.max_length,
            max_new_tokens=args.max_new_tokens,
            confidence_threshold=args.confidence_threshold,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
