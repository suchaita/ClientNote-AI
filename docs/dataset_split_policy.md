# Dataset Split and Leakage Policy

**Scope:** Proposed policy for future data preparation. No existing records are assigned or moved by this document.

## Principles shared by both tasks

- Keep Task A and Task B in separate datasets, manifests, metrics, and decisions.
- Split by original source document, patient-independent source group, and duplicate/near-duplicate cluster—not by JSONL line.
- Keep every translation, simplification, paraphrase, excerpt, and augmentation derived from one source in the same split.
- Preserve source-defined benchmark splits. Record dataset release, split version, deterministic random seed, grouping algorithm/version, and assignment date in a separate split manifest.
- Do not use test material for prompts, generation, training, threshold selection, error-driven prompt edits, or manual tuning. Evaluation set outputs and labels stay access-controlled until final evaluation.
- Keep source benchmark records distinguishable from project-derived annotations and synthetic records.

## Task A

### MeDAL

- MeDAL's original train partition is a potential training partition only after source and content rights are approved.
- Its original validation partition is reserved for model selection only after rights approval.
- Its original test partition is held for final evaluation only. It must never enter prompts, generation, training, error analysis that changes the system, or manual tuning.
- Preserve the original split field and record source release/version. Never re-randomize the benchmark's original partitions.
- Derived full-context/resolved-instruction annotations stay linked to the source record and inherit its split. A derived label does not replace the original labelled answer.

### India-focused 100-item collection

Proposed allocation: **70 train / 15 validation / 15 test**. This keeps most of the small collection available to learn local abbreviation patterns while retaining nontrivial development and held-out checks. It is a proposal only; ambiguity and source grouping may require changing these counts.

- Split by source document/reference family and context/template cluster. Keep variants of the same shorthand, copied instruction, or generated context together where they could reveal an answer.
- Keep source IDs, original source labels, and project-derived annotations distinguishable.
- Keep the 15-item test subset out of all prompt design, generation seeds, manual tuning, and training. If the source-family groups do not support this split without leakage, use fewer items or report the limitation rather than splitting near duplicates apart.

## Task B

For a small initial dataset, propose **70% train / 15% validation / 15% test**, rounded at the source-group level. Use whole-source groups; do not promise exact ratios if the number or size of independent groups is too small. A final held-out test group must remain untouched through prompt/model selection.

Group together all records from the same source document and any excerpt, simplified English version, Bengali translation, paraphrase, synthetic derivative, or repeated template. When exact source identity is missing, group conservatively by normalized text and semantic/near-duplicate review. Random line-level splitting is unsafe because translated or lightly paraphrased versions can otherwise appear in both training and test sets.

The split manifest should include task, record ID, source document/group ID, duplicate group, split, source dataset release, split-policy version, algorithm/version, random seed, date, and reviewer/curator role. For a future randomized split, use a recorded fixed seed (proposed default `2026`) and publish the grouping decisions internally. Do not assign existing records during this milestone.

## Leakage checks before freezing a split

- Exact text duplicate scan on source text and all derived text.
- Near-duplicate review across splits for normalized strings, overlapping excerpts, shared source lineage, and repeated templates.
- Verify that both languages and every derivative remain with their source group.
- Verify source-defined test partitions have not been mixed with project train/validation records.
- Re-run checks after any correction, regrouping, or new source import; version the manifest rather than silently editing the old one.
