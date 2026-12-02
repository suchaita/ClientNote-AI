# India-focused 100-item abbreviation curation

**Schema:** `schemas/india_abbreviation_curation_v1.json` (separate from the Task A MeDAL/training schema).  
**File:** `datasets/curation/india_abbreviations_v1.jsonl`  
**Current status:** `datasets/curation/india_abbreviations_v1.jsonl` contains 100 project-authored, reference-checked draft entries across 22 abbreviation forms. All are pending independent clinical review and source-rights confirmation; zero are evaluation-ready or training-eligible. See `datasets/curation/india_abbreviations_annotation_notes.md` and `datasets/curation/india_abbreviations_reference_register.md`.

## What counts as one independent item

One item is a unique abbreviation-in-context decision with full context, expansion or safe abstention, category, evidence, source rights, and review. Repeated copies, repeated abbreviation/meaning with effectively the same template context, and near-duplicate paraphrases do not increase the independent count. Keep alternatives separate and cite sources for each meaning. Context-sensitive forms such as PT, OD, BD, SOS, or PRN cannot be assigned one meaning outside their documented context.

## Curation steps

1. Identify an exact, reliable source for the abbreviation/meaning and the intended Indian clinical context. Record title, publisher, URL, version/date, access date, locator, terms, reuse status, and source ID.
2. Determine whether the context itself can be copied or whether an authorized expert-authored/de-identified or clearly labeled project-authored synthetic context is needed. Do not use real patient data.
3. Record the full context and all plausible alternatives. Leave `verified_expansion` null and mark ambiguity when the context or source does not decide one meaning.
4. Record the India-specific usage basis (for example, an explicit Indian formulary/guideline or documented expert review). Do not assert Indian usage merely because an abbreviation is common elsewhere.
5. A qualified reviewer independently verifies the meaning and context. A rights reviewer separately verifies copying/translation/training scope. Do not put a candidate into training merely because it is in the 100-item collection.
6. Run the curation audit for schema, duplicate IDs, exact curation duplicates, near-duplicate contexts and recorded eligibility gates. Human reviewers adjudicate near-duplicate findings.

Qwen may help format or draft after the meaning has been verified, but it is not evidence and cannot approve or supply the source meaning. Never use MeDAL test rows to draft contexts, tune a prompt, or create examples. Preserve any benchmark source label and original split separately from project annotations.

## Count report

`python scripts/validate_india_abbreviations.py --input datasets/curation/india_abbreviations_v1.jsonl` reports records, unique curation keys, source/expert verification, human status, near duplicates, and the independent eligible count. The numerical target is met only when at least 100 distinct entries have source/expert verification, explicit permitted reuse, completed human review, no unresolved ambiguity/flags, and no near-duplicate exclusion. The script never repairs or approves a row.
