"""Training-only exact-text dictionary baseline for MeDAL label prediction."""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from analyze_medal_dataset import SPLITS, _column, _load, _resolve_split_path

STOP_WORDS = set("a an and are as at be been by for from had has have in into is it its of on or that the their then there these this those to was were which with within without".split())

def _tokens(text: str) -> list[str]:
    return [word for word in re.findall(r"[\w]+", text.casefold(), flags=re.UNICODE) if word not in STOP_WORDS]


def _dataset(path: Path, label_col: str | None, text_col: str | None):
    header, rows = _load(path)
    label = label_col or _column(header, ("LABEL", "label", "target", "concept"), "label")
    text = text_col or _column(header, ("TEXT", "text", "abstract", "input"), "text")
    if label not in header or text not in header: raise ValueError(f"{path}: requested columns absent")
    return rows, label, text


def evaluate(data_dir: Path, *, label_column: str | None = None,
             text_column: str | None = None, max_errors: int = 25,
             method: str = "bm25") -> dict[str, Any]:
    train, label, text = _dataset(_resolve_split_path(data_dir, "train"), label_column, text_column)
    dictionary: dict[str, str] = {}
    conflicts: set[str] = set()
    for row in train:
        key, target = row[text], row[label]
        if not key.strip() or not target.strip(): continue
        if key in dictionary and dictionary[key] != target: conflicts.add(key)
        else: dictionary[key] = target
    for key in conflicts: dictionary.pop(key, None)
    tokenized = [_tokens(row[text]) for row in train]
    doc_frequency: Counter[str] = Counter()
    postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for doc_index, tokens in enumerate(tokenized):
        term_counts = Counter(tokens)
        if train[doc_index][text] in conflicts:
            continue
        for term, frequency in term_counts.items():
            doc_frequency[term] += 1
            postings[term].append((doc_index, frequency))
    avg_length = sum(map(len, tokenized)) / len(tokenized) if tokenized else 0.0

    def retrieve(query: str) -> str | None:
        if method == "exact_text":
            return dictionary.get(query) if query.strip() else None
        terms = Counter(_tokens(query))
        if not terms or not avg_length: return None
        scores: dict[int, float] = defaultdict(float)
        k1, b = 1.2, 0.75
        ranked_terms = sorted(((term, qtf, doc_frequency.get(term, 0)) for term, qtf in terms.items()),
                              key=lambda item: (item[2], item[0]))
        # Rare terms are more discriminative and keep full-corpus inference bounded.
        informative = [x for x in ranked_terms if 0 < x[2] / len(train) <= 0.8][:16]
        for term, qtf, df in informative:
            idf = math.log(1 + (len(train) - df + 0.5) / (df + 0.5))
            for index, tf in postings[term]:
                length = len(tokenized[index])
                denom = tf + k1 * (1 - b + b * length / avg_length)
                scores[index] += qtf * idf * tf * (k1 + 1) / denom
        if not scores: return None
        # Preserve source order for deterministic score ties.
        best = max(scores, key=lambda i: (scores[i], -i))
        predicted = train[best][label]
        return None if not predicted.strip() else predicted

    results = {}
    for split in ("validation", "test"):
        rows, _, _ = _dataset(_resolve_split_path(data_dir, split), label_column, text_column)
        correct = unresolved = 0
        per_label: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
        errors = []
        for index, row in enumerate(rows):
            gold = row[label]; prediction = retrieve(row[text])
            bucket = per_label[gold]
            bucket[1] += 1
            if prediction is None:
                unresolved += 1; bucket[2] += 1
            elif prediction == gold:
                correct += 1; bucket[0] += 1
            if len(errors) < max_errors and prediction != gold:
                errors.append({"row": index + 2, "gold": gold, "prediction": prediction,
                               "reason": ("unresolved exact-text lookup" if method == "exact_text" else "no lexical training match")
                                         if prediction is None else "incorrect retrieval",
                               "text_excerpt": row[text][:240]})
        results[split] = {"examples": len(rows), "correct": correct, "incorrect": len(rows)-correct,
                          "unresolved": unresolved,
                          "exact_match_accuracy": correct / len(rows) if rows else None,
                          "accuracy_within_resolved": correct / (len(rows)-unresolved) if len(rows) != unresolved else None,
                          "per_label": {k: {"correct": v[0], "examples": v[1], "unresolved": v[2],
                                            "accuracy": v[0]/v[1] if v[1] else None}
                                        for k, v in sorted(per_label.items())}, "error_examples": errors}
    return {"method": ("training-only BM25 lexical nearest-example retrieval" if method == "bm25"
                       else "training-only exact raw TEXT lookup; conflicting training texts excluded"),
            "method_id": method,
            "training_rows": len(train), "unique_training_texts": len(dictionary),
            "conflicting_training_texts_excluded": len(conflicts), "label_column": label,
            "text_column": text, "results": results,
            "limitations": ["Exact retrieval cannot generalize to unseen or differently formatted text.",
                            "Ambiguous/conflicting training text is left unresolved.",
                            "MeDAL label prediction is a dataset proxy task and does not establish safe clinical abbreviation expansion.",
                            "Training label quality and dataset rights were not independently verified."]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--label-column")
    parser.add_argument("--text-column")
    parser.add_argument("--max-errors", type=int, default=25)
    parser.add_argument("--method", choices=("bm25", "exact_text"), default="bm25")
    args = parser.parse_args(argv)
    if args.max_errors < 0: parser.error("--max-errors must be non-negative")
    try:
        result = evaluate(args.data_dir, label_column=args.label_column, text_column=args.text_column,
                          max_errors=args.max_errors, method=args.method)
        rendered = "# MeDAL exact-text retrieval baseline\n\n" + json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.report:
            with args.report.open("x", encoding="utf-8", newline="\n") as stream: stream.write(rendered)
            print(f"Report: {args.report}")
            for split, stats in result["results"].items():
                print(f"{split}: accuracy={stats['exact_match_accuracy']:.4f}, correct={stats['correct']}, incorrect={stats['incorrect']}, unresolved={stats['unresolved']}")
        else: print(rendered)
    except (OSError, ValueError, csv.Error) as exc: parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__": raise SystemExit(main())
