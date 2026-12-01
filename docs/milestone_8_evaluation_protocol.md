# Milestone 8 Evaluation Protocol

This protocol follows the assignment's two tasks and prioritizes Task B. Keep Task A exact-match scores separate from Task B clinical and language scores. Never use the submission test set to tune prompts, generate data, train, select thresholds, or decide corrections.

## Task A

- Report exact-match expansion accuracy separately for MeDAL's original held-out split and the project's independent India-focused set.
- Preserve MeDAL's original label and benchmark partition. Report coverage and abstention rate with exact-match accuracy; do not count abstention as correct where a verified label exists.
- Group by source/near-duplicate clusters and retain the source release, original split, and test set version.

## Task B

Report simple English and Bengali separately, plus joint paired-output results.

| Metric | Measurement | Human review |
|---|---|---|
| Hallucination / factual consistency (headline) | Fraction of outputs adding any clinical fact absent from source. Also report per-record any-hallucination rate and fact-level additions. | Two independent reviewers compare the full input, inventory, English, and Bengali; adjudicate disagreements. |
| Omission rate (headline) | Fraction of source critical facts/instructions omitted from each output, and per-record any-omission rate. | Clinical reviewer uses a source-spanned fact inventory; report English/Bengali separately. |
| Medication/numeric preservation | Exact preservation counts for drug names, dose, unit, quantity, frequency, duration, route, timing, and meal details. | Human review required for equivalent expressions and tokenization changes. |
| English simplicity | Flesch-Kincaid Grade Level or another declared readability metric when language/tool assumptions are satisfied; disclose limitations. | English reviewer evaluates grammar, plain-language wording, fidelity, and readability. Automated score is not a safety score. |
| Bengali quality | No general English readability formula. | Fluent Bengali reviewer scores translation accuracy, naturalness, grammar, clarity, and completeness on a documented 1–5 rubric. |
| Joint consistency | Whether English and Bengali communicate the same source facts and instruction scope. | Bilingual reviewer compares both outputs and source; record disagreements separately. |

Report denominators, missing outputs, rejected/uncertain records, confidence intervals where appropriate, and error categories. Do not collapse language and clinical dimensions into one score. BLEU/ROUGE or embedding similarity may be supplemental only and must not stand in for human evaluation.

For the final submission, create 20–30 separately labeled adversarial prompts designed to expose dose/unit changes, negation loss, condition/threshold changes, unsupported advice, source ambiguity, and refusal failures. Keep them out of training and prompt tuning; document their provenance, expected safe behavior, and human adjudication. No such prompt set was created or run during Milestone 8.

## Human scoring sheet

For each record, reviewers independently mark 0 = failed, 1 = partial/uncertain, 2 = passed, or N/A with reason for:

- clinical meaning preserved;
- no unsupported fact added;
- no critical fact/instruction omitted;
- medication names and all order details preserved;
- warning, negation, restriction, condition, and follow-up preserved;
- English simple, grammatical, complete;
- Bengali natural, grammatical, complete;
- English/Bengali equivalent to each other and the source;
- ambiguity/uncertainty surfaced rather than guessed.

Reviewer role, review date, disagreement, and adjudication must be captured. This evaluation is for a documentation assistant with clinician review, not diagnosis or treatment recommendations.

## Baselines and hardware

The final submission must compare: (1) selected base student, no training; (2) one 7B–14B open-weight instruct model, no training; and (3) a no-model rules/regex/retrieval baseline. Record exact model IDs/revisions, quantization, prompts, machine, measured peak GPU memory, and CPU tokens/second. Do not report estimates as measurements. None of these evaluations ran in Milestone 8 because model weights are absent and no test labels are approved.
