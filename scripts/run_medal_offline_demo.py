"""Run a local-only MeDAL label demonstration; every output requires clinician review."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_medal_sft import _prompt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True, help="Local base-model snapshot; never fetched from a network")
    parser.add_argument("--adapter-dir", type=Path, required=True, help="Local fine-tuned PEFT adapter")
    parser.add_argument("--text", help="One biomedical abstract/context; omit to read from stdin")
    parser.add_argument("--abbreviation", default="", help="Optional target abbreviation in the context")
    parser.add_argument("--max-length", type=int, default=768)
    parser.add_argument("--four-bit", action="store_true", help="Use 4-bit quantization on a compatible GPU")
    args = parser.parse_args(argv)
    if not args.model_dir.is_dir(): parser.error(f"Local model directory not found: {args.model_dir}")
    if not args.adapter_dir.is_dir(): parser.error(f"Local adapter directory not found: {args.adapter_dir}")
    try:
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    except ImportError as exc: parser.error(f"Install requirements-medal-colab.txt: {exc}")
    text = args.text if args.text is not None else input("Biomedical context: ")
    if not text.strip(): parser.error("Text must not be empty")
    kwargs = {"device_map": "auto", "local_files_only": True, "trust_remote_code": False}
    if args.four_bit:
        if not torch.cuda.is_available(): parser.error("--four-bit requires a compatible CUDA GPU")
        kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForCausalLM.from_pretrained(args.model_dir, **kwargs)
    model = PeftModel.from_pretrained(model, args.adapter_dir, local_files_only=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True, trust_remote_code=False)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    prompt = _prompt({"text": text, "abbreviation": args.abbreviation.strip()})
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=args.max_length).to(model.device)
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=32, do_sample=False, pad_token_id=tokenizer.eos_token_id)
    label = tokenizer.decode(output[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip().splitlines()[0]
    print(json_output(label))
    print("MeDAL label suggestion only. Verify the context and output; clinician review is required. Not a diagnosis or treatment recommendation.")
    return 0


def json_output(label: str) -> str:
    import json
    return json.dumps({"predicted_medal_label": label, "review_required": True}, ensure_ascii=False)


if __name__ == "__main__": raise SystemExit(main())
