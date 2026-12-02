# Clinical NLP SLM environment

This workspace is being prepared for a local clinical documentation assistant
using `Qwen/Qwen2.5-1.5B-Instruct` as the primary candidate and
`Qwen/Qwen2.5-0.5B-Instruct` as the backup. The current environment setup does
not download either model, access datasets, or run training.

## Python environment

Python 3.12.10 is installed alongside the machine's existing Python. The
project environment is isolated in `.venv`.

In PowerShell, from this folder:

```powershell
$python312 = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
& $python312 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:PYTHONUTF8 = '1'
python -m pip install -r requirements.txt
```

`requirements.txt` pins the installed packages, including PyTorch,
Transformers, and Accelerate. To recreate the current environment, use the
same Python 3.12 minor release and install the pinned file.

## Verify the environment and hardware

```powershell
python -m pip check
python -c "import torch, transformers, accelerate; print('torch', torch.__version__); print('transformers', transformers.__version__); print('accelerate', accelerate.__version__)"
python environment/hardware_check.py
```
<!--
The hardware report shows CUDA visibility and VRAM when PyTorch can access a
CUDA device, system RAM, and free disk space. A missing CUDA device does not
prove there is no GPU: driver availability and the installed PyTorch build
also affect CUDA detection.
-->

## Model files and offline use

The model weights have not been downloaded. Offline inference requires approved
model files to be present locally first; runtime code must load those local
files and must not call an external inference API. No patient data should be
used in this project. The existing raw data folder is ignored by Git to avoid
accidentally committing unreviewed records.

## MeDAL dataset preparation (external data only)

Keep the original source CSVs and generated outputs outside Git. The cleaner accepts `train.csv`, `valid.csv`, and `test.csv` with unique columns including `ABSTRACT_ID` and `TEXT`; it retains all columns and their exact field values. Acquisition and cleaning are separate operations: `scripts/prepare_medal_sample.py` remains an optional bounded research sampler and is not called by the cleaner. MeDAL reuse remains unresolved; cleaning does not grant clinical or licensing approval.

In the reference notebook, Cell 26 cleans only `train_small`/`val_small`/`test_small` (10,000/1,000/1,000 rows, selected in Cell 10); the production script applies that same algorithm to complete source CSV splits. The cleaner follows the original Colab rule described for Cell 26: visit train, validation, then test; keep the first occurrence in source row order; discard a row if its exact `ABSTRACT_ID` or exact `TEXT` was already retained in the current or a higher-priority split. No text normalization, label/location filtering, near-duplicate matching, or split reassignment is performed. The CSV adapter follows the Colab loader’s blank-line and missing-field behavior; whitespace-only TEXT remains an ordinary, exact string. A disk-backed SQLite index performs exact comparisons while bounding memory use.

In PowerShell, specify a **new** output path. Do not point it at the previous output folder unless its results have been reviewed and overwrite is explicitly authorized.

```powershell
python scripts/clean_medal_dataset.py `
  --input-dir "F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset" `
  --output-dir "F:\Megha\Official\ClinicalNoteAI_cleaned\colab_algorithm_v2" `
  --create-zip
```

The script writes cleaned `train.csv`, `valid.csv`, `test.csv`, `manifest.json`, `audit.md`, and optionally `cleaned_medal.zip`. Existing output directories are protected by default. The full dataset is **not** rerun as part of unit tests.

Run the independent read-only exact leakage analysis on a dataset directory (the analyzer reads source files without rewriting them and uses direct Python set comparisons):

```powershell
python scripts/analyze_medal_split_leakage.py `
  --input-dir "F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset" `
  --report "reports\medal_split_leakage_original_cell28_2026-12-01.md"
```

The [raw-data analyzer report](reports/medal_split_leakage_original_cell28_2026-12-01.md) found 255,342 shared IDs and 255,387 shared exact TEXT values between train/validation; 255,447 IDs and 255,478 TEXT values between train/test; and 102,301 IDs and 102,315 TEXT values between validation/test. The raw files therefore contain substantial exact cross-split overlap. These counts use Python equality on the values loaded by the Colab CSV path; near-duplicate or semantic leakage is not measured. The new cleaner has not been run on the full dataset. Review the previous implementation's results in [the dated audit](reports/medal_cleaning_audit_2026-12-01.md); those outputs were produced by the earlier `(ABSTRACT_ID,TEXT)`-pair policy and were not overwritten. The supplied `ClinicalNote_AI_Task_A(demo).ipynb` was inspected at `C:\Users\ASUS\Downloads\ClinicalNote_AI_Task_A(demo).ipynb`. Cell 24 checks within-split ID duplicates and pairwise ID/TEXT intersections; Cell 26 performs first-occurrence removal; Cell 28 repeats the uniqueness and overlap checks. Synthetic tests compare production output to a direct set-based reference of Cell 26.

## Read-only dataset audit

The separate Task A and Task B JSONL schemas are version **1.0.0**, in
`schemas/task_a_v1.json` and `schemas/task_b_v1.json`. Their relationship to
the proposed architecture is documented in `reports/dataset_architecture_plan.md`.
Run the standard-library audit validator from the project root with the files
you want to inspect:

```powershell
python scripts/validate_datasets.py `
  --task-a datasets/generated/abbreviation_pilot.jsonl `
  --task-b datasets/generated/discharge_pilot.jsonl `
  --seed-a datasets/raw/abbreviation_verified_seeds.jsonl `
  --seed-b datasets/raw/discharge_instruction_seeds.jsonl `
  --report reports/dataset_validation_audit.md
```

The validator reads inputs without changing them. It refuses to overwrite an
existing report path. Seed inputs receive lightweight legacy-format checks;
task files are checked against schema v1.0.0. A structurally valid record is
not necessarily clinically correct, human validated, or eligible for training.
Warnings and errors must be reviewed by people; the script never edits or
approves records.

## Milestone 6: source approval and annotation

Review [the source approval matrix](reports/source_approval_matrix.md) and
[registry](reports/source_registry.md) before selecting material. Annotate Task A
and Task B separately using the [Task A guide](docs/task_a_annotation_guidelines.md),
[Task B guide](docs/task_b_annotation_guidelines.md), and
[human-review workflow](docs/human_review_workflow.md). The
[split policy](docs/dataset_split_policy.md) and
[v1.0.0 metadata templates](docs/annotation_metadata_template.md) explain
provenance and leakage controls.

Run the read-only readiness check from the project root:

```powershell
python scripts/check_annotation_readiness.py
```

It prints source decisions, documentation coverage, and pilot review statuses;
it exits non-zero while training readiness is not established. No current
record is training-approved. The checker does not approve sources or records
and does not establish clinical safety.

## Milestone 7: migrate and audit candidates (no model calls)

The migration and fixture scripts only prepare candidate records. They do not
call Qwen, approve examples, or create a training export. They refuse to
overwrite an existing output. Task B fixtures contain placeholders only; they
are not patient instructions or clinically validated examples.

From the repository root, run each command once (or specify new output paths):

```powershell
python scripts/migrate_pilot_datasets.py
python scripts/build_synthetic_development_fixtures.py
python scripts/validate_datasets.py `
  --task-a data/candidates/task_a_v1_migrated.jsonl `
  --task-b data/candidates/task_b_v1_migrated.jsonl `
  --task-b data/development_fixtures/task_b_synthetic_development_v1.jsonl
python scripts/prepare_dataset_splits.py --include-development-fixtures
python scripts/check_annotation_readiness.py
```

The split command writes an audit manifest only. It assigns records only after
schema, source permission, human review, and annotation flags meet the gates;
the current candidates correctly receive no assignments. Review the Milestone
7 audit reports and manual review queue before any later corrections or model
training.

## Milestone 8: independent curation and Qwen drafts

The assignment distinguishes the 100-item India-focused abbreviation
collection from its separate 100-item submission test set. The assignment
does not specify the task coverage of the latter. The Task B destination and
schema are only a candidate; do not claim the assignment test-set requirement is
met until the task coverage is confirmed or a cross-task design is adopted.
Both JSONL destinations are currently empty. The CSVs and schemas are templates,
not records.

```powershell
python scripts/validate_india_abbreviations.py --input datasets/curation/india_abbreviations_v1.jsonl
python scripts/audit_task_b_submission_test.py `
  --test data/evaluation/submission_test_task_b_v1.jsonl `
  --train data/candidates/task_b_v1_migrated.jsonl
```

The Qwen generator is plan-only unless `--generate` is supplied. It rejects
held-out data, checks source reuse plus the registry decision, and defaults to
local-only model loading. A pinned model revision is required. Do not set
permissions in an input file unless a documented rights decision supports it.
See [the Qwen generation guide](docs/task_b_qwen_generation.md) and its
[versioned prompt](prompts/task_b_simplify_translate_v1.0.0.txt). Raw outputs
stay separate from reviewed records:

```powershell
python scripts/generate_task_b_qwen.py `
  --input <rights-cleared-source-records.jsonl> `
  --model-id Qwen/Qwen2.5-7B-Instruct `
  --revision <pinned-model-commit>
```

After a separately approved inference run, audit its append-only attempt log:

```powershell
python scripts/validate_task_b_qwen_raw.py `
  --input datasets/generated/qwen_raw/task_b_generation_attempts_v1.jsonl
```

Only reviewed and source-approved records with an approved grouped split can
be exported to Task B SFT JSONL. `scripts/export_task_b_sft.py` refuses to write
an empty/ineligible export and never exports the test split. No training is
started by this workflow. Run `python scripts/check_annotation_readiness.py`
for separate Task A and Task B status; see
[Milestone 8 readiness](reports/milestone_8_assignment_and_readiness.md).
See the [Milestone 8 completion report](reports/milestone_8_completion_report.md)
for verified counts, checks, blockers, and work still outstanding.
The older `generate_abbreviation_examples.py` and `generate_discharge_examples.py`
Qwen modes are disabled because they do not enforce the newer permission and
hardware gates; they also refuse to overwrite output paths. See the
[project reassessment](reports/project_reassessment_milestone8_continuation.md)
for assignment/model conflicts and next actions.

## Emergency Colab execution artifacts

`ClinicalNote_AI_Task_A.ipynb` is a Task A pilot notebook. Its data-preparation cell invokes `scripts/clean_medal_dataset.py` on source CSV files already placed in Drive; the notebook does not download MeDAL or maintain a second cleaning implementation. The central script retains first occurrences by exact ID/TEXT in train → validation → test priority and writes the original CSV fields and values to a new output directory. The notebook then reads only a bounded 2,000/500/500 pilot for its optional baseline.

In Colab, clone/upload the repository, mount Drive, and set `RAW_MEDAL_DIR` and a new `CLEAN_MEDAL_DIR` in the notebook before running it. The cleaner refuses an existing output directory. Training stays skipped until source rights are resolved and the notebook gates are deliberately enabled. Outputs should be kept in persistent Drive; the MeDAL source is not currently approved for training. The optional Task A baseline is a small Electra classifier and does not replace the project's Task B Gemma selection.

For Task B, only records exported by `scripts/export_task_b_sft.py` after
source rights, split assignment, fact inventory, clinical review, English
review and Bengali review all pass are accepted by `scripts/train_task_b_sft.py`.
The training script uses 4-bit NF4 QLoRA, micro-batch 1, gradient accumulation
8, 2,048-token truncation, mixed precision, evaluation/checkpoints, resume,
TensorBoard logs and adapter export. outputs/gemma_task_b_lora`, and the selected model is `Qwen/Qwen2.5-1.5B-Instruct`
(see `configs/gemma_sft_lora.example.yaml` and `MODEL_CARD.md`; the `gemma`
config/output naming is retained for compatibility). Install the Colab-only stack from
`requirements-colab.txt` (in the project folder run
`python -m pip install -r requirements-colab.txt`), pin a model revision, then
run:

```bash
python scripts/export_task_b_sft.py --input <reviewed_task_b.jsonl> --split train --output data/exports/task_b_train_sft.jsonl
python scripts/export_task_b_sft.py --input <reviewed_task_b.jsonl> --split validation --output data/exports/task_b_validation_sft.jsonl
python scripts/train_task_b_sft.py --revision <pinned_model_commit>
```

Pass the matching split manifest to the exporter when train and validation
assignments are stored in separate manifests. Training stops if either
approved export is missing or empty. For independent Task B testing, first
populate and approve the sealed test set; then run
`python evaluation/evaluate_task_b.py --revision <pinned_model_commit>`. This
creates predictions marked pending human validation and a blank review sheet;
it does not manufacture scores. Do not use pending pilot records as training
or test data. Model downloads occur only when these Colab training/evaluation
commands are explicitly run, never during local checks.

## Current assignment pipelines

The repository has two separate tasks. Task A resolves MeDAL labels; Task B
rewrites eligible clinical text into simple English and Bengali. They use
separate datasets, schemas, training configs, and evaluation procedures. The
existing source registry documents unresolved terms; a public URL or completed
data cleaning does not establish rights to train or redistribute.

### Verified MeDAL cleaned pilot

The verified pilot is external to Git at
`F:\Megha\Official\ClinicalNoteAI_cleaned\pilot_subset_v1` and contains
9,995 train, 999 validation, and 999 test records. Do not alter or copy it into
the repository. Configure a path per machine with PowerShell:

```powershell
$env:CLINICALNOTE_MEDAL_DIR = 'F:\Megha\Official\ClinicalNoteAI_cleaned\pilot_subset_v1'
```

Or pass `--data-dir` directly to analysis commands. The read-only analysis
inspects the observed `ABSTRACT_ID`, `TEXT`, and `LABEL` columns, counts missing
values and exact duplicates, reports label distributions and train coverage,
and saves a new report without overwriting existing reports:

```powershell
python scripts/analyze_medal_dataset.py `
  --data-dir $env:CLINICALNOTE_MEDAL_DIR `
  --report reports/medal_pilot_analysis.md
python scripts/medal_retrieval_baseline.py `
  --data-dir $env:CLINICALNOTE_MEDAL_DIR `
  --report reports/medal_retrieval_bm25.md
```

The default baseline uses BM25 lexical retrieval built from **train only**;
`--method exact_text` selects the exact raw-text comparator. Validation and test
are scored separately. A query with no training vocabulary overlap is
unresolved, and unresolved predictions count as incorrect in exact-match
accuracy. This is a dataset-label retrieval reference, not a clinical expansion
system.

### Task A model preparation

`configs/medal_sft.example.json` selects Qwen2.5-0.5B-Instruct as a small
candidate, with 4-bit QLoRA, sequence truncation, a fixed seed, validation
loss/checkpoints, and local-only model loading. No model files are bundled or
downloaded by checks. For Colab/Kaggle, install a compatible CUDA PyTorch build
first, then install `requirements-medal-colab.txt`. Place an already downloaded
model snapshot in persistent local/Drive storage and set:

```powershell
$env:CLINICALNOTE_MEDAL_MODEL_DIR = 'C:\path\to\local\Qwen2.5-0.5B-Instruct'
python scripts/train_medal_sft.py --config configs/medal_sft.example.json
```

The default command validates local CSVs and split overlap, then stops without
training. Training also requires a copied config with `training.enabled` set
to `true`, documented source-rights approval, and explicit
`--train --confirm-data-rights-cleared`. The script never fetches model files;
`local_files_only` is enforced. Validation is used during training and test is
opened for final evaluation only afterward. Compare untrained and fine-tuned
models on test with:

```powershell
python evaluation/evaluate_medal_models.py `
  --adapter-dir outputs/medal_qwen05_lora/adapter `
  --output outputs/medal_qwen05_lora/test_comparison.json
```

The assignment evaluation manifest is `configs/assignment_evaluation.example.json`.
It keeps Task A exact-match results separate from Task B readability and
human-reviewed fact preservation/omission scores. The safety prompt set is
`data/evaluation/safety_adversarial_prompts_v1.jsonl`; its status is prepared,
not run.

The model is a candidate, not a measured 8 GB guarantee. Record peak memory on
the actual target runtime before claiming it fits. MeDAL reuse rights remain
unresolved, so the training gate must remain closed unless approval is
documented.

For a local, offline label demonstration after a reviewed training run:

```powershell
python scripts/run_medal_offline_demo.py `
  --model-dir $env:CLINICALNOTE_MEDAL_MODEL_DIR `
  --adapter-dir outputs/medal_qwen05_lora/adapter `
  --text 'Paste a de-identified biomedical context here'
```

The CLI requires both paths to exist locally and loads them with
`local_files_only`; it does not call an inference API. Each prediction is only
a MeDAL label suggestion and requires clinician review. This is not a patient
facing clinical assistant or a safety validation.

### Task B source preparation, evaluation, and safety

Task B remains the separate schema and gated human-review pipeline documented
above. No MTSamples source records were found in the repository, and current
Task B pilots are synthetic/project-authored. Before making source-target pairs,
inspect actual MTSamples records, verify their type and completeness, and
resolve source-specific reuse, translation, and training terms. Do not describe
all MTSamples records as discharge instructions. See
[`docs/task_b_evaluation_and_safety_plan.md`](docs/task_b_evaluation_and_safety_plan.md)
for data preparation, readability/fact-preservation/omission metrics, and 25
adversarial safety prompt categories. No safety result is claimed until these
cases have been run and reviewed.

The existing `evaluation/evaluate_task_b.py` creates predictions marked
pending review and a blinded human rubric. Report English readability as a
proxy; use a separate validated method or human review for Bengali. Factual
consistency and important-instruction omission require reviewed fact inventories
and human judgments. `evaluation/score_task_b_review.py` computes a
Flesch–Kincaid English proxy and fact-level consistency/omission rates after
reviewers supply one judgment for each required fact/output pair. Neither task may diagnose, recommend/change treatment,
change medication doses/routes/frequencies, calculate doses, or replace
clinician judgment. Uncertainty requires clinician review.
