# Human Review Workflow

**Applies to:** Task A and Task B v1.0.0 records. This workflow defines gates; it does not approve existing records.

## Controlled process

`source screening → rights approval → record preparation → annotation → independent review → correction → final review → training eligibility assessment`

| Stage / role | Responsibilities | Required evidence |
|---|---|---|
| Source screener | Identify the exact source/release, intended task, relevance, privacy concerns, and record-level provenance. | Source ID, URL, version, locator, access date, source-content lineage, issue flags. |
| Rights approver | Review the actual source terms for the proposed activity (read/reference, copy, adapt, translate, train, evaluate, redistribute, commercial use). Escalate uncertainty; do not infer permission from access. | Terms URL/text and version, decision for each activity, attribution/restrictions, rationale, approver role/date. |
| Annotator | Prepare a faithful source record and required fields; identify uncertainty and abstain or block where needed. | Original source kept distinct from annotation, spans/fact inventory, generation metadata, rationale. |
| Clinical reviewer | Confirm clinical meaning, original labels/evidence for Task A, and all critical facts in Task B outputs. | Independent clinical decision, role/date, notes, unresolved issue disposition. |
| English reviewer | Confirm grammatical, patient-friendly English and preservation of all source meaning. | Independent English decision, role/date, notes. |
| Bengali reviewer | Confirm natural Bengali and faithful clinical meaning; flag uncertain terms. | Independent Bengali decision, role/date, notes. |
| Fact-inventory reviewer | Independently compare Task B facts/spans with the complete source and both outputs. | Fact inventory decision, role/date, missing/extra-fact notes. |
| Final dataset curator | Verify schema, provenance/rights evidence, required independent reviews, issue flags, and split/leakage controls before eligibility. | Eligibility checklist, source decision, schema version, split manifest/version, curator role/date. |

## Decision handling

- **Correction:** keep the prior value/status and record the correction, reason, reviewer, date, and relationship to the revised version. Do not silently overwrite provenance or source text.
- **Disagreement:** preserve both annotations and reasons; refer to an independent qualified adjudicator. Do not average or automatically choose the model/source majority. Until resolved, set a blocking issue and keep the record ineligible.
- **Task A abstention:** insufficient context, conflicting sources, or multiple plausible senses means `abstain_for_human_review`; do not force a label.
- **Task B rejection/block:** incomplete or contradictory source text, unclear medication order, unsupported output, unresolved rights, or unresolvable translation issue blocks the record. Keep output fields null where the v1.0.0 schema permits and document the issue.
- **Reviewer independence:** where practical, reviewers should not be the annotator or have a conflict that could bias the decision. Record role and any declared conflict; do not invent names or qualifications.
- **Audit trail:** retain source/version/locator, source terms and access dates, original labels, annotation revisions, automated reports, all human decisions, disagreements, corrections, and split assignments.

## Training eligibility gate

A schema-valid item is not thereby clinically validated or training-approved. Each item must have all of the following before a curator may mark it eligible in a later, explicit workflow:

1. Permission for the precise reuse (including copying, model training, translation/adaptation as applicable, commercial context, and redistribution plan) recorded for every source.
2. The correct Task A or Task B v1.0.0 schema and complete source provenance.
3. All required independent human reviews completed and recorded.
4. No unresolved clinical, English, Bengali, fact-inventory, ambiguity, source, privacy, or licensing issue.
5. Approved train/validation/test assignment with source/duplicate group isolation.
6. No use of held-out test data in prompts, generation, training, or manual tuning.

The readiness checker only reports whether prerequisites appear present. It cannot itself approve rights, annotations, or clinical safety.
