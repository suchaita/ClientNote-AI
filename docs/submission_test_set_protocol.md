# Independent 100-item submission test set

**Assignment scope:** the PDF requires an independent “own test set of 100 items” but does not say whether it covers Task 1, Task 2, or both. It separately requires an own set of 100 Indian Task 1 items. Do not count those Indian examples as the submission test set. The existing Task B file/schema is only a candidate design and is not claimed to satisfy the assignment until the task coverage is confirmed or the team adopts and documents a cross-task test design. Keep every test item independent from training/validation and preserve each task's own evaluation protocol.

**File:** `data/evaluation/submission_test_task_b_v1.jsonl`  
**Schema:** `schemas/task_b_submission_test_v1.json`  
**Current status:** empty; 0/100 independently sourced and human-labeled test items.

## Curation and sealing steps

1. Select an instruction source only after item-level source, privacy, attribution, copying, translation and evaluation rights are recorded. Preserve exact source text, document type and locator. Do not use a document behind a login/paywall, blocked by robots.txt, real patient data, or a source with unresolved reuse terms.
2. Keep the test collection separate from train/validation paths and Qwen generation inputs. Do not use its source text or reference outputs for prompt tuning, training, batch generation, error-driven changes, or threshold/model selection.
3. Create a source-spanned fact inventory, then independently obtain clinical, English, Bengali, and fact-inventory review. Preserve reviewer roles, dates and correction history. Reference English and Bengali outputs must not be produced or approved by the model being evaluated.
4. Record source and version provenance, generation/authoring method, rights status, duplicate group and issue flags. Keep source text and the notes/reference answers used to label the item with the evaluation artifact, not in training folders.
5. Run exact and near-duplicate comparisons against all train and validation records and within the test set. Group translations, excerpts, paraphrases and same-document records. Any overlap requires source-level adjudication; do not silently remove or relabel it.
6. Freeze and version the 100-item test file, hash it, restrict access until evaluation, and record who sealed it and when. Use it once for final evaluation; publish the test count, exclusions, overlap method and results.

`python scripts/audit_task_b_submission_test.py --test data/evaluation/submission_test_task_b_v1.jsonl --train <train.jsonl> --validation <validation.jsonl>` checks schema, spans, review evidence, source-registry status, duplicate source text and exact/near source-text overlap. It cannot establish clinical correctness, lawful use, semantic equivalence or test-set secrecy. The audit never approves records.
