# Pre-Training Readiness Audit

**Audit Date:** 2026-12-02  
**Scope:** Final read-only pre-training audit of documentation, source licensing, human reviews, datasets, scripts, Colab readiness, and referenced file paths. No datasets, splits, configs, or source approvals were modified, and no model training was started.

---

## 1. Final Decision

**NOT READY**

Training must **not** start yet. While the codebase, schemas, safety guardrails, unit tests (53/53 passing), and structural dataset preparations are complete, **0 of 15** sources in `reports/source_registry.md` have training approval, and **0** records across MeDAL, India-100, Task B candidates, and the 100-item Task B submission test set have completed required human validation and source-rights sign-off.

---

## 2. Verified Completed Items

- **Codebase & Verification Suite:**
  - `python -m unittest discover -s tests`: **53 tests passed** (verified prior to this audit; no code modified).
  - `demo.py`, `evaluation/evaluate_safety.py`, `evaluation/evaluate_medal_models.py`, `evaluation/evaluate_task_b.py`, `evaluation/score_task_b_review.py`, `scripts/train_medal_sft.py`, and `scripts/train_task_b_sft.py` are implemented and aligned to `Qwen/Qwen2.5-0.5B-Instruct` (Task A) and `Qwen/Qwen2.5-1.5B-Instruct` (Task B), within the `<= 1.5B` assignment parameter cap.
- **Documentation & Placeholders:**
  - `docs/colab_training_and_eval_runbook.md`: References existing scripts, configs, datasets, and evaluation commands; explicitly gates training on source-rights approval, `training.enabled: true` in a copied config, and `human_validated` reviews.
  - `MODEL_CARD.md`: Clearly distinguishes measured results (BM25 `15.27%` val / `14.82%` test; deterministic safety guardrails `10/25` caught upfront) from pending Colab GPU and human-review experiments (`[PENDING_COLAB_RUN]`, `[PENDING_HUMAN_REVIEW_AND_COLAB_RUN]`, `[PENDING_MEASUREMENT]`).
  - `reports/final_report_template.md`: Contains only supported results and clearly marked `[PENDING]` / `[PENDING_COLAB]` / `[PENDING_REVIEW]` placeholders.
- **Measured Baselines & Audits Already Run:**
  - Task A BM25 model-free baseline on `final_medal_v1_2026-12-02`: **15.27%** validation (`3,817 / 25,000`), **14.82%** test (`3,705 / 25,000`) (`reports/medal_final_v1_bm25_baseline_2026-12-02.md`).
  - Task B 100-item test set structural & leakage audit (`scripts/audit_task_b_submission_test.py`): **100/100** records, **0** schema errors, **0** cross-split collisions, **0** within-test near-duplicates.
  - Task B 200-item synthetic candidate corpus (`data/candidates/task_b_synthetic_corpus_v1.jsonl`): **200/200** structurally valid (`scripts/validate_datasets.py`: 0 errors).
  - Deterministic safety guardrail audit (`reports/safety_guardrail_audit_2026-12-02.json`): **10/25** adversarial prompts caught upfront; **15/25** queued for model + human evaluation.

---

## 3. Outstanding Human Reviews

All records remain `pending_human_validation` (0 human-validated records across all datasets):

| Dataset | Total Records | Human-Validated | Pending Review | Required Reviewers |
|---|---:|---:|---:|---|
| `datasets/curation/india_abbreviations_v1.jsonl` (India-100) | 100 | **0** | **100** (`human_review_status: pending_human_validation`, `verification_status: pending_source_check`) | Clinical / domain verification + independent human review |
| `data/candidates/task_b_synthetic_corpus_v1.jsonl` (Task B candidates) | 200 | **0** | **200** (`clinical`, `english`, `bengali`, `fact_inventory` all `pending_human_validation`) | Clinical reviewer, English reviewer, fluent Bengali reviewer, fact-inventory reviewer |
| `data/evaluation/submission_test_task_b_v1.jsonl` (Task B 100-item test) | 100 | **0** | **100** (`clinical`, `english`, `bengali`, `fact_inventory` all `pending_human_validation`) | Independent Clinical, English, Bengali, and fact-inventory reviewers |
| `data/candidates/task_a_v1_migrated.jsonl` & `task_b_v1_migrated.jsonl` | 20 + 20 | **0** | **20 + 20** | Clinical, English, Bengali, and source/flag resolution |

---

## 4. Outstanding Licensing and Source-Rights Approvals

Per `reports/source_registry.md` and `scripts/check_annotation_readiness.py` (**15 decision rows; 0 approved for training**):

- **Pending (`9`):** `src-medal` (HF card lists license `unknown`; underlying PubMed/NLM abstract copyright unresolved), `src-india-100`, `src-medmcqa`, `src-mtsamples` (educational print/share/link terms do not grant ML training or translation; related Microsoft corpus carries "Do Not Translate or Localize"), `ref-who-guidelines`, `ref-icmr` (excludes third-party content; document-level training/translation unresolved), `ref-mohfw`, `ref-nlm-pubmed-terms`, `src-medlineplus`.
- **Conditional (`3`, training permission `unresolved`):** `src-project-authored-synthetic-pilot`, `src-project-authored-synthetic-fixtures-m7`, `src-synthea` (Apache-2.0 software; output/embedded terminology requires screening).
- **Approved Reference-Only (`2`, `not_approved` for training):** `ref-rxnorm`, `ref-icd10-who`.
- **Blocked (`1`):** `ref-mohfw-mdds-seed-link` (404 URL).

**MeDAL Training Approval:** MeDAL (`src-medal`) is **not** approved for training. Both `configs/medal_sft.example.json` (`training.enabled: false`) and `scripts/train_medal_sft.py` (`--confirm-data-rights-cleared`) keep training locked until source rights are documented.

---

## 5. Dataset Readiness by Task

| Task | Training / Eval Inputs Present | Structural / Leakage Status | Training / Eval Ready? |
|---|---|---|---|
| **Task A — MeDAL** | `F:\Megha\Official\projects\datasets\ClinicalNote_AI\ClinicalNoteAI_cleaned\final_medal_v1_2026-12-02` (`200,000` train / `25,000` val / `25,000` test) | Structurally clean; 0 missing values; 0 exact cross-split overlap; `train_medal_sft.py` input preflight passes | **NO** — `src-medal` rights unresolved; `training.enabled: false` |
| **Task A — India-100** | `datasets/curation/india_abbreviations_v1.jsonl` (`100` records, 22 abbreviations) | 0 duplicates; structurally valid | **NO** — 100/100 `pending_human_validation` and `pending_source_check` |
| **Task B — Train/Val** | `data/candidates/task_b_synthetic_corpus_v1.jsonl` (`200` records) + `task_b_v1_migrated.jsonl` (`20` records) | 200/200 schema-valid; 0 errors | **NO** — 0 approved split assignments; `data/exports/task_b_train_sft.jsonl` and `task_b_validation_sft.jsonl` do not exist yet (blocked by `export_task_b_sft.py` gates) |
| **Task B — 100-Item Test** | `data/evaluation/submission_test_task_b_v1.jsonl` (`100` records) | 0 schema errors; 0 cross-split/within-test near-duplicate collisions | **NO** — 100/100 `pending_human_validation`; `test_set_ready: false` |

---

## 6. Missing Files, Placeholders, or Dependencies

1. **Intentionally Deferred / Not-Yet-Generated Artifacts (expected pre-training):**
   - `configs/medal_sft.reviewed.json` — does not exist yet (referenced in runbook as the reviewed copy to create only after MeDAL rights approval).
   - `data/exports/task_b_train_sft.jsonl` and `data/exports/task_b_validation_sft.jsonl` — do not exist yet (cannot be exported until Task B candidates pass human review, source approval, and `prepare_dataset_splits.py` assignment).
   - Local model weights (`Qwen/Qwen2.5-0.5B-Instruct`, `Qwen/Qwen2.5-1.5B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`) — not downloaded locally.
2. **All Other Referenced Paths Verified (`True`):**
   - `environment/hardware_check.py`, `requirements-medal-colab.txt`, `requirements-colab.txt`, `reports/medal_final_v1_bm25_baseline_2026-12-02.md`, `evaluation/evaluate_medal_models.py`, `configs/medal_sft.example.json`, `datasets/curation/india_abbreviations_v1.jsonl`, `scripts/train_medal_sft.py`, `scripts/prepare_dataset_splits.py`, `data/candidates/task_b_synthetic_corpus_v1.jsonl`, `scripts/export_task_b_sft.py`, `scripts/train_task_b_sft.py`, `evaluation/evaluate_task_b.py`, `evaluation/score_task_b_review.py`, `evaluation/evaluate_safety.py`, `demo.py`, `data/evaluation/submission_test_task_b_v1.jsonl`, `reports/source_registry.md`, `reports/safety_guardrail_audit_2026-12-02.json`, `scripts/audit_task_b_submission_test.py`.
3. **Colab Dependency Note:**
   - Local `.venv` has `torch==2.15.0+cpu` (no CUDA GPU, no `peft`/`bitsandbytes`/`datasets`/`tensorboard`).
   - `requirements-medal-colab.txt` specifies `transformers>=4.46,<5`, whereas `requirements-colab.txt` specifies `transformers>=5.10.1` (and still carries a stale Gemma 4 header comment). Installing both in the same Colab runtime will upgrade `transformers` to `>=5.10.1`; pin exact versions after the first real Colab run.

---

## 7. Colab Readiness

- **Ready at the code/script level:** All training and evaluation scripts (`train_medal_sft.py`, `train_task_b_sft.py`, `evaluate_medal_models.py`, `evaluate_task_b.py`, `evaluate_safety.py`) support 4-bit NF4 QLoRA, pinned revisions/local caches, and VRAM/latency logging.
- **Blocked at the data/governance level:** Colab execution cannot legally or procedurally begin training until source permissions and human-review gates are resolved, and `data/exports/task_b_{train,validation}_sft.jsonl` + `configs/medal_sft.reviewed.json` are generated.

---

## 8. Blockers Preventing Training

1. **Zero training-approved sources (`0 / 15`)** in `reports/source_registry.md` (including `src-medal` and `src-project-authored-synthetic-pilot`).
2. **Zero human-validated records** across India-100 (`0/100`), Task B synthetic candidates (`0/200`), Task B migrated pilots (`0/20`), and Task B submission test set (`0/100`).
3. **No approved Task B split assignments or SFT exports** (`data/exports/task_b_train_sft.jsonl` and `task_b_validation_sft.jsonl` absent).
4. **No local CUDA GPU or downloaded model weights** on the current host (Colab/Kaggle GPU required).
