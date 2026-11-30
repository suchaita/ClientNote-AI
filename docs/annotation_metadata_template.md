# Annotation Metadata Template (Schema v1.0.0)

These are copyable, fictional **schema templates** only. They do not identify approved sources or clinical meanings. Replace placeholders only with verified information. Keep Task A and Task B records in separate JSONL files. Validate against `schemas/task_a_v1.json` or `schemas/task_b_v1.json`.

## Task A template

```json
{
  "schema_version": "1.0.0",
  "example_id": "<PROJECT_RECORD_ID>",
  "task": "abbreviation_resolution",
  "context": "The fixture token is XYZ.",
  "abbreviation": "XYZ",
  "abbreviation_span": {"start": 21, "end": 24},
  "verified_meaning": "fixture expansion",
  "candidate_meanings": [
    {"meaning": "fixture expansion", "source_ids": ["<SOURCE_ID>"]}
  ],
  "original_source_label": null,
  "original_source_label_source_id": null,
  "resolved_instruction": "The fixture token is fixture expansion.",
  "ambiguity_status": "clear_in_context",
  "resolution_status": "resolved",
  "source": [
    {
      "source_id": "<SOURCE_ID>",
      "title": "<OFFICIAL_SOURCE_TITLE>",
      "publisher": "<PUBLISHER>",
      "url": null,
      "access_date": null,
      "section_or_page": "<LOCATOR>",
      "version_or_date": null,
      "license_or_terms": "<UNVERIFIED_TERMS_SUMMARY>",
      "license_url": null,
      "reuse_status": "unknown",
      "source_type": "other"
    }
  ],
  "source_lineage": {"dataset": "<SOURCE_DATASET>", "record_id": "<SOURCE_RECORD_ID>"},
  "generation_metadata": {
    "method": "human_curated",
    "model_id": null,
    "model_revision": null,
    "prompt_version": null,
    "generated_at": null,
    "seed_ids": []
  },
  "validation_status": "pending_human_validation",
  "review": {"reviewer_role": null, "reviewed_at": null, "notes": []},
  "duplicate_group_id": null,
  "issue_flags": []
}
```

The fixture expansion above is not a medical abbreviation or evidence. For unresolved cases, set `verified_meaning` and `resolved_instruction` to `null`, choose a non-clear ambiguity status, and set `resolution_status` to `abstain_for_human_review`. Retain an original source label and its source ID only when the original dataset actually supplies one.

## Task B template

```json
{
  "schema_version": "1.0.0",
  "example_id": "<PROJECT_RECORD_ID>",
  "task": "medical_text_simplification",
  "text_type": "discharge_instruction",
  "source_text": "Fixture has [DRUG] at [DOSE].",
  "simple_english": "Fixture has [DRUG] at [DOSE].",
  "bengali": "পরীক্ষামূলক পাঠ্যে [DRUG] [DOSE] উল্লেখ আছে।",
  "critical_clinical_facts": [
    {
      "fact_id": "<FACT_ID_1>",
      "category": "medication_name",
      "source_span": {"start": 12, "end": 18, "text": "[DRUG]"},
      "canonical_value": null,
      "required_in_outputs": ["simple_english", "bengali"]
    },
    {
      "fact_id": "<FACT_ID_2>",
      "category": "dose",
      "source_span": {"start": 22, "end": 28, "text": "[DOSE]"},
      "canonical_value": null,
      "required_in_outputs": ["simple_english", "bengali"]
    }
  ],
  "fact_inventory_status": "pending_human_validation",
  "source": [
    {
      "source_id": "<SOURCE_ID>",
      "title": "<OFFICIAL_SOURCE_OR_FIXTURE_TITLE>",
      "publisher": "<PUBLISHER_OR_PROJECT>",
      "url": null,
      "access_date": null,
      "section_or_page": null,
      "version_or_date": null,
      "license_or_terms": "<UNVERIFIED_TERMS_SUMMARY>",
      "license_url": null,
      "reuse_status": "unknown",
      "source_type": "other"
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
  "issue_flags": ["unverified_source"],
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
  "duplicate_group_id": null
}
```

The Task B fixture mentions placeholders and is not a treatment instruction. The Bengali sentence describes the fixture text; it does not tell a patient to take anything. Preserve separate status decisions; a null reviewer/date means review is pending.

## Metadata boundaries

- **Source metadata:** `source[]` documents the material and reuse terms. Keep one entry per evidence/source and preserve stable source IDs.
- **Generation metadata:** records how this record was prepared; do not attribute model generation unless it occurred.
- **Clinical annotations:** Task A candidate meanings/spans/labels or Task B fact inventory are annotations, not source provenance.
- **Human review:** use the task's explicit review role, date, notes, and status fields. Never fill a reviewer identity before the review occurs.
- **Dataset split metadata:** v1.0.0 has no split field. Store assignments in a separate versioned split manifest keyed by record ID; do not add undeclared fields to these records.
- **Unresolved terms:** retain `reuse_status: "unknown"` or another truthful v1.0.0 value. A URL is not evidence of a licence.
