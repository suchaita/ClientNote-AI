# ClinicalNote AI — Milestone 7 Repository Audit

**Date:** 2026-12-01  
**Scope:** Read-only inspection of accessible project files and the four specified seed/pilot JSONL files. The excluded `data/raw/archive.zip` and its extracted tree were not opened, listed, or processed.

## Files inspected

- Data: `datasets/raw/abbreviation_verified_seeds.jsonl`, `datasets/raw/discharge_instruction_seeds.jsonl`, `datasets/generated/abbreviation_pilot.jsonl`, `datasets/generated/discharge_pilot.jsonl`.
- Schema and checks: `schemas/task_a_v1.json`, `schemas/task_b_v1.json`, `scripts/validate_datasets.py`, `scripts/check_annotation_readiness.py`, both `scripts/generate_*.py` generation scripts, and software tests under `tests/`.
- Provenance/review docs: `reports/source_registry.md`, `reports/source_approval_matrix.md`, `reports/pilot_dataset_audit.md`, prior validation and Milestone 6 reports, `docs/task_a_annotation_guidelines.md`, `docs/task_b_annotation_guidelines.md`, `docs/human_review_workflow.md`, `docs/dataset_split_policy.md`, `docs/annotation_metadata_template.md`, and `README.md`.
- Model files and external datasets were not downloaded. The raw archive is excluded by the source registry and remained untouched.

## Findings

| Severity | Finding | Evidence / impact | Safe action taken |
|---|---|---|---|
| **Critical blocker** | No source has explicit model-training approval. | Registry has 0 approved training sources. MeDAL, MTSamples, MedMCQA and the MoHFW seed reference remain unresolved or blocked. | Preserved/extended the registry and rights matrix without upgrading any source. Candidate rows retain `reuse_status=unknown` or blocked evidence. |
| **Critical blocker** | None of the pilot translations or annotations has documented independent review. | Both 20-row pilots have pending statuses. Bengali review is absent. | Migrated statuses stay pending; separate manual queue created. |
| **High** | All 40 existing pilots predate v1.0.0 task schemas. | Baseline validator: 80 lines inspected (40 seed records plus 40 pilots); 40 passed the lightweight seed checks, 40 pilots invalid, 720 errors, 120 warnings. | Created separate v1-schema candidate files; originals unchanged. |
| **High** | Abbreviation seed evidence is not verified. | All Task A pilot source URLs point to the historical MDDS PDF URL that previously returned 404; no original MeDAL label exists in these records. | Candidates abstain, keep the old expansion only as an unverified candidate, set the original source label to null, and add a review queue entry. |
| **High** | Task B pilot has no reviewed fact inventory. | Source text and outputs exist, but fact inventory is absent in legacy data. | Migrated facts are empty and `fact_inventory_status` stays pending; review required before eligibility. |
| **High** | The existing readiness checker originally summarized only old pilots. | It did not separately check new candidate provenance, task-specific reviews, split status, or candidate eligibility. | Extended read-only report to show Task A and primary Task B candidate status separately. |
| **Medium** | Raw Task A seed contexts are duplicated. | 20 unique seed IDs; 1 unique `pilot_context` (19 duplicate texts). | Recorded as a seed-quality issue; seeds were not changed. |
| **Medium** | Generation scripts write legacy structures and use Qwen only when explicitly invoked. | Their outputs do not directly conform to v1.0.0, and the generation scripts do not populate reviewed fact inventories/provenance required by current schemas. | Documented mismatch; no generation or model load was run. Future ingestion should target v1.0.0 or use a reviewed converter. |
| **Medium** | Current near-duplicate groups are not represented in the legacy files. | Similar Task A contexts differ mainly by abbreviation or dosage shorthand. | Added read-only exact/near-duplicate grouping to the split manifest workflow; no examples were dropped. |

## Existing file statistics

| File | Records | Unique IDs | Exact duplicate text | Notes |
|---|---:|---:|---:|---|
| Task A raw seeds | 20 | 20 | 19 duplicate instances (one unique context) | Legacy seed layout; source link unresolved. |
| Task A generated pilot | 20 | 20 | 0 | Curated/seed-pilot metadata; not Qwen output; all pending. |
| Task B raw seeds | 20 | 20 | 0 | Project synthetic pilot seeds; rights/review not established. |
| Task B generated pilot | 20 | 20 | 0 | Synthetic examples; not real clinical records; all pending. |

No duplicate IDs were observed within these four files. IDs across the Task A and Task B pilots are task-specific and distinct. The split similarity scan later identified **14** Task A near-duplicate pairs; this is a heuristic flag, not a clinical duplicate determination.

## Migration and validation results

- Created 20 Task A and 20 Task B v1.0.0 migration candidates while preserving source files and IDs.
- Created a CSV manual review queue for all 40 pilot candidates.
- Created 10 placeholder-only Task B development fixtures covering the ten requested categories. These are software/annotation fixtures, not clinical examples, not patient advice, and not approved for training.
- Candidate schema audit: 90 records inspected (40 migrations, 10 placeholder fixtures, 40 raw seeds); 90 parsed; 90 passed applicable structural checks; 0 structural errors; 186 warnings. Warnings chiefly indicate unresolved human review, source reuse, and heuristic missing-fact concerns. Structural pass does not validate medical meaning or Bengali quality.
- Test suite: 17 software tests pass. No model inference, data download, training, or Qwen generation was performed.

## Existing scripts and remaining human actions

The schema validator functions as a read-only structural and limited heuristic checker. The Qwen generation scripts can draft examples but do not certify them, do not independently establish source truth, and currently produce legacy output fields. The migration script preserves unverified source claims as candidates rather than labels. The split tool refuses eligibility unless source decisions, reuse, review, flags, and schema requirements pass; as expected, it produced no train/validation/test assignments.

Manual actions: resolve source permissions and exact source provenance; have qualified clinical reviewers verify abbreviation meanings and Task B facts; have independent English and fluent Bengali reviewers evaluate outputs; adjudicate the 14 similarity pairs; and separately decide if the placeholder fixtures are useful. Do not use any candidate for training until a later eligibility review establishes every requirement.
