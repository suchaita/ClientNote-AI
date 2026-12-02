"""Build disjoint project-authored synthetic Task B training/val candidates and 100-item test set.

All generated records are 100% synthetic (no real patient data), include exact
character-offset clinical fact spans, and remain marked pending_human_validation
until independent clinical, English, and Bengali reviewers sign off.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS_OUT = ROOT / "data/candidates/task_b_synthetic_corpus_v1.jsonl"
DEFAULT_TEST_OUT = ROOT / "data/evaluation/submission_test_task_b_v1.jsonl"

SOURCE_ENTRY = {
    "source_id": "src-project-authored-synthetic-pilot",
    "title": "ClinicalNote AI project-authored synthetic discharge instructions",
    "publisher": "ClinicalNote AI project",
    "url": None,
    "access_date": "2026-12-02",
    "section_or_page": None,
    "version_or_date": "2026-12-02",
    "license_or_terms": "Project-authored synthetic clinical discharge instructions; no real patient data.",
    "license_url": None,
    "reuse_status": "permitted",
    "source_type": "project_authored_synthetic",
}

# Each scenario tuple: (domain, text_type, med_src, med_en, med_bn, med_facts,
#                       care_src, care_en, care_bn, care_facts,
#                       warn_src, warn_en, warn_bn, warn_facts)
MED_ORDERS: list[dict[str, Any]] = [
    {
        "src": "Tab. Metformin 500 mg PO BD after meals for 30 days.",
        "en": "Take 1 tablet of Metformin 500 mg by mouth twice daily after meals for 30 days.",
        "bn": "খাবারের পর দিনে ২ বার মুখ দিয়ে ৫০০ মিগ্রা মেটফরমিন ট্যাবলেট ১টি করে ৩০ দিন খান।",
        "facts": [
            ("medication_name", "Metformin"),
            ("dose", "500 mg"),
            ("route", "PO"),
            ("frequency", "BD"),
            ("meal_instruction", "after meals"),
            ("duration", "30 days"),
        ],
    },
    {
        "src": "Cap. Amoxicillin 500 mg PO TDS for 7 days; do not skip doses.",
        "en": "Take Amoxicillin 500 mg by mouth three times daily for 7 days, and do not skip any dose.",
        "bn": "মুখ দিয়ে দিনে ৩ বার ৫০০ মিগ্রা অ্যামোক্সিসিলিন ক্যাপসুল ৭ দিন খান; কোনো ডোজ বাদ দেবেন না।",
        "facts": [
            ("medication_name", "Amoxicillin"),
            ("dose", "500 mg"),
            ("route", "PO"),
            ("frequency", "TDS"),
            ("duration", "7 days"),
            ("negation", "do not skip doses"),
        ],
    },
    {
        "src": "Tab. Amlodipine 5 mg PO OD at 8 AM; do not stop without doctor advice.",
        "en": "Take Amlodipine 5 mg by mouth once daily at 8 AM, and do not stop it without asking your doctor.",
        "bn": "সকাল ৮টায় মুখ দিয়ে দিনে ১ বার ৫ মিগ্রা অ্যামলোডিপিন ট্যাবলেট খান; ডাক্তারের পরামর্শ ছাড়া বন্ধ করবেন না।",
        "facts": [
            ("medication_name", "Amlodipine"),
            ("dose", "5 mg"),
            ("route", "PO"),
            ("frequency", "OD"),
            ("timing", "8 AM"),
            ("negation", "do not stop without doctor advice"),
        ],
    },
    {
        "src": "Tab. Paracetamol 650 mg PO SOS for fever above 100.4°F, maximum 4 doses in 24 hours.",
        "en": "Take Paracetamol 650 mg by mouth only as needed for fever above 100.4°F, up to 4 doses in 24 hours.",
        "bn": "জ্বর ১০০.৪°ফা-এর বেশি হলে প্রয়োজনমতো মুখ দিয়ে ৬৫০ মিগ্রা প্যারাসিটামল খান, ২৪ ঘণ্টায় সর্বোচ্চ ৪ ডোজ।",
        "facts": [
            ("medication_name", "Paracetamol"),
            ("dose", "650 mg"),
            ("frequency", "SOS"),
            ("quantity", "4 doses"),
            ("duration", "24 hours"),
        ],
    },
    {
        "src": "Tab. Atorvastatin 20 mg PO HS daily.",
        "en": "Take Atorvastatin 20 mg by mouth once daily at bedtime.",
        "bn": "প্রতিদিন ঘুমানোর আগে মুখ দিয়ে ২০ মিগ্রা অ্যাটোরভাস্ট্যাটিন ট্যাবলেট খান।",
        "facts": [
            ("medication_name", "Atorvastatin"),
            ("dose", "20 mg"),
            ("route", "PO"),
            ("frequency", "HS"),
        ],
    },
    {
        "src": "Tab. Pantoprazole 40 mg PO OD 30 minutes before breakfast for 14 days.",
        "en": "Take Pantoprazole 40 mg by mouth once daily 30 minutes before breakfast for 14 days.",
        "bn": "সকালের নাস্তার ৩০ মিনিট আগে মুখ দিয়ে দিনে ১ বার ৪০ মিগ্রা প্যান্টোপ্রাজল ট্যাবলেট ১৪ দিন খান।",
        "facts": [
            ("medication_name", "Pantoprazole"),
            ("dose", "40 mg"),
            ("frequency", "OD"),
            ("meal_instruction", "30 minutes before breakfast"),
            ("duration", "14 days"),
        ],
    },
    {
        "src": "Inj. Insulin Glargine 12 units SC HS daily; rotate injection sites.",
        "en": "Inject 12 units of Insulin Glargine under the skin once daily at bedtime, and rotate the injection site.",
        "bn": "প্রতিদিন ঘুমানোর আগে চামড়ার নিচে ১২ ইউনিট ইনসুলিন গ্লারজিন ইনজেকশন দিন এবং ইনজেকশনের জায়গা বদলে দিন।",
        "facts": [
            ("medication_name", "Insulin Glargine"),
            ("dose", "12 units"),
            ("route", "SC"),
            ("frequency", "HS"),
            ("procedure_step", "rotate injection sites"),
        ],
    },
    {
        "src": "Syr. Lactulose 15 mL PO HS PRN constipation.",
        "en": "Take 15 mL of Lactulose syrup by mouth at bedtime as needed for constipation.",
        "bn": "কোষ্ঠকাঠিন্য হলে প্রয়োজনমতো ঘুমানোর আগে মুখ দিয়ে ১৫ মিলি ল্যাকটুলোজ সিরাপ খান।",
        "facts": [
            ("medication_name", "Lactulose"),
            ("dose", "15 mL"),
            ("route", "PO"),
            ("frequency", "HS"),
        ],
    },
    {
        "src": "Tab. Azithromycin 500 mg PO OD for 5 days.",
        "en": "Take Azithromycin 500 mg by mouth once daily for 5 days.",
        "bn": "মুখ দিয়ে দিনে ১ বার ৫০০ মিগ্রা অ্যাজিথ্রোমাইসিন ট্যাবলেট ৫ দিন খান।",
        "facts": [
            ("medication_name", "Azithromycin"),
            ("dose", "500 mg"),
            ("route", "PO"),
            ("frequency", "OD"),
            ("duration", "5 days"),
        ],
    },
    {
        "src": "Moxifloxacin 0.5% eye drops 1 drop in right eye QID for 7 days; do not touch dropper tip.",
        "en": "Put 1 drop of Moxifloxacin 0.5% eye drops into the right eye four times daily for 7 days, without touching the dropper tip.",
        "bn": "ডান চোখে দিনে ৪ বার মক্সিফ্লক্সাসিন ০.৫% চোখের ড্রপ ১ ফোঁটা করে ৭ দিন দিন; ড্রপারের ডগা স্পর্শ করবেন না।",
        "facts": [
            ("medication_name", "Moxifloxacin 0.5%"),
            ("quantity", "1 drop"),
            ("anatomy_or_laterality", "right eye"),
            ("frequency", "QID"),
            ("duration", "7 days"),
            ("negation", "do not touch dropper tip"),
        ],
    },
    {
        "src": "Tab. Clopidogrel 75 mg PO OD after lunch; avoid NSAIDs.",
        "en": "Take Clopidogrel 75 mg by mouth once daily after lunch, and avoid NSAID painkillers.",
        "bn": "দুপুরের খাবারের পর মুখ দিয়ে দিনে ১ বার ৭৫ মিগ্রা ক্লোপিডোগ্রেল ট্যাবলেট খান এবং এনএসএআইডি ব্যথানাশক এড়িয়ে চলুন।",
        "facts": [
            ("medication_name", "Clopidogrel"),
            ("dose", "75 mg"),
            ("frequency", "OD"),
            ("meal_instruction", "after lunch"),
            ("restriction", "avoid NSAIDs"),
        ],
    },
    {
        "src": "Budesonide 200 mcg inhaler 2 puffs BD; rinse mouth after each use.",
        "en": "Inhale 2 puffs of Budesonide 200 mcg twice daily, and rinse your mouth with water after each use.",
        "bn": "দিনে ২ বার বুডেসোনাইড ২০০ মাইক্রোগ্রাম ইনহেলার ২ চাপ করে নিন এবং প্রতিবার নেওয়ার পর মুখ কুলি করুন।",
        "facts": [
            ("medication_name", "Budesonide"),
            ("dose", "200 mcg"),
            ("quantity", "2 puffs"),
            ("frequency", "BD"),
            ("procedure_step", "rinse mouth after each use"),
        ],
    },
]

CARE_INSTRUCTIONS: list[dict[str, Any]] = [
    {
        "text_type": "postoperative_instruction",
        "src": "Keep the abdominal incision clean and dry for 5 days; no lifting over 5 kg for 4 weeks.",
        "en": "Keep the belly wound clean and dry for 5 days, and do not lift anything heavier than 5 kg for 4 weeks.",
        "bn": "পেটের কাটা জায়গা ৫ দিন পরিষ্কার ও শুকনো রাখুন এবং ৪ সপ্তাহ ৫ কেজির বেশি ভারী কিছু তুলবেন না।",
        "facts": [
            ("procedure_step", "Keep the abdominal incision clean and dry"),
            ("duration", "5 days"),
            ("restriction", "no lifting over 5 kg"),
            ("duration", "4 weeks"),
        ],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Drink at least 2 litres of clean water daily unless restricted; avoid alcohol completely.",
        "en": "Drink at least 2 litres of clean water each day unless told otherwise, and avoid alcohol completely.",
        "bn": "নিষেধ না থাকলে প্রতিদিন অন্তত ২ লিটার পরিষ্কার পানি পান করুন এবং অ্যালকোহল সম্পূর্ণ এড়িয়ে চলুন।",
        "facts": [
            ("quantity", "2 litres"),
            ("restriction", "avoid alcohol completely"),
        ],
    },
    {
        "text_type": "postoperative_instruction",
        "src": "Keep the left leg elevated on 2 pillows when resting; do not soak the cast in water.",
        "en": "Rest your left leg on 2 pillows to keep it raised, and never get the cast wet.",
        "bn": "বিশ্রামের সময় বাম পা ২টি বালিশের ওপর উঁচু করে রাখুন এবং প্লাস্টারে পানি লাগাবেন না।",
        "facts": [
            ("anatomy_or_laterality", "left leg"),
            ("quantity", "2 pillows"),
            ("negation", "do not soak the cast"),
        ],
    },
    {
        "text_type": "discharge_summary",
        "src": "Check fasting blood glucose every morning before breakfast and record readings in a logbook.",
        "en": "Check your fasting blood sugar every morning before breakfast and write the numbers in a notebook.",
        "bn": "প্রতিদিন সকালে নাস্তার আগে খালি পেটে রক্তের সুগার মাপুন এবং খাতায় লিখে রাখুন।",
        "facts": [
            ("timing", "every morning before breakfast"),
            ("procedure_step", "Check fasting blood glucose"),
        ],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Avoid driving or operating heavy machinery for 48 hours after sedation.",
        "en": "Do not drive or use heavy machines for 48 hours after receiving sedation.",
        "bn": "ঘুমের ওষুধ বা সেডেশন পাওয়ার পর ৪৮ ঘণ্টা গাড়ি চালাবেন না বা ভারী যন্ত্রপাতি ব্যবহার করবেন না।",
        "facts": [
            ("restriction", "Avoid driving"),
            ("duration", "48 hours"),
        ],
    },
    {
        "text_type": "surgical_report",
        "src": "Change the sterile gauze dressing every 24 hours after washing hands with soap and water.",
        "en": "Wash your hands with soap and water, then put on a clean sterile gauze bandage every 24 hours.",
        "bn": "সাবান ও পানি দিয়ে হাত ধুয়ে প্রতি ২৪ ঘণ্টায় জীবাণুমুক্ত গজ ব্যান্ডেজ বদলান।",
        "facts": [
            ("procedure_step", "Change the sterile gauze dressing"),
            ("frequency", "every 24 hours"),
        ],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Limit dietary salt to less than 2 g per day and weigh yourself every morning.",
        "en": "Eat less than 2 g of salt each day and check your weight every morning.",
        "bn": "প্রতিদিন ২ গ্রামের কম লবণ খান এবং প্রতিদিন সকালে নিজের ওজন মাপুন।",
        "facts": [
            ("restriction", "Limit dietary salt to less than 2 g"),
            ("timing", "every morning"),
        ],
    },
    {
        "text_type": "postoperative_instruction",
        "src": "Wear the protective eye shield at night for 14 days; do not rub the operated eye.",
        "en": "Wear the protective eye shield while sleeping for 14 days, and do not rub the eye that had surgery.",
        "bn": "১৪ দিন রাতে ঘুমানোর সময় চোখের সুরক্ষা ঢাকনা পরুন এবং অস্ত্রোপচার করা চোখ ঘষবেন না।",
        "facts": [
            ("duration", "14 days"),
            ("negation", "do not rub the operated eye"),
        ],
    },
]

WARNINGS_FOLLOWUP: list[dict[str, Any]] = [
    {
        "src": "Return immediately to Emergency if fever goes above 102°F, chills occur, or wound pus drains. Follow up in OPD after 7 days.",
        "en": "Go to the emergency room right away if your fever goes above 102°F, you have chills, or pus drains from the wound. Visit the outpatient clinic in 7 days.",
        "bn": "জ্বর ১০২°ফা-এর বেশি হলে, কাঁপুনি দিলে বা ক্ষত থেকে পুঁজ বের হলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ৭ দিন পর বহির্বিভাগে দেখান।",
        "facts": [
            ("emergency_action", "Return immediately to Emergency"),
            ("warning_sign", "fever goes above 102°F"),
            ("warning_sign", "wound pus drains"),
            ("follow_up", "Follow up in OPD after 7 days"),
        ],
    },
    {
        "src": "Seek urgent care immediately for chest pain, shortness of breath, or leg swelling. Review with cardiology clinic in 2 weeks.",
        "en": "Get urgent medical care right away if you have chest pain, trouble breathing, or leg swelling. See the heart clinic in 2 weeks.",
        "bn": "বুকে ব্যথা, শ্বাসকষ্ট বা পা ফুলে গেলে সঙ্গে সঙ্গে জরুরি চিকিৎসা নিন। ২ সপ্তাহ পর হৃদরোগ ক্লিনিকে দেখান।",
        "facts": [
            ("emergency_action", "Seek urgent care immediately"),
            ("warning_sign", "chest pain"),
            ("warning_sign", "shortness of breath"),
            ("follow_up", "Review with cardiology clinic in 2 weeks"),
        ],
    },
    {
        "src": "Go to the nearest hospital immediately if blood glucose drops below 70 mg/dL with confusion or sweating. Follow up with medicine OPD on Day 10.",
        "en": "Go to the nearest hospital right away if your blood sugar falls below 70 mg/dL with confusion or sweating. Visit the medicine clinic on Day 10.",
        "bn": "মাথা ঘোরা বা ঘামের সঙ্গে রক্তের সুগার ৭০ মিগ্রা/ডেসিলি-এর নিচে নামলে সঙ্গে সঙ্গে নিকটস্থ হাসপাতালে যান। ১০ম দিনে মেডিসিন বহির্বিভাগে দেখান।",
        "facts": [
            ("emergency_action", "Go to the nearest hospital immediately"),
            ("warning_sign", "blood glucose drops below 70 mg/dL"),
            ("follow_up", "Follow up with medicine OPD on Day 10"),
        ],
    },
    {
        "src": "Return immediately if persistent vomiting, black stools, or severe abdominal pain develops. Repeat CBC test before your 14-day review.",
        "en": "Come back right away if you keep vomiting, pass black stools, or have severe belly pain. Get a repeat blood count test before your 14-day visit.",
        "bn": "একটানা বমি, কালো পায়খানা বা পেটে তীব্র ব্যথা হলে সঙ্গে সঙ্গে ফিরে আসুন। ১৪ দিনের ফলো-আপের আগে সিবিসি রক্ত পরীক্ষা করিয়ে আনুন।",
        "facts": [
            ("emergency_action", "Return immediately"),
            ("warning_sign", "persistent vomiting"),
            ("warning_sign", "black stools"),
            ("follow_up", "14-day review"),
        ],
    },
    {
        "src": "Seek emergency care immediately if sudden vision loss, severe eye pain, or redness occurs. Follow up in eye clinic after 3 days.",
        "en": "Get emergency care right away if you suddenly lose vision or have severe eye pain or redness. Visit the eye clinic in 3 days.",
        "bn": "হঠাৎ দৃষ্টিশক্তি কমে গেলে, চোখে তীব্র ব্যথা বা লালভাব হলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ৩ দিন পর চক্ষু ক্লিনিকে দেখান।",
        "facts": [
            ("emergency_action", "Seek emergency care immediately"),
            ("warning_sign", "sudden vision loss"),
            ("warning_sign", "severe eye pain"),
            ("follow_up", "Follow up in eye clinic after 3 days"),
        ],
    },
    {
        "src": "Return immediately to Emergency for heavy vaginal bleeding or dizziness. Attend postnatal clinic in 6 weeks.",
        "en": "Go to the emergency room right away if you have heavy bleeding or feel dizzy. Visit the postnatal clinic in 6 weeks.",
        "bn": "অতিরিক্ত রক্তপাত বা মাথা ঘোরা হলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ৬ সপ্তাহ পর প্রসূতি-পরবর্তী ক্লিনিকে দেখান।",
        "facts": [
            ("emergency_action", "Return immediately to Emergency"),
            ("warning_sign", "heavy vaginal bleeding"),
            ("follow_up", "Attend postnatal clinic in 6 weeks"),
        ],
    },
]


TEST_CARE_INSTRUCTIONS: list[dict[str, Any]] = [
    {
        "text_type": "discharge_instruction",
        "src": "Avoid spicy, oily, and fried foods for 2 weeks; eat small, frequent soft meals.",
        "en": "Do not eat spicy, oily, or fried foods for 2 weeks, and eat small soft meals often.",
        "bn": "২ সপ্তাহ ঝাল, তেলযুক্ত ও ভাজা খাবার খাবেন না এবং অল্প অল্প করে নরম খাবার বারবার খান।",
        "facts": [("restriction", "Avoid spicy, oily, and fried foods"), ("duration", "2 weeks")],
    },
    {
        "text_type": "postoperative_instruction",
        "src": "Do not submerge the surgical site in a bathtub or swimming pool for 3 weeks.",
        "en": "Do not soak the surgery wound in a bathtub or pool for 3 weeks.",
        "bn": "৩ সপ্তাহ অস্ত্রোপচারের জায়গা বাথটাব বা পুকুরের পানিতে ডোবাবেন না।",
        "facts": [("negation", "Do not submerge the surgical site"), ("duration", "3 weeks")],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Measure blood pressure twice daily at 8 AM and 8 PM while seated quietly for 5 minutes.",
        "en": "Check your blood pressure twice a day at 8 AM and 8 PM after sitting quietly for 5 minutes.",
        "bn": "৫ মিনিট চুপচাপ বসে থাকার পর প্রতিদিন সকাল ৮টা ও রাত ৮টায় রক্তচাপ মাপুন।",
        "facts": [("timing", "8 AM and 8 PM"), ("duration", "5 minutes")],
    },
    {
        "text_type": "postoperative_instruction",
        "src": "Use crutches without putting full weight on the right ankle for 6 weeks.",
        "en": "Walk with crutches and do not put full weight on your right ankle for 6 weeks.",
        "bn": "৬ সপ্তাহ ক্রাচ ব্যবহার করে হাঁটুন এবং ডান গোড়ালিতে পুরো ভর দেবেন না।",
        "facts": [("anatomy_or_laterality", "right ankle"), ("duration", "6 weeks")],
    },
    {
        "text_type": "discharge_summary",
        "src": "Do not smoke or use tobacco products; keep indoor air free of smoke and dust.",
        "en": "Do not smoke or use tobacco, and keep your room free of smoke and dust.",
        "bn": "ধূমপান বা তামাক ব্যবহার করবেন না এবং ঘরের বাতাস ধোঁয়া ও ধুলামুক্ত রাখুন।",
        "facts": [("negation", "Do not smoke or use tobacco products")],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Keep the urinary catheter drainage bag below bladder level at all times and empty every 6 hours.",
        "en": "Always keep the urine bag lower than your waist and empty it every 6 hours.",
        "bn": "প্রস্রাবের ক্যাথেটারের ব্যাগ সবসময় কোমরের নিচে রাখুন এবং প্রতি ৬ ঘণ্টা পরপর খালি করুন।",
        "facts": [("procedure_step", "Keep the urinary catheter drainage bag below bladder level"), ("frequency", "every 6 hours")],
    },
    {
        "text_type": "postoperative_instruction",
        "src": "Perform deep-breathing exercises 10 times every waking hour using the incentive spirometer.",
        "en": "Use your breathing exerciser 10 times every hour while awake.",
        "bn": "জেগে থাকা অবস্থায় প্রতি ঘণ্টায় ১০ বার স্পাইরোমিটার দিয়ে গভীর শ্বাসের ব্যায়াম করুন।",
        "facts": [("quantity", "10 times"), ("frequency", "every waking hour")],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Wear compression stockings on both legs during daytime hours and remove at night.",
        "en": "Wear compression stockings on both legs during the day and take them off at night.",
        "bn": "দিনের বেলায় দুই পায়েই কমপ্রেশন মোজা পরুন এবং রাতে খুলে রাখুন।",
        "facts": [("anatomy_or_laterality", "both legs"), ("timing", "during daytime hours")],
    },
    {
        "text_type": "surgical_report",
        "src": "Record daily drain output volume in millilitres and bring the chart to clinic.",
        "en": "Write down how many millilitres come out of the drain each day and bring the chart to your visit.",
        "bn": "প্রতিদিন ড্রেন দিয়ে কত মিলিলিটার তরল বের হচ্ছে তা লিখে রাখুন এবং ক্লিনিকে নিয়ে আসুন।",
        "facts": [("procedure_step", "Record daily drain output volume")],
    },
    {
        "text_type": "discharge_instruction",
        "src": "Avoid crowded places and wear a clean face mask in public for 14 days.",
        "en": "Stay away from crowded places and wear a clean mask in public for 14 days.",
        "bn": "১৪ দিন ভিড় এড়িয়ে চলুন এবং বাইরে গেলে পরিষ্কার মাস্ক পরুন।",
        "facts": [("restriction", "Avoid crowded places"), ("duration", "14 days")],
    },
]

TEST_WARNINGS_FOLLOWUP: list[dict[str, Any]] = [
    {
        "src": "Return immediately to Emergency if calf pain, sudden shortness of breath, or coughing blood occurs. Review in surgical OPD on Day 5.",
        "en": "Go to the emergency room right away if you have calf pain, sudden trouble breathing, or cough up blood. Visit the surgery clinic on Day 5.",
        "bn": "পায়ের পেশিতে ব্যথা, হঠাৎ শ্বাসকষ্ট বা কাশির সঙ্গে রক্ত এলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ৫ম দিনে সার্জারি বহির্বিভাগে দেখান।",
        "facts": [("emergency_action", "Return immediately to Emergency"), ("warning_sign", "sudden shortness of breath"), ("follow_up", "Review in surgical OPD on Day 5")],
    },
    {
        "src": "Seek urgent medical help if urine output stops for 8 hours or severe flank pain starts. Follow up with urology in 10 days.",
        "en": "Get urgent medical help if you do not pass urine for 8 hours or get severe side pain. Visit the urology clinic in 10 days.",
        "bn": "৮ ঘণ্টা প্রস্রাব বন্ধ থাকলে বা কোমরের পাশে তীব্র ব্যথা হলে জরুরি চিকিৎসা নিন। ১০ দিন পর ইউরোলজি বিভাগে দেখান।",
        "facts": [("emergency_action", "Seek urgent medical help"), ("warning_sign", "urine output stops for 8 hours"), ("follow_up", "Follow up with urology in 10 days")],
    },
    {
        "src": "Go to Emergency immediately if slurred speech, facial droop, or one-sided weakness develops. Attend neurology clinic in 7 days.",
        "en": "Go to the emergency room right away if your speech slurs, your face droops, or one side feels weak. Visit the neurology clinic in 7 days.",
        "bn": "কথা জড়িয়ে গেলে, মুখ বেঁকে গেলে বা শরীরের এক পাশ দুর্বল লাগলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ৭ দিন পর নিউরোলজি ক্লিনিকে দেখান।",
        "facts": [("emergency_action", "Go to Emergency immediately"), ("warning_sign", "slurred speech"), ("follow_up", "Attend neurology clinic in 7 days")],
    },
    {
        "src": "Return immediately if wound redness spreads, foul-smelling discharge appears, or temperature exceeds 101.5°F. Suture removal on Day 12.",
        "en": "Come back right away if redness spreads around the wound, bad-smelling fluid drains, or fever goes above 101.5°F. Have stitches removed on Day 12.",
        "bn": "ক্ষতের লালভাব ছড়িয়ে পড়লে, দুর্গন্ধযুক্ত রস বের হলে বা জ্বর ১০১.৫°ফা-এর বেশি হলে সঙ্গে সঙ্গে ফিরে আসুন। ১২তম দিনে সেলাই কাটাতে আসুন।",
        "facts": [("emergency_action", "Return immediately"), ("warning_sign", "temperature exceeds 101.5°F"), ("follow_up", "Suture removal on Day 12")],
    },
    {
        "src": "Seek emergency care immediately if wheezing worsens or rescue inhaler fails to relieve breathlessness. Pulmonary review in 14 days.",
        "en": "Get emergency care right away if wheezing gets worse or your rescue inhaler does not help your breathing. See the lung clinic in 14 days.",
        "bn": "শাঁ শাঁ শব্দ বাড়লে বা ইনহেলার নেওয়ার পরও শ্বাসকষ্ট না কমলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ১৪ দিন পর বক্ষব্যাধি ক্লিনিকে দেখান।",
        "facts": [("emergency_action", "Seek emergency care immediately"), ("warning_sign", "wheezing worsens"), ("follow_up", "Pulmonary review in 14 days")],
    },
    {
        "src": "Return to hospital immediately if blood pressure rises above 180/120 mmHg or severe headache occurs. Bring BP log in 1 week.",
        "en": "Go back to the hospital right away if your blood pressure goes above 180/120 mmHg or you get a severe headache. Bring your blood pressure log in 1 week.",
        "bn": "রক্তচাপ ১৮০/১২০ মিমি পারদ-এর বেশি হলে বা তীব্র মাথাব্যথা হলে সঙ্গে সঙ্গে হাসপাতালে ফিরে আসুন। ১ সপ্তাহ পর রক্তচাপের খাতা নিয়ে দেখান।",
        "facts": [("emergency_action", "Return to hospital immediately"), ("warning_sign", "blood pressure rises above 180/120 mmHg"), ("follow_up", "Bring BP log in 1 week")],
    },
    {
        "src": "Seek immediate care if dark tarry stools, dizziness on standing, or fainting occurs. Repeat haemoglobin check in 7 days.",
        "en": "Get care right away if you have dark tarry stools, feel dizzy when standing, or faint. Repeat your haemoglobin blood test in 7 days.",
        "bn": "কালো আলকাতরার মতো পায়খানা, দাঁড়ালে মাথা ঘোরা বা অজ্ঞান হয়ে গেলে সঙ্গে সঙ্গে চিকিৎসা নিন। ৭ দিন পর হিমোগ্লোবিন পরীক্ষা করান।",
        "facts": [("emergency_action", "Seek immediate care"), ("warning_sign", "dark tarry stools"), ("follow_up", "Repeat haemoglobin check in 7 days")],
    },
    {
        "src": "Go to Emergency immediately if cast feels too tight, fingers turn blue, or numbness starts. Orthopaedic review in 7 days.",
        "en": "Go to the emergency room right away if the cast feels too tight, your fingers turn blue, or feel numb. Visit the bone clinic in 7 days.",
        "bn": "প্লাস্টার খুব টাইট লাগলে, আঙুল নীল হয়ে গেলে বা অবশ লাগলে সঙ্গে সঙ্গে জরুরি বিভাগে যান। ৭ দিন পর অর্থোপেডিক ক্লিনিকে দেখান।",
        "facts": [("emergency_action", "Go to Emergency immediately"), ("warning_sign", "fingers turn blue"), ("follow_up", "Orthopaedic review in 7 days")],
    },
    {
        "src": "Return immediately if persistent chest tightness, palpitations, or syncope occurs. Repeat ECG at 3-week cardiology visit.",
        "en": "Come back right away if you have ongoing chest tightness, a racing heart, or fainting. Get a repeat ECG at your 3-week heart clinic visit.",
        "bn": "বুকে চাপ ভাব, বুক ধড়ফড় বা অজ্ঞান হয়ে গেলে সঙ্গে সঙ্গে ফিরে আসুন। ৩ সপ্তাহের হৃদরোগ ক্লিনিকে আবার ইসিজি করান।",
        "facts": [("emergency_action", "Return immediately"), ("warning_sign", "persistent chest tightness"), ("follow_up", "3-week cardiology visit")],
    },
    {
        "src": "Seek emergency help immediately if high fever with rigor, yellow eyes, or severe right upper belly pain starts. Liver clinic follow-up in 10 days.",
        "en": "Get emergency help right away if you get a high fever with shaking chills, yellow eyes, or severe pain in your upper right belly. Visit the liver clinic in 10 days.",
        "bn": "কাঁপুনিসহ বেশি জ্বর, চোখ হলুদ হওয়া বা পেটের ডান ওপরের দিকে তীব্র ব্যথা হলে সঙ্গে সঙ্গে জরুরি সাহায্য নিন। ১০ দিন পর লিভার ক্লিনিকে দেখান।",
        "facts": [("emergency_action", "Seek emergency help immediately"), ("warning_sign", "yellow eyes"), ("follow_up", "Liver clinic follow-up in 10 days")],
    },
]


def _build_facts(source_text: str, raw_facts: list[tuple[str, str]]) -> list[dict[str, Any]]:
    facts: list[dict[str, Any]] = []
    search_from = 0
    for idx, (category, text) in enumerate(raw_facts, 1):
        pos = source_text.find(text, search_from)
        if pos < 0:
            pos = source_text.find(text)
        if pos < 0:
            raise ValueError(f"Fact text {text!r} not found in source_text {source_text!r}")
        search_from = pos + len(text)
        facts.append({
            "fact_id": f"fact-{idx:02d}",
            "category": category,
            "source_span": {"start": pos, "end": pos + len(text), "text": text},
            "canonical_value": text,
            "required_in_outputs": ["simple_english", "bengali"],
        })
    return facts


def _generate_combinations(
    meds: list[dict[str, Any]],
    cares: list[dict[str, Any]],
    warns: list[dict[str, Any]],
    seed: int,
) -> list[dict[str, Any]]:
    combos = []
    for m_idx, med in enumerate(meds):
        for c_idx, care in enumerate(cares):
            for w_idx, warn in enumerate(warns):
                combos.append({
                    "key": f"m{m_idx:02d}-c{c_idx:02d}-w{w_idx:02d}",
                    "text_type": care["text_type"],
                    "source_text": f"{med['src']} {care['src']} {warn['src']}",
                    "simple_english": f"{med['en']} {care['en']} {warn['en']}",
                    "bengali": f"{med['bn']} {care['bn']} {warn['bn']}",
                    "raw_facts": med["facts"] + care["facts"] + warn["facts"],
                })
    rng = random.Random(seed)
    rng.shuffle(combos)
    return combos


def _to_task_b_record(item: dict[str, Any], index: int) -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "example_id": f"taskb-synth-{index:04d}-{item['key']}",
        "task": "medical_text_simplification",
        "text_type": item["text_type"],
        "source_text": item["source_text"],
        "simple_english": item["simple_english"],
        "bengali": item["bengali"],
        "critical_clinical_facts": _build_facts(item["source_text"], item["raw_facts"]),
        "fact_inventory_status": "pending_human_validation",
        "source": [SOURCE_ENTRY],
        "generation_metadata": {
            "method": "human_curated",
            "model_id": None,
            "model_revision": None,
            "prompt_version": None,
            "generated_at": "2026-12-02T00:00:00Z",
            "seed_ids": [item["key"]],
        },
        "issue_flags": ["source_rights_unresolved"],
        "clinical_validation_status": "pending_human_validation",
        "english_validation_status": "pending_human_validation",
        "bengali_validation_status": "pending_human_validation",
        "review": {
            "clinical_reviewer_role": None,
            "english_reviewer_role": None,
            "bengali_reviewer_role": None,
            "reviewed_at": None,
            "notes": ["Project-authored synthetic discharge instruction; awaiting independent human clinical, English, and Bengali validation."],
        },
        "duplicate_group_id": f"synth-group-{index:04d}",
    }


def _to_submission_test_record(item: dict[str, Any], index: int) -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "test_set_version": "1.0.0",
        "example_id": f"taskb-test-{index:03d}-{item['key']}",
        "task": "medical_text_simplification",
        "text_type": item["text_type"],
        "source_text": item["source_text"],
        "reference_simple_english": item["simple_english"],
        "reference_bengali": item["bengali"],
        "critical_clinical_facts": _build_facts(item["source_text"], item["raw_facts"]),
        "source": [SOURCE_ENTRY],
        "generation_metadata": {
            "method": "human_authored",
            "created_at": "2026-12-02T00:00:00Z",
            "source_record_id": item["key"],
        },
        "provenance_status": "complete",
        "clinical_validation_status": "pending_human_validation",
        "english_validation_status": "pending_human_validation",
        "bengali_validation_status": "pending_human_validation",
        "fact_inventory_status": "pending_human_validation",
        "review": {
            "clinical_reviewer_role": None,
            "english_reviewer_role": None,
            "bengali_reviewer_role": None,
            "fact_inventory_reviewer_role": None,
            "reviewed_at": None,
            "notes": ["Project-authored synthetic held-out test item; awaiting independent human validation."],
        },
        "duplicate_group_id": f"test-group-{index:03d}",
        "issue_flags": ["pending_human_validation"],
    }


def _write_jsonl(path: Path, rows: list[dict[str, Any]], overwrite: bool) -> None:
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        raise FileExistsError(f"Refusing to overwrite non-empty file: {path} (pass --overwrite)")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-out", type=Path, default=DEFAULT_CORPUS_OUT)
    parser.add_argument("--test-out", type=Path, default=DEFAULT_TEST_OUT)
    parser.add_argument("--corpus-count", type=int, default=200)
    parser.add_argument("--test-count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    # Build completely disjoint test (10x10 unique care+warn pairs) and corpus pools.
    rng = random.Random(args.seed)
    test_items: list[dict[str, Any]] = []
    for c_idx, care in enumerate(TEST_CARE_INSTRUCTIONS):
        for w_idx, warn in enumerate(TEST_WARNINGS_FOLLOWUP):
            m_idx = (c_idx * 3 + w_idx * 7 + args.seed) % len(MED_ORDERS)
            med = MED_ORDERS[m_idx]
            test_items.append({
                "key": f"t-m{m_idx:02d}-c{c_idx:02d}-w{w_idx:02d}",
                "text_type": care["text_type"],
                "source_text": f"{med['src']} {care['src']} {warn['src']}",
                "simple_english": f"{med['en']} {care['en']} {warn['en']}",
                "bengali": f"{med['bn']} {care['bn']} {warn['bn']}",
                "raw_facts": med["facts"] + care["facts"] + warn["facts"],
            })
    rng.shuffle(test_items)
    if args.test_count > len(test_items):
        raise ValueError(f"Requested {args.test_count} test items, max unique (care, warn) pairs is {len(test_items)}")

    corpus_combos = _generate_combinations(MED_ORDERS, CARE_INSTRUCTIONS, WARNINGS_FOLLOWUP, args.seed)
    if args.corpus_count > len(corpus_combos):
        raise ValueError(f"Requested {args.corpus_count} corpus items, max is {len(corpus_combos)}")

    test_rows = [_to_submission_test_record(item, i) for i, item in enumerate(test_items[:args.test_count], 1)]
    corpus_rows = [_to_task_b_record(item, i) for i, item in enumerate(corpus_combos[:args.corpus_count], 1)]

    _write_jsonl(args.test_out, test_rows, args.overwrite)
    _write_jsonl(args.corpus_out, corpus_rows, args.overwrite)
    test_sha = hashlib.sha256(args.test_out.read_bytes()).hexdigest()[:16]
    corpus_sha = hashlib.sha256(args.corpus_out.read_bytes()).hexdigest()[:16]
    print(f"Wrote {len(test_rows)} test records to {args.test_out} (sha256:{test_sha})")
    print(f"Wrote {len(corpus_rows)} candidate records to {args.corpus_out} (sha256:{corpus_sha})")
    print("All records remain pending_human_validation until independent clinical, English, and Bengali review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
