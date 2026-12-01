"""Generate fictional contextual abbreviation examples from verified seeds.

This script never asks Qwen to decide what an abbreviation means. The verified
meaning and its source come from the input seed and are copied unchanged into
every generated record. Every generated record remains pending human review.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

DEFAULT_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
REQUIRED_SEED_FIELDS = {"seed_id", "abbreviation", "verified_meaning", "source"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON at {path}:{line_number}: {error}") from error
            missing = REQUIRED_SEED_FIELDS - row.keys()
            if missing:
                raise ValueError(f"{path}:{line_number} missing: {', '.join(sorted(missing))}")
            if not isinstance(row["source"], dict) or not row["source"].get("name"):
                raise ValueError(f"{path}:{line_number} source.name is required")
            rows.append(row)
    return rows


def load_qwen(model_id: str):
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as error:
        raise RuntimeError(
            "Install torch and transformers in the Colab runtime first. "
            "The model is downloaded only when this script is run with --generate."
        ) from error

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=dtype,
        device_map="auto",
    )
    return tokenizer, model


def generate_context(tokenizer, model, seed: dict[str, Any], temperature: float) -> str:
    import torch

    system = (
        "Create one short, fictional, de-identified clinical sentence that uses the given "
        "abbreviation naturally. The provided verified meaning is ground truth; do not alter, "
        "expand, or reinterpret it. Add no diagnosis, treatment, dose, measurement, warning, "
        "or patient-specific fact beyond the one needed to make a neutral example. Return only "
        "the sentence. This is synthetic text and still requires human review."
    )
    user = (
        f"Abbreviation: {seed['abbreviation']}\n"
        f"Verified meaning (copy as ground truth, do not output another meaning): "
        f"{seed['verified_meaning']}\n"
        "Write a brief context sentence containing the abbreviation."
    )
    prompt = tokenizer.apply_chat_template(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.inference_mode():
        output = model.generate(
            **inputs,
            max_new_tokens=96,
            do_sample=temperature > 0,
            temperature=max(temperature, 0.01),
            pad_token_id=tokenizer.eos_token_id,
        )
    text = tokenizer.decode(output[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
    return " ".join(text.strip().split()).strip('"')


def build_record(seed: dict[str, Any], context: str, model_id: str, index: int) -> dict[str, Any]:
    return {
        "example_id": f"abbr-gen-{seed['seed_id']}-{index:03d}",
        "task": "abbreviation_resolution",
        "context": context,
        "abbreviation": seed["abbreviation"],
        "target_expansion": seed["verified_meaning"],
        "verified_meaning": seed["verified_meaning"],
        "source": seed["source"],
        "seed_id": seed["seed_id"],
        "generation": {"method": "qwen_local", "model": model_id},
        "validation_status": "pending_human_validation",
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Verified abbreviation seed JSONL")
    parser.add_argument("--output", type=Path, required=True, help="New generated JSONL output path")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--generate", action="store_true", help="Deprecated; exits until a source-rights and hardware gated Task A workflow is implemented")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--temperature", type=float, default=0.2)
    args = parser.parse_args()

    if args.generate:
        parser.error(
            "Legacy Qwen generation is disabled because it lacks the current source-rights, "
            "model-revision, and hardware gates. Task A has no replacement Qwen path yet; "
            "curate only from verified, permission-cleared references and keep review pending."
        )
    if args.output.exists():
        parser.error(f"Refusing to overwrite existing output; choose a new path: {args.output}")
    seeds = read_jsonl(args.input)
    if not seeds:
        parser.error("No verified abbreviation seeds found")
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    tokenizer = model = None
    rows = []
    for index in range(args.limit):
        seed = seeds[index % len(seeds)]
        context = seed.get("pilot_context")
        if not context:
            parser.error("Without --generate, every seed needs a pilot_context")
        rows.append(build_record(seed, context, "none", index + 1))
        rows[-1]["generation"] = {"method": "seed_pilot", "model": None}
    write_jsonl(args.output, rows)
    print(f"Wrote {len(rows)} pending-review examples to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
