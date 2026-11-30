# Task A — Clinical Abbreviation Annotation Guidelines

**Schema:** Task A JSONL v1.0.0 (`schemas/task_a_v1.json`)  
**Status:** Annotation procedure; no example is approved by this document.

## Purpose

Resolve one marked abbreviation in its full context only when the context and cited evidence support one meaning. Otherwise abstain. The output preserves the original context and replaces only the target span when resolved.

## Required input and evidence

For each record, collect:

- Full original clinical sentence or instruction, copied verbatim.
- Exact target abbreviation and zero-based, half-open character span `[start, end)` into that context.
- All plausible candidate meanings considered, each linked to one or more source IDs.
- Source details for each candidate: official title, publisher, URL or stable locator, version/date, access date, relevant section/page, licence/terms and reuse status.
- Original dataset label and its original source ID where applicable. Keep this separate from `verified_meaning` and `resolved_instruction`.
- Source lineage (dataset and record ID), generation method, model/prompt details if used, and review metadata.

Do not treat an LLM suggestion or an unsourced expansion as a candidate supported by evidence.

## Procedure

1. Read the whole context, including punctuation and surrounding instructions.
2. Confirm the selected abbreviation exactly matches the marked span. Do not target an unrelated occurrence.
3. Read the original label and candidate meanings, then inspect the recorded sources and locators.
4. Decide whether this context selects one sourced meaning. Record the evidence and any discrepancy; do not use familiarity alone as proof.
5. If one meaning is supported, put it in `verified_meaning`, mark `ambiguity_status=clear_in_context` and `resolution_status=resolved`, and construct `resolved_instruction` by replacing only the target span.
6. If context is insufficient, conflicting, ambiguous, or the source does not support the meaning, set `verified_meaning` and `resolved_instruction` to `null`; use the appropriate ambiguity status and `resolution_status=abstain_for_human_review`.
7. Preserve the original benchmark label and split separately. A derived annotation is never a replacement for the source label.
8. Record reviewer role, review date, and a concise rationale. Any correction or disagreement must remain in the audit trail.

## Rules

- Never guess an expansion, expand unrelated abbreviations, or silently correct source content.
- Never use external knowledge to override an original benchmark label without documenting the conflict and retaining both values.
- Keep MeDAL's original train/validation/test partitions. Test examples are held out: do not use them for prompts, generation, training, error-driven prompt changes, or manual tuning.
- Do not create derived contexts from benchmark evaluation records.
- Keep candidate senses distinct. The same abbreviation can have multiple meanings.
- Ambiguous or weakly sourced records remain abstentions pending human review.
- A passing JSON schema check does not verify the source or clinical correctness.

## Illustrative examples (fictional placeholders, not clinical data)

All tokens below are invented fixture labels. They do not assert any medical abbreviation meaning and must not be copied into a dataset.

### Clear, sourced placeholder

Suppose a fictional glossary entry explicitly defines token `XYZ` as `fixture expansion`, and the reviewer confirms that the surrounding fixture context uses that sense.

```text
Context: The fixture token is XYZ.
Target: XYZ
Candidate: fixture expansion (fictional glossary source, verified for this exercise)
Resolved instruction: The fixture token is fixture expansion.
```

The words before and after `XYZ` are unchanged.

### Ambiguous placeholder — abstain

```text
Context: The fixture token is QRS.
Candidates: fixture meaning A; fixture meaning B
Context evidence: does not choose between them
verified_meaning: null
resolved_instruction: null
resolution_status: abstain_for_human_review
```

### Candidate unsupported by its cited source

```text
Context: The fixture token is LMN.
Candidate: fixture meaning C
Recorded source: does not contain LMN or meaning C
Decision: do not resolve; record source conflict or unverified evidence and abstain
```

### Exact replacement only

```text
Original: Before [TOKEN], keep all fixture wording.
Replacement: Before fixture expansion, keep all fixture wording.
```

Only the target span changes. If capitalization, punctuation, dosage, or any other source text changes, reject the derived instruction and correct it from the source.

## Reviewer checklist

- [ ] Full context is present and verbatim.
- [ ] Target spelling and span select exactly the intended occurrence.
- [ ] Every candidate has a traceable, relevant source locator.
- [ ] Context supports one meaning, or the record safely abstains.
- [ ] Original source label is preserved separately and any discrepancy is recorded.
- [ ] Resolved instruction changes only the target span.
- [ ] No other abbreviation or clinical content was changed.
- [ ] Source rights/status and provenance are recorded.
- [ ] Reviewer role, date, and rationale are recorded.
- [ ] MeDAL split boundaries and test-set isolation are intact.
