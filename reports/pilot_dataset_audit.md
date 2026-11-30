# ClinicalNote AI — Pilot Dataset Audit

**Audit scope:** Milestone 3 review of the four pilot JSONL files, the two generation scripts, and the README.  
**Audit date:** 2026-11-30  
**Disposition:** Audit only. No seed, pilot, script, or README was modified. No example was approved. No model was loaded and no new example was generated.

## Summary

Inspected 40 pilot records (20 abbreviation and 20 discharge-simplification records), plus 40 corresponding seed records. All four files parse as JSONL. Pilot IDs are unique, all rows have the correct task label, no exact duplicate records were found, and every example remains pending human validation.

The pilot is **structurally reviewable, but not ready to be treated as clinically validated or used for training**. Main concerns:

1. The discharge examples are general synthetic instructions. They do not cover surgical reports or discharge summaries, and have little coverage of medication names, doses, routes, or frequency preservation.
2. The English drafts often repeat already-simple source text, so this pilot does not yet show meaningful simplification.
3. The abbreviation examples test a small set of frequency codes in fictional contexts. OD is explicitly ambiguous in clinical practice, but the records do not have a structured ambiguity flag.
4. The URL recorded for the abbreviation source currently returns 404. An official NHSRC-hosted copy of the code directory contains the listed meanings, but is labeled a draft for discussion; the seeds also state that reuse terms were not found.
5. The README does not describe the newly added dataset pipeline or pilot records.

## Structural validation

| File | Records | JSONL parse | Required content / provenance | Status |
|---|---:|---|---|---|
| `datasets/raw/abbreviation_verified_seeds.jsonl` | 20 | Pass | Seed ID, abbreviation, meaning, source object | No validation status field; these are input seeds, not approved output examples |
| `datasets/generated/abbreviation_pilot.jsonl` | 20 | Pass | Context, abbreviation, target, verified meaning, source, seed ID, generation metadata | All `pending_human_validation` |
| `datasets/raw/discharge_instruction_seeds.jsonl` | 20 | Pass | Seed ID, source instruction, English/Bengali pilot draft, source object | No validation status field; these are input seeds |
| `datasets/generated/discharge_pilot.jsonl` | 20 | Pass | Original instruction, English, Bengali, source, seed ID, generation metadata | All pending; English and Bengali each pending |

All 40 pilot IDs are unique. The task labels are `abbreviation_resolution` and `discharge_simplification`, respectively. All pilot records retain source metadata and match their corresponding seed content. No exact duplicate JSON objects or repeated pilot contexts/source instructions were found.

The abbreviation records use `generation.method = seed_pilot` and `model = null`; the discharge records use `generation.method = curated_pilot` and `model = null`. These metadata were left unchanged. Both describe non-Qwen pilot content; the abbreviation label is less explicit about curation and may confuse readers, but should only be changed through an approved metadata correction.

## Clinical meaning and preservation

### Abbreviation task

The 12 meanings used in the 20 examples match the medication-frequency entries shown in the recorded code-directory source: OD, BD, TID, QID, AC, PC, SOS, QH, Q2H, HS, Q4H, and STAT. The source describes OD as “Once a day” and BD as “Twice a day,” consistent with the seed targets. The seeds note that OD has other meanings, and the example context is medication frequency.

However, abbreviation ambiguity is not represented in a machine-readable field. A future reviewer or training filter cannot distinguish a one-sense example from a context-sensitive abbreviation such as OD from the schema alone. The source contexts are synthetic and contain phrases such as “one tablet” or “one capsule”; these are example context details, not facts verified by the frequency glossary. The target is only the expansion, so it does not retain the entire input instruction as an output. Confirm that extraction-only targets meet the updated requirement to preserve the original clinical instruction.

### Discharge task

The numeric strings present in the source are preserved in both languages: `12/05/2026`, `102°F`, and `2 weeks`. Negations/restrictions in the two relevant examples (“does not stop” and “Do not lift…”) are retained in the English and Bengali drafts. Warning and escalation instructions for fever, bleeding, breathing difficulty, swelling, and spreading redness are present in both language outputs.

There are no concrete medicine names, dose amounts, routes, or medication schedules in these 20 source instructions, so preservation of those categories cannot be assessed from this pilot. Generic references to a “medicine list” and “prescription label” are not medication examples. “Drink water as directed in your discharge plan” depends on another document not included in the record; the output preserves that dependency but the source itself is incomplete when read alone. “Follow the prescription label for each medicine” similarly refers to external instructions and must not be filled in by a simplifier.

The current numeric check in the generation script only compares numeric strings. It does not detect a changed unit (for example, °F changed to °C), changed medicine name, altered route/frequency, a dropped negation, or a changed warning. A passing numeric check is therefore not a clinical-preservation check.

## English quality

The English is grammatical and generally preserves the source meaning. Several examples are already plain language and remain unchanged or nearly unchanged: the wound, rest, and redness examples. This is safe for meaning preservation but offers little evidence that the system can simplify complex medical text.

The “support device” and “prescription label” examples still use terms some patients may find unclear. The pilot does not include a reading-level target or readability measurement. In “Keep a copy of these instructions for your records,” the English output drops “for your records.” The main action remains, but the purpose is omitted; retain it or have a reviewer decide whether that detail is material.

## Bengali quality

The translations are understandable overall and preserve the explicit numbers and the visible negation/restriction in the pilot. “ফলো-আপ” and “ড্রেসিং” are common borrowed clinical terms, but a patient review should confirm they are familiar to the intended audience.

Examples needing closer language review:

- `synthetic-water`: “আপনার ছাড়পত্রের পরিকল্পনায় যেমন বলা হয়েছে” is understandable but somewhat literal/unnatural. A Bengali reviewer should choose a more natural phrase for “as directed in your discharge plan” without adding directions.
- `synthetic-walk`: “সহায়ক যন্ত্র” is broad and formal. Since the English source is also nonspecific, the translation should remain nonspecific, but a patient reviewer should assess whether this phrase is clear.
- `synthetic-copy`: the Bengali retains the instruction to keep a copy but, like the English, does not explicitly retain the purpose “for your records.”

These are review observations, not approvals or definitive Bengali clinical-linguist judgments. Every Bengali output remains pending human validation.

## Abbreviation source and ambiguity review

The recorded URL `https://www.mohfw.gov.in/sites/default/files/Part-III%20Code%20Directories%20Health%20MDDS.pdf` returned 404 during this audit. An official [NHSRC-hosted copy of the Part-III code directory](https://nhsrcindia.org/sites/default/files/2021-04/Part-III%20Code%20Directories%20Health%20MDDS_0.pdf) contains the same listed medication-frequency codes and expansions. The [NHSRC index](https://www.nhsrcindia.org/ref-MDASFHD-DVFD) describes the material as a “Draft Version For Discussion.” The current seed fields also say the licence/reuse terms were not stated, so permission to redistribute these source-derived records remains unresolved.

OD is appropriately presented in a medication context but remains a high-risk ambiguous abbreviation (including an ophthalmic sense). The contexts help, but the records lack fields such as `ambiguity_status`, `sense_context`, or `human_review_reason`. Other abbreviations can also have domain-specific meanings. The generator currently trusts any supplied seed meaning and prompts Qwen to write a context; it does not check that Qwen's sentence actually makes the intended sense clear. It also does not implement an “unknown/ambiguous—refer to human” output.

## Examples requiring human correction or decision

No record has been automatically approved. These should remain pending:

| Record / seed | Review issue |
|---|---|
| `abbr-gen-mohfw-od-tablet-001`, `abbr-gen-mohfw-od-capsule-013` | Confirm the medication-frequency interpretation of OD is sufficiently clear and decide how ambiguity should be represented. |
| All abbreviation pilot rows | Confirm that an expansion-only target satisfies the updated instruction-preservation objective; confirm the synthetic “one tablet/capsule” context wording is acceptable for training. |
| All abbreviation pilot rows | Replace or supplement the stale recorded source URL with a working source reference after confirming acceptable source terms. The alternate NHSRC copy is marked draft for discussion. |
| `discharge-gen-synthetic-water-003` | Review Bengali naturalness and retain the explicit dependency on the discharge plan without inventing a quantity or schedule. |
| `discharge-gen-synthetic-walk-006` | Patient-review the clarity of “support device” / “সহায়ক যন্ত্র”; do not guess a specific device. |
| `discharge-gen-synthetic-copy-020` | Decide whether the purpose “for your records” must remain explicitly in both outputs. |
| `discharge-gen-synthetic-prescription-014` | Confirm the rewording preserves “follow the prescription label” and does not imply any new dose or schedule. |
| `discharge-gen-synthetic-followup-007` | Confirm the date format is understood by the intended audience; the exact date string is preserved, but the format itself can be interpreted differently across locales. |

## Pipeline and README observations

- The README still describes an environment preflight and does not document the dataset schemas, seed files, pilot files, validation statuses, or Colab commands.
- There is no audit/validation script yet. The current generation scripts check basic seed fields and output existence, but not duplicate inputs, source/licence completeness, context ambiguity, or the full clinical-preservation requirements.
- `generate_discharge_examples.py` checks only numeric string equality; it does not compare units or clinical entities and can still emit an unsafe translation that passes that check.
- Both scripts repeat seeds when `--limit` exceeds the input count. The current pilot has a one-to-one match, but larger limits may produce repeated seed material with different IDs.
- The primary-task pilot has no field that classifies an item as a surgical report, postoperative instruction, or discharge summary/instruction. At present it covers only short instructions, some of which are postoperative-style.
- The scripts keep generated outputs pending, which is correct. Their prompts are safeguards for generation, not proof of accuracy.

## Recommendations for the next batch

1. Keep all 40 records pending until a reviewer signs off. Add explicit reviewer identity/date and correction notes only through the later approved validation workflow.
2. Resolve source URL and reuse terms for the abbreviation meanings before distributing or training on source-derived data. Keep both the source reference and the context-specific sense.
3. Add explicit ambiguity/incompleteness fields so ambiguous abbreviations and instructions can be routed to human review rather than guessed.
4. Define Task A's output format so it expands the abbreviation while retaining the rest of the original instruction if preservation is required.
5. Improve coverage for Task B with clearly sourced or synthetic examples in all three requested categories: surgical reports, postoperative instructions, and discharge summaries/instructions. Include controlled examples containing medicine names, doses, units, routes, frequency, duration, meal timing, negation, warning signs, and follow-up details.
6. Have Bengali translations reviewed by a fluent Bengali speaker familiar with patient-facing healthcare language. Record that review separately from English review.
7. Expand automated validation beyond number checks: compare dose/unit strings, medicine names, routes, frequency, duration, warning/action statements, and negation; treat automated checks as flags, not approvals.
8. Add duplicate/leakage and source-term checks during the approved validation/preparation milestone, and document the pipeline in the README.

## Audit outcome

**Structure:** Pass for the 40 pilot records.  
**Duplicate check:** No exact duplicates detected.  
**Clinical readiness:** Not established; key preservation categories are not represented in the discharge pilot, and the abbreviation task needs explicit ambiguity handling.  
**Human validation:** Still required for every record, especially Bengali text and OD examples.  
**Training eligibility:** Do not treat the pending pilot as approved training data.
