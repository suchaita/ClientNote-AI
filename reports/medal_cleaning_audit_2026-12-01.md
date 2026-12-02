# MeDAL earlier-cleaner real-data audit — 2026-12-01

> **Superseded for the Colab Cell 26 policy.** These counts came from the earlier `(ABSTRACT_ID,TEXT)` within-split cleaner. The outputs were left untouched; do not treat this as verification of the revised algorithm.

## Inputs and outputs

- Raw directory: `F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset`
- Input format: three UTF-8 CSV split files, header `ABSTRACT_ID,TEXT,LOCATION,LABEL` (accepted case-insensitively)
- Output directory: `F:\Megha\Official\ClinicalNoteAI_cleaned\pretrain_subset_2026-12-01`
- Output files: split JSONL, `manifest.json`, `audit.md`, and `cleaned_medal.zip`
- The cleaner streamed rows; it did not keep entire splits in memory.

## Results

| Split | Original | Cleaned | Removed | Removal reasons |
|---|---:|---:|---:|---|
| Train | 3,000,000 | 2,531,051 | 468,949 | duplicate `(abstract_id, exact text)` |
| Validation | 1,000,000 | 940,534 | 59,466 | duplicate `(abstract_id, exact text)` |
| Test | 1,000,000 | 940,256 | 59,744 | duplicate `(abstract_id, exact text)` |
| **Total** | **5,000,000** | **4,411,841** | **588,159** | **within-split duplicates** |

Cross-split overlaps: **525,128 identities**. They were reported in the manifest for review and were not removed or moved. All rows retained original split assignments. No other removal reasons were recorded.

The supplied reference counts (10,000/1,000/1,000 to 9,995/999/999) were **not reproduced**. The actual files contain 5,000,000 rows, and the source revision behind the 12,000-row reference has not been identified. Cleaning rules were not changed to force the reference counts.

## Integrity checks

- SHA-256 hashes of all three raw CSVs after cleaning match the pre-run hashes recorded in the manifest; raw files remained unchanged.
- The generated ZIP passed CRC integrity validation. All three JSONL members were read from the archive and parsed; counts matched the manifest.
- The source directory still contains an empty extensionless file named `python` (0 bytes). It is not one of the expected MeDAL split files and was not created or modified by the cleaner. Its contents cannot reveal its origin; determining exactly why it was created requires shell/process history that is not available from the file itself. It was left untouched.
- Structural validation does not establish clinical correctness, source licensing, or training eligibility. MeDAL reuse approval remains separate.

