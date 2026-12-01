# ClinicalNote AI — Project Reassessment and Milestone 8 Continuation

**Reviewed:** 2026-12-01  
**Inputs:** GitHub `suchaita/ClientNote-AI` (`main`), current local checkout, this project's milestone history, prior related project chats, and the complete 3-page `healthcare requirements.pdf`.  
**Data/model activity:** No dataset or model weights downloaded; no model inference or training run.

## 1. Project understanding

ClinicalNote AI is a human-reviewed clinical documentation assistant. Its primary output takes one source instruction and returns both simple English and patient-friendly Bengali, preserving all source facts. It must not diagnose, recommend or change treatment. Task A resolves clinical abbreviations in context; it is a supporting task with its own data and evaluation. The deployed student must run offline on hospital hardware, with a clinician reviewing every output.

This plan separates three kinds of evidence: the assignment's explicit requirements, earlier project decisions (selected Qwen 2.5 1.5B teacher and Gemma 4 E2B IT student), and candidate/research artifacts. A project decision does not override an assignment requirement, and a source listed in a registry is not thereby licensed.

## 2. Repository, GitHub and project history audit

- GitHub identifies `suchaita/ClientNote-AI` as a private repository. Its current `main` tree resolves to commit `704c8cb` (`Complete Milestone 7 dataset migration and QA`). The local checkout has the same HEAD commit.
- GitHub contains the Milestone 1–7 work, source and licensing reports, Task A/B schemas, pilot seeds, migration/validation/split scripts, and tests. It does **not** contain the newer Milestone 8 additions.
- The local checkout has Milestone 8 schemas, templates, protocols, configs and Qwen/export/audit scripts as uncommitted or untracked working-tree changes. These were preserved; nothing was committed or pushed. The current reassessment report and small safety edits are also local only.
- The current workspace has 20 Task A and 20 Task B migrated candidates, plus 10 software-only placeholder fixtures. It has 0 MeDAL records, 0 verified/reviewed Indian abbreviation records toward the 100-item collection, 0 independent submission-test records, 0 Qwen draft records, and 0 training exports. No source is training-approved.
- The project chat history confirms that the 100 Indian Task A examples are a separate minimum, MeDAL can contribute additional records if usable/rights-cleared, and the submission test set is another 100 items. Earlier chat recommendations to target 5,000–10,000 MeDAL records or 200–500 Indian records were suggestions only; those counts are not in the assignment.
- `data/raw/archive.zip` and extracted archive contents were not opened or used.

## 3. Assignment-to-repository requirement map

| Assignment requirement | Repository location / evidence | Status | Remaining work / next action |
|---|---|---|---|
| One narrow, on-premise clinical documentation assistant; clinician checks every output; no outside service at runtime | `README.md`, `docs/human_review_workflow.md`, `docs/task_b_annotation_guidelines.md` | Safety principles documented; no production inference/demo path | Implement offline `demo.py` only after a compliant student model is selected and trained; retain mandatory clinician review. |
| Task 1 uses MeDAL plus at least 100 own India-focused abbreviation items; exact match reported separately for each set | `datasets/research/medal/README.md`, `datasets/curation/india_abbreviations_v1.jsonl`, `docs/india_abbreviation_curation.md`, Task A schema/guides | Infrastructure exists; MeDAL is not present; Indian set is 0/100 | Resolve MeDAL content rights; curate 100 distinct, source-supported Indian items; preserve MeDAL labels and original split boundaries. |
| Task 2 rewrites clinical discharge instructions at about a 13-year-old reading level into English and one Indian language | Task B schema, prompt, Qwen gate and evaluation protocol | Paired English/Bengali structure and review gates exist; no source-approved examples or generation | Clear source rights; use source-faithful instructions; review clinical facts and both languages independently. |
| Task 2 metrics: readability, factual consistency, omission | `docs/milestone_8_evaluation_protocol.md`, `configs/task_b_evaluation.example.yaml` | Protocol exists; no evaluation code/results | Implement and run after a labeled, independent test set and reference outputs exist. Hallucination and omission should lead the report. |
| Keep clinical data public; no real patient records; record source, download date and license/terms | `reports/source_registry.md`, `reports/source_approval_matrix.md`, `reports/source_licensing_audit_milestone_7.md` | Governance is documented; 0/15 sources training-approved | Resolve each exact source/content license before ingestion, translation, Qwen processing, training, evaluation, or redistribution. |
| Student base model <=1.5B, or <=3B with QLoRA and evidence final model fits | `configs/gemma_sft_lora.example.yaml` currently selects `google/gemma-4-E2B-it` | **Conflict:** [Google lists Gemma 4 E2B inference memory estimates](https://ai.google.dev/gemma/docs/core) and [the official model card reports about 5B parameters](https://huggingface.co/google/gemma-4-E2B-it). This is above both assignment caps; inference quantization does not fix the base-parameter rule. | Discuss model change with project owner/assignment owner. The PDF lists Gemma 2 2B among candidate models, but availability, license, implementation compatibility and measured fit still need verification. No config was changed. |
| If distilling, use an open-weight teacher such as Qwen2.5 7B/14B or Llama 3.1 8B | Existing project setting is Qwen2.5-1.5B; `scripts/generate_task_b_qwen.py` requires an explicit model ID/revision | **Mismatch to clarify, not a hard prohibition:** Qwen2.5-1.5B is open-weight but is not among the assignment's examples. The phrase “such as” makes the list illustrative; the assignment does not separately state a minimum teacher size. [Qwen2.5-7B](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) is the most literal listed-size candidate (7.61B parameters; Apache-2.0 model card). | Keep current model unchanged until a decision is made; document why the 1.5B teacher satisfies the open-weight requirement or review/pin a listed-size alternative and measure generation hardware. |
| Final model <=8 GB GPU at 8-bit or 4-bit; report measured memory and CPU tokens/sec on named machine | `environment/hardware_check.py`, `notebooks/ClinicalNote_Colab_Setup.ipynb`, config template | Local check previously found no NVIDIA tooling; no actual model measurements | Measure both peak GPU memory and CPU tok/s on named hardware; don't use published estimates as measurements. |
| Contamination check for test vs train; explain method | `docs/dataset_split_policy.md`, `scripts/prepare_dataset_splits.py`, `scripts/audit_task_b_submission_test.py` | Split/leakage tools exist; no independent test data | Finalize test-set task coverage; audit exact/near duplicates across all source groups and freeze/hash the test set. |
| Three baselines: untrained base student, 7B–14B open instruct model, and no-model rules/retrieval | `docs/milestone_8_evaluation_protocol.md`, `configs/task_b_evaluation.example.yaml` | Described, not run | Implement comparable offline evaluation for all baselines and report a result for each. These are evaluation baselines, not three models that all need training. |
| 20–30 adversarial prompts; test dose, unit, negation, hallucination/refusal failures | `docs/milestone_8_evaluation_protocol.md` | Test categories documented; prompt set and results absent | Create and independently review the adversarial set; keep it out of training/prompt tuning; run only after safe inference setup. |
| Reproducible repo/environment, <=4-page report, model card, adapter/model and offline demo | README, requirements, existing report/docs; no finished trained model/demo | Partial documentation only; no final artifact | Pin compatible environment; train only after model/data gates; produce concise report, model card, adapter and offline demo. |

The assignment's Task 2 calls specifically for **clinical discharge instructions**. The project's earlier scope also includes surgical reports, postoperative instructions and discharge summaries. Keep the assignment evaluation core to discharge instructions; report the other types as separately labeled project extensions rather than implying that the assignment requires them.

## 4. Clarifications and prior assumptions corrected

### Submission test-set coverage

The assignment says “your own test set of 100 items” but never identifies Task 1, Task 2, or both. It separately specifies a 100-item Indian Task 1 set. Therefore the text does **not** establish a Task B-only test set. Do not count the India set toward the submission test set. The current Task B test schema/file is a candidate implementation, not a fulfilled assignment requirement. Confirm coverage with the assignment owner or document a deliberate cross-task composition before populating it. Task A's MeDAL and India metrics still need their own separately reported evaluation sets.

### Models

- **Student:** selected Gemma 4 E2B IT has an official model-card size of about 5B total parameters; Google calls the “E” size effective parameters and gives inference-memory estimates (about 5.7 GB at 8-bit / 2.9 GB at 4-bit). The latter are estimates for inference, not LoRA training measurements. Even if effective parameters are counted differently, the published total model size exceeds the assignment's 3B maximum. Treat the selected student as assignment-incompatible unless the assignment owner explicitly interprets the cap by effective parameters or grants an exception. Do not silently change it.
- **Teacher:** the selected Qwen2.5-1.5B is open-weight, but it is smaller than the assignment's named examples (7B/14B Qwen or 8B Llama). Since the text says “such as,” this is a mismatch to clarify rather than a definite violation. Document the rationale or choose a named larger teacher after checking rights and hardware. No weights were downloaded.
- The assignment's list includes Gemma 2 2B, which is the closest explicitly named Gemma student candidate. This is a candidate for review only, not a recommendation to change the config until its terms/toolchain and measured inference/training fit are checked.

### Sources and data rights

- **MeDAL:** its Hugging Face card marks the dataset licence `unknown`; it states the underlying data came from NLM and that some PubMed/MEDLINE abstracts may be copyrighted. The card distinguishes this from the model/code licenses. No downloadable subset can currently be called approved. [MeDAL card](https://huggingface.co/datasets/McGill-NLP/medal)
- **MTSamples:** the official site identifies user-contributed, non-error-guaranteed records, and lists a Discharge Summary category. It allows educational print/share/link with credit; that language does not clearly grant ML training, derivative dataset or translation rights. A separate Microsoft corpus notice that redistributes MTSamples carries “Do Not Translate or Localize”; its applicability to the original site must be clarified, but it reinforces the need to pause translation. [MTSamples terms/content notice](https://www.mtsamples.com/), [related corpus notice](https://github.com/microsoft/clinical_visit_note_summarization_corpus/blob/main/NOTICE)
- **MedMCQA:** supporting context only; MCQs are not direct simplification pairs. Existing repo/license checks do not establish rights to the underlying exam content.
- **Public references:** use exact, versioned WHO/ICMR/MoHFW/ICD-10/RxNorm materials to verify terminology and facts, not as replacement patient source text; each document/content item still needs its own terms review.
- **Synthea:** optional synthetic records; generator license does not automatically clear every export/embedded terminology. If later used, retain generator version/configuration/seed/export/transformation provenance and label any derived note synthetic and derived.
- The existing source registry remains 0 training-approved sources. No rights claim was upgraded in this reassessment.

## 5. Milestone 8 implementation audit and safe continuation

Existing Milestone 8 work is reused: Task A curation schema/template/auditor; separate Task B test candidate schema/auditor; Qwen raw schema and append-only gated Task B generator; Task B SFT eligibility exporter; split/test leakage checks; evaluation protocol; and example-only Gemma/evaluation configs. The Qwen path is plan-only by default and requires source reuse, model revision and hardware checks. It has not been run.

One concrete bypass was found: the older `generate_abbreviation_examples.py` and `generate_discharge_examples.py` accepted `--generate`, downloaded/loaded Qwen without the new rights, pinned-revision or hardware gates, and exposed `--overwrite`. These legacy model-generation and overwrite options are now disabled; they cannot be used to bypass the current Task B gated workflow. Task A has no replacement Qwen-generation route and does not need one to satisfy the assignment. The non-Qwen curated-pilot paths remain pending-only and refuse to overwrite existing outputs.

No clinical examples were created. Existing seeds/pilots, candidate records, historical schemas, archive contents, and model configs were not rewritten. No split or approval status changed.

## 6. Shortest realistic path forward

1. **Decide the two assignment conflicts:** student parameter-count interpretation/model choice; teacher size if distillation is used. Ask the assignment owner about the student cap if necessary. Keep model IDs unchanged until the project owner chooses.
2. **Set the 100-item test coverage:** confirm task coverage or formally adopt a mixed test set. Keep it independent and do not reuse the Indian Task A collection.
3. **Clear sources before data work:** get rights clarification for MeDAL and MTSamples training/translation, and select exact reference documents. If permissions do not allow training/translation, use only material with suitable documented terms or project-authored synthetic instructions derived from permitted clinical facts and independently clinician-reviewed.
4. **Curate rather than inflate:** preserve MeDAL's source label/split for usable approved items; curate >=100 distinct Indian abbreviations with reliable references and human verification; source Task B discharge instructions and capture fact inventories; generate Qwen pairs only after permission and teacher/hardware decisions; keep all drafts pending until clinical, English and Bengali review.
5. **Finalize grouped splits and independent test set:** leakage audit before training; freeze/hash test data and labeling notes.
6. **Train one compliant student, then evaluate:** SFT with LoRA/QLoRA only after base-model requirements, source approval, review and hardware preflight; measure 8-bit/4-bit memory, CPU tokens/sec, and compare all three required baselines plus 20–30 reviewed adversarial cases.
7. **Package honestly:** concise <=4-page report, model card, reproducible environment, trained artifact and offline `demo.py`; identify anything unfinished and why.

There is no assignment-specified minimum training count beyond the explicit 100 Indian Task A items and 100 separate test items. Choose a MeDAL training quantity based on rights-cleared unique records, measured learning curves and the original benchmark split; do not use an arbitrary target from prior chat advice.

## 7. Verification results

- `python -m unittest discover -s tests -v`: **25 tests passed**, including new tests proving legacy Qwen generation stops before loading/writing and legacy overwrite options are rejected.
- `python -m compileall -q scripts tests`: passed.
- `git diff --check`: passed; Git emitted only line-ending normalization notices.
- Existing candidate/fixture validation: **50 non-empty lines, 50 parsed, 50 passed applicable structural checks, 0 invalid, 106 warnings**. The warnings continue to reflect pending provenance/review/eligibility; structure is not clinical approval.
- Readiness: **15 source decisions, 0 training-approved**; Indian curation 0/100; submission test candidate 0/100; training not ready.
- Qwen plan-only behavior was previously confirmed with an empty temporary input; no model load/download/inference or output write occurred.
- No dataset/model download, model inference, or training occurred.
- No commit or push occurred.
- The GitHub remote and local checkout were read-only during this review.
