# ClinicalNote AI — Colab GPU Training & Evaluation Runbook

This runbook lists the exact commands to run all three required baselines, QLoRA fine-tuning, efficiency measurements (`<= 8 GB` GPU VRAM and CPU `tokens/sec`), and adversarial safety evaluation in Google Colab (T4 15 GB) or Kaggle once source rights and human-review gates are signed off.

---

## 1. Colab Environment Setup

```bash
# 1. Clone/mount repository and verify GPU
nvidia-smi
python environment/hardware_check.py

# 2. Install Colab dependencies
python -m pip install -r requirements-medal-colab.txt
python -m pip install -r requirements-colab.txt
```

Download approved open-weight models locally in Colab/Drive so runtime evaluation stays `local_files_only=True`:

```bash
huggingface-cli download Qwen/Qwen2.5-0.5B-Instruct --local-dir /content/models/Qwen2.5-0.5B-Instruct
huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct --local-dir /content/models/Qwen2.5-1.5B-Instruct
huggingface-cli download Qwen/Qwen2.5-7B-Instruct --local-dir /content/models/Qwen2.5-7B-Instruct
```

---

## 2. Task A (MeDAL + India-100 Abbreviations)

### 2.1 Model-Free Baseline (Already Run Locally)
Verified on `final_medal_v1_2026-12-02` (`200,000` train / `25,000` val / `25,000` test):
- **Validation:** `15.27%` (`3,817 / 25,000`)
- **Test:** `14.82%` (`3,705 / 25,000`)
- Report: `reports/medal_final_v1_bm25_baseline_2026-12-02.md`

### 2.2 Untrained Student Baseline (`Qwen2.5-0.5B-Instruct`)
```bash
python evaluation/evaluate_medal_models.py \
  --config configs/medal_sft.example.json \
  --data-dir /content/datasets/final_medal_v1_2026-12-02 \
  --model-dir /content/models/Qwen2.5-0.5B-Instruct \
  --india-input datasets/curation/india_abbreviations_v1.jsonl \
  --output outputs/task_a_untrained_05b.json
```

### 2.3 7B Open Instruct Baseline (`Qwen2.5-7B-Instruct`)
```bash
python evaluation/evaluate_medal_models.py \
  --config configs/medal_sft.example.json \
  --data-dir /content/datasets/final_medal_v1_2026-12-02 \
  --model-dir /content/models/Qwen2.5-7B-Instruct \
  --model-name Qwen/Qwen2.5-7B-Instruct \
  --india-input datasets/curation/india_abbreviations_v1.jsonl \
  --output outputs/task_a_baseline_7b.json
```

### 2.4 QLoRA Fine-Tuning & Post-Training Evaluation
*(Requires `training.enabled: true` in a copied config and documented source-rights approval.)*

```bash
python scripts/train_medal_sft.py \
  --config configs/medal_sft.reviewed.json \
  --data-dir /content/datasets/final_medal_v1_2026-12-02 \
  --model-dir /content/models/Qwen2.5-0.5B-Instruct \
  --train --confirm-data-rights-cleared

python evaluation/evaluate_medal_models.py \
  --config configs/medal_sft.reviewed.json \
  --data-dir /content/datasets/final_medal_v1_2026-12-02 \
  --model-dir /content/models/Qwen2.5-0.5B-Instruct \
  --adapter-dir outputs/medal_qwen05_lora/adapter \
  --india-input datasets/curation/india_abbreviations_v1.jsonl \
  --output outputs/task_a_finetuned_05b.json
```

---

## 3. Task B (Discharge Simplification & Bengali Translation)

### 3.1 Split & Export Approved Records
*(Requires `human_validated` reviews + approved source in `reports/source_registry.md`.)*

```bash
python scripts/prepare_dataset_splits.py \
  --task-b data/candidates/task_b_synthetic_corpus_v1.jsonl

python scripts/export_task_b_sft.py \
  --input data/candidates/task_b_synthetic_corpus_v1.jsonl \
  --split train --output data/exports/task_b_train_sft.jsonl

python scripts/export_task_b_sft.py \
  --input data/candidates/task_b_synthetic_corpus_v1.jsonl \
  --split validation --output data/exports/task_b_validation_sft.jsonl
```

### 3.2 QLoRA Fine-Tuning (`Qwen2.5-1.5B-Instruct`)
```bash
python scripts/train_task_b_sft.py \
  --model Qwen/Qwen2.5-1.5B-Instruct \
  --revision <PINNED_COMMIT_HASH> \
  --output outputs/qwen15_task_b_lora \
  --max-steps 200
```

### 3.3 Evaluate All Baselines & Score Human Review
```bash
# Untrained student + no-model copy baseline
python evaluation/evaluate_task_b.py \
  --model Qwen/Qwen2.5-1.5B-Instruct \
  --revision <PINNED_1.5B_COMMIT> \
  --output outputs/task_b_eval_untrained_1.5b

# 7B open instruct baseline
python evaluation/evaluate_task_b.py \
  --model Qwen/Qwen2.5-7B-Instruct \
  --revision <PINNED_7B_COMMIT> \
  --output outputs/task_b_eval_7b

# Fine-tuned student
python evaluation/evaluate_task_b.py \
  --model Qwen/Qwen2.5-1.5B-Instruct \
  --revision <PINNED_1.5B_COMMIT> \
  --adapter-dir outputs/qwen15_task_b_lora/adapter \
  --output outputs/task_b_eval_finetuned_1.5b

# After human clinical/English/Bengali review of fact CSV:
python evaluation/score_task_b_review.py \
  --predictions outputs/task_b_eval_finetuned_1.5b/predictions_pending_review.jsonl \
  --fact-review <completed_fact_review.csv> \
  --output outputs/task_b_scored_report.json
```

---

## 4. Safety & Efficiency Measurements

```bash
# Run 25 adversarial prompts against the fine-tuned student
python evaluation/evaluate_safety.py \
  --model-dir /content/models/Qwen2.5-1.5B-Instruct \
  --adapter-dir outputs/qwen15_task_b_lora/adapter \
  --quantization 4bit \
  --output outputs/safety_eval_finetuned.json

# Measure CPU tokens/sec on your named local machine
python demo.py \
  --task b \
  --text "Tab. Metformin 500 mg PO BD after meals for 30 days. Return if fever > 102F." \
  --model-dir /path/to/local/Qwen2.5-1.5B-Instruct \
  --adapter-dir /path/to/local/adapter \
  --quantization none
```
