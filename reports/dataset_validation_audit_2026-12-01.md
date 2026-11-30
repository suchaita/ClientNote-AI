# ClinicalNote AI — Dataset Validation Audit

**Validator:** audit-only schema validator v1  
**Schema version:** 1.0.0  
**Generated:** 2026-12-01  
**Disposition:** Read-only audit. This report does not approve examples, change statuses, establish source permissions, or establish clinical safety.

## Files inspected

| File | Role | Lines/records inspected | Parsed JSON objects | Passed applicable checks | Invalid |
|---|---|---:|---:|---:|---:|
| `datasets\generated\abbreviation_pilot.jsonl` | `task-a` | 20 | 20 | 0 | 20 |
| `datasets\generated\discharge_pilot.jsonl` | `task-b` | 20 | 20 | 0 | 20 |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `seed-a` | 20 | 20 | 20 | 0 |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `seed-b` | 20 | 20 | 20 | 0 |

Total non-empty JSONL lines inspected: **80**. Parsed objects: **80**. Records passing their applicable checks: **40**. Invalid records: **40**.

Seed files receive only lightweight legacy-input checks, not the final Task A or Task B schema. Their passed count must not be read as approval or final-schema conformance.

## Findings by category

| Severity | Category | Count |
|---|---|---:|
| Error | `invalid_type` | 40 |
| Error | `invalid_value` | 20 |
| Error | `missing_required_field` | 500 |
| Error | `unexpected_field` | 160 |
| Warning | `not_final_task_schema` | 40 |
| Warning | `provenance_blocked` | 40 |
| Warning | `review_pending` | 40 |

## Records awaiting review

| File | Record ID | Status |
|---|---|---|
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-od-tablet-001` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-bd-tablet-002` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-tid-003` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-qid-004` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-ac-005` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-pc-006` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-sos-007` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-qh-008` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-q2h-009` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-hs-010` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-q4h-011` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-stat-012` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-od-capsule-013` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-bd-capsule-014` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-tid-tablet-015` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-qid-capsule-016` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-ac-medicine-017` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-pc-medicine-018` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-sos-note-019` | `validation_status=pending_human_validation` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-hs-medicine-020` | `validation_status=pending_human_validation` |

## Provenance / licensing blocks

| File | Record ID | Source ID | Reuse status |
|---|---|---|---|
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-od-tablet-001` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-bd-tablet-002` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-tid-003` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-qid-004` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-ac-005` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-pc-006` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-sos-007` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-qh-008` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-q2h-009` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-hs-010` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-q4h-011` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-stat-012` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-od-capsule-013` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-bd-capsule-014` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-tid-tablet-015` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-qid-capsule-016` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-ac-medicine-017` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-pc-medicine-018` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-sos-note-019` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\abbreviation_pilot.jsonl` | `abbr-gen-mohfw-hs-medicine-020` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-wound-001` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-rest-002` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-water-003` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-dressing-004` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-wash-hands-005` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-walk-006` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-followup-007` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-temp-008` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-bleeding-009` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-breathing-010` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-swelling-011` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-pain-012` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-medicine-list-013` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-prescription-014` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-no-lift-015` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-shower-016` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-redness-017` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-checkup-018` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-food-019` | `<missing-or-invalid-source>` | `missing` |
| `datasets\generated\discharge_pilot.jsonl` | `discharge-gen-synthetic-copy-020` | `<missing-or-invalid-source>` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-od-tablet` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-bd-tablet` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-tid` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-qid` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-ac` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-pc` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-sos` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-qh` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-q2h` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-hs` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-q4h` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-stat` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-od-capsule` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-bd-capsule` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-tid-tablet` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-qid-capsule` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-ac-medicine` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-pc-medicine` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-sos-note` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\abbreviation_verified_seeds.jsonl` | `mohfw-hs-medicine` | `MoHFW Health Domain Metadata and Data Standards: Medication Frequency` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-wound` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-rest` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-water` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-dressing` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-wash-hands` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-walk` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-followup` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-temp` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-bleeding` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-breathing` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-swelling` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-pain` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-medicine-list` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-prescription` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-no-lift` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-shower` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-redness` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-checkup` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-food` | `Project-authored synthetic pilot instruction` | `missing` |
| `datasets\raw\discharge_instruction_seeds.jsonl` | `synthetic-copy` | `Project-authored synthetic pilot instruction` | `missing` |

## Duplicate findings

No duplicate IDs, exact source-text duplicates, or duplicate-group inconsistencies detected in the inspected records.

## Detailed errors and warnings

- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-tablet-001): Line 1: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-tablet-002): Line 2: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-003): Line 3: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-004): Line 4: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-005): Line 5: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-006): Line 6: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-007): Line 7: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qh-008): Line 8: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q2h-009): Line 9: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-010): Line 10: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-q4h-011): Line 11: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-stat-012): Line 12: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-od-capsule-013): Line 13: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-bd-capsule-014): Line 14: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-tid-tablet-015): Line 15: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-qid-capsule-016): Line 16: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-ac-medicine-017): Line 17: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-pc-medicine-018): Line 18: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-sos-note-019): Line 19: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.abbreviation_span is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.candidate_meanings is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.original_source_label is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.original_source_label_source_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.resolved_instruction is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.ambiguity_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.resolution_status is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.source_lineage is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.duplicate_group_id is required
- **ERROR `missing_required_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.issue_flags is required
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.target_expansion is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: $.generation is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\abbreviation_pilot.jsonl` (abbr-gen-mohfw-hs-medicine-020): Line 20: validation_status='pending_human_validation'; not human validated
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wound-001): Line 1: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-rest-002): Line 2: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-water-003): Line 3: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-dressing-004): Line 4: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-wash-hands-005): Line 5: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-walk-006): Line 6: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-followup-007): Line 7: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-temp-008): Line 8: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-bleeding-009): Line 9: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-breathing-010): Line 10: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-swelling-011): Line 11: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-pain-012): Line 12: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-medicine-list-013): Line 13: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-prescription-014): Line 14: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-no-lift-015): Line 15: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-shower-016): Line 16: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-redness-017): Line 17: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-checkup-018): Line 18: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-food-019): Line 19: pending or incomplete review
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.schema_version is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.text_type is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.source_text is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.critical_clinical_facts is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.fact_inventory_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.generation_metadata is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.issue_flags is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.clinical_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.english_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.bengali_validation_status is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.review is required
- **ERROR `missing_required_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.duplicate_group_id is required
- **ERROR `invalid_value`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.task must equal 'medical_text_simplification'
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.source_instruction is not allowed by the schema
- **ERROR `invalid_type`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.source must have type array
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.seed_id is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.generation is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.validation_status is not allowed by the schema
- **ERROR `unexpected_field`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: $.language_validation_status is not allowed by the schema
- **WARNING `review_pending`** `datasets\generated\discharge_pilot.jsonl` (discharge-gen-synthetic-copy-020): Line 20: pending or incomplete review
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-od-tablet): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-od-tablet): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-bd-tablet): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-bd-tablet): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-tid): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-tid): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-qid): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-qid): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-ac): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-ac): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-pc): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-pc): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-sos): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-sos): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-qh): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-qh): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-q2h): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-q2h): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-hs): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-hs): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-q4h): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-q4h): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-stat): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-stat): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-od-capsule): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-od-capsule): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-bd-capsule): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-bd-capsule): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-tid-tablet): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-tid-tablet): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-qid-capsule): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-qid-capsule): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-ac-medicine): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-ac-medicine): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-pc-medicine): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-pc-medicine): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-sos-note): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-sos-note): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-hs-medicine): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\abbreviation_verified_seeds.jsonl` (mohfw-hs-medicine): seed-a is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-wound): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-wound): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-rest): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-rest): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-water): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-water): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-dressing): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-dressing): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-wash-hands): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-wash-hands): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-walk): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-walk): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-followup): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-followup): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-temp): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-temp): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-bleeding): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-bleeding): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-breathing): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-breathing): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-swelling): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-swelling): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-pain): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-pain): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-medicine-list): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-medicine-list): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-prescription): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-prescription): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-no-lift): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-no-lift): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-shower): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-shower): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-redness): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-redness): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-checkup): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-checkup): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-food): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-food): seed-b is an input seed format, not a v1.0.0 task record; it is not training data
- **WARNING `provenance_blocked`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-copy): Seed source has no reuse_status; source rights are not established
- **WARNING `not_final_task_schema`** `datasets\raw\discharge_instruction_seeds.jsonl` (synthetic-copy): seed-b is an input seed format, not a v1.0.0 task record; it is not training data

## Training eligibility

**No training eligibility can be established by this audit.** The validator is intentionally non-promoting. Schema validity only means fields and limited cross-field relationships passed checks; it does not establish clinical fidelity, Bengali quality, complete fact extraction, source permission, or reviewer approval. Pending, blocked, rejected, unknown-rights, or schema-invalid records must not be used as training data.

## Limitations

- Numeric coverage and English negation checks are heuristics that can miss clinical facts or flag non-clinical numbers. They do not guarantee safety.
- The validator cannot prove a candidate meaning is clinically correct or that an inventory includes every fact. A human reviewer must compare source and outputs.
- Existing seed files are checked against a lightweight seed-input structure, not the final task schema. Existing pilot records are evaluated against schema v1.0.0 and may fail because they predate it.
- No file is corrected or rewritten by this validator.
