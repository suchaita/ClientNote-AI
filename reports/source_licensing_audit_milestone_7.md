# ClinicalNote AI — Milestone 7 Source and Licensing Audit

**Review date:** 2026-12-01  
**Method:** Public source metadata and terms pages reviewed; no dataset or model files downloaded. This report records unresolved rights questions and is not legal advice. Access to a page or repository is not a training licence.

## Source-by-source status

| Source | Availability / ownership evidence | Training | Translation / derivatives | Attribution and restrictions | Current use decision |
|---|---|---|---|---|---|
| MeDAL | Public Hugging Face card describes abstract text, target location and labelled substitution. It currently shows licence **unknown**. The underlying abstract text may retain publisher/author rights; repository/model code terms do not settle content rights. | No blanket permission verified. Do not download or use until legal/data-governance review clears the actual content and intended use. | Unresolved. | Cite dataset and paper only if use is later approved; NLM does not own all PubMed abstract rights. Keep original benchmark splits isolated. | `pending_verification`, not approved for training/evaluation. |
| MTSamples | Official site has user-contributed reports, including a “Discharge Summary” category, and says samples may be incomplete/errorful. It permits print/share/link for educational purposes with credit. It does not establish that every transcript is a discharge instruction. | The educational sharing language does not explicitly approve model training or derivative dataset creation. | No clear translation/localization grant. Related redistributed corpus carries a “Do Not Translate or Localize” notice; applicability needs rights-holder clarification. | Credit MTSamples when its stated educational use is permitted; that attribution does not expand permission. Inspect every item and remove residual identifiers. | `pending_verification`, not approved. |
| MedMCQA | Public authors' repository describes a medical entrance exam question dataset and links an MIT licence. Checked licence scope says software and associated documentation; coverage of question/answer/explanation content and upstream exam material remains unclear. | No explicit data-content training permission verified. | No translation or derivative rights established for the data content. | Cite authors/paper if later permitted; preserve benchmark splits. MCQs may support terminology/context only and are not direct simplification pairs. | `pending_verification`, supporting/reference role only. |
| MoHFW MDDS reference in seeds | The exact historical PDF URL remains recorded in the registry; prior check returned 404. No document/version/content or terms could be verified. A draft directory is not a verified clinical authority. | No. | No. | Preserve historical URL and ID; do not silently replace it. Any substitute requires a new source ID, source evidence, and explicit supersession trail. | `blocked`; existing expansion claims remain unverified. |
| Synthea | Official repository identifies synthetic patient simulator software and Apache-2.0 code. That does not itself establish the terms for all generated export formats or embedded terminology. | No blanket output-training permission inferred. | Output/format/terminology and any derived prose need review. Derived notes cannot be described as original Synthea discharge summaries. | Preserve code notices; for any future run record version/tag, configuration, modules, geography, random seed, export format/version, and every transformation. No run occurred. | `conditional` for future review; output permission unresolved. |
| WHO guidelines / ICD-10 | Rights are document- and product-specific. Many WHO publications have licence notices, but third-party material and ICD-10 classification terms have separate terms. | No general model-training permission established. | Check exact publication and relevant licence before adapting/translating. | Record exact document, edition, section/page, access date, notices, attribution, and whether commercial use applies. | Public guidelines are reference candidates only; exact documents pending. ICD-10 browser is narrow reference-only use. |
| ICMR guidelines | Website copyright policy is not a blanket grant for every included guideline or third-party content. No specific clinical guideline is selected. | No explicit training permission verified. | Adaptation/translation scope unresolved per document. | Record exact document and third-party notices; follow attribution requirements. | Reference-only candidate; document-level review pending. |
| Project-authored synthetic pilot and M7 placeholder fixtures | The existing Task B pilot labels itself project-authored synthetic. The M7 development fixtures contain bracketed placeholders only; neither is an external clinical source. Authorship/provenance does not equal a licence decision or prove safety. | Not approved. | Not approved pending project ownership/terms determination and human clinical/language validation. | Keep all review states pending. No synthetic text is evidence of clinical validity. | Registry decisions are conditional/unresolved; reuse status remains unknown. |

## Evidence checked

- [MeDAL Hugging Face dataset card](https://huggingface.co/datasets/McGill-NLP/medal) shows licence `unknown`, describes the abbreviation-disambiguation task, and identifies abstract text/location/label fields. The dataset page also warns the viewer is disabled because arbitrary Python loading code is required. **No dataset code or data was run/downloaded.**
- [MTSamples official site](https://www.mtsamples.com/) states user-contributed examples may not be complete or error-free, identifies Discharge Summary and Surgery categories, and permits print/share/link for educational purposes with credit. That statement does not establish training or translation rights.
- [MedMCQA repository](https://github.com/medmcqa/medmcqa) links an [MIT licence](https://github.com/medmcqa/medmcqa/blob/main/LICENSE.md); the checked repository description calls it a multiple-choice medical exam dataset. The rights scope for all underlying questions and upstream content is not resolved by the repository link alone.
- [Synthea repository](https://github.com/synthetichealth/synthea) identifies the simulator and links its [Apache-2.0 licence](https://github.com/synthetichealth/synthea/blob/master/LICENSE). Software licensing is recorded separately from output/export and embedded terminology rights.
- WHO, ICMR and MoHFW document-specific rights findings and links are preserved in the existing [source approval matrix](source_approval_matrix.md) and [source registry](source_registry.md). The broken MoHFW URL remains blocked; it has not been replaced.

## Registry updates

Added two source IDs to the current decision table and activity matrix:

- `src-project-authored-synthetic-pilot` — conditional, training permission unresolved.
- `src-project-authored-synthetic-fixtures-m7` — conditional, training permission unresolved; placeholder-only development use.

No existing source was promoted to approved. The existing source records, historical findings, and raw files were not changed. No source content was added to a training/evaluation candidate based on public availability alone.

## Human/legal actions still required

1. Determine rights for MeDAL's underlying article/abstract text and the project's intended model-training, evaluation, translation, commercial and redistribution scope.
2. Obtain written clarification for MTSamples derivative, translation and training rights, and review each transcript's source type and privacy.
3. Confirm whether MedMCQA's dataset contents, not only repository software, are covered by a usable licence; preserve benchmark boundaries.
4. Select and review exact WHO, ICMR or MoHFW documents one at a time; record version, locator, terms and date. Keep the historical MDDS PDF blocked.
5. For any future Synthea use, review generated export/terminology terms and preserve reproducibility metadata.
6. Decide project-authored synthetic content reuse/ownership and obtain the separate human reviews required by the data workflow.
