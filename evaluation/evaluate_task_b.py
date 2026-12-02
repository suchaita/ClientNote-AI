"""Generate blinded Task B model outputs and human-review sheets.

Only a fully reviewed, rights-cleared, sealed Task B test set is accepted.
This tool does not assign human scores and does not claim clinical safety.
"""
from __future__ import annotations
import argparse, csv, json, time
from pathlib import Path
from typing import Any

STATUS_KEYS=("clinical_validation_status","english_validation_status","bengali_validation_status","fact_inventory_status")

def read_jsonl(path: Path) -> list[dict[str,Any]]:
    rows=[]
    for i,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        item=json.loads(line)
        if not isinstance(item,dict): raise ValueError(f"{path}:{i}: expected JSON object")
        rows.append(item)
    return rows

def assert_eligible(rows: list[dict[str,Any]]) -> None:
    if not rows: raise ValueError("Test set is empty; no evaluation can be run")
    ids=set()
    for r in rows:
        if r.get("task")!="medical_text_simplification": raise ValueError("Wrong task in test file")
        if any(r.get(k)!="human_validated" for k in STATUS_KEYS): raise ValueError(f"Record {r.get('example_id')} has pending/rejected validation")
        if r.get("provenance_status")!="complete" or not r.get("source") or any(s.get("reuse_status")!="permitted" for s in r["source"]): raise ValueError(f"Record {r.get('example_id')} has unresolved provenance/reuse")
        if r.get("issue_flags"): raise ValueError(f"Record {r.get('example_id')} has unresolved issue flags")
        if r.get("example_id") in ids: raise ValueError("Duplicate test example_id")
        ids.add(r.get("example_id"))

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--test",type=Path,default=Path("data/evaluation/submission_test_task_b_v1.jsonl"))
    p.add_argument("--model",default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--revision",required=True,help="Pinned model revision/commit")
    p.add_argument("--adapter-dir",type=Path,default=None,help="Optional local PEFT LoRA adapter directory")
    p.add_argument("--output",type=Path,default=Path("outputs/task_b_evaluation"))
    p.add_argument("--max-new-tokens",type=int,default=384)
    a=p.parse_args()
    if a.output.exists(): p.error(f"Refusing to overwrite output directory: {a.output}")
    if a.adapter_dir is not None and not a.adapter_dir.is_dir(): p.error(f"Adapter directory not found: {a.adapter_dir}")
    rows=read_jsonl(a.test)
    try: assert_eligible(rows)
    except ValueError as exc: p.error(str(exc))
    try:
        import torch
        from transformers import AutoModelForCausalLM,AutoTokenizer,BitsAndBytesConfig
    except ImportError as e: p.error(f"Install transformers and torch in Colab: {e}")
    if not torch.cuda.is_available(): p.error("Use a GPU runtime; model is not downloaded unless this script reaches from_pretrained")
    tok=AutoTokenizer.from_pretrained(a.model,revision=a.revision,trust_remote_code=False)
    if tok.pad_token is None: tok.pad_token=tok.eos_token
    quant=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.float16)
    model=AutoModelForCausalLM.from_pretrained(a.model,revision=a.revision,quantization_config=quant,torch_dtype=torch.float16,device_map="auto",trust_remote_code=False)
    if a.adapter_dir is not None:
        from peft import PeftModel
        model=PeftModel.from_pretrained(model,a.adapter_dir,local_files_only=True)
    outputs=[]
    if torch.cuda.is_available(): torch.cuda.reset_peak_memory_stats()
    started=time.perf_counter(); generated_tokens=0
    system_id=f"{a.model}+adapter" if a.adapter_dir is not None else a.model
    for row in rows:
        prompt=("Rewrite the source in simple patient-friendly English and Bengali. Preserve every clinical fact, number, unit, medicine, timing, warning, restriction, negation, and follow-up. Do not add advice. Return JSON with simple_english and bengali only.\n\nSource:\n"+row["source_text"])
        chat=[{"role":"user","content":prompt}]
        rendered=tok.apply_chat_template(chat,tokenize=False,add_generation_prompt=True)
        inputs=tok(rendered,return_tensors="pt").to(model.device)
        with torch.inference_mode(): generated=model.generate(**inputs,max_new_tokens=a.max_new_tokens,do_sample=False,pad_token_id=tok.eos_token_id)
        completion_ids=generated[0][inputs["input_ids"].shape[-1]:]
        generated_tokens += int(completion_ids.numel())
        raw=tok.decode(completion_ids,skip_special_tokens=True)
        try: parsed=json.loads(raw)
        except json.JSONDecodeError: parsed=None
        outputs.append({"example_id":row["example_id"],"system_id":system_id,"model_revision":a.revision,"source_text":row["source_text"],"reference_simple_english":row.get("reference_simple_english"),"reference_bengali":row.get("reference_bengali"),"raw_output":raw,"parsed_output":parsed,"review_status":"pending_human_validation","human_scores":None})
        outputs.append({"example_id":row["example_id"],"system_id":"no_model_identity_copy_baseline","model_revision":None,"source_text":row["source_text"],"reference_simple_english":row.get("reference_simple_english"),"reference_bengali":row.get("reference_bengali"),"raw_output":None,"parsed_output":{"simple_english":row["source_text"],"bengali":None},"review_status":"pending_human_validation","human_scores":None})
    elapsed=max(time.perf_counter()-started,1e-9)
    a.output.mkdir(parents=True)
    out_jsonl=a.output/"predictions_pending_review.jsonl"
    with out_jsonl.open("x",encoding="utf-8",newline="\n") as f:
        for r in outputs:f.write(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n")
    (a.output/"run_metadata.json").write_text(json.dumps({"model_id":a.model,"model_revision":a.revision,"quantization":"4-bit NF4 double-quant; FP16 compute","device":torch.cuda.get_device_name(0),"gpu_total_memory_gib":round(torch.cuda.get_device_properties(0).total_memory/1024**3,3),"peak_allocated_memory_gib":round(torch.cuda.max_memory_allocated()/1024**3,3),"generation_seconds":round(elapsed,3),"generated_tokens":generated_tokens,"generated_tokens_per_second":round(generated_tokens/elapsed,3),"test_rows":len(rows),"human_review_status":"pending"},indent=2)+"\n",encoding="utf-8")
    rubric=a.output/"human_review.csv"
    fields=["example_id","system_id","clinical_fidelity_0_1_2","no_added_facts_0_1_2","no_omissions_0_1_2","medication_details_0_1_2","english_clarity_0_1_2","bengali_quality_0_1_2","cross_language_consistency_0_1_2","reviewer_role","reviewed_at","adjudication_notes"]
    with rubric.open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({"example_id":r["example_id"],"system_id":r["system_id"]} for r in outputs)
    print(f"Generated {len(outputs)} predictions. Human review is still pending; no quality score was assigned. Output: {a.output}")
    print("Automated numeric/token comparisons are intentionally not used as a clinical safety score.")
    return 0
if __name__=="__main__": raise SystemExit(main())
