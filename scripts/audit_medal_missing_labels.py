"""Read-only comparison of source MeDAL expansions against final-v1 outputs."""
from __future__ import annotations
import argparse, csv, json
from collections import Counter
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, required=True, help="cleaned source JSONL directory")
    ap.add_argument("--output", type=Path, required=True, help="final-v1 output directory")
    ap.add_argument("--report", type=Path, required=True)
    args = ap.parse_args()
    source_labels: dict[str, set[str]] = {s: set() for s in ("train", "validation", "test")}
    counts: dict[str, Counter[str]] = {s: Counter() for s in source_labels}
    for split in source_labels:
        with (args.source / f"{split}.jsonl").open(encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                row = json.loads(line)
                vals = row.get("label")
                if not isinstance(vals, list) or len(vals) != 1 or not isinstance(vals[0], str):
                    raise ValueError(f"{split}.jsonl:{line_no}: unexpected label field")
                label = vals[0].strip()
                source_labels[split].add(label)
                counts[split][label] += 1
    output_labels: dict[str, set[str]] = {s: set() for s in source_labels}
    for split in output_labels:
        with (args.output / f"{split}.csv").open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                output_labels[split].add(row["label"].strip())
    global_labels = set().union(*source_labels.values())
    lines = [
        "# MeDAL final-v1 missing-label investigation (read-only)", "",
        "Inputs were read only. This report does not change or regenerate final-v1.", "",
        f"Distinct source labels (union of cleaned splits): **{len(global_labels):,}**.", "",
        "| Split | Source labels | Output labels | Missing vs global source | Missing also absent from that source split |",
        "|---|---:|---:|---:|---:|",
    ]
    for split in ("train", "validation", "test"):
        missing = sorted(global_labels - output_labels[split], key=str.casefold)
        absent_source = [x for x in missing if x not in source_labels[split]]
        lines.append(f"| {split} | {len(source_labels[split]):,} | {len(output_labels[split]):,} | {len(missing):,} | {len(absent_source):,} |")
        lines += ["", f"### {split}: expansions missing from output", ""]
        if missing:
            lines.extend(f"- `{label}` (source rows in split: {counts[split].get(label, 0):,}; present in this original split: {'yes' if label in source_labels[split] else 'no'})" for label in missing)
        else:
            lines.append("- None.")
        lines.append("")
    lines += [
        "## Interpretation", "",
        "The final-v1 sampler allocates one selected row per observed abbreviation-expansion pair before distributing the remaining capacity by square-root frequency. The statistics show selected pair counts equal the post-decontamination pair counts, so the final sampler did not drop an eligible pair for lack of budget. The gaps therefore arose before sampling: source duplicates/ID or exact-sentence cross-split decontamination and/or removal of conflicting sentence-abbreviation annotations. The v1 aggregate audit reports 5,499 conflicting groups and 5,289 excluded conflicting rows; it does not retain per-label exclusion attribution, so this report does not claim a specific cause for any individual label without row-level evidence.", "",
        "A label absent from an original source split is a source-split absence. A label present in the source split but absent in v1 was eliminated during decontamination/conflict cleaning; the aggregate audit cannot distinguish those mechanisms for that label. Do not alter v1 or infer a clinical correction from this coverage audit.", "",
    ]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines), encoding="utf-8")
    print(f"Report written: {args.report}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
