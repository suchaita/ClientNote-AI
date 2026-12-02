# Draft README section — MeDAL provenance and ClinicalNote AI preparation

> This is a proposed insert for `datasets/research/medal/README.md`. The existing README and dataset files were not changed in this audit.

## MeDAL dataset: provenance, attribution, and local preparation

MeDAL is the **Medical Abbreviation Disambiguation Dataset for Natural Language Understanding Pretraining**, introduced by Zhi Wen, Xing Han Lu, and Siva Reddy. Cite the original paper as: Zhi Wen, Xing Han Lu, and Siva Reddy. 2020. “MeDAL: Medical Abbreviation Disambiguation Dataset for Natural Language Understanding Pretraining.” *Proceedings of the 3rd Clinical Natural Language Processing Workshop*, pp. 130–135. DOI: [10.18653/v1/2020.clinicalnlp-1.15](https://doi.org/10.18653/v1/2020.clinicalnlp-1.15).

The MeDAL dataset card describes records containing normalized abstract text, the location of a substituted abbreviation, and its source expansion label. It states that the dataset was retrieved and modified from the U.S. National Library of Medicine (NLM). NLM’s PubMed/MEDLINE data terms warn that some abstracts may be protected by copyright; NLM does not provide legal advice about copyright or fair use. The dataset card currently identifies the dataset license as **unknown**. The MeDAL paper citation and NLM attribution do not by themselves grant rights to reproduce, redistribute, or train on every abstract.

### ClinicalNote AI processing record

ClinicalNote AI’s recovered source and prepared outputs are stored outside this repository. An earlier project cleaning pass removed 588,159 within-split duplicate `(abstract_id, exact text)` rows from the 5-million-row source subset; it left cross-split overlaps in place, as documented in `reports/medal_cleaning_audit_2026-12-01.md`. The final-v1 preparation read those cleaned source JSONL files and verified their SHA-256 values against the cleaning manifest. The final step:

1. normalized sentence keys using Unicode NFC, case folding, and collapsed whitespace for cross-split decontamination while preserving punctuation;
2. prioritized held-out data as test, then validation, then train when the same normalized sentence or record ID crossed splits;
3. excluded sentence/target-abbreviation groups whose records had conflicting expansion labels;
4. selected a deterministic 250,000-row subset with seed 42, pair-aware one-example coverage where available, then square-root-frequency allocation within an 80/10/10 budget.

The resulting external `final_medal_v1_2026-12-02` contains 200,000 train, 25,000 validation, and 25,000 test rows. Its preparation audit reports 5,499 conflicting sentence-abbreviation groups and 5,289 excluded rows. These are project-side structural operations; they do not constitute source verification, clinical approval, or a rights determination. Consult `reports/dataset_recovery_inventory_2026-12-02.md` and `reports/medal_label_gap_final_v1_2026-12-02.md` for local preparation details and limitations.

### Rights and ownership

The MeDAL source license and rights in underlying PubMed abstracts and source articles remain under review. Permission to redistribute or use this text for model training has not been established by this project. Do not treat the model/software licenses mentioned by third-party repositories as a license for the underlying abstracts. ClinicalNote AI does **not** claim ownership of the original MeDAL dataset or its source text. Any future use or redistribution must follow the applicable NLM terms and the rights applicable to each source article, after review.

### Sources

- [MeDAL dataset card](https://huggingface.co/datasets/McGill-NLP/medal)
- [Wen, Lu, and Reddy (2020), ACL Anthology paper](https://aclanthology.org/2020.clinicalnlp-1.15/)
- [NLM copyright information for downloaded data](https://www.nlm.nih.gov/databases/download.html)
- [PubMed download and terms information](https://pubmed.ncbi.nlm.nih.gov/download/)
