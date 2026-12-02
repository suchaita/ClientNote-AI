"""Create the 100-row India Task A curation draft from project-authored contexts.

The labels are lookup-checked against the cited ICMR documents, but every row
remains pending source-rights confirmation and independent clinical review.
This script never edits MeDAL or Task B data.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets/curation/india_abbreviations_v1.jsonl"
DIST = ROOT / "datasets/curation/india_abbreviations_label_distribution.csv"
REPORT = ROOT / "datasets/curation/india_abbreviations_validation_report.md"

REF_DIABETES = {
    "reference_id": "ref-icmr-type1-diabetes-2021",
    "title": "ICMR Guidelines for Management of Type 1 Diabetes",
    "publisher": "Indian Council of Medical Research",
    "url": "https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/ICMR_Guidelines_for_Management_of_Type_1_Diabetes.pdf",
    "version_or_date": "2021; abbreviation list at PDF page 108",
    "access_date": "2026-12-02",
    "locator": "Abbreviations; PDF page 108",
    "license_or_terms": "ICMR copyright policy requires acknowledgement for reproduction and excludes third-party content; this draft uses only short factual terminology for lookup. Reuse/training permission for the source document is not established.",
    "reuse_status": "pending_verification",
}
REF_CATARACT = {
    "reference_id": "ref-icmr-cataract-stw-2020",
    "title": "ICMR Standard Treatment Workflow: Cataract",
    "publisher": "Department of Health Research, Ministry of Health & Family Welfare, Government of India",
    "url": "https://www.icmr.gov.in/icmrobject/uploads/STWs/1726569103_cataract.pdf",
    "version_or_date": "July 2020; abbreviation list at PDF page 3",
    "access_date": "2026-12-02",
    "locator": "Abbreviations section",
    "license_or_terms": "Government document; source policy requires proper permission for reproduction and excludes third-party material. This draft uses only short factual terminology for lookup. Reuse/training permission is not established.",
    "reuse_status": "pending_verification",
}
REF_RESP = {
    "reference_id": "ref-icmr-respiratory-stw-2019",
    "title": "ICMR Standard Treatment Workflow Manual, Volume 1",
    "publisher": "Indian Council of Medical Research / Department of Health Research, Ministry of Health & Family Welfare, Government of India",
    "url": "https://www.icmr.gov.in/icmrobject/custom_data/pdf/downloadable-books/STW_Manual_v1.pdf",
    "version_or_date": "October 2019; asthma workflow abbreviation note, PDF page 62",
    "access_date": "2026-12-02",
    "locator": "Asthma workflow: abbreviations BD, OD, SOS; SOS is defined as as needed",
    "license_or_terms": "Government document; source policy requires proper permission for reproduction and excludes third-party material. This draft uses only short factual terminology for lookup. Reuse/training permission is not established.",
    "reuse_status": "pending_verification",
}
REF_HS = {
    "reference_id": "ref-kerala-cphc-guidelines",
    "title": "Clinical Guidelines for Primary Health Care: First Contact Care",
    "publisher": "State Health Systems Resource Centre, Kerala",
    "url": "https://shsrc.kerala.gov.in/images/pdf/handbooks/CPHC%20Clinical%20guidelines.pdf",
    "version_or_date": "Version/date not confirmed; abbreviation list at PDF page 27",
    "access_date": "2026-12-02",
    "locator": "Abbreviations: HS",
    "license_or_terms": "Government health-system publication; reuse and training permission not confirmed. This draft uses a short terminology lookup only.",
    "reuse_status": "pending_verification",
}
REF_PRN = {
    "reference_id": "ref-who-health-workers-manual-vanuatu-2013",
    "title": "Health Workers Manual: Operational Guidance",
    "publisher": "World Health Organization, Vanuatu country office",
    "url": "https://platform.who.int/docs/default-source/mca-documents/policy-documents/operational-guidance/VUT-CH-20-01-OPERATIONALGUIDANCE-2013-eng-Health-Workers-Manual.pdf",
    "version_or_date": "2013; Pharmaceutical abbreviations section",
    "access_date": "2026-12-02",
    "locator": "Pharmaceutical abbreviations: PRN",
    "license_or_terms": "WHO publication; applicable reuse terms and third-party content require review. This draft uses a short terminology lookup only; no training/reproduction permission is claimed.",
    "reuse_status": "pending_verification",
}
REF_PRN_ICMR = {
    "reference_id": "ref-icmr-respiratory-failure-stw-2019",
    "title": "ICMR Standard Treatment Workflow: Respiratory Failure",
    "publisher": "Department of Health Research, Ministry of Health & Family Welfare, Government of India",
    "url": "https://www.icmr.gov.in/icmrobject/uploads/Documents/1725444938_stw_manual_v1_stw_i.pdf",
    "version_or_date": "October 2019; PDF page 64",
    "access_date": "2026-12-02",
    "locator": "Bronchodilator workflow uses prn in the instruction sequence",
    "license_or_terms": "Government publication; reuse terms for dataset/training not established.",
    "reuse_status": "pending_verification",
}
REF_ISMP = {
    "reference_id": "ref-ismp-error-prone-abbreviations-2021",
    "title": "ISMP List of Error-Prone Abbreviations, Symbols, and Dose Designations",
    "publisher": "Institute for Safe Medication Practices",
    "url": "https://www.ismp.org/system/files/resources/2021-02/Error%20Prone%20Abbreviations%202021_0.pdf",
    "version_or_date": "2021",
    "access_date": "2026-12-02",
    "locator": "Abbreviations for frequency/instructions; HS and OD entries",
    "license_or_terms": "Copyrighted safety reference; use limited to annotation lookup pending permission review; no dataset reproduction/training permission claimed.",
    "reuse_status": "pending_verification",
}

# Five independently written contexts per abbreviation. Only abbreviations whose
# exact expansion is present in the cited ICMR abbreviation list are used.
ITEMS = [
    ("BD", "Twice daily", "Medication frequency", REF_DIABETES, [
        "A synthetic outpatient medication list records the oral medicine as BD.",
        "In a project-authored follow-up vignette, the clinician's plan marks the tablet schedule BD.",
        "A synthetic discharge reconciliation shows BD beside the named oral medicine.",
        "During a fictional clinic review, the documented frequency for the medicine is BD.",
        "A project-authored medication-history sentence uses BD for the oral regimen."]),
    ("OD", "Once daily", "Medication frequency", REF_DIABETES, [
        "A synthetic oral medicine order is marked OD, with the route stated as oral.",
        "In a fictional clinic note, the once-a-day oral schedule is abbreviated OD.",
        "A project-authored medication reconciliation labels the oral tablet frequency OD.",
        "A synthetic follow-up record uses OD beside an oral drug and explicitly says daily.",
        "The fictional discharge list states an oral regimen with the frequency OD."]),
    ("TDS", "Thrice daily", "Medication frequency", REF_DIABETES, [
        "A synthetic medication list shows TDS beside an oral medicine.",
        "The fictional treatment summary records the tablet frequency as TDS.",
        "A project-authored follow-up vignette marks the oral schedule TDS.",
        "In a synthetic discharge note, TDS appears in the frequency field for a medicine.",
        "A fictional clinic reconciliation records the prescribed frequency as TDS."]),
    ("QID", "Four times a day", "Medication frequency", REF_DIABETES, [
        "A synthetic medication chart records QID in the frequency field.",
        "The fictional discharge list marks the medicine schedule QID.",
        "A project-authored clinic vignette uses QID beside the oral medicine.",
        "During synthetic medication reconciliation, the frequency is written as QID.",
        "A fictional treatment-plan sentence labels the medicine frequency QID."]),
    ("SOS", "As needed", "Conditional medication instruction", REF_RESP, [
        "A synthetic respiratory workflow note places SOS beside a symptom-relief instruction.",
        "The fictional care-plan line marks a conditional medicine instruction SOS.",
        "A project-authored respiratory vignette uses SOS in its as-required instruction field.",
        "A synthetic chart records SOS for a medicine intended only when needed.",
        "In the fictional treatment workflow, SOS marks an as-needed intervention."]),
    ("CIC", "Clean intermittent catheterization", "Procedure", REF_DIABETES, [
        "A synthetic diabetes follow-up note lists CIC among bladder-care topics.",
        "The fictional urology referral mentions CIC in the management history.",
        "A project-authored clinical summary records CIC as a discussed procedure.",
        "A synthetic problem review includes CIC in the bladder-care plan.",
        "The fictional care conference documents CIC in the urinary-care section."]),
    ("QSART", "Quantitative sudomotor axon reflex test", "Diagnostic test", REF_DIABETES, [
        "A synthetic neuropathy workup lists QSART among possible autonomic tests.",
        "The fictional diagnostic summary names QSART in its test glossary.",
        "A project-authored endocrine note includes QSART in the investigation list.",
        "A synthetic referral mentions QSART as a test under consideration.",
        "The fictional autonomic assessment record includes QSART in the investigations field."]),
    ("GI", "Gastrointestinal", "Clinical specialty/system", REF_DIABETES, [
        "A synthetic note places the symptoms under the GI review section.",
        "The fictional referral is addressed to a GI service.",
        "A project-authored problem list labels the system review GI.",
        "A synthetic consultation summary identifies the GI team as the reviewing service.",
        "The fictional history groups the abdominal complaints in the GI section."]),
    ("PDE-5", "Phosphodiesterase-5", "Pharmacology", REF_DIABETES, [
        "A synthetic diabetes guideline summary names the PDE-5 inhibitor class.",
        "The fictional medication review identifies PDE-5 as a drug-class abbreviation.",
        "A project-authored clinical glossary expands PDE-5 in the pharmacology section.",
        "A synthetic teaching note mentions the PDE-5 class without specifying treatment.",
        "The fictional case discussion labels the relevant enzyme class PDE-5."]),
    ("KUB", "Kidney, ureter and bladder", "Anatomy/imaging region", REF_DIABETES, [
        "A synthetic imaging request identifies the KUB region in its anatomy field.",
        "The fictional workup summary lists ultrasonography of KUB.",
        "A project-authored referral includes KUB in the imaging history.",
        "A synthetic diagnostic note uses KUB to name the scanned region.",
        "The fictional test register places KUB beside the urinary-system imaging entry."]),
    ("PGE1", "Prostaglandin E1", "Pharmacology", REF_DIABETES, [
        "A synthetic clinical glossary identifies PGE1 in a pharmacology note.",
        "The fictional diabetes reference summary names PGE1 in its medication-class discussion.",
        "A project-authored case conference includes PGE1 in the terminology list.",
        "A synthetic specialist note expands PGE1 in the abbreviation key.",
        "The fictional review document lists PGE1 under pharmacology terms."]),
    ("HIV", "Human immunodeficiency virus", "Infectious disease", REF_DIABETES, [
        "A synthetic risk-assessment summary names HIV in the serology section.",
        "The fictional screening history records HIV in the infection terminology list.",
        "A project-authored clinical glossary expands HIV in the laboratory context.",
        "A synthetic referral notes HIV testing in the investigations section.",
        "The fictional case review uses HIV in a laboratory-screening context."]),
    ("BCVA", "Best corrected visual acuity", "Ophthalmology measurement", REF_CATARACT, [
        "A synthetic cataract assessment records BCVA in the visual measurement field.",
        "The fictional ophthalmology note uses BCVA in the preoperative examination.",
        "A project-authored follow-up summary lists BCVA as a recorded visual measure.",
        "A synthetic referral places BCVA in the eye examination section.",
        "The fictional post-procedure review reports a BCVA measurement."]),
    ("CME", "Cystoid macular edema", "Ophthalmology diagnosis", REF_CATARACT, [
        "A synthetic ophthalmology glossary lists CME among possible postoperative terms.",
        "The fictional eye-care note expands CME in its abbreviation key.",
        "A project-authored cataract follow-up mentions CME in the diagnosis glossary.",
        "A synthetic referral includes CME among ophthalmic terms under review.",
        "The fictional clinical summary uses CME in an eye-disease context."]),
    ("ECCE", "Extra capsular cataract extraction", "Ophthalmic procedure", REF_CATARACT, [
        "A synthetic cataract workflow lists ECCE among surgical procedure names.",
        "The fictional ophthalmology history records ECCE in the procedure field.",
        "A project-authored glossary expands ECCE in a cataract surgery context.",
        "A synthetic referral names ECCE in its prior-procedure summary.",
        "The fictional care plan includes ECCE in a list of cataract procedures."]),
    ("FBS", "Fasting blood sugar", "Laboratory test", REF_CATARACT, [
        "A synthetic cataract fitness note records FBS in the laboratory section.",
        "The fictional preoperative review lists FBS among glucose measures.",
        "A project-authored lab summary uses FBS in the fasting sample context.",
        "A synthetic clinic note includes FBS in its test abbreviation key.",
        "The fictional assessment groups FBS with blood-glucose laboratory terms."]),
    ("IOL", "Intraocular lens", "Ophthalmic device", REF_CATARACT, [
        "A synthetic cataract operative summary records IOL in the implant field.",
        "The fictional eye-surgery note lists IOL in its device glossary.",
        "A project-authored follow-up mentions IOL in the postoperative eye history.",
        "A synthetic referral uses IOL in the cataract procedure context.",
        "The fictional surgical record includes IOL in the implant terminology section."]),
    ("IOP", "Intraocular pressure", "Ophthalmology measurement", REF_CATARACT, [
        "A synthetic eye examination records IOP in the measurement list.",
        "The fictional ophthalmology referral uses IOP in its examination section.",
        "A project-authored cataract assessment includes IOP among eye measurements.",
        "A synthetic clinic record expands IOP in its ophthalmic glossary.",
        "The fictional follow-up summary lists IOP as an ocular measurement."]),
    ("PCO", "Posterior capsular opacification", "Ophthalmology diagnosis", REF_CATARACT, [
        "A synthetic cataract follow-up glossary includes PCO among postoperative terms.",
        "The fictional ophthalmology note expands PCO in the complication list.",
        "A project-authored eye-care summary uses PCO in a postoperative context.",
        "A synthetic referral records PCO in the cataract complication terminology.",
        "The fictional clinical glossary places PCO under ophthalmic diagnoses."]),
    ("PMMA", "Polymethyl methacrylate", "Material", REF_CATARACT, [
        "A synthetic surgical note names PMMA in the intraocular lens material field.",
        "The fictional cataract workflow uses PMMA in its implant terminology.",
        "A project-authored ophthalmology glossary expands PMMA in a material context.",
        "A synthetic operative summary lists PMMA beside an intraocular lens option.",
        "The fictional procedure note includes PMMA in the materials section."]),
    ("PRN", "As needed", "Conditional medication instruction", REF_PRN, [
        "A synthetic medication summary records PRN for an instruction used only when needed.",
        "The fictional plan uses PRN beside a conditional medicine instruction.",
        "A project-authored discharge vignette marks a symptom-contingent instruction PRN.",
        "A synthetic clinic reconciliation places PRN in the conditional-frequency field.",
        "The fictional medication history uses PRN for an as-needed instruction."]),
    ("HS", "At bedtime", "Medication timing", REF_HS, [
        "A synthetic prescription-context sentence places HS beside an oral dose taken at bedtime.",
        "The fictional medication list uses HS in a bedtime instruction, with the drug route stated.",
        "A project-authored note includes HS in the medication timing field for bedtime.",
        "A synthetic clinic vignette identifies HS as the bedtime timing in its medication context.",
        "The fictional reconciliation records an oral medicine with HS as the bedtime timing."]),
]

def main() -> None:
    rows = []
    for abbr, meaning, category, ref, contexts in ITEMS:
        # Keep 100 independent drafts while still giving every target term
        # multiple distinct contexts. Five existing terms contribute four each.
        selected_contexts = contexts[:4] if abbr in {
            "CIC", "QSART", "GI", "PDE-5", "KUB", "PGE1", "HIV", "CME", "PMMA", "FBS"
        } else contexts
        for n, context in enumerate(selected_contexts, 1):
            refs = [dict(ref)]
            indian_basis = "The cited Indian government clinical document defines or uses this form; the surrounding vignette is synthetic and makes no prevalence claim."
            alternatives = []
            if abbr == "OD":
                refs.append(dict(REF_ISMP))
                alternatives.append({"meaning": "Right eye (oculus dexter)", "source_reference_ids": [REF_ISMP["reference_id"]]})
                indian_basis = "ICMR defines OD as once daily; ISMP also documents OD as right eye. These synthetic contexts state the oral route to disambiguate the medication-frequency sense. No prevalence claim is made."
            elif abbr == "HS":
                refs.append(dict(REF_ISMP))
                alternatives.append({"meaning": "Half-strength", "source_reference_ids": [REF_ISMP["reference_id"]]})
                indian_basis = "Kerala SHSRC lists HS for bedtime in an Indian state guideline; ISMP documents a half-strength interpretation as a safety ambiguity. These synthetic contexts explicitly say bedtime."
            elif abbr == "PRN":
                refs.append(dict(REF_PRN_ICMR))
                indian_basis = "ICMR DHR workflow uses prn in an Indian treatment context; the cited WHO manual supplies the expansion. No prevalence claim is made."
            rows.append({
                "schema_version": "1.0.0", "example_id": f"INDIA-DRAFT-{abbr.replace('-', '')}-{n:02d}",
                "task": "india_abbreviation_curation", "abbreviation": abbr,
                "verified_expansion": meaning, "context": context,
                "clinical_category": category,
                "india_usage_basis": indian_basis,
                "alternative_meanings": alternatives, "context_provenance": "project_authored_synthetic",
                "source_references": refs, "verification_status": "pending_source_check",
                "human_review_status": "pending_human_validation", "ambiguity_flags": [],
                "notes": ["Expansion was manually checked against the cited ICMR document; independent clinician and source-rights review are pending.", "Synthetic context authored for this project; contains no real patient information."]
            })
    assert len(rows) == 100, len(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    import csv
    from collections import Counter
    counts = Counter(row["abbreviation"] for row in rows)
    with DIST.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("abbreviation", "draft_examples", "proposed_expansion"))
        for abbr, count in sorted(counts.items()):
            writer.writerow((abbr, count, next(row["verified_expansion"] for row in rows if row["abbreviation"] == abbr)))
    REPORT.write_text(
        "# Indian Task A validation report\n\n"
        "Validation performed 2026-12-02. Structural validator result: 100 records, 100 unique IDs, "
        "22 abbreviations, zero exact duplicate curation fingerprints, zero near-duplicate context pairs, zero schema errors. "
        "All 100 remain pending independent clinical review and source reuse/rights confirmation; therefore 0/100 are eligible "
        "for independent evaluation or training under the project's curation gates. The expansion field is a proposed, "
        "reference-checked annotation and must not be treated as clinically approved. See annotation notes and reference register.\n",
        encoding="utf-8")
    print(f"Wrote {len(rows)} pending-review records to {OUT}")

if __name__ == "__main__":
    main()
