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
be exported to Gemma SFT JSONL. `scripts/export_task_b_sft.py` refuses to write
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

`ClinicalNote_AI_Task_A.ipynb` is a self-contained Task A pilot notebook. It
fetches a bounded 2,000/500/500 MeDAL prefix from the official train,
validation and test CSV files, keeps the original source splits and labels,
checks duplicate IDs/locations/labels, and saves a manifest with the sample
hash. It does not use `load_dataset("McGill-NLP/medal")`, since the current
Hub repository's custom loader downloads/extracts the large archive. The
prefix selection is reproducible but potentially order-biased. MeDAL reuse is
still unresolved: the sample remains research-only, and the notebook's
training gate is off until that decision is documented. Its optional Task A
baseline is a small Electra classifier and does not replace the project's
Task B Gemma selection.

Open the notebook in Google Colab, select **Runtime → Change runtime type →
T4 GPU**, and use **Runtime → Run all**. The bounded data download and integrity
checks then run automatically. Training stays skipped until source rights
are resolved and the two notebook flags are deliberately enabled. Outputs
are written below `/content/clinicalnote_ai`; back them up before the runtime
ends. The notebook reuses an existing sample and refuses to overwrite partial
outputs.

For Task B, only records exported by `scripts/export_task_b_sft.py` after
source rights, split assignment, fact inventory, clinical review, English
review and Bengali review all pass are accepted by `scripts/train_task_b_sft.py`.
The training script uses 4-bit NF4 QLoRA, micro-batch 1, gradient accumulation
8, 2,048-token truncation, mixed precision, evaluation/checkpoints, resume,
TensorBoard logs and adapter export. The selected model remains
`google/gemma-4-E2B-it`; the script does not claim this model meets the
assignment's size or 8 GB constraint. Install the Colab-only stack from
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
