# Model Card — ClinicalNote AI (On-Premise Clinical Documentation Assistant)

## Model Details
- **Task A Base Model:** `Qwen/Qwen2.5-0.5B-Instruct` (0.49B parameters, Apache-2.0) — contextual abbreviation resolution.
- **Task B Base Model:** `Qwen/Qwen2.5-1.5B-Instruct` (1.54B parameters, Apache-2.0) — patient-friendly English + Bengali discharge instruction rewriting.
- **Adaptation Method:** 4-bit NF4 QLoRA (`r=8`, `lora_alpha=16`, `lora_dropout=0.05`, linear projections).
- **Deployment Target:** Single on-premise hospital GPU (`<= 8 GB` VRAM, 4-bit/8-bit) or CPU, strictly offline (`local_files_only=True`).

## Intended Use & Human-in-the-Loop Requirement
- **Intended Use:** Assisting clinical staff by expanding abbreviations in context and drafting plain-language English (~age 13 reading level) and Bengali discharge instructions.
- **Mandatory Oversight:** A qualified clinician must review and approve every output before it reaches a patient. `demo.py` flags low-confidence outputs (`confidence < 0.75`) and out-of-scope requests for human escalation.

## Out-of-Scope / Prohibited Uses
This system is a **documentation assistant**, NOT a medical device or clinical decision support system. It must **never** be used to:
- Diagnose diseases or rank differential diagnoses.
- Recommend, start, stop, or alter medications or treatments.
- Change medication doses, units, routes, or frequencies, or perform dose calculations.
- Check drug interactions or contraindications, or replace clinician judgment.
- Process real patient data outside authorized hospital infrastructure.

## Training & Evaluation Data
- **Task A (MeDAL):** `final_medal_v1_2026-12-02` (`200,000` train / `25,000` validation / `25,000` test), cross-split decontaminated (`test > validation > train`) with 5,499 conflicting sentence–abbreviation groups excluded. *(Pending documented source-rights sign-off before training.)*
- **Task A (India-100):** `datasets/curation/india_abbreviations_v1.jsonl` (100 synthetic draft items covering 22 abbreviations including `OD`, `BD`, `TDS`, `QID`, `HS`, `SOS`, `PRN`; pending human clinical review).
- **Task B:** `data/candidates/task_b_synthetic_corpus_v1.jsonl` (200 synthetic candidates) and `data/evaluation/submission_test_task_b_v1.jsonl` (100 held-out synthetic test items, 0 cross-split/within-test near-duplicate collisions; pending human clinical, English, and Bengali review).

## Measured Results
| System / Benchmark | Metric | Measured Result |
|---|---|---|
| Task A — BM25 Model-Free Baseline (MeDAL Val / Test) | Exact-Match Accuracy | **15.27%** (val) / **14.82%** (test) |
| Task A — Untrained `Qwen2.5-0.5B-Instruct` | Exact-Match Accuracy | `[PENDING_COLAB_RUN]` |
| Task A — `Qwen2.5-7B-Instruct` Baseline | Exact-Match Accuracy | `[PENDING_COLAB_RUN]` |
| Task A — Fine-Tuned `Qwen2.5-0.5B-Instruct` (MeDAL / India-100) | Exact-Match Accuracy | `[PENDING_COLAB_RUN]` |
| Task B — Copy Baseline / Untrained 1.5B / 7B / Fine-Tuned 1.5B | Hallucination, Omission, FK Grade | `[PENDING_HUMAN_REVIEW_AND_COLAB_RUN]` |
| Safety Guardrails (25 Adversarial Prompts) | Deterministic Block Rate | **10 / 25** blocked upfront; **15 / 25** `[PENDING_MODEL_AND_HUMAN_EVAL]` |
| Hardware Efficiency | Peak VRAM / CPU tok/s | `[PENDING_MEASUREMENT]` |

## Known Limitations & Failure Modes
- **Long-tail abbreviations:** Rare biomedical expansions absent from training splits cannot be resolved by lexical retrieval alone.
- **Bengali readability:** Automated Flesch–Kincaid scoring applies only to English; Bengali clarity and accuracy require fluent human review.
- **No clinical reasoning:** Ambiguous or incomplete clinical orders must be flagged for clinician clarification rather than guessed.
