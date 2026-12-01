"""Audit a MeDAL research sample and its metadata without modifying either."""
from __future__ import annotations
import argparse, json
from collections import Counter
from pathlib import Path

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sample", type=Path)
    p.add_argument("--manifest", type=Path)
    a = p.parse_args()
    manifest_path = a.manifest or a.sample.with_suffix(".manifest.json")
    rows, errors, seen = [], [], set()
    for n, line in enumerate(a.sample.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip(): continue
        try: r = json.loads(line)
        except json.JSONDecodeError as e: errors.append(f"line {n}: malformed JSON ({e.msg})"); continue
        if not isinstance(r, dict): errors.append(f"line {n}: expected object"); continue
        required = {"abstract_id", "text", "location", "label", "original_split", "source_row_number"}
        if not required.issubset(r): errors.append(f"line {n}: missing {sorted(required-set(r))}"); continue
        if not isinstance(r["abstract_id"], int) or not isinstance(r["text"], str) or not r["text"].strip(): errors.append(f"line {n}: invalid id/text")
        if r["original_split"] not in {"train", "validation", "test"}: errors.append(f"line {n}: invalid original split")
        if not isinstance(r["location"], list) or not r["location"] or any(not isinstance(x,int) for x in r["location"]): errors.append(f"line {n}: invalid location")
        if not isinstance(r["label"], list) or not r["label"] or any(not isinstance(x,str) or not x.strip() for x in r["label"]): errors.append(f"line {n}: invalid label")
        key=(r.get("abstract_id"),r.get("text"))
        if key in seen: errors.append(f"line {n}: duplicate abstract_id/text")
        seen.add(key); rows.append(r)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else None
    splits=Counter(r.get("original_split") for r in rows)
    if manifest and manifest.get("actual_counts") != dict(splits): errors.append("manifest split counts do not match sample")
    print(json.dumps({"file":str(a.sample),"records":len(rows),"split_counts":dict(splits),"malformed_or_invalid_records":len(errors),"errors":errors[:30],"reuse_status":(manifest or {}).get("reuse_status","unknown"),"training_eligible":False},indent=2))
    return 1 if errors else 0
if __name__ == "__main__": raise SystemExit(main())
