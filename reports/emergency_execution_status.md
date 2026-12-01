# ClinicalNote AI — Emergency Execution Status

**Date:** 2026-12-01  
**Scope:** emergency Task A/Task B implementation and Colab preparation. No remote changes were committed or pushed.

## Summary

The working repository now contains a self-contained Task A Colab pilot notebook, bounded MeDAL sample acquisition and audit scripts, a guarded Task B SFT trainer, and a guarded Task B inference/review driver. These are runnable artifacts, but the data and human-review gates prevent a valid training/evaluation run today.

| Deliverable | Status | Evidence / blocker |
|---|---|---|
| Task A notebook | Implemented; notebook JSON and all code cells parse locally | `ClinicalNote_AI_Task_A.ipynb`; GPU training is opt-in and rights-gated |
| MeDAL pilot | Acquisition implemented; **0 rows downloaded locally** | Local DNS lookup for `zenodo.org` failed; use bounded notebook/script from internet-enabled Colab |
| Task A India collection | Not complete: 0/100 | Curation JSONL remains empty; requires source-verified human work |
| Task B source records | Not complete: 0 approved; current 20-record pilot is pending | Source registry has 0 training-approved sources; 20 pilot records and 10 software-only fixtures remain unapproved |
| Task B SFT pipeline | Implemented; not run | Requires non-empty exports from existing approved-only exporter; none exist |
| Task B evaluation driver | Implemented; not run | Test JSONL is empty (0/100), and evaluation requires complete human review plus reuse permission |
| GPU training | Not executed | Local environment has no CUDA tooling/training libraries; no model weights downloaded |
| Final assignment submission | Not complete | Independent 100-item test set, 100 India collection, approved training data, final model and human evaluation remain outstanding |

## MeDAL access decision

The current Hugging Face MeDAL viewer is disabled because the repository requires arbitrary Python code execution. Its legacy builder downloads/extracts `pretrain_subset.zip` (about 2.1 GB) or `full_data.csv.zip` (about 5.2 GB), so the notebook deliberately does not call it. The official Zenodo record exposes original `train.csv`, `valid.csv`, and `test.csv` files, which can be read as bounded prefixes and closed after 2,000/500/500 records. The sampling method is reproducible and preserves source-defined partitions, but uses file prefixes and may be order-biased; it is a pilot, not a statistically representative sample. The script writes original text, `abstract_id`, `location`, `label`, original split, row number, SHA-256, and access metadata.

The local fetch attempt did not produce files because this environment could not resolve `zenodo.org` (`getaddrinfo failed`). No ZIP or CSV archive was downloaded. The MeDAL source card says its licence is unknown and the source data may include copyrighted PubMed abstracts; therefore the sample remains research-only and is blocked from training until the documented source-rights decision changes.

## Task A notebook contents

- Colab dependency setup and CUDA/GPU report, with CPU-only acquisition/audit fallback.
- Optional Google Drive mount for persistent samples, checkpoints and outputs; `/content` fallback clearly reports that runtime files are temporary.
- Bounded source-split acquisition with no full-archive loader, non-overwrite checks, source-field validation, duplicate detection, label/location checks and sample hash manifest.
- Original MeDAL split boundaries preserved. The notebook does not synthesize or relabel data.
- A small Electra classification baseline for Task A only; train/validation/test are kept separate, checkpoint recovery is enabled, test label coverage is reported, and unseen labels are counted as incorrect in all-test exact match.
- Rights gate defaults to off. No metrics are printed as achieved unless the training cells actually run.

## Task B implementation

`scripts/train_task_b_sft.py` consumes only the JSONL produced by the existing approval-gated Task B exporter. It requires train and validation exports, a pinned model revision, and a CUDA runtime. The current setup is 4-bit NF4 QLoRA, batch size 1, gradient accumulation 8, maximum sequence length 2,048, FP16 compute, step-based validation/checkpoints, resume, TensorBoard logs and adapter export. Task B data stays in the existing schema and review gates. No pending pilot data is promoted.

`evaluation/evaluate_task_b.py` refuses an empty, unreviewed, issue-flagged or reuse-blocked independent test set. It writes model predictions plus an identity-copy no-model baseline and a blank human-review sheet; all generated predictions remain pending. It records actual GPU, quantization, peak allocated GPU memory and generated tokens/second only when actually run. It does not treat automatic token/numeric checks or output generation as human evaluation.

## Model and hardware compatibility

The selected student remains `google/gemma-4-E2B-it`. Google's current model card reports **2.3B effective parameters and 5.1B total parameters including embeddings**. The assignment threshold is stated as up to 3B unless QLoRA and a final model under 8 GB are demonstrated. The selected model is therefore over 3B by total count; whether the assignment accepts its effective count is unresolved. The planned NF4 QLoRA run is not proof of final artifact size, 8 GB compliance, or T4 feasibility. Record measured peak memory and exported artifact size from an actual run before claiming compatibility. No model change was made.

## Local checks

- Notebook JSON valid; seven Python code cells parsed after excluding the Colab `%pip` magic.
- `python -m compileall -q scripts evaluation tests`: passed.
- Existing suite: **25 tests passed**.
- Dataset schema audit: **50 candidate/fixture records inspected, 50 structurally valid, 0 invalid, 106 warnings**. Warnings reflect unresolved approvals/reviews and are not clinical errors adjudicated by the validator.
- Readiness check: **0 sources approved for training**, 0/100 India records, 0/100 independent test records, no Task A or Task B training-ready rows.
- CLI help for new acquisition, audit, training and evaluation scripts: passed.
- `git diff --check`: passed (only line-ending normalization warnings on existing modified files).
- MeDAL sample count: **0**; no model weights downloaded; no Qwen/Gemma inference, training or GPU evaluation executed.

## Before submission: priority order

1. From internet-enabled Colab, open `ClinicalNote_AI_Task_A.ipynb`, choose a T4 GPU, mount Drive, and run acquisition/audit cells. Keep the sample classified research-only unless source-use approval is documented.
2. Resolve MeDAL's source/rights terms and document the exact use allowed before enabling its training flag.
3. Complete and independently review the 100-item India-focused Task A collection. The current collection is empty.
4. Obtain source/use approval and complete clinical, English, Bengali and fact-inventory review for Task B. Do not rely on the current pending pilot.
5. Resolve the assignment's independent 100-item test-set task coverage and prepare, seal, and human-validate the set. The current test set is empty.
6. Verify Gemma access and the assignment parameter interpretation. Run a short Colab QLoRA preflight only after approved exports exist; record peak VRAM, adapter/final artifact size and throughput.
7. Run held-out baselines and bilingual human evaluation. Do not report any score before the corresponding run and review are complete.

## Source notes

- MeDAL [Hugging Face card](https://huggingface.co/datasets/McGill-NLP/medal) (viewer disabled; licence unknown) and [official Zenodo record](https://zenodo.org/records/4482922) (v4; split CSV files and source terms).
- Google's [Gemma 4 E2B instruction model card](https://huggingface.co/google/gemma-4-E2B-it) states the effective/total parameter counts and Apache 2.0 metadata.
- Google's [Gemma 4 QLoRA guide](https://gemma.ai/tuning/qlora/) documents the supported Transformers/PEFT stack and NF4 configuration. It does not certify this project run or the assignment's 8 GB requirement.
