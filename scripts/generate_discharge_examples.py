"""Generate simple English and Bengali drafts from supplied instructions.

Qwen outputs are always pending human validation. The source instruction is
copied verbatim and never replaced by either generated translation.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

DEFAULT_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
REQUIRED_SEED_FIELDS = {"seed_id", "source_instruction", "source"}
NUMBER_PATTERN = re.compile(r"\d+(?:[.,/]\d+)*")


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
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype, device_map="auto")
    return tokenizer, model


def generate_pair(tokenizer, model, instruction: str) -> tuple[str, str]:
    import torch

    system = (
        "Rewrite the supplied discharge instruction for a patient in simple, natural language. "
        "Return valid JSON with exactly the keys simple_english and bengali. Preserve every "
        "clinical fact, medicine name, dose, frequency, route, number, unit, warning sign, "
        "time, and action exactly. Do not add advice, explanations, or facts. If a phrase is "
        "ambiguous, keep it close to the source instead of guessing. The Bengali is an "
        "unverified draft and must not be treated as approved."
    )
    user = f"Source instruction (copy meaning exactly):\n{instruction}"
    prompt = tokenizer.apply_chat_template(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        tokenize=False,
        add_generation_prompt=True,
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.inference_mode():
        output = model.generate(
            **inputs,
            max_new_tokens=256,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    response = tokenizer.decode(output[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
    start, end = response.find("{"), response.rfind("}")
    if start < 0 or end < start:
        raise ValueError(f"Qwen did not return a JSON object: {response!r}")
    result = json.loads(response[start : end + 1])
    if set(result) != {"simple_english", "bengali"}:
        raise ValueError("Qwen JSON must contain only simple_english and bengali")
    if not all(isinstance(result[key], str) and result[key].strip() for key in result):
        raise ValueError("Qwen returned an empty/non-string translation")
    return result["simple_english"].strip(), result["bengali"].strip()


def require_same_number_strings(source: str, *outputs: str) -> None:
    """Stop generation if numeric strings were added, omitted, or changed."""
    expected = NUMBER_PATTERN.findall(source)
    for language, output in zip(("simple_english", "bengali"), outputs):
        observed = NUMBER_PATTERN.findall(output)
        if observed != expected:
            raise ValueError(
                f"Numeric preservation check failed for {language}: "
                f"source={expected!r}, output={observed!r}. Review this example manually."
            )


def build_record(seed: dict[str, Any], english: str, bengali: str, model_id: str) -> dict[str, Any]:
    return {
        "example_id": f"discharge-gen-{seed['seed_id']}",
        "task": "discharge_simplification",
        "source_instruction": seed["source_instruction"],
        "simple_english": english,
        "bengali": bengali,
        "source": seed["source"],
        "seed_id": seed["seed_id"],
        "generation": {"method": "qwen_local", "model": model_id},
        "validation_status": "pending_human_validation",
        "language_validation_status": {"en": "pending_human_validation", "bn": "pending_human_validation"},
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Source discharge instructions JSONL")
    parser.add_argument("--output", type=Path, required=True, help="New generated JSONL output path")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--generate", action="store_true", help="Load Qwen and generate drafts")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--overwrite", action="store_true", help="Allow replacing the output file")
    args = parser.parse_args()

    if args.output.exists() and not args.overwrite:
        parser.error(f"Output exists; choose another path or pass --overwrite: {args.output}")
    seeds = read_jsonl(args.input)
    if not seeds:
        parser.error("No discharge instructions found")
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    tokenizer = model = None
    if args.generate:
        tokenizer, model = load_qwen(args.model)

    rows = []
    for index in range(args.limit):
        seed = seeds[index % len(seeds)]
        if args.generate:
            english, bengali = generate_pair(tokenizer, model, seed["source_instruction"])
        else:
            if "pilot_simple_english" not in seed or "pilot_bengali" not in seed:
                parser.error("Without --generate, every seed needs pilot_simple_english and pilot_bengali")
            english, bengali = seed["pilot_simple_english"], seed["pilot_bengali"]
        require_same_number_strings(seed["source_instruction"], english, bengali)
        record = build_record(seed, english, bengali, args.model if args.generate else "none")
        if not args.generate:
            record["generation"] = {"method": "curated_pilot", "model": None}
        record["example_id"] = f"discharge-gen-{seed['seed_id']}-{index + 1:03d}"
        rows.append(record)
    write_jsonl(args.output, rows)
    print(f"Wrote {len(rows)} pending-review examples to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
