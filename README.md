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
