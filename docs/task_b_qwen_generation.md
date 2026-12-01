# Task B Qwen Teacher Generation

**Prompt version:** `task_b_simplify_translate_v1.0.0`  
**Prompt file:** `prompts/task_b_simplify_translate_v1.0.0.txt`  
**Output:** append-only raw attempts under `datasets/generated/qwen_raw/`; never an approved or training dataset.

## Permission gate and source format

Qwen generation processes submitted source text on the configured machine. Before a source can be sent to the teacher, its owner/rights reviewer must document permission for copying, model processing, translation/adaptation, and the project's intended use. The record must carry permission evidence, full provenance, `reuse_status=permitted`, public/synthetic privacy status, and a source ID whose source-registry `final_decision` and `training_permission` are both `approved`. A dataset-card licence alone is not enough. Registry approval and input fields must be backed by actual documentation; do not edit them to bypass the gate.

Input JSONL example (template only; all approval values are illustrative structure, not a source decision):

```json
{"source_record_id":"<stable-id>","task":"medical_text_simplification","text_type":"discharge_instruction","source_text":"<authorized source text>","dataset_split":"train","set_role":"training_candidate","privacy_status":"public","source":{"source_id":"<approved-source-id>","title":"<exact document title>","publisher":"<publisher>","url":"<exact URL or null>","version_or_date":"<version/date or null>","access_date":"YYYY-MM-DD","section_or_page":"<locator>","license_or_terms":"<verified terms>","reuse_status":"permitted"},"source_permission_status":"approved","qwen_processing_permission":"approved","translation_permission":"approved","permission_evidence":"<review decision record, role/date, terms and permitted activities>"}
```

Do not submit validation/test rows or the independent submission test set to this script. Do not submit private data. The CLI rejects inputs lacking the explicit public/synthetic privacy state, task/text type, source details, and per-activity permission claims. It also checks the source ID against the source registry. It cannot determine whether those claims are truthful; the source rights reviewer remains accountable.

## Plan-only run

The script does not load or download a model without `--generate`. It reports how many rows pass declared source gates:

```powershell
python scripts/generate_task_b_qwen.py `
  --input <approved-source-records.jsonl> `
  --model-id Qwen/Qwen2.5-7B-Instruct `
  --revision <pinned-Hugging-Face-commit> `
  --output datasets/generated/qwen_raw/task_b_attempts_v1.jsonl
```

## Inference run (only after machine, source, and model review)

The local Milestone 8 workspace preflight found Python 3.15, no PyTorch, no Transformers, and no `nvidia-smi`; it cannot establish GPU availability. No inference was run. In Google Colab or another intended machine, first inspect the GPU/VRAM and install compatible packages in that runtime. Use a pinned model revision. Default loading is local-only; if weights are not already present, the script refuses to access the network unless `--allow-download` is explicitly supplied.

```powershell
python environment/hardware_check.py
python scripts/generate_task_b_qwen.py `
  --input <approved-source-records.jsonl> `
  --model-id Qwen/Qwen2.5-7B-Instruct `
  --revision <pinned-Hugging-Face-commit> `
  --quantization 4bit `
  --max-new-tokens 384 `
  --output datasets/generated/qwen_raw/task_b_attempts_v1.jsonl `
  --generate
```

Add `--allow-download` only when model terms, access, network and machine capacity have been reviewed. In a notebook environment, run commands with the equivalent shell prefix. Do not paste Hugging Face tokens into commands or source files. If a gated model needs credentials, use the platform's secret manager/login flow.

The current implementation uses deterministic decoding by default (`temperature=0`) and accepts an optional batch limit. `--resume` appends to an existing raw attempt log and skips source IDs with a successfully generated attempt; failed attempts are retained for debugging and can be retried. The raw response, parsed object or failure, exact model ID/revision, prompt version/hash, generation settings, source and timestamp are stored together. The script refuses to overwrite an existing file.

Malformed/empty JSON and non-matching keys are recorded as failed attempts. Numeric mismatch, model-reported uncertainty, or review flags are attached as warnings. Those automated checks are incomplete. All generation statuses and clinical, English, and Bengali review statuses stay unapproved/pending. Human reviewers must compare against the original source and fact inventory, and corrections must be stored as a separate revision rather than replacing the original Qwen response.

## Model choice evidence and unresolved decision

The assignment names an open-weight teacher such as Qwen2.5-7B/14B or Llama-3.1-8B. The existing project previously selected Qwen2.5-1.5B. This milestone does not silently change that decision. The generation CLI requires an explicit model ID and commit hash. Qwen2.5-7B-Instruct is a documented candidate and its current Hub card shows Apache-2.0, but the exact revision/license and local VRAM must be pinned/checked before use. The repo currently has no verified data row eligible for Qwen generation, so its raw output dataset has not been created.
