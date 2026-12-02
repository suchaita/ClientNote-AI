"""Read-only audit of original MeDAL train contamination against fixed pilot eval."""
from __future__ import annotations

import argparse
import csv
import json
import math
import sqlite3
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from clean_medal_dataset import PANDAS_MISSING, _id_key, _text_key


def load_eval(path: Path) -> list[tuple[bytes, bytes, str]]:
    rows: list[tuple[bytes, bytes, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        header = next(reader)
        if not {"ABSTRACT_ID", "TEXT", "LABEL"}.issubset(header):
            raise ValueError(f"{path}: expected ABSTRACT_ID, TEXT, LABEL")
        ii, ti, li = (header.index(c) for c in ("ABSTRACT_ID", "TEXT", "LABEL"))
        for row in reader:
            if not row:
                continue
            row.extend([""] * (len(header) - len(row)))
            if len(row) > len(header):
                raise ValueError(f"{path}: row has fields beyond header")
            rows.append((_id_key(row[ii]), _text_key(row[ti]), row[li]))
    return rows


def expected_random_bins(freqs: list[int], n_total: int, n_draw: int) -> list[float]:
    """Expected labels with 1, 2-5, 6-10, >10 draws under hypergeometric sampling."""
    bins = [0.0, 0.0, 0.0, 0.0]
    denom = math.lgamma(n_total + 1) - math.lgamma(n_draw + 1) - math.lgamma(n_total - n_draw + 1)
    for count in freqs:
        lo, hi = max(0, n_draw - (n_total - count)), min(count, n_draw)
        def logchoose(a: int, b: int) -> float:
            if b < 0 or b > a:
                return -math.inf
            return math.lgamma(a + 1) - math.lgamma(b + 1) - math.lgamma(a - b + 1)
        prob = math.exp(logchoose(count, lo) + logchoose(n_total-count, n_draw-lo) - denom)
        for k in range(lo, hi + 1):
            if 1 <= k <= 1:
                bins[0] += prob
            elif 2 <= k <= 5:
                bins[1] += prob
            elif 6 <= k <= 10:
                bins[2] += prob
            elif k > 10:
                bins[3] += prob
            if k < hi:
                prob *= ((count-k) / (k+1)) * ((n_draw-k) / (n_total-count-n_draw+k+1))
    return bins


def waterfill(freqs: dict[str, int], budget: int) -> dict[str, int]:
    labels = sorted(freqs)
    if budget > sum(freqs.values()):
        raise ValueError("budget exceeds eligible training rows")
    low, high = 0, max(freqs.values())
    while low < high:
        mid = (low + high + 1) // 2
        if sum(min(c, mid) for c in freqs.values()) <= budget:
            low = mid
        else:
            high = mid - 1
    out = {label: min(count, low) for label, count in freqs.items()}
    rem = budget - sum(out.values())
    for label in labels:
        if rem == 0:
            break
        if out[label] < freqs[label]:
            out[label] += 1
            rem -= 1
    assert rem == 0 and sum(out.values()) == budget
    return out


def hybrid(freqs: dict[str, int], budget: int) -> dict[str, int]:
    labels = sorted(freqs)
    minq = 2 if budget >= 2 * len(labels) else 1
    if budget < minq * len(labels):
        raise ValueError("budget cannot cover all labels once")
    out = {label: min(minq, c) for label, c in freqs.items()}
    rem = budget - sum(out.values())
    active = {label for label in labels if out[label] < freqs[label]}
    # Capped proportional allocation by sqrt(source label frequency), with deterministic largest remainders.
    while rem and active:
        weights = {label: math.sqrt(freqs[label]) for label in active}
        totalw = sum(weights.values())
        proposed = {label: rem * weights[label] / totalw for label in active}
        capped = {label for label in active if proposed[label] >= freqs[label] - out[label]}
        if capped:
            for label in capped:
                q = freqs[label] - out[label]
                out[label] += q
                rem -= q
            active -= capped
            continue
        floors = {label: int(proposed[label]) for label in active}
        assigned = sum(floors.values())
        for label, q in floors.items():
            out[label] += q
        rem -= assigned
        order = sorted(active, key=lambda label: (-(proposed[label] % 1), label))
        for label in order:
            if rem == 0:
                break
            if out[label] < freqs[label]:
                out[label] += 1
                rem -= 1
        active = {label for label in active if out[label] < freqs[label]}
    assert rem == 0 and sum(out.values()) == budget
    return out


def dist(counts: list[int]) -> dict[str, Any]:
    vals = sorted(counts)
    def quantile(p: float) -> int:
        return vals[math.ceil(p * len(vals)) - 1]
    return {"labels": len(vals), "examples_per_label": {
        "1": sum(x == 1 for x in vals), "2-5": sum(2 <= x <= 5 for x in vals),
        "6-10": sum(6 <= x <= 10 for x in vals), ">10": sum(x > 10 for x in vals)},
        "min": vals[0] if vals else 0, "median": quantile(.5) if vals else 0,
        "max": vals[-1] if vals else 0}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-train", type=Path, required=True)
    ap.add_argument("--pilot", type=Path, required=True)
    ap.add_argument("--sizes", type=int, nargs="+", default=[50000,100000,250000,500000])
    args = ap.parse_args()

    evals = {"validation": load_eval(args.pilot / "validation.csv"), "test": load_eval(args.pilot / "test.csv")}
    scopes = {**evals, "combined": evals["validation"] + evals["test"]}
    maps = {}
    for name, rows in scopes.items():
        idmap: dict[bytes, set[int]] = defaultdict(set)
        txmap: dict[bytes, set[int]] = defaultdict(set)
        pairset: set[tuple[bytes, bytes]] = set()
        for i, (idv, txv, _) in enumerate(rows):
            idmap[idv].add(i); txmap[txv].add(i); pairset.add((idv, txv))
        maps[name] = (idmap, txmap, pairset)

    stat = {name: {k: 0 for k in ("rows", "id", "text", "both_any", "both_same_record", "either", "id_only", "text_only", "multi_eval_records")} for name in scopes}
    unique = {name: {k: set() for k in ("id", "text", "both_any", "both_same_record", "either")} for name in scopes}
    affected_labels = {name: set() for name in scopes}
    eligible_rows = Counter(); eligible_dedup_rows = Counter()
    train_raw = train_contaminated = dedup_removed_eligible = 0
    seen_eval_ids = {name: m[0] for name, m in maps.items()}
    seen_eval_texts = {name: m[1] for name, m in maps.items()}
    seen_eval_pairs = {name: m[2] for name, m in maps.items()}
    tmp = tempfile.NamedTemporaryFile(prefix="medal_audit_", suffix=".sqlite", delete=False)
    tmp.close()
    db = sqlite3.connect(tmp.name)
    db.execute("CREATE TABLE ids (k BLOB PRIMARY KEY) WITHOUT ROWID")
    db.execute("CREATE TABLE texts (k BLOB PRIMARY KEY) WITHOUT ROWID")
    try:
        with args.source_train.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, strict=True); header = next(reader)
            ii, ti, li = (header.index(c) for c in ("ABSTRACT_ID", "TEXT", "LABEL"))
            for row in reader:
                if not row: continue
                row.extend([""] * (len(header) - len(row)))
                if len(row) > len(header): raise ValueError("source row exceeds header")
                train_raw += 1
                idv, txv, label = _id_key(row[ii]), _text_key(row[ti]), row[li]
                row_hit = False
                for name, (idmap, txmap, pairset) in maps.items():
                    ih = idv in idmap; th = txv in txmap
                    both = ih and th
                    same = (idv, txv) in pairset
                    union = idmap.get(idv, set()) | txmap.get(txv, set())
                    sh = stat[name]; sh["rows"] += 1
                    sh["id"] += ih; sh["text"] += th; sh["both_any"] += both
                    sh["both_same_record"] += same; sh["either"] += ih or th
                    sh["id_only"] += ih and not th; sh["text_only"] += th and not ih
                    sh["multi_eval_records"] += len(union) > 1
                    u = unique[name]
                    if ih: u["id"].add((idv, txv))
                    if th: u["text"].add((idv, txv))
                    if both: u["both_any"].add((idv, txv))
                    if same: u["both_same_record"].add((idv, txv))
                    if ih or th:
                        u["either"].add((idv, txv)); affected_labels[name].add(label); row_hit = True
                if row_hit:
                    train_contaminated += 1
                    continue
                eligible_rows[label] += 1
                id_seen = db.execute("SELECT 1 FROM ids WHERE k=?", (idv,)).fetchone()
                tx_seen = db.execute("SELECT 1 FROM texts WHERE k=?", (txv,)).fetchone()
                if id_seen or tx_seen:
                    dedup_removed_eligible += 1
                    continue
                db.execute("INSERT INTO ids VALUES (?)", (idv,))
                db.execute("INSERT INTO texts VALUES (?)", (txv,))
                eligible_dedup_rows[label] += 1
                if train_raw % 500000 == 0:
                    print(f"scanned {train_raw:,} source rows", flush=True)
    finally:
        db.close(); Path(tmp.name).unlink(missing_ok=True)

    counts = list(eligible_dedup_rows.values())
    freqs = dict(eligible_dedup_rows)
    n_eligible = sum(counts); n_labels = len(freqs)
    sizes = []
    for n in args.sizes:
        if n > n_eligible: continue
        rand = expected_random_bins(counts, n_eligible, n)
        balanced = waterfill(freqs, n)
        hyb = hybrid(freqs, n)
        def packed(q: dict[str, int]) -> dict[str, Any]:
            return {**dist(list(q.values())), "records": sum(q.values()), "coverage_pct": 100*sum(v>0 for v in q.values())/n_labels}
        sizes.append({"records": n, "random_expected_bins": {"1":rand[0],"2-5":rand[1],"6-10":rand[2],">10":rand[3]},
                      "random_expected_labels": sum(rand), "random_coverage_pct": 100*sum(rand)/n_labels,
                      "balanced_quota": packed(balanced), "hybrid_sqrt_quota": packed(hyb),
                      "raw_size_MB_est": round(args.source_train.stat().st_size / train_raw * n / 1e6, 2)})
    affected = {}
    for name in scopes:
        affected[name] = {**stat[name], "unique_training_record_pairs": {k: len(v) for k,v in unique[name].items()},
                          "affected_distinct_train_labels": len(affected_labels[name])}
    print(json.dumps({"source_train_rows":train_raw, "overlap":affected,
                      "contaminated_source_train_rows_combined":train_contaminated,
                      "unique_affected_training_pairs_combined":len(unique["combined"]["either"]),
                      "eligible_raw_rows":sum(eligible_rows.values()),
                      "eligible_raw_label_distribution":dist(list(eligible_rows.values())),
                      "eligible_deduplicated_rows":n_eligible,
                      "eligible_dedup_rows_removed_by_train_internal_policy":dedup_removed_eligible,
                      "eligible_label_distribution":dist(counts), "eligible_label_counts":{
                          "1":sum(x==1 for x in counts),"2-5":sum(2<=x<=5 for x in counts),
                          "6-10":sum(6<=x<=10 for x in counts),">10":sum(x>10 for x in counts)},
                      "validation_labels":len({r[2] for r in evals["validation"]}), "test_labels":len({r[2] for r in evals["test"]}),
                      "eligible_coverage_of_validation_labels":len(set(freqs)&{r[2] for r in evals["validation"]}),
                      "eligible_coverage_of_test_labels":len(set(freqs)&{r[2] for r in evals["test"]}),
                      "source_train_bytes":args.source_train.stat().st_size, "candidate_sampling":sizes}, indent=2))


if __name__ == "__main__":
    main()
