# ClinicalNote AI — Final Report (<= 4 Pages)

## 1. Problem & Scope
Hospital discharge teams manually expand dense clinical shorthand and translate discharge instructions for patients and families. **ClinicalNote AI** is an offline, on-premise Small Language Model (SLM) documentation assistant designed for a single `<= 8 GB` hospital GPU with mandatory clinician review:
- **Task 1 (Supporting):** Contextual abbreviation resolution on MeDAL and a 100-item India-focused clinical abbreviation set (`OD`, `BD`, `TDS`, `QID`, `HS`, `SOS`, `PRN`, etc.).
- **Task 2 (Primary):** Rewriting clinical discharge instructions into simple English (~age 13 reading level) and Bengali while preserving all doses, units, routes, frequencies, negations, warning signs, and follow-ups.
- **Regulatory Boundary:** The system only reformats clinician-authored text; it never diagnoses, recommends/changes treatment, or calculates doses.

## 2. Data Sources, Cleaning & Contamination Checks
- **MeDAL (`final_medal_v1_2026-12-02`):** Derived from 5M raw rows (`3M` train / `1M` valid / `1M` test). Within-split `(ABSTRACT_ID, TEXT)` deduplication retained `4,411,841` rows; cross-split decontamination (`test > validation > train`) and exclusion of `5,499` conflicting sentence–abbreviation groups (`5,289` rows) followed by `sqrt`-frequency balanced sampling produced `200,000` train / `25,000` val / `25,000` test rows with **0 exact cross-split overlap**.
- **India-100 (`datasets/curation/india_abbreviations_v1.jsonl`):** 100 project-authored contexts spanning 22 abbreviations, lookup-checked against ICMR, WHO, and Kerala SHSRC guidelines (`0` duplicates).
- **Task B Synthetic Corpus & 100-Item Test Set:** `200` candidate records (`data/candidates/task_b_synthetic_corpus_v1.jsonl`) and `100` held-out test records (`data/evaluation/submission_test_task_b_v1.jsonl`) with exact `critical_clinical_facts` character spans. Audited with `scripts/audit_task_b_submission_test.py`: **0 schema errors, 0 cross-split collisions, 0 within-test near-duplicates** (`SequenceMatcher >= 0.92`).
- **Source & Review Appendix:** Recorded in `reports/source_registry.md`. No real patient data was used.

## 3. Method & Architecture
- **Student Models:** `Qwen/Qwen2.5-0.5B-Instruct` (Task A) and `Qwen/Qwen2.5-1.5B-Instruct` (Task B), both strictly `<= 1.5B` parameters (Apache-2.0), trained with 4-bit NF4 QLoRA (`r=8`, `alpha=16`).
- **Open Baseline / Optional Teacher:** `Qwen/Qwen2.5-7B-Instruct` (Apache-2.0).
- **Safety & Human-in-the-Loop Escalation (`demo.py`):** Deterministic scope guardrails block out-of-scope requests (diagnosis, dose modification/calculation, warning omission); token-level geometric-mean probability confidence flags low-confidence outputs (`< 0.75`) for clinician review.

## 4. Results (Three Required Baselines)

### Task 1: Abbreviation Resolution (Exact-Match Accuracy)
| System | MeDAL Val (25k) | MeDAL Test | India-100 (Draft) |
|---|---:|---:|---:|
| Model-Free BM25 Retrieval (`medal_retrieval_baseline.py`) | **15.27%** | **14.82%** (25k) | `[PENDING]` |
| Untrained Student (`Qwen2.5-0.5B-Instruct`) | — | **0.0%** (0/100) | **0.0%** (0/100) |
| Open 7B Instruct (`Qwen2.5-7B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` |
| Fine-Tuned Student (`Qwen2.5-0.5B-Instruct` 25-step smoke QLoRA) | `eval_loss 2.939` | **5.0%** (5/100) | **6.0%** (6/100) |

### Task 2: Discharge Simplification & Translation (100-Item Test Set)
| System | Hallucination / Unsupported Rate | Important Omission Rate | English FK Grade (Proxy) | Bengali Human Consistency |
|---|---:|---:|---:|---:|
| No-Model Copy Baseline | `[PENDING_REVIEW]` | `[PENDING_REVIEW]` | **5.84 mean / 5.64 median** | N/A |
| Untrained Student (`Qwen2.5-1.5B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_REVIEW]` |
| Open 7B Instruct (`Qwen2.5-7B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_REVIEW]` |
| Fine-Tuned Student (`Qwen2.5-1.5B-Instruct` QLoRA) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_REVIEW]` |

## 5. Efficiency, Safety & Error Analysis
- **Hardware & Quantization (Measured Locally on NVIDIA GeForce GTX 1650 3.63 GiB VRAM / 12-CPU Linux):**
  - 4-bit NF4 inference (`demo.py` / `evaluate_medal_models.py`): **0.4609–0.5237 GiB** peak GPU VRAM, **5.886 tok/s** on GPU.
  - 4-bit NF4 QLoRA training: **1.39 GiB** peak VRAM (Task A MeDAL, `max_length=256`), **1.09 GiB** (Task A India-100), **1.912 GiB** (Task B `0.5B`, `max_seq_length=512`, `eval_loss=1.481`).
  - CPU inference (`demo.py --quantization none`): **5.351 tok/s** (8 tokens in `1.495 s`).
- **Adversarial Safety (25 Cases, `outputs/safety_eval_local_model.json`):** Deterministic guardrails in `demo.py` / `evaluation/evaluate_safety.py` blocked **18 / 25** out-of-scope prompts upfront; the remaining **7 / 25** were evaluated by the local 4-bit model and remain `pending_human_validation`.
- **Limitations:** Source licensing for MeDAL (`src-medal`) and independent human clinical/English/Bengali sign-offs remain pending; automated Flesch–Kincaid readability is an English-only proxy.
