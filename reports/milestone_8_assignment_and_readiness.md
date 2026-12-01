# Milestone 8 — Assignment Interpretation and Dataset Readiness

**Reviewed:** 2026-12-01  
**Assignment artifact available:** `SLM_Assignment_Healthcare.docx` from the user's attachment; no PDF copy was present in the repository. The Word document's text and tables were extracted read-only. It states that the submission includes a code repository, a report, model/demo, and an independently labeled 100-item test set.

## 1. Requirements from the assignment

The assignment explicitly sets out two data obligations:

1. **Task 1:** use MeDAL and build an own set of 100 items covering Indian clinical practice, including Indian dosing shorthand. It defines Task 1 evaluation as exact-match accuracy separately for each set.
2. **Submission:** “Your own test set of 100 items, along with the notes you used to label it.” This submission section does not specify whether those 100 items are for Task 1, Task 2, or both.

These are not safely interchangeable. The assignment does not state whether the separate submission test set covers Task 1, Task 2, or both. Do not count any Indian abbreviation item toward that separate requirement. The current Task B test schema/file is a candidate design only; it is not claimed to satisfy the assignment until coverage is confirmed or a cross-task test design is adopted. Keep Task A's MeDAL original held-out benchmark and India evaluation separately reported. No test data has been fabricated to resolve the ambiguity.

## 2. Repository audit

Audited the full Git-tracked repository inventory, current `main` branch and history, README, schemas, generation/validation/readiness scripts, source registry/matrix, Milestones 1–7 reports, review docs, candidates, split manifest and pilot/seed files. At start, branch was `main`, HEAD `704c8cb` (`Complete Milestone 7 dataset migration and QA`), and the working tree had no reported modifications. Raw `data/raw/archive.zip` and extracted archive files remain excluded and were not opened. The attached assignment artifact is outside the repository and was inspected without importing it into the project.

Existing reusable work: Task A/B v1.0.0 schemas, seed/pilot migration candidates, blocked/pending source decisions, reviewer queue, near-duplicate split manifest, seed generation scripts, audit validator, and read-only readiness checker. The existing Task B Qwen generator is legacy-format, can overwrite when explicitly enabled, has no source permission gate, and is not safely resumable. Milestone 8 adds a separate gated raw-attempt workflow rather than changing historic generation data or v1.0.0 schemas.

## 3. Dataset counts (verified from files)

| Requirement / artifact | Current count | Verified / approved | Status |
|---|---:|---:|---|
| MeDAL examples in workspace | 0 | 0 | Not downloaded; source rights unresolved. Dataset is not used. |
| Own Indian abbreviation collection | 0 / 100 | 0 | Empty versioned curation JSONL and CSV template created; no source-verified independent entries. |
| Separate 100-item submission test set | 0 / 100 | 0 | Empty Task B candidate JSONL/schema/template created. Task coverage is unspecified; candidate does not yet satisfy the submission requirement. |
| Existing Task A migrated pilot candidates | 20 | 0 human-approved | Abstentions/pending review; historical MoHFW PDF link remains blocked. |
| Existing Task B migrated pilot candidates | 20 | 0 human-approved | Pending fact, clinical, English, Bengali and source-rights review. |
| Placeholder-only development records | 10 | 0 clinically meaningful | Software fixtures only; never count toward assignment data. |
| Raw Qwen generations in Milestone 8 pipeline | 0 | 0 | No source row passes permission gates, and inference was not run. |
| Training-approved source registry rows | 0 | 0 | Rights and scope remain unresolved. |
| Task B train/validation/test assignments | 0 | 0 | Milestone 7 manifest remains all-excluded, not a training export. |

MeDAL's current Hugging Face dataset card labels its licence unknown and describes a large abstract-based disambiguation collection with text, location and original label fields. No data was downloaded. Keep it in research/reference status until underlying abstract rights and intended training/evaluation uses are cleared. [MeDAL dataset card](https://huggingface.co/datasets/McGill-NLP/medal)

## 4. Task B source screening

- MTSamples is a candidate only. Its own site describes user-contributed reports, says they may be incomplete/errorful, and permits educational print/share/link with attribution; this does not clearly permit machine-learning training, dataset derivatives or Bengali localization. Do not use its content in Qwen prompts or training until rights are clarified and each note type is checked. [MTSamples](https://www.mtsamples.com/)
- MedlinePlus may contain useful patient-education source text, but NLM distinguishes selected public-domain summaries from other copyrighted/licensed material. A new `src-medlineplus` entry is pending; no exact content page has been selected or copied. Check each exact page, byline/credit and any third-party material first. [NLM MedlinePlus content terms](https://medlineplus.gov/about/using/usingcontent/)
- WHO, ICMR and MoHFW references remain document/version-specific validation material, not a source of replacement patient instructions. Synthea remains an optional synthetic generator with output/terminology review outstanding. MedMCQA supports context/terminology only and is not a paired simplification corpus. See source registry/matrix for the full evidence and prior decisions.
- There is not yet enough approved source material to create a real Task B test set, Task A India collection, or Qwen generation batch. This is an access/rights/review blocker, not a reason to invent examples.

## 5. Teacher/student model and hardware compatibility

The assignment's teacher examples are open-weight Qwen2.5-7B/14B-Instruct or Llama-3.1-8B. Existing code/documentation names Qwen2.5-1.5B-Instruct. The Qwen model card says this checkpoint has **1.54B** parameters; it is just over the assignment's stated 1.5B base-model threshold if interpreted literally. This is a project decision mismatch. The 1.5B selection is not silently replaced. A candidate Qwen2.5-7B-Instruct model card reports Apache-2.0 and 7.61B parameters, matching the assignment's teacher example, but revision, exact terms, processing permission, and actual local VRAM still require checking. [Qwen2.5-1.5B-Instruct card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), [Qwen2.5-7B-Instruct card](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct)

The selected student remains `google/gemma-4-E2B-it` in the configuration template. Current model documentation lists 2.3B effective parameters but 5.1B including embeddings. This exceeds the assignment's “up to 3B” threshold if it is based on total parameters, while the E2B effective count falls under 3B. Google estimates about 2.9 GB static Q4 inference weights, but explicitly excludes runtime/context overhead and says fine-tuning costs substantially more. This is not a verified 8 GB training or final inference result. Model-size interpretation and compatibility require discussion and measurement before training; this report does not change the chosen student. [Gemma 4 E2B model card](https://huggingface.co/google/gemma-4-E2B-it), [Gemma memory guidance](https://gemma.ai/models/gemma-4/)

The local preflight reported Windows 11, Python 3.15 (outside project expectation 3.11/3.12), 4 logical CPU cores, 53.54 GiB free disk, no PyTorch, no Transformers, and no `nvidia-smi`; system RAM was unavailable to the check. It cannot establish GPU/VRAM availability. No model was loaded or downloaded. For a later generation run, use a suitable GPU environment, verify free VRAM and model access first, pin a commit hash, and download only after approval. Google reports the Gemma 4 weights under Apache 2.0; retain exact terms/notices for any model distribution. [Gemma 4 license](https://gemma.ai/resources/apache-2/)

## 6. Implementation status

**Implemented:** Task A India curation schema/template and audit; separate Task B test-set schema/template and train/validation near-duplicate audit; versioned strict paired-output Qwen prompt; read-only Qwen plan, source registry/rights gate, explicit model revision, hardware preflight, local-only default, explicit download switch, batch limit, resume, append-only raw response logging, failure/JSON/numeric checks, pending statuses; raw generation audit; approved-record-only Task B Gemma SFT exporter; SFT/evaluation config templates; independent human evaluation protocol; source registry and Milestone 8 assignment/readiness reports.

**Not implemented or intentionally blocked:** actual 100-entry Indian collection; separate 100-record submission test set; MeDAL ingestion; Qwen generation; Gemma training; final model compatibility measurement; clinical/English/Bengali human approvals; an approved Task B training/validation export; model baselines and performance metrics. The primary reason is that no source or record currently passes rights and human-review gates, and this environment has no verified accelerator.

## 7. Next human actions

1. Confirm whether the independent 100-item submission test set should be Task B only (recommended), Task A only, or a specified mix. Keep it separate from the 100 own Indian abbreviation collection.
2. Obtain source/legal decisions for MeDAL, MTSamples translation/training, MedMCQA content, and exact patient-instruction pages; document each activity and version. Don't send unresolved material to Qwen.
3. Decide whether the project's Qwen2.5-1.5B teacher selection should be retained despite assignment language or changed to an assignment-sized open teacher. No silent switch occurred.
4. Decide how the Gemma E2B total/effective parameter counts should be interpreted under the assignment limit, and measure actual QLoRA memory before any full training.
5. Have qualified reviewers curate sourced, contextual abbreviation candidates and independently label test references. Maintain separate clinical, English, Bengali and fact-inventory decisions.
6. Once rights-cleared approved items exist, run the read-only dataset audits, prepare a new grouped split manifest, export only eligible train/validation rows, and keep the independent test set sealed until evaluation.

No data/model download, Qwen call, generation, training, or human approval occurred in this milestone.
