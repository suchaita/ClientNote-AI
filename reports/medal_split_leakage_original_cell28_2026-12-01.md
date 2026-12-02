# MeDAL split leakage analysis

Read-only structural analysis. Source rows are not modified.
IDs use the integer comparison type shown by the original notebook; TEXT uses exact, case-sensitive Unicode values without normalization. The CSV loader uses pandas default missing markers; these are treated as the same missing value. Near-duplicate and semantic leakage are not assessed.

## Split counts

| Split | Records | Unique IDs | Duplicate ID rows | Unique TEXT | Duplicate TEXT rows | Unique (ID,TEXT) records |
|---|---:|---:|---:|---:|---:|---:|
| train | 3000000 | 2531051 | 468949 | 2530992 | 469008 | 2531051 |
| validation | 1000000 | 940534 | 59466 | 940530 | 59470 | 940534 |
| test | 1000000 | 940256 | 59744 | 940249 | 59751 | 940256 |

## Pairwise split overlaps

| Pair | Shared unique IDs | Shared exact TEXT values |
|---|---:|---:|
| train-validation | 255342 | 255387 |
| train-test | 255447 | 255478 |
| validation-test | 102301 | 102315 |

## Interpretation

These counts describe exact-value matches only. They do not prove absence of near-duplicate, paraphrase, or semantic leakage, and do not establish clinical correctness, licensing, or training eligibility.
