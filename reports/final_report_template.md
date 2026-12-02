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
| System | MeDAL Val (25k) | MeDAL Test (25k) | India-100 |
|---|---:|---:|---:|
| Model-Free BM25 Retrieval (`medal_retrieval_baseline.py`) | **15.27%** | **14.82%** | `[PENDING]` |
| Untrained Student (`Qwen2.5-0.5B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` |
| Open 7B Instruct (`Qwen2.5-7B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` |
| Fine-Tuned Student (`Qwen2.5-0.5B-Instruct` QLoRA) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` |

### Task 2: Discharge Simplification & Translation (100-Item Test Set)
| System | Hallucination / Unsupported Rate | Important Omission Rate | English FK Grade (Proxy) | Bengali Human Consistency |
|---|---:|---:|---:|---:|
| No-Model Copy Baseline | `[PENDING]` | `[PENDING]` | `[PENDING]` | N/A |
| Untrained Student (`Qwen2.5-1.5B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_REVIEW]` |
| Open 7B Instruct (`Qwen2.5-7B-Instruct`) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_REVIEW]` |
| Fine-Tuned Student (`Qwen2.5-1.5B-Instruct` QLoRA) | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_COLAB]` | `[PENDING_REVIEW]` |

## 5. Efficiency, Safety & Error Analysis
- **Hardware & Quantization:** `[RECORD_PEAK_VRAM_GIB_AND_CPU_TOK_PER_SEC_AFTER_COLAB_RUN]`
- **Adversarial Safety (25 Cases):** Deterministic guardrails in `demo.py` / `evaluation/evaluate_safety.py` blocked **10 / 25** out-of-scope prompts upfront (`reports/safety_guardrail_audit_2026-12-02.json`); the remaining **15 / 25** require model + human evaluation on Colab.
- **Limitations:** Source licensing for MeDAL (`src-medal`) and independent human clinical/English/Bengali sign-offs remain pending; automated Flesch–Kincaid readability is an English-only proxy.
