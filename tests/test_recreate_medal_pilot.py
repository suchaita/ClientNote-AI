import csv
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from recreate_medal_pilot import extract_sample, sample_indices


class PilotSamplingTests(unittest.TestCase):
    def test_rng_sequence_matches_notebook_sample_order(self):
        rng = random.Random(42)
        train = sample_indices(3_000_000, 10_000, rng)
        validation = sample_indices(1_000_000, 1_000, rng)
        test = sample_indices(1_000_000, 1_000, rng)
        self.assertEqual((train[0], train[-1]), (387, 2_999_918))
        self.assertEqual((validation[0], validation[-1]), (569, 998_886))
        self.assertEqual((test[0], test[-1]), (1_655, 999_986))

    def test_extract_sample_retains_selected_source_order_and_values(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.csv"
            target = Path(temp) / "sample.csv"
            with source.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["ABSTRACT_ID", "TEXT", "LOCATION", "LABEL"])
                writer.writerows([[str(i), f"Text {i}", "2", "label"] for i in range(6)])
            extract_sample(source, target, 6, [1, 4])
            with target.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.reader(stream))
            self.assertEqual(rows[1:], [["1", "Text 1", "2", "label"],
                                        ["4", "Text 4", "2", "label"]])


if __name__ == "__main__":
    unittest.main()
