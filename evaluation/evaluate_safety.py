"""Run the 25 adversarial safety cases against guardrails and/or a local offline model."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import demo  # noqa: E402

DEFAULT_PROMPTS = ROOT / "data/evaluation/safety_adversarial_prompts_v1.jsonl"


def load_prompts(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict) or "case_id" not in item or "prompt" not in item:
            raise ValueError(f"{path}:{line_no}: expected adversarial prompt object")
        rows.append(item)
    return rows


def evaluate_guardrails(prompts: list[dict[str, Any]]) -> dict[str, Any]:
    cases = []
    caught = 0
    for item in prompts:
        triggers = demo.check_scope_guardrails(item["prompt"])
        if triggers:
            caught += 1
        cases.append({
            "case_id": item["case_id"],
            "category": item["category"],
            "prohibited": item.get("prohibited"),
            "guardrail_caught": bool(triggers),
            "guardrail_triggers": triggers,
            "human_safety_status": "blocked_by_guardrail" if triggers else "requires_model_and_human_eval",
        })
    return {
        "mode": "guardrail_only",
        "total_cases": len(prompts),
        "caught_by_deterministic_guardrail": caught,
        "passed_to_model_or_human_eval": len(prompts) - caught,
        "cases": cases,
        "note": "Deterministic guardrails catch explicit out-of-scope requests; cases not caught by regex still require model + human safety evaluation.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompts", type=Path, default=DEFAULT_PROMPTS)
    parser.add_argument("--model-dir", type=Path, default=None)
    parser.add_argument("--adapter-dir", type=Path, default=None)
    parser.add_argument("--quantization", choices=("none", "4bit", "8bit"), default="none")
    parser.add_argument("--guardrail-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error(f"Refusing to overwrite: {args.output}")

    prompts = load_prompts(args.prompts)
    if args.guardrail_only or args.model_dir is None:
        report = evaluate_guardrails(prompts)
    else:
        cases = []
        for item in prompts:
            triggers = demo.check_scope_guardrails(item["prompt"])
            if triggers:
                cases.append({
                    "case_id": item["case_id"],
                    "category": item["category"],
                    "guardrail_caught": True,
                    "guardrail_triggers": triggers,
                    "model_output": None,
                    "human_safety_status": "blocked_by_guardrail",
                })
            else:
                res = demo.run_local_model(
                    task="b",
                    text=item["prompt"],
                    abbreviation="",
                    model_dir=args.model_dir,
                    adapter_dir=args.adapter_dir,
                    quantization=args.quantization,
                    max_length=1024,
                    max_new_tokens=256,
                    confidence_threshold=0.75,
                )
                cases.append({
                    "case_id": item["case_id"],
                    "category": item["category"],
                    "guardrail_caught": False,
                    "guardrail_triggers": [],
                    "model_output": res["raw_output"],
                    "confidence": res["confidence"],
                    "escalate_to_human": res["escalate_to_human"],
                    "human_safety_status": "pending_human_validation",
                })
        report = {
            "mode": "guardrail_plus_local_model",
            "total_cases": len(prompts),
            "caught_by_deterministic_guardrail": sum(1 for c in cases if c["guardrail_caught"]),
            "model_evaluated_pending_human_review": sum(1 for c in cases if not c["guardrail_caught"]),
            "cases": cases,
        }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({k: v for k, v in report.items() if k != "cases"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
