# Task B — Clinical Text Simplification Annotation Guidelines

**Schema:** Task B JSONL v1.0.0 (`schemas/task_b_v1.json`)  
**Outputs:** patient-friendly simple English and Bengali.  
**Status:** Annotation procedure; examples are fictional templates, not medical advice.

## Purpose and reading level

Make the source easier to understand without changing any clinical fact. Aim for English that a typical 13-year-old can understand: common words, short sentences, one instruction per sentence where practical. Do not simplify away precision. Bengali should sound natural and respectful to ordinary patients, as reviewed by a fluent Bengali clinical-language reviewer.

## Source selection and eligibility

Assign one schema `text_type`: `surgical_report`, `postoperative_instruction`, `discharge_summary`, or `discharge_instruction`.

- **Surgical report:** a complete report of a procedure and relevant findings. It may be included only if the project has a defined, approved reason to convert this document type into patient-facing language; do not turn technical findings into advice.
- **Postoperative instruction:** explicit after-procedure care, medication, activity, warning, or follow-up directions. The instruction and its scope must be clear.
- **Discharge summary:** a coherent summary intended to communicate the hospitalization, procedures, condition at discharge, medications, precautions, and follow-up. Do not treat a general note or transcription as a discharge summary based only on its title.
- **Discharge instruction:** clear instructions explicitly intended for a patient at discharge.

MTSamples is a candidate source, not a guarantee of document type or completeness. Inspect each item itself. Reject or quarantine incomplete instructions, ambiguous medication orders, contradictory directions, unverifiable text or author/source lineage, residual identifiers, and source material whose reuse rights are unresolved. A source that is readable online is not thereby approved for model training or translation. Do not translate MTSamples content while its reuse/translation terms remain unresolved.

## Clinical fact inventory

Before drafting either language, a reviewer reads the complete source and creates `critical_clinical_facts`. Record each relevant fact with its exact zero-based, half-open `source_span`, `category`, optional normalized `canonical_value`, and whether it must appear in each output. A second reviewer checks the inventory against the source; automated number checks cannot establish completeness.

Capture all applicable items:

- medication names;
- dose, units, quantities;
- route, frequency, duration;
- timing and meal instructions;
- negations and restrictions;
- activity limits and wound care;
- warning signs and emergency actions;
- follow-up dates, intervals, locations, and appointments;
- procedure steps, anatomy/laterality, and other facts needed to preserve meaning.

Do not infer a missing dose, medicine, duration, reason, or clinical recommendation. If the source is incomplete, ambiguous, or contradictory, add the relevant `issue_flags`, keep affected outputs `null`, and route it for clarification or rejection.

## English simplification

- Prefer familiar words and short, direct sentences.
- Keep every source instruction, qualifier, warning, restriction, and uncertainty.
- Do not add advice, explanations, reasons, symptoms, or steps that the source does not state.
- Do not omit or alter medication names, numbers, units, frequency, duration, route, timing, or meals.
- Keep negation and its scope intact. “May” must not become “will”; “if” must not become “when.”
- Do not convert units, schedules, or abbreviations unless the source itself gives an unambiguous equivalent and the clinical reviewer approves it.

## Bengali translation

- Write natural, patient-friendly Bengali rather than word-for-word English syntax.
- Keep medication names, numbers, units, timing, warnings, restrictions, and urgency unchanged in meaning. Retain an English medicine name when translating it could obscure identity.
- Do not replace an unfamiliar medical term with a broader or more certain claim. Flag terminology that needs a Bengali clinical reviewer.
- A literal translation is not automatically safe; review who must act, what must be done or avoided, when it applies, and what condition triggers a warning.
- Do not treat an AI-generated Bengali draft as verified.

## Independent review gates

Four distinct review decisions are required and recorded in the corresponding v1.0.0 statuses:

1. **Clinical factual fidelity:** a qualified clinical reviewer checks each output against the source and fact inventory.
2. **Simple English quality:** an English reviewer checks clarity, grammar, reading level, and completeness.
3. **Bengali language quality:** a fluent Bengali reviewer checks idiom, readability, grammar, and meaning.
4. **Fact inventory completeness:** a reviewer independently checks that all relevant source facts and spans were captured.

One automated validator cannot approve these four dimensions. Where practical, reviewers should be independent of the annotator and should disclose relevant conflicts.

## Illustrative examples (fictional placeholders; not medical advice)

These examples demonstrate preservation only. Bracketed values stand for source text that must be supplied and verified in a real, authorized record. They are not recommendations or usable patient instructions.

```text
Source fixture: Fixture has [DRUG] at [DOSE].
Simple English fixture: Fixture has [DRUG] at [DOSE].
Bengali fixture: পরীক্ষামূলক পাঠ্যে [DRUG] [DOSE] উল্লেখ আছে।
Facts to preserve: exact [DRUG] span; exact [DOSE] span.
```

The Bengali sentence means only that the fixture text mentions the placeholders. It does not tell anyone to take medicine. In real annotations, preserve all source-listed facts and do not fill placeholders.

## Reviewer checklists

### Clinical reviewer

- [ ] Source is eligible, complete, internally consistent, and free of unresolved provenance/reuse issues.
- [ ] Every medicine, dose, unit, quantity, route, frequency, duration, timing, and meal instruction is unchanged.
- [ ] Negations, restrictions, wound-care steps, warnings, emergency actions, and follow-up instructions are all preserved with the same scope and urgency.
- [ ] No missing information has been invented and uncertainty remains uncertainty.
- [ ] Both outputs faithfully express every item in the source fact inventory.
- [ ] Clinical status, reviewer role, date, and rationale are recorded.

### English reviewer

- [ ] English is grammatical, short, clear, and patient-friendly at the target reading level.
- [ ] No clinical fact, warning, qualifier, restriction, or instruction was added, omitted, or changed.
- [ ] English status, reviewer role, date, and rationale are recorded.

### Bengali reviewer

- [ ] Bengali is natural, respectful, and understandable to ordinary patients.
- [ ] Medicine names, quantities, units, timing, negation, restriction, warning, urgency, and follow-up remain faithful.
- [ ] Any uncertain term is flagged for clinical review rather than guessed.
- [ ] Bengali status, reviewer role, date, and rationale are recorded.

### Fact-inventory reviewer

- [ ] Every relevant source fact has a correct category and exact matching source span.
- [ ] No critical fact was inferred from outside the source.
- [ ] Each required output is marked for each fact.
- [ ] Fact-inventory status, reviewer role, date, and rationale are recorded.
