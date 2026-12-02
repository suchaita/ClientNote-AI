# Task A 100-example location and provenance report

**Audit date:** 2026-12-02  
**Scope:** Repository search of `data/`, `datasets/`, `reports/`, `notebooks/`, scripts and generated/temporary-style folders; input contents were read only. No existing dataset, notebook, script, report, or README was edited. This report, the quality-audit report, and the separate README-section draft are newly created files. The `outputs/`, `experiments/`, root `tmp/`, and root `temp/` folders are absent. No XLSX/XLS files were found. `.git/` and `.venv/` internals were excluded as repository metadata and installed dependencies, not dataset storage.

## Intended 100-example file

- **Path:** `datasets/curation/india_abbreviations_v1.jsonl`
- **Format / size:** JSON Lines, 174,445 bytes.
- **Nonblank records:** 100.
- **Provenance:** The records are AI-assistant-authored synthetic draft contexts placed as hard-coded strings in `scripts/draft_india_eval.py`; running that script serializes those strings and labels into JSONL. The generator itself does not invoke an LLM. It is not copied from MeDAL or another record corpus. The entries cite public reference documents for terminology lookup.
- **Generator:** `scripts/draft_india_eval.py`. The file is already modified relative to Git `HEAD`, and the generator script is currently untracked. The script uses a write operation that can replace its output if run again; it was not run during this audit. The examples have not been approved by a human reviewer: all 100 carry `pending_source_check` and `pending_human_validation`, with no reviewer/date evidence.
- **SHA-256 of the unchanged examples:** `634fc140d2e7aee796db22e93428d13af9cf2180d886f51758d6172e2a54878c`
- **SHA-256 of the generator script:** `255758e8b6a344923691e632cb538024109dda6835ca3014b94949c22289f525`

All 100 were found in the intended file. They have 100 unique IDs and 100 distinct exact context strings. There are 22 abbreviation forms, each with 4 or 5 examples. The independent curation validator reports zero schema errors, zero exact duplicate fingerprints, and zero heuristic near-duplicate pairs; it also reports **0 eligible** because source-reuse approval and human validation are pending. A zero near-duplicate result from the script is not proof that the highly formulaic contexts are semantically independent.

## Other Task A-related files found

| Path | Records / status | Provenance and relation to the 100 |
|---|---:|---|
| `datasets/generated/abbreviation_pilot.jsonl` | 20 | Earlier seed-pilot file; a separate pilot, not the 100-row curation set. |
| `datasets/raw/abbreviation_verified_seeds.jsonl` | 20 | Seed records; their file name is not independent evidence of clinical verification or reuse rights. |
| `data/candidates/task_a_v1_migrated.jsonl` | 20 | Migrated review candidates, all pending/blocked in their metadata; not the 100-row set. |
| `datasets/templates/india_abbreviations_template.csv` | 0 data rows | Empty template. |
| `data/evaluation/submission_test_task_b_v1.jsonl` | 0 | Separate empty Task B test file; not the India set. |
| `reports/milestone_7_manual_review_queue.csv` | 40 total | Mixed Task A/Task B review queue, not the 100-row set. |

`datasets/generated/discharge_pilot.jsonl`, Task B candidates, development fixtures, safety prompts, the MeDAL split manifest, and the archived surgery file were also inventoried; none is the India 100-example file. The root notebook `ClinicalNote_AI_Task_A.ipynb` and notebooks in `notebooks/` do not refer to the 100-row path or its generator. The reference MeDAL notebook concerns MeDAL preparation/evaluation, not these 100 examples.

The legacy `scripts/generate_abbreviation_examples.py` is a separate seed/Qwen pilot route. Its Qwen generation mode is disabled by its own gate and did not create the 100-row curation file. No other matching 100-record Task A dataset was found in repository data, dataset, report, notebook, or generated locations.
