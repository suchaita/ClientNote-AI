# ClinicalNote AI — Milestone 7 Completion Report

**Date:** 2026-12-01  
**Disposition:** Audit and candidate-preparation milestone completed. This does not establish clinical safety, language quality, source permission, or training readiness.

## Summary

- Audited the accessible repository files and the four specified seed/pilot JSONL files. The registry-excluded `data/raw/archive.zip` and its extracted tree were not opened or processed.
- Migrated 20 Task A and 20 Task B legacy pilots into separate candidate JSONL files using the existing v1.0.0 schemas. Original IDs and source text are retained; unverified fields remain unresolved and review states stay pending.
- Created 10 Task B placeholder-only development fixtures and two human-review CSV queues. The fixtures contain no actual medicine, dose, diagnosis, warning, treatment, or appointment values. Their placeholders are for software and annotation workflow demonstration only.
- Added an eligibility-gated deterministic split manifest and leakage report. It is a report/manifest, not a training export.
- Updated source registry/matrix with synthetic-source status and wrote repository and licensing audits.
- Updated the read-only readiness checker to report Task A and primary Task B separately, including source permission, human review, issue flags, and split conditions.
- No data source was downloaded. No Qwen inference, Gemma download, fine-tuning, or model training took place.

## Files created

- `data/candidates/task_a_v1_migrated.jsonl` — 20 Task A candidates.
- `data/candidates/task_b_v1_migrated.jsonl` — 20 Task B candidates.
- `data/development_fixtures/task_b_synthetic_development_v1.jsonl` — 10 placeholder-only fixtures.
- `data/splits/milestone_7_split_manifest_v1.jsonl` — versioned eligibility/split manifest for 50 candidates/fixtures.
- `reports/milestone_7_manual_review_queue.csv` — 40 migrated pilot records.
- `reports/milestone_7_fixture_review_queue.csv` — 10 optional placeholder-fixture review items.
- `reports/milestone_7_repository_audit.md`.
- `reports/source_licensing_audit_milestone_7.md`.
- `reports/milestone_7_leakage_and_split_audit.md`.
- `reports/milestone_7_completion_report.md`.
- `scripts/migrate_pilot_datasets.py`.
- `scripts/build_synthetic_development_fixtures.py`.
- `scripts/prepare_dataset_splits.py`.
- `tests/test_milestone7_pipeline.py`.

## Files modified

- `scripts/validate_datasets.py` — added heuristic warnings when inventoried source fact values are not found verbatim in required output fields; translation and normalization can trigger these warnings, so human comparison remains mandatory.
- `scripts/check_annotation_readiness.py` — separate candidate readiness for Task A and Task B, now including the 10 Task B development fixtures.
- `reports/source_registry.md` and `reports/source_approval_matrix.md` — added the two project synthetic source entries as conditional/unresolved; did not approve them.
- `README.md` — added candidate-generation, audit, and split commands.

No existing raw seed or pilot JSONL, v1.0.0 schema, historical audit report, model file, or archive was modified. No existing file was overwritten; all new-output scripts refuse an existing output path.

## Before/after validation

| Audit | Records inspected | Parsed | Passing applicable checks | Invalid | Errors | Warnings |
|---|---:|---:|---:|---:|---:|---:|
| Before migration: 40 seeds + 40 legacy pilots | 80 | 80 | 40 | 40 | 720 | 120 |
| After: 40 candidates + 10 placeholder fixtures + 40 seeds | 90 | 90 | 90 | 0 | 0 | 186 |

The 40 seed records only receive lightweight legacy checks, not full task-schema validation. After migration, structural schema checks passed, but 186 warnings remain for pending review, unresolved source reuse, or heuristic possible missing facts. A passing schema check is not a clinical/language approval.

Existing dataset duplicate audit: all four files had unique record/seed IDs. The 20 Task A seeds had 20 IDs but only one unique `pilot_context` (19 repeated texts). Exact source text was otherwise unique within each pilot/seed file. The separate conservative source-text similarity scan flagged 14 Task A near-duplicate pairs and grouped them; it did not remove records.

## Dataset migration and human review

| Task | Candidate records | Structurally valid | Human reviews complete | Training eligible |
|---|---:|---:|---:|---:|
| Task A — abbreviation resolution | 20 | 20 | 0 | 0 |
| Task B — simplification, primary | 30 including 10 placeholder fixtures | 30 | 0 | 0 |

For Task A, the historical MoHFW URL is still blocked and the pilot's expansion is carried only as an unverified candidate. `verified_meaning` and `resolved_instruction` are null, and the record abstains. The candidate does not claim its expansion is an original MeDAL label.

For Task B, legacy pilot language is preserved as a draft, but the fact inventory is empty, all independent review states remain pending, and source reuse is unknown. The fixture set is labeled project-authored placeholder material and is not clinical data or patient advice. Bengali quality has not been certified.

## Sources, rights, and split results

- Current registry: 0 training-approved sources; 8 pending verification, 1 blocked, 3 conditional, and 2 narrow reference-only decisions.
- The exact old MoHFW seed URL remains blocked because it returned 404 in the previous source check. No replacement was silently introduced.
- MeDAL lists licence `unknown`; underlying abstract rights are unresolved. MTSamples permits educational print/share/link with credit, but that does not establish model training or translation rights. MedMCQA's repository MIT notice does not settle underlying exam question/answer rights. Synthea's Apache-2.0 grant applies to its software; output/export and embedded terminology terms remain to be assessed. See the linked source matrix for evidence and URLs.
- The split manifest covers 50 records: 20 Task A plus 30 Task B including development fixtures. **0 train, validation, or test assignments** were made because permission and human-review gates are unmet. It records individual reasons and 14 near-duplicate pairs.
- Both readiness summaries report schema validity separately from complete provenance, source approval, reviews, flags, and split assignment. Neither task is training-ready.

## Tests and limitations

- `python -m unittest discover -s tests -v` — **17 tests passed**.
- `python -m compileall -q scripts tests` — passed.
- `git diff --check` — passed; Git displayed only expected CRLF-conversion notices for modified text files.
- Candidate validator — **90 parsed, 0 structural errors, 186 warnings**.
- Readiness checker — Task A: 20/20 schema-valid, zero with approved source/review/split; Task B: 30/30 schema-valid, zero with approved source/review/split; overall training readiness: **no**.

Automated span/numeric/negation/source-text checks are heuristics. They cannot prove fact-inventory completeness, interpret medical context, determine whether an abbreviation is correct, establish that English is simpler, or verify that Bengali is natural and clinically equivalent. Text similarity can miss paraphrases and flag benign similar phrasing. Legal/licensing assessments also need appropriate review.

## Manual actions and next milestone

1. Resolve exact source provenance and rights for each source, including copy, translation, model-training, evaluation, commercial and redistribution uses.
2. Have a qualified clinical reviewer verify Task A source evidence/context and the Task B critical-fact inventories and meaning preservation.
3. Have independent English and fluent Bengali reviewers assess readability, grammar, naturalness and clinical faithfulness, documenting role/date/rationale without inventing reviewer identities.
4. Review the 14 Task A near-duplicate pairs, the repeated raw Task A seed context, and all 40 migrated records; decide whether the 10 placeholder fixtures are useful.
5. Record corrections with version history. Keep blocked or unresolved records out of eligible data.
6. After rights and review work, rerun validation/readiness, then create a new versioned split manifest. Training requires a later explicit milestone and separate model/hardware/licence verification.

**Readiness answer:** Task A is ready for qualified source/clinical review as a blocked abstention candidate set. Task B is ready for qualified clinical and language review as a pending candidate set; its 10 additional fixtures are placeholder-only. **Neither dataset is eligible for model training.**
