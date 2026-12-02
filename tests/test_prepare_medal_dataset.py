from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import prepare_medal_dataset as prep  # noqa: E402


def row(record_id: int, text: str, location: int, label: str) -> dict:
    return {"abstract_id": record_id, "text": text, "location": [location], "label": [label],
            "source_row_number": record_id}


class MedalPreparationTests(unittest.TestCase):
    def test_quota_allocator_preserves_all_pairs_and_is_deterministic(self) -> None:
        counts = {"rare": 2, "mid": 4, "common": 20}
        first = prep.allocate_quotas(counts, 12)
        self.assertEqual(first, prep.allocate_quotas(counts, 12))
        self.assertEqual(set(first), set(counts))
        self.assertEqual(sum(first.values()), 12)
        self.assertGreaterEqual(first["rare"], 1)
        self.assertLessEqual(first["common"], counts["common"])

    def test_build_removes_cross_split_sentences_and_conflicts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            rows = {
                "train": [row(1, "Given ABBR today", 1, "expansion one"),
                          row(2, "Conflict X noted", 1, "label from train"),
                          row(3, "Train only Z", 2, "train expansion")],
                "validation": [row(4, "Given ABBR today", 1, "expansion one"),
                               row(5, "Validation only Y", 2, "validation expansion")],
                "test": [row(6, "Given ABBR today", 1, "expansion one"),
                         row(7, "Conflict X noted", 1, "label from test"),
                         row(8, "Test only T", 2, "test expansion")],
            }
            for split, values in rows.items():
                (source / f"{split}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in values), encoding="utf-8")
            out = root / "prepared"
            stats = prep.build(root, out, total_rows=30, seed=11, source_path=source)
            self.assertEqual(stats["input_audit"]["conflicting_sentence_abbreviation_groups"], 1)
            self.assertEqual(stats["selected_rows"], {"train": 1, "validation": 1, "test": 2})
            counts = prep.verify_outputs(out)
            self.assertEqual(counts, {"train": 1, "validation": 1, "test": 2})
            with (out / "test.csv").open(encoding="utf-8", newline="") as f:
                test_rows = list(csv.DictReader(f))
            self.assertTrue(all(r["abstract_id"] != "7" for r in test_rows))
            self.assertEqual(test_rows[0]["abbreviation"], "ABBR")
            self.assertTrue((out / "label_coverage_report.md").is_file())

    def test_output_path_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            existing = root / "already-there"
            existing.mkdir()
            with self.assertRaises(FileExistsError):
                prep.build(root, existing, source_path=root)


if __name__ == "__main__":
    unittest.main()
