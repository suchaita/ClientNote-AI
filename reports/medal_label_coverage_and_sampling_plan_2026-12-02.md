# MeDAL Label Coverage and Sampling Plan

**Status:** Phase 1 investigation complete. No dataset, pipeline, labels, or evaluation split was changed. No training was started.

## Executive summary

The low training-to-test label coverage is primarily a consequence of taking a small random pilot from a very large, long-tailed, multiclass corpus. MeDAL has 22,555 distinct labels in each original split. A 10,000-row random training sample cannot represent most rare labels, even though every label in the full original training split is represented there. The seed-42 result is within ordinary sampling variation and is not evidence of a faulty random seed or label-format defect.

There is a separate, decisive safety issue for the requested label-aware build: exact records in the original training pool overlap the pilot's fixed validation and test sets. The task prohibits using evaluation rows to select training examples, while the existing evaluator rejects exact train/evaluation text overlap. Consequently, a new training subset cannot presently be certified as leak-free and compatible with the unchanged pilot evaluation. I stopped before materializing any candidate dataset. The current pilot remains suitable for exploratory training and evaluation only with its limitations clearly reported; it is not an adequate basis for claiming performance across all MeDAL labels.

## Inputs and scope

This was a read-only analysis of the original MeDAL subset, the existing pilot, its manifest/audit outputs, and the local pipeline scripts. It did not download data, change files in either dataset, modify labels, sample candidate rows, train a model, or alter pipeline code.

The original source splits contain 3,000,000 training rows, 1,000,000 validation rows, and 1,000,000 test rows. The verified pilot contains 9,995 training rows, 999 validation rows, and 999 test rows. The pilot was built from seed-42 random samples and then passed through the existing duplicate-cleaning step.

## 1. Dataset structure and label semantics

The source CSV schema is `ABSTRACT_ID`, `TEXT`, `LOCATION`, and `LABEL`. `LABEL` is the MeDAL target term associated with the abstract; `LOCATION` records the location of the substituted term. The task is term restoration/classification, not ordinary clinical note summarization. For the local source files, labels are single field values: the 5,000,000 scanned rows had no empty labels, pipe-delimited labels, or LOCATION/LABEL arity mismatches.

The assignment's local report evaluates MeDAL and the separate India set independently. It does not specify that MeDAL test rows with labels absent from training should be dropped. The original test split is therefore the evaluation distribution to preserve unless the assignment owner explicitly says otherwise. Relevant dataset references: [MeDAL paper (ClinicalNLP 2020)](https://aclanthology.org/2020.clinicalnlp-1.15.pdf) and [MeDAL dataset card](https://huggingface.co/datasets/McGill-NLP/medal).

## 2. Label frequency distribution in the original splits

There are exactly 22,555 unique labels in each of original train, validation, and test. Full original training contains every label observed in validation and test. The number of records per label is strongly split-dependent because the original corpus construction class-caps examples per label; the source train has substantially more examples per label than validation/test.

| Split | Rows | Labels | Per-label frequency distribution | Median | Maximum |
|---|---:|---:|---|---:|---:|
| Original train | 3,000,000 | 22,555 | 6–10: 1,349; 11–50: 6,651; 51–100: 3,413; >100: 11,142 | 98 | 268 |
| Original validation | 1,000,000 | 22,555 | 2: 522; 3–5: 2,284; 6–10: 2,807; 11–50: 7,644; 51–100: 9,298 | 33 | 90 |
| Original test | 1,000,000 | 22,555 | 2: 515; 3–5: 2,286; 6–10: 2,843; 11–50: 7,605; 51–100: 9,306 | 33 | 90 |

Frequency counts are counts of rows per exact label in each original split. All labels had at least six training examples in the original train split, but many labels are extremely sparse in validation/test and therefore easy to omit in a 1,000-row pilot evaluation.

## 3. Why the pilot has low label coverage

The pilot train has 7,165 labels after cleaning; the pilot test has 957. Only 449 of those test labels occur in pilot training, covering 470 of 999 test records. Thus 550 test records (55.1%) have labels unseen in the pilot train. The imbalance is expected when a small random training sample is drawn from tens of thousands of classes, many with comparatively low source frequency. The pilot test itself also contains many distinct labels because it is sampled from the broad original test distribution.

The seed-42 sample's 7,166 unique train labels before cleaning is close to the random-sampling expectation of about 7,212 (approximately 0.74 standard deviations below the expected value). Against the fixed test distribution, the expected number of covered test records for a 10,000-row random draw is about 489 (approximate SD 16); the observed 470 is about 1.2 SD below that expectation. These are approximate finite-population sampling calculations. They show no unusual seed effect. Changing the seed would move coverage modestly, not resolve the underlying long tail.

The duplicate cleaner removed seven rows from the sampled splits. On the sampled test, coverage was 471/1,000 before cleaning and 470/999 after cleaning. That one-record difference is not the cause of the coverage issue.

## 4. Seed, label formatting, and unseen-label diagnosis

### Seed 42

Seed 42 selected a typical random sample. It did not create the broad coverage gap. A different random seed could yield a somewhat higher or lower number, but would not give reliable representation to the long tail at a 10,000-row training size.

### Formatting inconsistencies

The label audit found no normalization collisions across the original five million rows under Unicode NFC, trimming, whitespace collapsing, and case-folding. The pilot labels match the source values under the same canonicalization checks. No evidence was found that the reported missing labels are mainly alternate spellings, case, or whitespace variants. The unseen pilot-test labels should be treated as genuinely absent from the sampled training split, not silently merged or relabeled.

### Exact overlap safety check

An exact ID/text scan against the original training pool found:

| Fixed pilot evaluation split | Evaluation rows with a matching original-training record | Matching original-training rows |
|---|---:|---:|
| Validation | 297 / 999 | 408 |
| Test | 275 / 999 | 356 |
| Combined | 572 / 1,998 | 764 |

Every match found by ID also had identical `TEXT`; matching by ID, exact text, or both yielded the same matched evaluation-record counts. Some evaluation records appear multiple times in source training, which explains why the raw matched-row count exceeds the distinct matched evaluation count.

This is not proof the existing pilot itself leaks: its own train/validation/test audit reports no overlap among the pilot splits. It does mean that selecting new rows from the original training pool independently of evaluation data can reintroduce records that are already in the fixed pilot validation/test. Excluding those records would require consulting the evaluation records to choose training rows, contrary to the task's explicit rule. The existing trainer also rejects exact train/test text overlap. Therefore no final label-aware CSVs were written.

## 5. Seen-label versus unseen-label test performance

The existing BM25 baseline has 53 exact matches among 999 pilot test records: **5.31% overall**.

| Test group | Rows | BM25 exact matches | Exact-match accuracy |
|---|---:|---:|---:|
| Target label represented in pilot train | 470 | 53 | 11.28% |
| Target label absent from pilot train | 529 | 0 | 0.00% |
| All pilot test rows | 999 | 53 | 5.31% |

The seen/unseen split is a diagnostic breakdown, not a replacement headline metric. Because this BM25 candidate system can only return labels present in its training index, zero accuracy on unseen labels is structurally expected. Report the full fixed test score as primary and include seen/unseen scores as secondary context. Do not compare a seen-only score as if it represented the original held-out distribution.

## 6. Candidate sampling comparison (planning estimates only)

The following are expected coverage or deterministic label quota allocations computed from original training label counts. No candidate rows were selected or written, so these are planning figures, not measured dataset audits or model results.

| Training rows | Random sample: expected labels represented | Random sample: expected singletons | Equal per-label allocation: labels represented | Hybrid allocation: labels represented |
|---:|---:|---:|---:|---:|
| 50,000 | 15,656 (69.4%) | 4,333 | 22,555 (100%), 2–3 rows/label | 22,555 (100%), 2–3 rows/label |
| 100,000 | 18,343 (81.3%) | 3,463 | 22,555 (100%), 4–5 rows/label | 22,555 (100%), 2–7 rows/label |
| 250,000 | 20,945 (92.9%) | 2,149 | 22,555 (100%), 6–12 rows/label | 22,555 (100%), 2–18 rows/label |
| 500,000 | 22,052 (97.8%) | 1,064 | 22,555 (100%), 6–25 rows/label | 22,555 (100%), 5–35 rows/label |

The equal allocation gives labels nearly equal weight and can discard much of the original class-frequency distribution. The hybrid planning option first guarantees two examples per label, then allocates remaining rows proportional to the square root of source frequency, capped at source availability. This moderates dominance by common labels while retaining more frequency signal. If a safe rebuild is later authorized and the evaluation-split conflict is resolved without using held-out data for example selection, 100,000 hybrid rows are a practical first candidate: the quota plan represents all 22,555 labels with 2–7 rows each. This recommendation is conditional and does not claim an accuracy improvement.

Storage estimates based on the source train's average CSV row size are approximately 59 MB, 118 MB, 295 MB, and 590 MB uncompressed for 50k, 100k, 250k, and 500k rows, respectively. Compression estimates are rough extrapolations from the pilot archive and will vary with selected text. No output dataset was created at the proposed destination.

## 7. Suitability and recommended evaluation strategy

### Current pilot

The current pilot is suitable for pipeline smoke checks and exploratory baseline/model work if all results are described as pilot results. It is weak for estimating broad label-aware performance: over half its test records have labels unseen in the pilot train, and the test has only 999 examples. The observed 5.31% BM25 exact-match score should be interpreted on that complete fixed pilot test, with the seen/unseen breakdown above.

For assignment reporting, retain the complete original held-out test distribution and report overall metrics as primary. Report seen-label and unseen-label slices as supplemental diagnostics, along with the number of rows in each slice. Never drop unseen-label test cases from the primary score. Use validation only for development/model selection and the fixed test only for final evaluation. Keep the separate India-set evaluation separate as required by the assignment.

### Label-aware training sample

A label-aware training subset could improve class representation, but its test performance must be assessed against the same untouched original test distribution to preserve comparability. Under the present constraints and discovered overlap, there is no compliant way to build that subset from the original pool while both (a) not consulting validation/test during train selection and (b) guaranteeing zero exact overlap with the pilot's fixed validation/test. Do not create a seen-label-only test or move test rows into training to make coverage appear better.

If the assignment owner permits a protocol change, the defensible options are to use the full original official split structure for a new experiment, or authorize a documented leakage-exclusion procedure that consults fixed evaluation records. The latter would expressly relax the current rule and should be approved before any build. Until then, retain the current pilot and its original splits unchanged.

## 8. Additional preparation required

No label repair or normalization is indicated. No extra dataset download is needed. The pilot manifest and original splits should remain as they are. The only prerequisite for the requested larger label-aware training artifact is resolution of the fixed-evaluation overlap conflict and approval of a compliant split protocol. Once resolved, a new output directory can be built without overwriting the verified pilot; then row counts, label coverage, duplicates, schema, and cross-split leakage should be audited before training.

## 9. Actions taken

- Read and analyzed existing source, pilot, manifest/audit, and pipeline artifacts.
- Computed descriptive label counts, pilot coverage, seen/unseen baseline breakdown, source-train exact overlap, and candidate quota expectations.
- Added this report only.
- Did not edit either dataset, resample or replace test, alter labels, change pipeline code, download data, train a model, or commit changes.
