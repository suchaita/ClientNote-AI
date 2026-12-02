# MeDAL final-v1 missing-label investigation (read-only)

Inputs were read only. This report does not change or regenerate final-v1.

Distinct source labels (union of cleaned splits): **22,555**.

| Split | Source labels | Output labels | Missing vs global source | Missing also absent from that source split |
|---|---:|---:|---:|---:|
| train | 22,555 | 22,552 | 3 | 0 |

### train: expansions missing from output

- `acquired idiopathic sideroblastic anaemia` (source rows in split: 2; present in this original split: yes)
- `contractional work` (source rows in split: 4; present in this original split: yes)
- `fast resistant` (source rows in split: 2; present in this original split: yes)

| validation | 22,555 | 22,529 | 26 | 0 |

### validation: expansions missing from output

- `adaptive capacity scores` (source rows in split: 1; present in this original split: yes)
- `alcohol nonpreferring` (source rows in split: 2; present in this original split: yes)
- `aminoindanphosphonic acid` (source rows in split: 2; present in this original split: yes)
- `analgesicassociated nephropathy` (source rows in split: 2; present in this original split: yes)
- `anteromedial nucleus` (source rows in split: 4; present in this original split: yes)
- `bauhinia purpurea agglutinin` (source rows in split: 1; present in this original split: yes)
- `bbi concentrate` (source rows in split: 1; present in this original split: yes)
- `cortical epileptic afterdischarges` (source rows in split: 2; present in this original split: yes)
- `daily spontaneous running` (source rows in split: 1; present in this original split: yes)
- `ethylenediurea` (source rows in split: 2; present in this original split: yes)
- `fast resistant` (source rows in split: 2; present in this original split: yes)
- `forced expiration technique` (source rows in split: 1; present in this original split: yes)
- `freedom from biochemical failure` (source rows in split: 1; present in this original split: yes)
- `guanosine cyclic phosphate` (source rows in split: 2; present in this original split: yes)
- `hyperthermic antiblastic perfusion` (source rows in split: 3; present in this original split: yes)
- `internal medullary lamina` (source rows in split: 3; present in this original split: yes)
- `mean circulatory pressure` (source rows in split: 1; present in this original split: yes)
- `milan hypertensive rats` (source rows in split: 1; present in this original split: yes)
- `multisomatoform disorder` (source rows in split: 2; present in this original split: yes)
- `nucleus interpositus posterior` (source rows in split: 2; present in this original split: yes)
- `principal sensory nucleus of the trigeminal nerve` (source rows in split: 1; present in this original split: yes)
- `replication error positive` (source rows in split: 2; present in this original split: yes)
- `tegmental pedunculopontine nucleus` (source rows in split: 3; present in this original split: yes)
- `transient hyperaemic response` (source rows in split: 1; present in this original split: yes)
- `ultrasmall superparamagnetic iron oxide particles` (source rows in split: 2; present in this original split: yes)
- `ventrobasal nucleus of the thalamus` (source rows in split: 1; present in this original split: yes)

| test | 22,552 | 22,551 | 4 | 3 |

### test: expansions missing from output

- `anteroventral third ventricular` (source rows in split: 2; present in this original split: yes)
- `chinook salmon embryo cells` (source rows in split: 0; present in this original split: no)
- `endoscopic retrograde cholangiopancreatographic` (source rows in split: 0; present in this original split: no)
- `lateral nucleus of amygdala` (source rows in split: 0; present in this original split: no)

## Interpretation

The final-v1 sampler allocates one selected row per observed abbreviation-expansion pair before distributing the remaining capacity by square-root frequency. The statistics show selected pair counts equal the post-decontamination pair counts, so the final sampler did not drop an eligible pair for lack of budget. The gaps therefore arose before sampling: source duplicates/ID or exact-sentence cross-split decontamination and/or removal of conflicting sentence-abbreviation annotations. The v1 aggregate audit reports 5,499 conflicting groups and 5,289 excluded conflicting rows; it does not retain per-label exclusion attribution, so this report does not claim a specific cause for any individual label without row-level evidence.

A label absent from an original source split is a source-split absence. A label present in the source split but absent in v1 was eliminated during decontamination/conflict cleaning; the aggregate audit cannot distinguish those mechanisms for that label. Do not alter v1 or infer a clinical correction from this coverage audit.
