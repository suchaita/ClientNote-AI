# Dataset Recovery and Preparation Inventory — 2026-12-02

## Storage locations

- Code repository: this Git workspace.
- External dataset root: `F:\Megha\Official\projects\ClinicalNote_AI\datasets`.
- Recovered source files were read-only inputs. New MeDAL outputs are in a separate versioned directory on F:.
- The recovered MeDAL JSONL hashes matched the existing cleaning manifest during preparation.

## MeDAL source inventory

| File | Bytes | Rows | Format / role |
|---|---:|---:|---|
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset\train.csv` | 3,541,556,520 | 3,000,000 | Original source train CSV |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset\valid.csv` | 1,180,795,804 | 1,000,000 | Original source validation CSV |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset\test.csv` | 1,180,152,075 | 1,000,000 | Original source test CSV |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\ClinicalNoteAI_cleaned\pretrain_subset_2026-12-01\train.jsonl` | 3,167,966,919 | 2,531,051 | Previously cleaned train; reused |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\ClinicalNoteAI_cleaned\pretrain_subset_2026-12-01\validation.jsonl` | 1,199,790,196 | 940,534 | Previously cleaned validation; reused |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\ClinicalNoteAI_cleaned\pretrain_subset_2026-12-01\test.jsonl` | 1,193,236,667 | 940,256 | Previously cleaned test; reused |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset.zip` | 2,068,022,776 | — | Original archive; left unchanged |
| `F:\Megha\Official\projects\ClinicalNote_AI\datasets\ClinicalNoteAI_cleaned\pretrain_subset_2026-12-01\cleaned_medal.zip` | 1,870,092,503 | — | Prior cleaned archive; left unchanged |

The original CSV columns are `ABSTRACT_ID`, `TEXT`, `LOCATION`, and `LABEL`. The cleaned JSONL fields are `abstract_id`, `text`, `location`, `label`, `original_split`, and `source_row_number`. `LOCATION` is a zero-based whitespace-token index; the target abbreviation is extracted from that token. For example, the first inspected record points to `TAC` with expansion `transverse aortic constriction`.

The previous within-split cleaning retained 4,411,841 rows and removed 588,159 duplicate `(ABSTRACT_ID, TEXT)` records. Its manifest also recorded 525,128 cross-split duplicate identities. The new preparation verified all three cleaned JSONL SHA-256 values against that manifest, then removed cross-split sentence/ID overlaps with priority **test → validation → train** and excluded conflicting labels for the same normalized sentence and target abbreviation.

## Final MeDAL dataset

Location: `F:\Megha\Official\projects\ClinicalNote_AI\datasets\ClinicalNoteAI_cleaned\final_medal_v1_2026-12-02`.

| Output | Rows / entries | Bytes |
|---|---:|---:|
| `train.csv` | 200,000 | 225,721,702 |
| `validation.csv` | 25,000 | 28,989,164 |
| `test.csv` | 25,000 | 29,449,542 |
| `label_distribution.csv` | 22,552 selected pairs | 757,940 |
| `split_manifest.csv` | 250,000 | 28,199,704 |
| `dataset_statistics.json` | — | 3,598 |
| `cleaning_audit.md` | — | 997 |
| `label_coverage_report.md` | — | 544 |

Total output size is about **313 MB**. The sample uses seed 42 and 80/10/10 split sizes with a deterministic square-root frequency allocation and one-per-pair floor where the split supports it. Selected label/pair coverage: **22,552 train, 22,529 validation, 22,551 test**. The run checked that no normalized sentence crossed splits and that required fields were non-empty. It excluded 5,499 conflicting sentence/abbreviation groups (5,289 candidate rows) and did not invent replacement labels.

This is structural preparation only. The official MeDAL card still labels the dataset licence unknown and points to PubMed/NLM material; NLM notes that some abstracts may be copyrighted and advises users to resolve rights for reuse. The source registry therefore keeps MeDAL content training rights unresolved; the prepared data is **not authorized for training yet**.

## Task B inventory and decision

The external dataset directory contains no MTSamples download or approved bilingual Task B corpus. The repository has 20 migrated Task B candidates and 10 placeholder-only development fixtures. The new preparation script inspected the 20 candidates and wrote empty train/validation/test CSVs plus statistics, an exclusion queue, and audit/source-register reports under `datasets/processed/task_b_v1/`. All 20 were excluded because they have no approved split assignment, no source reuse approval, unresolved flags, and incomplete clinical, English, Bengali, and fact-inventory review.

The official MTSamples page, checked 2026-12-02, lists 108 Discharge Summary examples among its user-contributed reference reports, says samples may not be complete or error-free, and permits print/share/link for educational purposes with credit. It does not state permission for ML training or translation/localization. MTSamples is not discarded as a potential source; its content remains excluded until the rights-holder grants the needed uses. The existing 20 synthetic records are not promoted because their clinical and language reviews remain pending.

The 20 records are available in `datasets/processed/task_b_v1/task_b_review_queue.csv` for independent review; the train, validation, and test CSVs remain empty. Synthea was assessed but not run: its Apache-2.0 software can generate synthetic records, but it is U.S.-oriented and does not provide reviewed bilingual discharge instructions; export/terminology rights need separate screening. See `task_b_synthea_assessment.md`.

## Task A Indian evaluation collection

`datasets/curation/india_abbreviations_v1.jsonl` now contains **100 synthetic draft records** spanning 22 abbreviation forms, including OD, BD, TDS, QID, HS, SOS, and PRN. All records have unique IDs, no exact duplicate contexts, and no validator-flagged near-duplicate pairs. Proposed expansions were checked against the recorded ICMR, Kerala SHSRC, or WHO reference entries, but all 100 remain pending independent clinical review and source-rights confirmation; **0/100 are eligible for final evaluation or training**. See the annotation notes, reference register, label distribution, and validation report in `datasets/curation/`.

The read-only label comparison in `reports/medal_label_gap_final_v1_2026-12-02.md` identifies 3 train, 26 validation, and 4 test expansions absent from final-v1. The sampler retained all available post-decontamination pairs. The report lists each missing label and its source-split frequency; absent labels were filtered before sampling or were absent from the relevant source split. Per-label attribution between overlap/dedup and conflict filtering is not recoverable from the aggregate final-v1 audit, so no individual filter cause is asserted beyond source-split absences.

## Reproduction commands

From the repository root in PowerShell, use a new output version if changing the dataset; the script intentionally refuses to overwrite an existing output:

```powershell
.\.venv\Scripts\python.exe scripts\prepare_medal_dataset.py `
  --data-root "F:\Megha\Official\projects\ClinicalNote_AI\datasets" `
  --output-dir "F:\Megha\Official\projects\ClinicalNote_AI\datasets\ClinicalNoteAI_cleaned\final_medal_v2" `
  --total-rows 250000 --seed 42

.\.venv\Scripts\python.exe scripts\prepare_task_b_dataset.py `
  --input "data\candidates\task_b_v1_migrated.jsonl" `
  --manifest "data\splits\milestone_7_split_manifest_v1.jsonl" `
  --output-dir "datasets\processed\task_b_v2"
```

The full local test suite on 2026-12-02 passed **48 tests**. No model training or inference was run.
