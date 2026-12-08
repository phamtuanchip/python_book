import codecs
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
from so_nho import InputError, import_sales, month_bounds, parse_csv, report

HEADER = "txn_id,sold_on,category,amount_vnd\n"
BASE = 'A001,2026-12-01,Sách,45000\nA002,2026-12-02,"Vở, bút",25000\nA003,2027-01-01,Sách,30000\n'


class BookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = self.root / "test.sqlite3"
        self.csv = self.root / "sales.csv"

    def source(self, lines=BASE):
        self.csv.write_text(HEADER + lines, encoding="utf-8")
        return self.csv

    def test_import_twice(self):
        source = self.source()
        self.assertEqual(import_sales(self.db, source), {"inserted": 3, "duplicates": 0})
        self.assertEqual(import_sales(self.db, source), {"inserted": 0, "duplicates": 3})

    def test_report_rolls_year(self):
        import_sales(self.db, self.source())
        self.assertEqual(report(self.db, "2026-12"),
                         {"month": "2026-12", "count": 2, "total_vnd": 70000,
                          "by_category": {"Sách": 45000, "Vở, bút": 25000}})
        self.assertEqual(report(self.db, "2027-01")["total_vnd"], 30000)

    def test_conflict_rolls_back_prior_insert(self):
        import_sales(self.db, self.source())
        with self.assertRaisesRegex(InputError, "A001"):
            import_sales(self.db, self.source("NEW,2026-12-10,Sách,100\nA001,2026-12-01,Sách,1\n"))
        self.assertEqual(report(self.db, "2026-12")["count"], 2)

    def test_first_import_conflict_has_no_partial_rows(self):
        with self.assertRaises(InputError):
            import_sales(self.db, self.source("A,2026-12-10,Sách,100\nA,2026-12-10,Sách,101\n"))
        self.assertEqual(import_sales(self.db, self.source())["inserted"], 3)

    def test_read_bom_and_quoted_comma(self):
        self.csv.write_bytes(codecs.BOM_UTF8 + (HEADER + BASE).encode("utf-8"))
        self.assertEqual(parse_csv(self.csv)[1].category, "Vở, bút")

    def test_invalid_or_missing_amount(self):
        for amount in ["", "0", "-3", "3.5", "1000000001"]:
            with self.subTest(amount=amount), self.assertRaises(InputError):
                parse_csv(self.source(f"A,2026-12-10,Sách,{amount}\n"))

    def test_bad_dates(self):
        for value in ["2025-02-29", "20261201", "2026-13-01"]:
            with self.subTest(value=value), self.assertRaises(InputError):
                parse_csv(self.source(f"A,{value},Sách,10\n"))

    def test_header_and_wrong_field_count(self):
        self.csv.write_text("txn_id,wrong\nX,Y\n", encoding="utf-8")
        with self.assertRaises(InputError):
            parse_csv(self.csv)
        for record in ["A,2026-12-10,Sách\n", "A,2026-12-10,Sách,10,garbage\n"]:
            with self.subTest(record=record), self.assertRaises(InputError):
                parse_csv(self.source(record))

    def test_month_and_missing_db(self):
        self.assertEqual(month_bounds("2026-12"), ("2026-12-01", "2027-01-01"))
        for value in ["2026-1", "2026-00", "9999-12"]:
            with self.subTest(value=value), self.assertRaises(InputError):
                month_bounds(value)
        with self.assertRaises(InputError):
            report(self.db, "2026-12")
        self.assertFalse(self.db.exists())

    def test_cli_stdout_json_and_error_stderr(self):
        source = self.source()
        cmd = [sys.executable, str(ROOT / "code" / "so_nho.py"), "--db", str(self.db)]
        opts = {"capture_output": True, "encoding": "utf-8",
                "env": dict(os.environ, PYTHONIOENCODING="utf-8"), "timeout": 15}
        created = subprocess.run(cmd + ["import", str(source)], **opts)
        self.assertEqual(created.returncode, 0, created.stderr)
        self.assertEqual(json.loads(created.stdout)["inserted"], 3)
        summary = subprocess.run(cmd + ["report", "2026-12"], **opts)
        self.assertEqual(json.loads(summary.stdout)["total_vnd"], 70000)
        failed = subprocess.run(cmd + ["report", "now"], **opts)
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(failed.stdout, "")
        self.assertIn("YYYY-MM", failed.stderr)

    def test_large_file_fails(self):
        self.csv.write_bytes(b"x" * 2_000_001)
        with self.assertRaisesRegex(InputError, "2 MB"):
            parse_csv(self.csv)


if __name__ == "__main__":
    unittest.main()
