# Milestone 8 — Completion and Remaining Work

**Reviewed:** 2026-12-01  
**Scope:** dataset readiness audit, independent curation/test-set foundation, gated Qwen teacher workflow, SFT export gate, and evaluation planning.  
**Training/inference:** not run.

## Progress against the milestone

| Area | Completed | Still outstanding |
|---|---|---|
| Repository and assignment audit | Read-only repository review and original assignment DOCX review; archive excluded. | Resolve assignment owner's ambiguity about whether the separate 100-item submission test is Task B only or spans both tasks. |
| Task A Indian abbreviation set | Versioned schema, template, curation instructions and read-only quality/near-duplicate audit are implemented. | Curate 100 distinct, source-verified examples; obtain independent human review; preserve a separate Task A evaluation split. Current count: **0/100**. |
| Task B submission test | Separate schema, empty JSONL destination, template, test-set protocol and train/validation collision auditor are implemented. | Collect and independently label the set; create the agreed held-out set. Current count: **0/100**. |
| Qwen teacher drafts | Versioned prompt, explicit model/revision, rights and registry gate, local-only default, hardware check, raw-attempt schema/audit, append/resume behavior and review-pending status are implemented. | No source currently passes rights gates. Confirm the selected teacher against the assignment, exact revision, license and hardware before any inference. **0 drafts generated.** |
| Dataset preparation and SFT | Exporter accepts only fully reviewed, rights-cleared, split-assigned Task B records, excludes test, and refuses empty/overwriting exports. | No eligible records exist; no training export produced. Resolve source rights, curate/review data, and obtain split assignments. |
| Evaluation | Task A exact-match and Task B clinical/language metrics, review rubric, baselines and adversarial-test protocol documented. | Labels and models are unavailable; no evaluation or inference was run. |
| Hardware/model readiness | Local environment checked; chosen student remains Gemma 4 E2B IT. Assignment and model-card memory/size evidence is recorded in the readiness report. | Local host has no detected NVIDIA tooling and no installed PyTorch/Transformers. Verify Colab GPU/VRAM, actual training peak memory, CPU throughput, exact licenses/access, and Gemma compatibility with the assignment's <=8 GB constraint before fine-tuning. |

## Verified counts and checks

- Source registry: **15 decisions; 0 approved for training**. MeDAL, MTSamples and MedMCQA reuse terms remain unresolved; reference and conditional sources remain restricted to their recorded roles.
- Existing migrated candidates: **20 Task A and 20 Task B**, all still pending/blocked for provenance, review, and/or source-rights reasons. The additional 10 records are software placeholders and are not clinical data.
- Indian curation: **0 distinct eligible records out of 100**.
- Separate submission test set: **0 fully reviewed records out of 100**; the current Task B schema is only a candidate until task coverage is decided.
- Qwen raw attempts: **0**. No model was loaded, downloaded, or called.
- Training-approved records/exports: **0**. No Gemma training was started.
- `python -m unittest discover -s tests -v`: **23 tests passed**.
- `python -m compileall -q scripts tests`: passed.
- `git diff --check`: passed (Git only warned about line-ending normalization on four modified files).
- Dataset validator over the existing migrated and development-fixture inputs: **50 non-empty lines; 50 parsed; 50 passed applicable structural checks; 0 invalid; 106 warnings**. Warnings represent outstanding review/provenance and eligibility conditions; schema validity does not establish clinical quality or approval.
- Empty curation audit: 0 records, no structural errors, target unmet.
- Empty test-set audit against candidate files: 0 test records, no overlap detected, test-set readiness false.
- SFT exporter was exercised against existing Task B candidates: **0 eligible**, so it wrote no export.
- Qwen plan-only behavior was checked with an empty temporary input: **0 eligible**, no model load/download/inference, and no output write.

## Model and source decisions still needing evidence

The current project choice remains `google/gemma-4-E2B-it`; no replacement was made. The model evidence recorded in the readiness report distinguishes its 2.3B effective parameters from 5.1B total parameters. Public memory estimates are not measurements and do not prove an 8 GB LoRA/QLoRA training run will fit. Measure actual peak GPU use in the intended Colab runtime before training.

The existing teacher setting remains Qwen2.5-1.5B unless the project owner changes it after reviewing assignment fit. The assignment gives 7B–14B examples; Qwen2.5-1.5B is therefore an unresolved assignment mismatch, and its published card reports about 1.54B parameters. The gated generator requires a model ID and pinned commit explicitly and does not silently switch the teacher.

No dataset license was upgraded by this milestone. Verify the exact release, underlying text rights, training, translation/adaptation, processing and evaluation permissions for each source, and retain source/version/section/access-date evidence in the registry. Synthea-derived content must continue to be identified as synthetic and retain generation configuration and transformations.

## Files added or changed

Milestone 8 adds schemas under `schemas/`, empty destinations and templates under `datasets/` and `data/evaluation/`, the research-only MeDAL note, versioned Qwen prompt, curation and evaluation protocols, source/readiness documentation, gated scripts for curation audit, test-set audit, Qwen raw audit/generation and approved-only Task B SFT export, and example Gemma/evaluation configs. The README, source registry, source approval matrix, annotation-readiness checker and its test suite were updated. Details and links are in `milestone_8_assignment_and_readiness.md`.

The empty JSONL files and CSVs are templates/destinations, not generated examples. Existing seeds, pilots and historical schemas were not edited. `data/raw/archive.zip` and any extracted archive were not opened.

## Completion decision

The safe infrastructure and planning work is complete. Dataset population, source approval, inference, model compatibility measurements, training exports, Gemma fine-tuning, and final evaluation remain blocked on rights evidence, human-reviewed data, hardware verification, and the assignment's test-set scope clarification. No example is automatically approved, and **training eligibility has not been established**.
