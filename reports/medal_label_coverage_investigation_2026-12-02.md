# MeDAL Label Coverage and Evaluation Strategy

**Investigation date:** 2026-12-02  
**Scope:** Read-only analysis of the existing original `pretrain_subset` split CSVs and the verified `pilot_subset_v1`. No dataset, pipeline, label, split, or model was changed. No model was trained and no data were downloaded.

## Executive findings

The low pilot label coverage is primarily a consequence of taking a second, very small, non-stratified sample from MeDAL's already prepared 5-million-record benchmark subset. The original subset has all 22,555 observed labels represented in each of its 3M/1M/1M splits. The later seed-42 sample retains only 7,166 training labels from 10,000 train records; its 1,000-row test sample has 957 labels. Only 449 of these labels occur in the sampled training rows.

There is no evidence that label formatting caused the coverage result: the source scan found no blank labels, pipe-delimited labels, location/label count mismatches, or distinct raw label strings that collapsed under NFC normalization, trimming, whitespace collapsing, and case folding. For the inspected source files, the pilot analyzer's raw `LABEL` values correspond one-to-one with the target labels used by the reference notebook.

The seed-42 training draw is close to its expected class coverage under uniform random sampling. The problem is chiefly the 10,000-row sample size relative to 3 million training rows and 22,555 classes, not an anomalous seed. The seven duplicate removals during the already completed pilot cleaning reduced covered test examples from 471/1,000 to 470/999; they did not create the coverage gap.

## Dataset structure and label semantics

The local original files are in `F:\Megha\Official\projects\ClinicalNote_AI\datasets\original\pretrain_subset`. Their row counts and sizes match the source split inventory: 3,000,000 train, 1,000,000 validation, and 1,000,000 test rows. The verified pilot is at `F:\Megha\Official\ClinicalNoteAI_cleaned\pilot_subset_v1`.

MeDAL is an abbreviation-disambiguation corpus made by substituting abbreviations for full terms in PubMed abstracts. `TEXT` is the abstract containing a substituted abbreviation; `LOCATION` identifies its position; `LABEL` is the corresponding original long form. The dataset card describes the fields and identifies `test.csv` as the held-out evaluation split. The paper describes a 5-million-example subset divided into 3M/1M/1M splits and a class-aware sampling algorithm that caps class frequencies when constructing that subset. The notebook's `random.seed(42)` sampling is an additional operation applied afterward to create the 10k/1k/1k pilot. [MeDAL dataset card](https://huggingface.co/datasets/McGill-NLP/medal), [original MeDAL paper](https://aclanthology.org/2020.clinicalnlp-1.15.pdf).

The downloaded source CSVs in this workspace have one label and one location per row: all 5,000,000 rows had a non-empty `LABEL`; none had a `|` in `LABEL`; and all had matching `LOCATION`/`LABEL` item counts. The notebook calls `.split('|')` and chooses element zero, but this has no effect on the inspected files. It uses that label as the exact-match target. No label normalization merge was found.

## Original split label frequencies

Counts below treat a label as the normalized target string (NFC, trim, collapse whitespace, case-fold). Normalization did not change any source label identities in these files.

| Original split | Rows | Distinct labels | Labels with 1–5 rows | Labels with 6–10 rows | Labels with 11–50 rows | Labels with 51–100 rows | Labels with >100 rows | Median rows per label | Max rows per label |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 3,000,000 | 22,555 | 0 | 1,349 | 6,651 | 3,413 | 11,142 | 98 | 268 |
| Validation | 1,000,000 | 22,555 | 2,806 | 2,807 | 7,644 | 9,298 | 0 | 33 | 90 |
| Test | 1,000,000 | 22,555 | 2,801 | 2,843 | 7,605 | 9,306 | 0 | 33 | 90 |

Every one of the 22,555 labels occurs in all three original splits. Thus, none of the sampled pilot's test labels is genuinely absent from the **complete original training split**. “Unseen” in the current pilot means absent from its 9,995 sampled training records.

The ten most frequent labels in each original split are tied at the split maximum shown above; the source scan found many ties. Train examples include `hodgkins lymphoma`, `parathyroid hormonerelated protein`, and `lipoperoxidation` (268 rows each). Validation examples include `colorectal adenocarcinoma`, `corpus callosum`, and `craniofacial anomalies` (90 each). Test examples include `stress echocardiography`, `severe mental retardation`, and `electrochemical` (90 each). The full original splits are capped by the source sampling design; they are not a natural-frequency sample of the full PubMed corpus.

## Seed-42 sample and coverage

The recorded manifest and reference notebook agree on `random.seed(42)` followed by `sorted(random.sample(range(split_length), k))`, with `k` = 10,000/1,000/1,000. The index lists recorded in the existing manifest were used to count the historical sampled source rows; no new sample was generated.

| Split | Historical sampled rows before cleaning | Distinct labels before cleaning | Distinct labels after cleaning |
|---|---:|---:|---:|
| Train | 10,000 | 7,166 | 7,165 |
| Validation | 1,000 | 956 | 955 |
| Test | 1,000 | 957 | 957 |

The seed-42 train sample has 4,980 singleton labels, 1,664 labels appearing twice, 520 appearing 3–5 times, and only 2 appearing 6 times. A uniform 10,000-of-3,000,000 draw from the observed original training label frequencies has an expected 7,211.72 distinct labels. The observed 7,166 is about 0.74 approximate standard deviations below that expectation (approximate SD 61.58, ignoring small dependencies between class-inclusion indicators). This does not indicate an unusually poor seed.

Against the cleaned, fixed 999-row pilot test set, a uniform 10,000-row draw from the complete training split is expected to cover about 489 test rows and 466 distinct test labels. The observed result is 470 rows and 449 distinct labels, about 1.2 approximate standard deviations below each expectation using the same marginal-variance approximation. This is consistent with ordinary sampling variation; seed 42 is not a clear outlier.

| Coverage comparison | Test rows covered | Distinct test labels covered | Denominator |
|---|---:|---:|---:|
| Seed-42 pilot before cleaning | 471 | 449 | 1,000 rows / 957 labels |
| Verified cleaned pilot | 470 | 449 | 999 rows / 957 labels |
| Expected with uniform train sample, conditional on cleaned pilot test labels | about 489 | about 466 | 999 rows / 957 labels |

The cleaning removed five train rows, one validation row, and one test row, as recorded in the external pilot audit. It reduced test coverage by one covered test row. It is a minor contributor compared with the second-stage random sampling.

## Seen-label and unseen-label test performance

The BM25 baseline was built from training rows only. On the 999-row test set, the training split contains 470 test examples' gold labels; the remaining 529 rows have gold labels absent from the sampled training rows. The BM25 retriever can only return labels observed in its training index, so it cannot exactly match any of those 529 unseen targets.

| Test subset | Rows | Exact matches | Incorrect | Unresolved | Exact-match accuracy |
|---|---:|---:|---:|---:|---:|
| Gold label seen in sampled train | 470 | 53 | 417 | 0 | 11.28% |
| Gold label absent from sampled train | 529 | 0 | 529 | 0 | 0.00% |
| All test rows (primary pilot result) | 999 | 53 | 946 | 0 | 5.31% |

The seen-only result is a diagnostic, not the headline score. It omits more than half the test rows and would overstate performance for a system trained on this pilot. A separate exact-text comparator has no shared text across the cleaned splits and therefore abstains on all test rows (0/999 exact matches). These results are from the recorded model-free baselines; no untrained or fine-tuned model result exists.

## Root cause assessment

1. **Second-stage random subsampling:** the original benchmark subset has all 22,555 labels represented in train. The notebook's extra 10k sample is only 0.33% of the 3M train split; it retains 7,166 labels. Its test sample is only 0.1% of the 1M test split and contains 957 distinct labels.
2. **Many labels in the small test slice:** 914 of the 957 labels appear once in the 1,000-row seed sample; the other 43 appear twice. A random 10k training subset cannot be expected to cover every one of these classes.
3. **No formatting issue detected:** no empty or pipe-delimited values, no normalization collisions, and no location/label count mismatch were found in the original files or pilot. Raw field counting is not the source of the 449/957 figure for this data.
4. **Duplicate cleaning has little effect:** the seven removed rows changed the test row denominator by one and test coverage by one row.
5. **Retrieval has an additional limitation:** the 5.31% BM25 score is low even within the seen-label subset (11.28%), so label coverage alone does not explain all errors. Exact lexical nearest-neighbor retrieval is a weak classifier for context-dependent, long-form labels.

## Evaluation strategy and sample suitability

The assignment interpretation in the repository describes exact-match evaluation separately for the MeDAL set and the separate India-focused set; it does not specify a seen-label-only test metric. The source card also identifies the original `test.csv` as the held-out evaluation split. Therefore:

- Use the **full original held-out test split** for the primary MeDAL benchmark when rights and compute permit. If only a pilot-scale evaluation is feasible, keep the current 999-row test sample fixed and clearly call the result a pilot estimate from a uniform source-test sample.
- Score **every test row** for primary exact-match accuracy. Report seen-label and unseen-label breakdowns as secondary diagnostics; do not filter the primary denominator to labels observed in the sampled training subset.
- Do not move test examples into training, choose training labels by inspecting the test label list, tune on test results, or replace the existing test subset. Keep the assignment's separate India-focused evaluation independent and separately reported.
- The current pilot is suitable for checking pipeline behavior and documenting the difficulty of a small random sample. Its 9,995 rows and low training-label coverage make it a weak stand-in for the original 3M-row train distribution and unsuitable for a final claim about performance on the original benchmark.
- The existing 10k train subset is a second random sample, not a label-stratified sample. A future training-only sampling policy could allocate examples by labels observed in the original training split, but 10,000 rows cannot represent all 22,555 labels. Stratification might increase the number of distinct training labels, but it does not guarantee better coverage of the fixed test labels. Any such policy must be decided using the training split alone, evaluated on the unchanged validation/test splits, and reported alongside its resulting coverage. The official 3M/1M/1M subset itself was already sampled with a class-aware cap, according to the MeDAL paper.

## Additional preparation and blockers

No additional dataset or download is needed to explain the observed coverage. The local original split files are sufficient for future work, subject to the existing unresolved MeDAL rights decision. Preserve the verified 11,993-row pilot unchanged. For a final training run, decide whether to use the full original training split or a documented train-only pilot sampler; keep validation and test untouched and preserve the original boundaries.

No pipeline changes, resampling, label changes, model training, or test-set replacement were performed as part of this investigation. Any proposed sampler or evaluator change should be reviewed and approved before implementation.

## Sources

- Wen, Lu, and Reddy (2020), [MeDAL paper, ACL Anthology](https://aclanthology.org/2020.clinicalnlp-1.15/), including the 5M subset construction and its class-aware cap.
- [McGill-NLP MeDAL dataset card](https://huggingface.co/datasets/McGill-NLP/medal), for field semantics, split roles, and the unknown dataset license status.
- Repository's read-only assignment interpretation: `reports/milestone_8_assignment_and_readiness.md`.
- Local source files and the existing pilot's `manifest.json`, `audit.md`, and `leakage_analysis.md`; scanned read-only on 2026-12-02.
