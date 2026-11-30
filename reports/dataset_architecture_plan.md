# ClinicalNote AI — Dataset Architecture Plan

**Milestone:** Architecture planning only  
**Date:** 2026-11-30  
**Status:** Proposed design; no training data generated and no examples approved

This report uses the findings in [`pilot_dataset_audit.md`](pilot_dataset_audit.md). It is a design document, not a validation report or a grant of permission to use any source. The JSON snippets below are schema templates with placeholders; they are **not training examples**.

## 1. Two-task architecture

Keep the tasks in separate files, schemas, validation decisions, and eventual training/evaluation splits:

| Task | Purpose | Training target |
|---|---|---|
| **A — abbreviation resolution** | Resolve one marked abbreviation in its full surrounding instruction. Expand only when the evidence and context support one meaning. | Full instruction with only the target abbreviation expanded, or an explicit abstention/review label if unresolved. |
| **B — medical text simplification** | Rewrite a source document in patient-friendly English and Bengali without adding, dropping, or changing its clinical content. | `simple_english` and `bengali`, assessed independently. |

Task A's existing target is just the expansion. That does not explicitly preserve the rest of the instruction. The proposed `resolved_instruction` target retains the full source and changes only the abbreviation under review. Keep `verified_meaning` as evidence/annotation; it is not a substitute for the preserved instruction. If a source is ambiguous, contradictory, or unsupported, do not produce a guessed resolved instruction.

For Task B, use four stored `text_type` values to cover the three requested content categories: surgical report; postoperative instruction; discharge summary; discharge instruction. The last two together form the discharge-summary/instructions category. Surgical reports and summaries may be longer than instructions, so track both document-level counts and token totals to avoid letting long notes dominate training.

Do not put pending, blocked, contradictory, unlicensed, or otherwise unreviewed records into a training export. Keep a separate evaluation set and group splits by source document and duplicate cluster. The future data-preparation milestone should enforce these gates; this report does not implement them.

## 2. Proposed JSONL schemas

### Shared conventions

- One JSON object per line, UTF-8, one target task per file.
- `example_id` is a permanent, unique ID. Do not recycle IDs after a correction; record the correction as a new revision or a linked replacement.
- `source` is an array because one meaning or record may need more than one supporting reference. Each item records title, publisher, URL, access date, section/page, version, licence/terms, and reuse status.
- Preserve the source text verbatim. Store generated outputs separately; never replace source with a rewrite.
- Use explicit enums for status fields. `pending_human_validation` is not approved. Only designated reviewers may move an item to a validated status, with reviewer role, date, and notes recorded.
- A source with `reuse_status` of `unknown`, `permission_required`, or `prohibited` is ineligible for a training export, regardless of text quality.

### Task A — proposed final record

```json
{
  "example_id": "<stable-unique-id>",
  "task": "abbreviation_resolution",
  "context": "<full source clinical instruction, copied verbatim>",
  "abbreviation": "<one target abbreviation, exact source spelling>",
  "abbreviation_span": {"start": 0, "end": 0},
  "verified_meaning": "<one meaning supported in this context, or null>",
  "candidate_meanings": [
    {
      "meaning": "<verified candidate sense>",
      "source_ids": ["<source-id>"]
    }
  ],
  "resolved_instruction": "<full context with only the target abbreviation expanded, or null>",
  "ambiguity_status": "clear_in_context",
  "resolution_status": "resolved",
  "source": [
    {
      "source_id": "<stable-source-id>",
      "title": "<source title>",
      "publisher": "<publisher or maintainer>",
      "url": "<direct source URL>",
      "access_date": "YYYY-MM-DD",
      "section_or_page": "<table, section, page, or record locator>",
      "version_or_date": "<source version/date or null>",
      "license_or_terms": "<exact licence/terms summary, or unknown>",
      "license_url": "<direct licence/terms URL or null>",
      "reuse_status": "unknown"
    }
  ],
  "source_lineage": {"dataset": "<source dataset or synthetic>", "record_id": "<id or null>"},
  "generation_metadata": {
    "method": "human_curated",
    "model_id": null,
    "prompt_version": null,
    "generated_at": null
  },
  "validation_status": "pending_human_validation",
  "review": {"reviewer_role": null, "reviewed_at": null, "notes": []},
  "duplicate_group_id": "<cluster-id-or-null>"
}
```

`context` is the complete instruction, not just a fragment around the abbreviation. `abbreviation_span` points to the single occurrence being resolved; if multiple occurrences are to be resolved, create one linked record per target. `resolved_instruction` changes only that target span and preserves the rest of the source. Store the verified sense as `null` and the resolved instruction as `null` when the context does not support one answer. `ambiguity_status` should use values such as `clear_in_context`, `ambiguous_in_context`, `insufficient_context`, `source_conflict`, and `unverified`. `resolution_status` should distinguish `resolved` from `abstain_for_human_review`.

An ambiguity example should retain sourced candidate senses in `candidate_meanings` when the sources support them. Do not use an LLM-generated candidate as evidence. A human reviewer checks both the source and whether the context actually selects a sense. This gives the later model an explicit way to abstain instead of guessing.

### Task B — proposed final record

```json
{
  "example_id": "<stable-unique-id>",
  "task": "medical_text_simplification",
  "text_type": "surgical_report",
  "source_text": "<complete source text, copied verbatim>",
  "simple_english": "<patient-friendly English, or null while blocked>",
  "bengali": "<patient-friendly Bengali, or null while blocked>",
  "critical_clinical_facts": [
    {
      "fact_id": "<stable-within-record-id>",
      "category": "dose",
      "source_span": {"start": 0, "end": 0, "text": "<exact source span>"},
      "canonical_value": "<parsed value without changing the source wording>",
      "required_in_outputs": ["simple_english", "bengali"]
    }
  ],
  "fact_inventory_status": "pending_human_validation",
  "source": [
    {
      "source_id": "<stable-source-id>",
      "title": "<source title or synthetic recipe name>",
      "publisher": "<publisher or project>",
      "url": "<URL or null for internally authored synthetic text>",
      "access_date": "YYYY-MM-DD",
      "section_or_page": "<locator or null>",
      "version_or_date": "<version/date or null>",
      "license_or_terms": "<terms or unknown>",
      "license_url": "<direct licence/terms URL or null>",
      "reuse_status": "unknown",
      "source_type": "public_dataset"
    }
  ],
  "generation_metadata": {
    "method": "human_curated",
    "model_id": null,
    "model_revision": null,
    "prompt_version": null,
    "generated_at": null,
    "seed_ids": []
  },
  "issue_flags": [],
  "clinical_validation_status": "pending_human_validation",
  "english_validation_status": "pending_human_validation",
  "bengali_validation_status": "pending_human_validation",
  "review": {
    "clinical_reviewer_role": null,
    "english_reviewer_role": null,
    "bengali_reviewer_role": null,
    "reviewed_at": null,
    "notes": []
  },
  "duplicate_group_id": "<cluster-id-or-null>"
}
```

Allowed `text_type` values: `surgical_report`, `postoperative_instruction`, `discharge_summary`, and `discharge_instruction`. `source_type` should distinguish `public_dataset`, `project_authored_synthetic`, and any other approved provenance type. For synthetic inputs, also record the recipe/version and how the text was created; do not call them real records.

`critical_clinical_facts` is a checklist of source facts that must survive both rewrites. Suggested categories are `medication_name`, `dose`, `unit`, `quantity`, `frequency`, `duration`, `route`, `timing`, `meal_instruction`, `negation`, `restriction`, `warning_sign`, `emergency_action`, `follow_up`, `procedure_step`, `anatomy_or_laterality`, and `other`. Keep the exact source span as the evidence. Any normalized value is an additional aid and must not replace the original span. The fact inventory itself needs human review; automatic extraction can miss or misread facts.

Use `issue_flags` for `ambiguous_source`, `contradictory_source`, `incomplete_source`, `unverified_source`, `unsupported_output`, `missing_fact`, or similar specific conditions. If a source is incomplete or contradictory, keep the rewrite fields null and route the item for clarification/review. Do not ask the model to invent the missing part.

### Status values and training gate

Recommended review states: `pending_human_validation`, `human_validated`, `needs_correction`, `blocked_source_issue`, and `rejected`. Task A also needs `resolution_status` and `ambiguity_status`; Task B needs separate clinical, English, Bengali, and fact-inventory statuses. Do not collapse these into a single `approved` flag.

For Task B, training eligibility should require usable source rights, a reviewed fact inventory, `clinical_validation_status = human_validated`, `english_validation_status = human_validated`, and `bengali_validation_status = human_validated`, with no blocking issue flags. Task A should additionally require a verified meaning, a supported context-specific resolution, and reviewer confirmation that the resolved instruction preserves all non-target content. These are proposed gates, not implemented filters.

## 3. Clinical preservation validation strategy

The existing check compares digit strings. It catches some changed or omitted numbers but cannot tell whether `102°F` became `102°C`, whether a medicine name was changed, or whether “do not” was dropped. Use layered checks and treat every automated result as a review aid, never as a safety guarantee.

| Clinical feature | Useful automated flags | Human review still needed |
|---|---|---|
| Medication names | Exact source-to-output string checks, spelling/token checks, and a terminology lookup for likely generic/brand variants. | Confirm the same medicine is meant; multilingual transliteration and brand/generic matching can be ambiguous. A lexicon match does not establish clinical equivalence. |
| Dose, quantity, units | Extract number-unit pairs (including decimals, ranges, fractions, and units such as mg, mcg, mL, %, °F/°C); compare values and units across source and each output. | Review unit conversions, implicit quantities, punctuation, and whether a phrase changed the dose meaning. Prefer exact value/unit preservation; do not silently convert. |
| Frequency | Detect explicit schedules and frequency abbreviations, retaining the abbreviation and verified sense in the fact inventory; compare count/timing terms. | Confirm the context-specific sense. Do not convert a frequency into clock times unless the source gives those times. |
| Duration | Extract duration-value/unit pairs and temporal boundaries (`for`, `until`, `after`, `within`). | Confirm the period still attaches to the same medicine/action and was not confused with follow-up timing. |
| Route | Detect terms/abbreviations such as oral, topical, IV, or injection and compare their source spans. | Confirm a route was not inferred from the dosage form or omitted in Bengali. |
| Timing and meals | Flag morning/evening/bedtime, before/after meals, sequence, and time intervals. | Confirm relationships and order are unchanged; word matches alone cannot establish this. |
| Negation and restriction | Detect negation and restriction cues (`no`, `not`, `avoid`, `unless`, `without`, `until`, `only`) and compare their scope in each language. | Confirm what the negation applies to. A cue can remain in the sentence while its meaning is reversed. Bengali needs fluent review. |
| Warning signs / emergency instructions | Extract condition–action pairs and thresholds (e.g. symptom → call/urgent care); compare both sides of the pair and retain threshold and urgency. | A clinician must confirm no warning, trigger, urgency, or action was weakened or omitted. |
| Follow-up | Detect appointment/action, date, interval, destination, and return instructions. | Check dates and locale interpretation, who must act, where to return, and whether conditions were dropped. |
| Surgical facts | Extract procedure, anatomy/laterality, sequence, findings, and postoperative restrictions as source-linked facts. | Clinician checks that the rewrite preserves the relevant events and does not invent clinical interpretation. |

### Review workflow

1. **Source screening:** check provenance, patient-data restrictions, licence, and text category. Reject or block unknown-rights sources before drafting.
2. **Source integrity:** retain a verbatim immutable source field and a content hash. Mark ambiguity, contradiction, or incompleteness before simplification.
3. **Fact inventory:** create source spans for all critical facts. A clinician or qualified annotator confirms the inventory; automatic extraction is only a suggestion.
4. **Draft checks:** run exact entity, value/unit, frequency, route, time, negation, warning/action, and follow-up comparisons on English and Bengali separately. A failure becomes a flag, not automatic correction.
5. **Human review:** clinical reviewer compares source and outputs against every fact span. A fluent Bengali reviewer checks naturalness and semantic fidelity; ideally that reviewer also has clinical-language experience. Record separate outcomes.
6. **Disposition:** any changed, missing, added, ambiguous, or contradictory fact remains `needs_correction` or `blocked_source_issue`. Only human reviewers can mark the respective checks validated. Re-run checks after any correction.

No checklist, parser, terminology database, or language model can guarantee preservation. In particular, Bengali requires human evaluation because surface matching and automated translation metrics cannot reliably detect a changed clinical relationship.

## 4. Seed expansion distribution

### Task B content balance

Use document-level proportions rather than one raw total that ignores category. A reasonable starting target is:

| Content category | Share of source documents | Rationale |
|---|---:|---|
| Surgical reports | About one third | Missing from the current pilot; captures procedure steps, findings, anatomy/laterality, and dense clinical language. |
| Postoperative instructions | About one third | Captures restrictions, wound care, medication instructions, warnings, and what to do next. |
| Discharge summaries and instructions | About one third combined | Required primary-task coverage. Track `discharge_summary` and `discharge_instruction` separately; aim to keep the two subtypes represented rather than allowing short instructions to crowd out summaries. |

Within each subtype, use a difficulty mix near **one quarter easy, one half medium, one quarter difficult**. Easy examples establish the target style; medium examples should make up the largest share because they resemble normal multi-fact inputs; difficult examples test preservation under dense or long text. These are composition targets, not a claim about a sufficient dataset size. Reassess the mix from review errors and category-specific evaluation results.

Use labels to create a cross-coverage matrix rather than putting all medication details into one subtype:

- **Easy:** one or two explicit facts, plain syntax, no unresolved ambiguity. Include examples from every subtype, not only short instructions.
- **Medium:** multiple steps or facts; some abbreviations; at least one medication name plus dose/unit, frequency, timing/meal, route or duration; include a warning or follow-up fact in a subset.
- **Difficult:** longer multi-paragraph reports or summaries; several medications or actions; multiple units and time relationships; restrictions/negations; thresholds and escalation actions; anatomy/laterality; nested conditions such as “if X, call; if Y, seek urgent care.” Keep the source internally consistent and complete. Put genuinely ambiguous or contradictory material in a separate blocked challenge set, not in a guessed rewrite target.

Across every subtype and difficulty level, track whether records include medication names, doses/quantities, units, frequency, duration, routes, meal/timing instructions, negations/restrictions, warning signs, and follow-up. Numerical examples should include values with units, dates, ranges, and decimals where present in eligible sources. Coverage is not achieved just by counting numeric strings; the relation between each value and its instruction matters.

For Bengali, review each translation rather than only a sample. Mark which source text contains English clinical terminology, abbreviations, measurements, or culturally unfamiliar care terms. Preserve names/units and explain only when the source supports it; do not add a Bengali explanation that changes the instruction.

### Task A balance

Balance by abbreviation family and resolvability, not just frequency of common codes:

- Include context-clear examples across dosing/frequency, history/condition, procedure, laboratory, and other relevant clinical domains only when a source supports the sense.
- Include polysemous abbreviations in contrasting, sourced contexts so the model learns that the same token can mean different things.
- Include insufficient-context and genuinely ambiguous cases with an abstention/review target. The model should not be rewarded for guessing.
- Keep one target abbreviation per example and retain the full original instruction. Avoid creating examples by repeatedly swapping a synonym into the same template; those are near duplicates, not independent evidence.

Do not choose a fixed final record count before source availability, reviewer capacity, category coverage, and evaluation precision needs are known. Start with small review batches across the full matrix, measure correction and rejection rates, then size the next batch from the gaps. A pilot is for schema/workflow debugging, not for proving model quality.

### Exact and near-duplicate control

- Normalize Unicode (NFC), whitespace, and harmless formatting for an exact-source hash. Preserve digits, units, drug names, dates, laterality, and negation in the fingerprint; never normalize away clinical differences.
- Record source document IDs and derived-example lineage. Group all excerpts, rewrites, and synthetic variants from one source or seed under a `duplicate_group_id`.
- Use token n-gram overlap or MinHash/SimHash to flag likely near duplicates; use semantic similarity only as a secondary flag because similar medical notes may differ in a critical value.
- Send near-duplicate flags to a reviewer. Do not merge distinct cases automatically.
- Assign splits by source document and duplicate group before training/validation/test export. Keep all variants of one source in one split and run a cross-split similarity check.

## 5. Source and licensing strategy

### Abbreviation reference issue

The audit found that the MoHFW URL recorded in the current seeds returns 404. The alternative [NHSRC-hosted Part-III code directory](https://nhsrcindia.org/sites/default/files/2021-04/Part-III%20Code%20Directories%20Health%20MDDS_0.pdf) contains the listed frequency terms, but the [NHSRC index calls the document a draft for discussion](https://www.nhsrcindia.org/ref-MDASFHD-DVFD). It should not be promoted to verified clinical authority just because it is hosted by an official organization. Do not silently replace the broken URL. If considered again, add a new source record with the working URL, title, page/table, access date, draft status, terms status, and a `supersedes_source_id` link; keep the old source record in the audit trail. Prefer a current, approved medication-safety or institutional prescribing standard, and require a qualified reviewer to verify each context-specific meaning.

No single general abbreviation glossary should be treated as sufficient authority. Abbreviations vary by specialty, institution, and context. Use a source appropriate to the specific meaning; use medication-safety lists to identify unsafe forms, not as a dictionary of approved meanings.

### Candidate sources and permitted role

Access dates below are the date checked for this plan: **2026-11-30**. Confirm the current version and terms again when a source is actually added to a dataset.

| Source | Publisher and relevant section | What it can support | Licence / reuse status and recommendation |
|---|---|---|---|
| [MeDAL dataset card](https://huggingface.co/datasets/McGill-NLP/medal) and [paper](https://aclanthology.org/2020.clinicalnlp-1.15/) | McGill-NLP / Wen, Lu & Reddy; dataset summary, fields, splits, and paper method | Contextual abbreviation-disambiguation examples and candidate senses, mainly biomedical English; not Indian dosing authority. | Hugging Face metadata reports the licence as **unknown**. Do not download or train on it until the dataset authors and underlying PubMed/source-text rights are clarified. Record its large download footprint before any later approval. |
| [Joint Commission abbreviation FAQ](https://www.jointcommission.org/en/knowledge-library/support-center/standards-interpretation/standards-faqs/000001229) and [Official Do Not Use List](https://www.jointcommission.org/-/media/tjc/documents/resources/patient-safety-topics/patient-safety/do_not_use_list_9_14_18.pdf) | The Joint Commission; FAQ “Standardization” and “Prohibited Abbreviations”; list, p. 1 | Safety screen for error-prone forms and support for context-sensitive handling. The Commission says it does not publish an approved-abbreviation list. | The PDF says it may be copied and distributed; verify reuse terms for derivative/training use. US accreditation context: not an Indian expansion authority and not a positive abbreviation glossary. |
| [National Formulary of India 2011, “Common Abbreviations”](https://cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2018/UploadDataBankContent/NFI_2011%20%281%29.pdf) | Indian Pharmacopoeia Commission / CDSCO-hosted NFI; front matter, “Common Abbreviations” | Cross-checks some pharmacology/regulatory terms and their intended domain. | Publicly accessible, but a clear reuse licence was not found during this review. Treat as `unknown` for redistribution/training until confirmed. It is an older edition and must not override current prescribing guidance. |
| [NMC AMR Module for Prescribers](https://www.nmc.org.in/wp-content/uploads/2024/06/AMR%20Module%20for%20Prescribers.pdf) | National Medical Commission; “List of Abbreviations” | Cross-check selected antimicrobial and stewardship terminology in its stated domain. | No reuse licence identified in the retrieved document. Use only for meanings in scope and only after terms are checked; not a general dosing-abbreviation authority. |
| [NHSRC Part-III Code Directory](https://nhsrcindia.org/sites/default/files/2021-04/Part-III%20Code%20Directories%20Health%20MDDS_0.pdf) | National Health Systems Resource Centre / Health Domain Committee; Medication Frequency CD05.023, p. 81 | Documents the frequency labels found in the pilot. | Explicitly listed by NHSRC as a draft for discussion; terms unclear. Do not treat as verified clinical authority or training source without an approved version and rights confirmation. |
| [RxNorm Terms of Service](https://www.nlm.nih.gov/research/umls/rxnorm/docs/termsofservice.html) and [RxNorm FAQ](https://www.nlm.nih.gov/research/umls/rxnorm/faq.html) | US National Library of Medicine; data terms and source-vocabulary notes | Medication name/normalized drug-name cross-checks, not abbreviation expansion. | The NLM-created RxNorm identifiers/names are public domain with requested attribution; full releases include third-party vocabularies and require a UMLS licence, with source-specific restrictions. Current Prescribable Content has distinct access terms. Content is US-centric; do not assume complete coverage of Indian brands. |
| [Synthea repository](https://github.com/synthetichealth/synthea) | The Synthea project; project README and licence | Generator for explicitly synthetic patient histories and structured encounters. It may help create source scaffolds, not verified prose or clinical truth. | Repository code is Apache-2.0. Record generator version, configuration, seed, and output provenance; do not assume the code licence alone settles terms for every generated asset or downstream component. |
| [MTSamples home and legal/usage notice](https://www.mtsamples.com/index.asp) | MTSamples/MTHelpLine; sample-report notice | Candidate source text for report structure if item-level provenance and rights are clear. The site describes reports as user-contributed examples, warns they are not guaranteed complete/error-free, and requires attribution for educational sharing. | The site permission found is limited to print/share/link educational use; it does not clearly grant derivative model-training rights or Bengali translation. A dataset NOTICE also reports “Do Not Translate or Localize.” Do not create Bengali translations or training copies from it without explicit rights clarification. |

The existing `data/raw/archive.zip` and extracted surgery JSONL were not audited in Milestone 3 for source lineage or licence. Treat them as **unverified** until each file is mapped to its originating dataset, record IDs, source date, licence, and any translation/training restrictions. A third-party package's licence label does not automatically replace the original source's terms.

### Required source registry fields

For every source, keep: `source_id`, exact title, publisher/maintainer, direct URL, access date, source version/publication date, relevant page/section/table/record ID, licence name and URL or exact terms, reuse status, attribution requirements, language/translation restrictions, and a content checksum for the downloaded source artifact when one is retained. Use `reuse_status` values such as `permitted`, `permission_required`, `unknown`, and `prohibited`; `publicly accessible` is not itself a reuse status.

When a source URL changes or a better authority is found, add a new source ID and record `supersedes_source_id`, the reason, date, and reviewer. Do not edit an old record's source pointer in place or imply that the new source was used for past labels.

## 6. Data quality and validation workflow

1. **Source intake:** record provenance and terms; block unknown or restricted sources from training/export. Keep raw source separate from synthetic seeds, generated drafts, reviewed data, and processed splits.
2. **Schema and structural checks:** parse every JSONL line; check required keys/types/enums; IDs; task/text type; source metadata; status; empty strings/null rules; valid spans; output files contain one task only.
3. **Duplicate and lineage checks:** exact and near-duplicate flags; verify seed and source lineage; group before any data split.
4. **Meaning and fact annotation:** for Task A, source-backed candidate senses and ambiguity status; for Task B, source spans for critical fact inventory plus source ambiguity/completeness flags.
5. **Language review:** separate English and Bengali reviews. Record clinician review and Bengali language review independently; comments and corrections stay traceable.
6. **Automated preservation flags:** run entity/value/unit, frequency, duration, route, timing, polarity, warning/action, and follow-up checks. Any failure blocks automatic promotion and sends the row to review.
7. **Human disposition:** reviewers can validate, request correction, block, or reject. Preserve the original and previous output revisions. No automatic approval transition.
8. **Processed export:** only after a later approved implementation, filter for provenance rights, all relevant human validations, no unresolved flags, and no duplicates/leakage; split by source/duplicate group and keep test data isolated.

## 7. Recommended next implementation steps

After this plan is reviewed and approved:

1. Agree on the schema fields and enum values, especially Task A's full-instruction target and abstention representation.
2. Resolve which sources are allowed for derivative training and Bengali translation. Do not treat the draft NHSRC directory, MeDAL's unknown licence, or MTSamples educational sharing terms as automatic permission.
3. Map the existing raw surgery archive to its exact origin, records, licence, and restrictions before considering any reuse.
4. Implement schema validation and an audit-only mode first; it should report issues without rewriting data or changing statuses.
5. Build source/fact annotation and human review instructions. Include a Bengali reviewer workflow.
6. Define the category, difficulty, and fact-coverage matrix, then use a small manually reviewed tranche to test the workflow. Determine the final dataset size later from source availability, correction rate, category coverage, reviewer capacity, and evaluation needs.
7. Implement duplicate grouping and group-safe train/validation/test splits only after data have passed provenance and review gates.
8. Update the README and keep a versioned data card/source appendix with the final datasets.

## 8. Decision requested

Please review the schemas, the Task A preservation target, and the proposed source policy. No implementation, seed changes, pilot corrections, or training data generation has been done in this milestone. Human approval is still required for all existing pilot examples.
