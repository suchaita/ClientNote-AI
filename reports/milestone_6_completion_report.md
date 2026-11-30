# ClinicalNote AI — Milestone 6 Completion Report

**Completed:** 2026-12-01  
**Branch at start:** `main`  
**Working tree at start:** clean  
**Disposition:** Documentation and read-only readiness tooling complete. No records are approved for training.

## Files created or modified

**Created**

- `reports/source_approval_matrix.md`
- `reports/milestone_6_completion_report.md`
- `docs/task_a_annotation_guidelines.md`
- `docs/task_b_annotation_guidelines.md`
- `docs/human_review_workflow.md`
- `docs/dataset_split_policy.md`
- `docs/annotation_metadata_template.md`
- `scripts/check_annotation_readiness.py`
- `tests/test_annotation_readiness.py`

**Modified**

- `reports/source_registry.md` — appended a dated, machine-readable decision supplement; existing source IDs and earlier registry content were retained.
- `README.md` — added links to Milestone 6 documents and readiness-check instructions.

The v1.0.0 schemas and the existing dataset validator were not changed. No seed or pilot JSONL file was edited.

## Source-by-source research results

Official terms, dataset cards, repository license files, and government/WHO pages were checked on 2026-12-01. This is web research only, not a dataset download. Detailed use-by-use analysis and citations are in the [source approval matrix](source_approval_matrix.md); the [source registry](source_registry.md) preserves the old IDs and records machine-readable decisions.

| Source | Current decision | Key finding |
|---|---|---|
| MeDAL (`src-medal`) | `pending_verification` | The official Hugging Face card says licence `unknown`, describes abstract text, and reports a 7.3 GB dataset. MeDAL's model/code terms do not clear underlying PubMed abstract rights; NLM says abstracts may be copyrighted by publishers/authors. No blanket model training, translation, or redistribution permission was verified. |
| India-focused 100 items (`src-india-100`) | `pending_verification` | This collection has not been created. Every item needs its own sourced meaning, locator, rights review, and split. The MoHFW MDDS link cited by current seeds returned 404. |
| MedMCQA (`src-medmcqa`) | `pending_verification` | The repository contains an MIT file for “Software and associated documentation”; its scope over the exam question/answer content and upstream exam material is unclear. It remains supporting context only and is not a simplification-pair source. |
| MTSamples (`src-mtsamples`) | `pending_verification` | Its site permits educational printing/sharing/linking with notice and credit, but does not explicitly grant model training or translation rights. A related Microsoft corpus NOTICE says “Do Not Translate or Localize”; its applicability needs rights-holder clarification. MTSamples also says reports are user-contributed and may be incomplete or erroneous. |
| Synthea (`src-synthea`) | `conditional` | Apache-2.0 applies to generator software. Any later output still needs export-format and embedded-terminology review, plus version/configuration/seed/transform lineage. Derived notes must be labelled synthetic and derived. |
| WHO guidelines (`ref-who-guidelines`) | `pending_verification` | Many WHO publications since 2016 use CC BY-NC-SA 3.0 IGO, but the individual publication notice, third-party content, non-commercial status, and share-alike implications must be checked. Commercial use requires permission. |
| ICMR (`ref-icmr`) | `pending_verification` | Website policy permits accurate reproduction with prominent acknowledgement but excludes third-party material. It does not settle each document's translation, derivative, training, commercial, or redistribution terms. |
| MoHFW (`ref-mohfw`) | `pending_verification` | Terms vary by document/portal. No specific guideline was approved; the old seed-linked MDDS URL is unavailable and remains a separately recorded blocked source. |
| RxNorm (`ref-rxnorm`) | `approved_reference_only` | Narrowly allows human lookup of NLM-created native identifiers/names. Full releases need UMLS terms and may contain restricted source vocabularies; RxNorm is US-centric. This is not dataset/training approval. |
| WHO ICD-10 (`ref-icd10-who`) | `approved_reference_only` | Narrowly allows human lookup in the Version 2019 browser. Incorporating, modifying, translating, or redistributing classification content needs the applicable ICD-10 licence. ICD-10 is not ICD-11. |
| NLM PubMed terms (`ref-nlm-pubmed-terms`) | `pending_verification` | NLM is a rights-screening reference, not a content source. It says it does not own PubMed abstracts; article rights may remain with publishers/authors. |
| Seed-linked MDDS PDF (`ref-mohfw-mdds-seed-link`) | `blocked` | The exact recorded URL returned 404, preventing document/version/terms verification. It was not silently replaced. |

There are **zero sources approved for training**. There are two narrowly scoped `approved_reference_only` decisions, one conditional source, one blocked source, and eight pending-verification sources. No legal conclusion or permission was fabricated.

## Annotation and review foundations

- **Task A:** the guide specifies full-context review, exact target spans, sourced candidates, context-specific resolution or abstention, original-label separation, exact target-only replacement, MeDAL split isolation, and reviewer role/date/rationale. It includes fictional fixture examples only.
- **Task B:** the guide defines document-type screening, source rejection conditions, complete fact inventory/spans, plain English at approximately a 13-year-old reading level, patient-friendly Bengali review, and preservation of all listed clinical facts. Four separate reviews are required: clinical fidelity, English quality, Bengali quality, and fact-inventory completeness.
- **Human review:** the workflow assigns screener, rights approver, annotator, clinical/English/Bengali/fact reviewers, and final curator duties. It covers disagreement, correction history, abstention/rejection, independence, and an explicit non-automatic eligibility gate.
- **Splits:** Task A preserves MeDAL's original splits and proposes 70/15/15 for the India set with source-group isolation. Task B proposes a source-group 70/15/15 allocation. Both keep translations, paraphrases, excerpts, and duplicates with their source group; test material is held out. No existing records were assigned to splits.
- **Metadata:** both examples in `annotation_metadata_template.md` were parsed and checked against the current schemas and the existing validator. Split assignments are explicitly external to v1.0.0 JSONL and belong in a separate versioned manifest.

## Tests and audit results

- `python -m unittest discover -s tests -v` — **13 tests passed** (5 readiness/template tests and 8 dataset-validator tests). They use abstract fixtures or the current repository; no fake clinical dataset records were added.
- `python -m py_compile scripts/check_annotation_readiness.py scripts/validate_datasets.py tests/test_annotation_readiness.py tests/test_dataset_validator.py` — passed.
- `git diff --check` — passed; Git printed only a line-ending normalization notice for `reports/source_registry.md`.
- Existing validator, read-only, over the four seeds/pilots: **80 records parsed; 40 passed applicable legacy seed checks; 40 pilot records failed v1.0.0; 720 errors and 120 warnings**. No duplicate IDs or exact source-text duplicates were reported in the earlier audit. The status report is [`dataset_validation_audit_2026-12-01.md`](dataset_validation_audit_2026-12-01.md).
- Readiness checker: **12 source rows** (8 pending, 1 blocked, 1 conditional, 2 reference-only, 0 approved). All required documents are present. It reports 20 Task A and 20 Task B pilot records; zero are v1.0.0, zero have permitted complete provenance, zero have clear issue flags or recorded reviewer roles/dates, and all remain pending. No approved split manifest exists.
- The readiness checker exits **1**, as designed, because training readiness is not established.

## Training eligibility and limitations

Training readiness has **not changed**: no seed or pilot is training-approved, and no current source is approved to supply training data. Required source rights, v1.0.0 conformity, complete provenance, independent human reviews, issue resolution, and approved split assignment remain unmet.

The checker reads explicit decisions in the registry and visible pilot status fields; it cannot verify that a licence interpretation is correct, that a reviewer is qualified, that clinical facts are complete, that Bengali is safe, or that test leakage is absent. Passing schema checks never establishes clinical safety. Source decisions need owner/legal review where identified above. MTSamples translation needs clarification; MeDAL/MedMCQA content rights need confirmation; WHO/ICMR/MoHFW use must be resolved for each actual document; Synthea output terms remain conditional.

## Scope confirmation

- No MeDAL, MTSamples, MedMCQA, Synthea, or other dataset was downloaded.
- `data/raw/archive.zip` was not opened or extracted.
- No clinical examples were generated; no new training examples or model exports were created.
- Raw seeds and generated pilots were read-only and remain unapproved.
- No source reuse status or review status in a dataset record was changed.
- No Qwen or Gemma weights were downloaded; no inference or training was run.
- No real patient data was used.

## Recommended next step

Before any data ingestion, resolve the source-owner/licence questions recorded for MeDAL, MedMCQA, MTSamples translation/training, and the exact India-focused reference materials. Then obtain human review of the current pending pilots and only after approval design an explicit v1.0.0 migration plan and split manifest. Do not begin Milestone 7 until this milestone and the required rights decisions are reviewed.
