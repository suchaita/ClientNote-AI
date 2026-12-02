# India abbreviation curation annotation notes

**Status (2026-12-02):** 100 independent project-authored synthetic drafts are present in `india_abbreviations_v1.jsonl`. All 100 have unique IDs and contexts; the curation validator found no exact duplicate fingerprints or near-duplicate context pairs. Twenty-two distinct abbreviation forms are represented, including OD, BD, TDS, QID, HS, SOS, and PRN.

## Annotation rules applied

- Contexts are synthetic and contain no real patient data. No MeDAL text, labels, or held-out examples were used to write them.
- The target expansions were manually checked against the cited ICMR or Kerala SHSRC terminology entries; PRN was additionally checked against the cited WHO health-workers manual. Contexts were authored to make the abbreviation sense apparent, especially for OD (oral route stated to distinguish it from ophthalmic OD) and HS (bedtime timing stated).
- A source's use of a short form is evidence it occurs in that document, not evidence of national prevalence or preferred prescribing practice.
- Source text reuse/training permissions have not been established. The synthetic sentence is original, but the reference evidence does not grant dataset licensing rights.
- Every entry stays `pending_source_check` and `pending_human_validation`; the populated expansion field is a proposed annotation, not clinical approval.
- The set is an annotation/review package. It is not an independent held-out score set until qualified reviewers adjudicate every row, resolve ambiguity, and the rights review approves the relevant use.

## Current status

| Measure | Count |
|---|---:|
| Draft records | 100 |
| Unique IDs | 100 |
| Distinct abbreviations | 22 |
| Exact duplicate contexts | 0 |
| Validator near-duplicate pairs | 0 |
| Source/right verified and human validated eligible items | 0 |

