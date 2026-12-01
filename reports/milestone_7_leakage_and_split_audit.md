# Milestone 7 — Leakage and Split Audit

This is a manifest audit, not a training-data export. Excluded records remain outside train/validation/test partitions.

- Manifest version: `1.0.0`.
- Split policy: `milestone7-grouped-v1`; seed: `2026`.
- Records inspected: **50**; assignments: **0**.
- Exact/near-duplicate pairs flagged across candidate inputs: **14** (source-text similarity threshold 0.92; automatic flag only).

## Task-specific manifest results

| Task | Assigned | Excluded | Eligible but unsplit |
|---|---:|---:|---:|
| task-a | 0 | 20 | 0 |
| task-b | 0 | 30 | 0 |

## Exclusion reasons

| Task | Reason | Records |
|---|---|---:|
| task-a | `abbreviation_unresolved_or_abstained` | 20 |
| task-a | `clinical_abbreviation_review_pending` | 20 |
| task-a | `reviewer_metadata_incomplete` | 20 |
| task-a | `source_not_approved:ref-mohfw-mdds-seed-link:blocked:blocked` | 20 |
| task-a | `unresolved_annotation_flags` | 20 |
| task-b | `bengali_validation_status_pending` | 30 |
| task-b | `clinical_validation_status_pending` | 30 |
| task-b | `english_validation_status_pending` | 30 |
| task-b | `fact_inventory_status_pending` | 30 |
| task-b | `reviewer_metadata_incomplete` | 30 |
| task-b | `source_not_approved:src-project-authored-synthetic-fixtures-m7:conditional:unresolved` | 10 |
| task-b | `source_not_approved:src-project-authored-synthetic-pilot:conditional:unresolved` | 20 |
| task-b | `unresolved_annotation_flags` | 30 |

## Near-duplicate pairs

- `abbr-gen-mohfw-od-tablet-001` ↔ `abbr-gen-mohfw-bd-tablet-002` (similarity 0.982); kept in the same group.
- `abbr-gen-mohfw-od-tablet-001` ↔ `abbr-gen-mohfw-qid-004` (similarity 0.974); kept in the same group.
- `abbr-gen-mohfw-od-tablet-001` ↔ `abbr-gen-mohfw-hs-010` (similarity 0.965); kept in the same group.
- `abbr-gen-mohfw-bd-tablet-002` ↔ `abbr-gen-mohfw-qid-004` (similarity 0.974); kept in the same group.
- `abbr-gen-mohfw-bd-tablet-002` ↔ `abbr-gen-mohfw-hs-010` (similarity 0.965); kept in the same group.
- `abbr-gen-mohfw-tid-003` ↔ `abbr-gen-mohfw-qid-004` (similarity 0.923); kept in the same group.
- `abbr-gen-mohfw-qid-004` ↔ `abbr-gen-mohfw-hs-010` (similarity 0.957); kept in the same group.
- `abbr-gen-mohfw-ac-005` ↔ `abbr-gen-mohfw-pc-006` (similarity 0.984); kept in the same group.
- `abbr-gen-mohfw-q2h-009` ↔ `abbr-gen-mohfw-q4h-011` (similarity 0.980); kept in the same group.
- `abbr-gen-mohfw-od-capsule-013` ↔ `abbr-gen-mohfw-bd-capsule-014` (similarity 0.983); kept in the same group.
- `abbr-gen-mohfw-od-capsule-013` ↔ `abbr-gen-mohfw-qid-capsule-016` (similarity 0.975); kept in the same group.
- `abbr-gen-mohfw-bd-capsule-014` ↔ `abbr-gen-mohfw-qid-capsule-016` (similarity 0.975); kept in the same group.
- `abbr-gen-mohfw-tid-tablet-015` ↔ `abbr-gen-mohfw-qid-capsule-016` (similarity 0.924); kept in the same group.
- `abbr-gen-mohfw-ac-medicine-017` ↔ `abbr-gen-mohfw-pc-medicine-018` (similarity 0.984); kept in the same group.

Automated text similarity can miss paraphrases and can flag short generic text. Human review remains necessary. No record becomes eligible solely because a split was assigned.
