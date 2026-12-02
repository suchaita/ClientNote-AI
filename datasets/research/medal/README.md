# MeDAL research-only holding area

MeDAL remains subject to unresolved source/licensing review. Keep raw and cleaned files outside this repository; do not commit source datasets, output CSVs, archives, or temporary indexes.

## Original Colab duplicate-removal policy

`scripts/clean_medal_dataset.py` processes train, validation, and test in that priority order and retains the first record in source row order. It removes subsequent records when the exact `ABSTRACT_ID` or exact `TEXT` has already appeared in a retained record. It does not normalize text, apply content filters, change labels, or reassign splits. CSV blank lines and missing fields follow the Colab CSV loader; whitespace-only text remains a literal value. All source columns and field values are written unchanged to CSV outputs. A temporary disk-backed SQLite index limits memory consumption for large files.

Use a new output directory; the earlier output must not be replaced before review and explicit approval:

```powershell
python scripts/clean_medal_dataset.py `
  --input-dir "F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset" `
  --output-dir "F:\Megha\Official\ClinicalNoteAI_cleaned\colab_algorithm_v2" `
  --create-zip
```

Run the independent read-only analyzer separately:

```powershell
python scripts/analyze_medal_split_leakage.py `
  --input-dir "F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset" `
  --report "reports\medal_split_leakage_original_cell28_2026-12-01.md"
```

The original `ClinicalNote_AI_Task_A(demo).ipynb` is the reference: Cell 10 samples 10,000/1,000/1,000 rows; Cell 24 performs initial checks, Cell 26 removes duplicates by exact ID/TEXT sets with train → validation → test priority, and Cell 28 repeats the leakage checks. The full-data script applies Cell 26 to all rows rather than only the notebook sample. The actual raw-data report is `reports/medal_split_leakage_original_cell28_2026-12-01.md`; it found substantial exact ID and TEXT overlap across every split pair. The revised cleaner has not been run on the full dataset, so no cleaned-data leakage claim is made. Its Markdown report shows duplicate IDs and text within splits, unique counts, and pairwise cross-split overlaps. It detects exact matches only, not semantic or near-duplicate leakage. A zero-overlap report is required before describing a dataset as free of exact cross-split leakage; even then, it does not establish licensing, clinical correctness, or training eligibility.

The previously generated `F:\Megha\Official\ClinicalNoteAI_cleaned\pretrain_subset_2026-12-01` output used an earlier cleaning rule that deduplicated `(ABSTRACT_ID,TEXT)` pairs only within splits. It is intentionally left unchanged and must not be treated as output from the Colab Cell 26 policy. See [the dated audit](../../../reports/medal_cleaning_audit_2026-12-01.md).
