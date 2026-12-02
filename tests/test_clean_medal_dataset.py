"""Small fixtures for the original train→validation→test exact deduplication logic."""
import csv
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import clean_medal_dataset as cleaner
import analyze_medal_split_leakage as leakage

HEADER=["ABSTRACT_ID","TEXT","LOCATION","LABEL","SOURCE_NOTE"]


def write_splits(folder, splits):
    folder.mkdir(parents=True,exist_ok=True)
    for split, filename in cleaner.SPLITS.items():
        with (folder/filename).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n'); w.writerow(HEADER); w.writerows(splits[split])


def fixture_splits():
    return {
        "train": [
            ["1","T1","0","L1","first train row"],
            ["1","different text","1","L2","duplicate train id"],
            ["2","T1","2","L3","duplicate train text"],
            ["3","T3","","L4","empty location preserved"],
            ["4","T4","bad","","malformed values preserved"],
        ],
        "validation": [
            ["3","V3","9","LV","duplicate ID from train"],
            ["5","T3","x","LV2","duplicate TEXT from train"],
            ["6","V6","2","LV3","first unique validation"],
        ],
        "test": [
            ["7","T4","","LT","duplicate text from train"],
            ["6","new test text","0","LT2","duplicate ID from validation"],
            ["8","T8","0","LT3","first unique test"],
        ],
    }


def reference_algorithm(splits):
    """Literal set-based reference for the described Cell 26 behavior."""
    seen_ids, seen_texts = set(), set()
    result={}
    for split in ("train","validation","test"):
        local_ids, local_texts, kept = set(), set(), []
        for row in splits[split]:
            record_id = None if row[0] in cleaner.PANDAS_MISSING else int(float(row[0]))
            text = None if row[1] in cleaner.PANDAS_MISSING else row[1]
            if record_id in local_ids or record_id in seen_ids or text in local_texts or text in seen_texts:
                continue
            local_ids.add(record_id); local_texts.add(text); kept.append(row)
        seen_ids.update(local_ids); seen_texts.update(local_texts)
        result[split]=kept
    return result


class MedalCleaningTests(unittest.TestCase):
    def setUp(self): self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
    def tearDown(self): self.temp.cleanup()

    def test_production_matches_reference_algorithm_exactly(self):
        raw=self.root/'raw'; out=self.root/'clean'; source=fixture_splits(); write_splits(raw,source)
        result=cleaner.clean_dataset(raw,out)
        expected=reference_algorithm(source)
        for split,filename in cleaner.SPLITS.items():
            with (out/filename).open(encoding='utf-8',newline='') as f:
                reader=csv.reader(f); self.assertEqual(next(reader),HEADER)
                actual=list(reader)
            self.assertEqual(actual,expected[split])
        self.assertEqual(result['total_original_records'],11)
        self.assertEqual(result['total_retained_records'],5)
        self.assertEqual(result['total_removed_records'],6)

    def test_duplicate_id_and_text_removal_reasons(self):
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,fixture_splits())
        result=cleaner.clean_dataset(raw,out)
        reasons={s:v['removal_reason_record_hits'] for s,v in result['splits'].items()}
        self.assertEqual(reasons['train']['duplicate_id_within_split'],1)
        self.assertEqual(reasons['train']['duplicate_text_within_split'],1)
        self.assertEqual(reasons['validation']['duplicate_id_previous_split'],1)
        self.assertEqual(reasons['validation']['duplicate_text_previous_split'],1)
        self.assertEqual(reasons['test']['duplicate_id_previous_split'],1)
        self.assertEqual(reasons['test']['duplicate_text_previous_split'],1)

    def test_split_priority_order_and_original_record_order(self):
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,fixture_splits())
        cleaner.clean_dataset(raw,out)
        for split, filename in cleaner.SPLITS.items():
            with (out/filename).open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
            self.assertTrue(all(r['SOURCE_NOTE'] not in {'duplicate train id','duplicate train text','duplicate ID from train','duplicate TEXT from train','duplicate text from train','duplicate ID from validation'} for r in rows))
        with (out/'train.csv').open(encoding='utf-8',newline='') as f:
            self.assertEqual([r['SOURCE_NOTE'] for r in csv.DictReader(f)],['first train row','empty location preserved','malformed values preserved'])

    def test_source_values_and_all_columns_are_preserved_without_extra_filtering(self):
        raw=self.root/'raw'; out=self.root/'clean'; source=fixture_splits(); write_splits(raw,source)
        cleaner.clean_dataset(raw,out)
        with (out/'train.csv').open(encoding='utf-8',newline='') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(list(rows[1].keys()),HEADER)
        self.assertEqual(rows[1]['LOCATION'],'')
        self.assertEqual(rows[2]['LOCATION'],'bad')
        self.assertEqual(rows[2]['LABEL'],'')

    def test_loaded_id_types_missing_values_unicode_and_case_sensitivity(self):
        source={
            "train": [["001","Upper","0","A","id first"],["2","","","B","missing text"],
                      ["","Missing-ID","0","X","missing ID first"],
                      ["10"," ","7","Y","one-space"],["11","  ","8","Z","two-spaces"],
                      ["3","Café","x","C","composed"],["4","case","y","D","lowercase text"]],
            "validation": [["1","different","1","E","numeric duplicate ID"],
                           ["NA","unique text","1","E2","duplicate missing ID"],
                           ["5","NA","2","F","duplicate missing text"],
                           ["6","upper","3","G","case differs"],
                           ["7","cafe\u0301","4","H","decomposed unicode"],
                           ["12"," ","9","I","duplicate whitespace text"]],
            "test": [["8","Café","5","I","duplicate composed text"],
                     ["9","Case","6","J","different case kept"]],
        }
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,source)
        cleaner.clean_dataset(raw,out)
        expected=reference_algorithm(source)
        for split,filename in cleaner.SPLITS.items():
            with (out/filename).open(encoding='utf-8',newline='') as f:
                reader=csv.reader(f); next(reader); actual=list(reader)
            self.assertEqual(actual,expected[split])
        self.assertEqual([r[-1] for r in expected['validation']],['case differs','decomposed unicode'])
        self.assertEqual([r[-1] for r in expected['test']],['different case kept'])

    def test_blank_lines_are_skipped_and_missing_trailing_fields_are_padded(self):
        source=fixture_splits(); source["train"].append(["10","short row","","","" ])
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,fixture_splits())
        with (raw/'train.csv').open('a',encoding='utf-8',newline='') as f:
            f.write('10,short row\n\n')
        result=cleaner.clean_dataset(raw,out)
        self.assertEqual(result['splits']['train']['original_records'],6)
        with (out/'train.csv').open(encoding='utf-8',newline='') as f:
            reader=csv.reader(f); next(reader); actual=list(reader)
        expected=reference_algorithm(source)['train']
        self.assertEqual(actual,expected)
        self.assertEqual(actual[-1],['10','short row','','',''])
        report=self.root/'leakage.md'
        analyzed=leakage.analyze(raw,report)
        self.assertEqual(analyzed['split_counts']['train']['records'],6)

    def test_existing_output_protected(self):
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,fixture_splits()); cleaner.clean_dataset(raw,out)
        with self.assertRaises(FileExistsError): cleaner.clean_dataset(raw,out)

    def test_zip_contains_cleaned_csv_and_audit(self):
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,fixture_splits())
        cleaner.clean_dataset(raw,out,create_zip=True)
        import zipfile
        with zipfile.ZipFile(out/'cleaned_medal.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),set(cleaner.REQUIRED_OUTPUTS))
            self.assertEqual(list(csv.reader(z.open('train.csv').read().decode().splitlines())),[HEADER,*reference_algorithm(fixture_splits())['train']])

    def test_manifest_and_audit_counts(self):
        raw=self.root/'raw'; out=self.root/'clean'; write_splits(raw,fixture_splits())
        result=cleaner.clean_dataset(raw,out)
        self.assertEqual(result['split_priority'],['train','validation','test'])
        self.assertIn('retained_records',result['splits']['train'])
        self.assertTrue((out/'audit.md').is_file())


class MedalLeakageAnalyzerTests(unittest.TestCase):
    def setUp(self): self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
    def tearDown(self): self.temp.cleanup()

    def test_analyzer_reports_within_and_cross_split_counts_read_only(self):
        raw=self.root/'raw'; write_splits(raw,fixture_splits())
        before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in raw.iterdir()}
        report=self.root/'leakage.md'
        result=leakage.analyze(raw,report)
        self.assertTrue(result['read_only'])
        self.assertEqual(result['split_counts']['train']['records'],5)
        self.assertEqual(result['split_counts']['train']['duplicate_id_rows'],1)
        self.assertEqual(result['split_counts']['train']['duplicate_text_rows'],1)
        self.assertEqual(result['pairwise_overlaps']['train-validation']['unique_id_overlap'],1)
        self.assertEqual(result['pairwise_overlaps']['train-validation']['exact_text_overlap'],1)
        self.assertEqual(result['pairwise_overlaps']['validation-test']['unique_id_overlap'],1)
        self.assertEqual(result['pairwise_overlaps']['validation-test']['exact_text_overlap'],0)
        after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in raw.iterdir()}
        self.assertEqual(before,after)
        self.assertIn('near-duplicate',report.read_text(encoding='utf-8'))


if __name__=='__main__': unittest.main()
