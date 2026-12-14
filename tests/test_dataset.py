"""Đối chứng độc lập cho dữ liệu demo P02. Chạy trực tiếp bằng Python."""
import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "laptops.csv"
VALIDATOR = ROOT / "src" / "validate_dataset.py"
with DATASET.open(encoding="utf-8-sig", newline="") as stream:
    ROWS = list(csv.DictReader(stream))


class ValidatorCLI(unittest.TestCase):
    def test_exact_decimal_limits(self):
        for field, low, high, below, above in [
                ("weight_kg", "0.9", "3", "0.89999999999999999", "3.0000000000000001"),
                ("battery_hours", "2", "16", "1.99999999999999999", "16.000000000000001")]:
            for value in (low, high, below, above):
                with self.subTest(field=field, value=value):
                    row = dict(ROWS[0], **{field: value})
                    data = io.StringIO()
                    csv.writer(data, lineterminator="\n").writerows([row.keys(), row.values()])
                    if value in (low, high):
                        self.check(data.getvalue(), 0, "rows=1 issues=0")
                    else:
                        self.check(data.getvalue(), 1, f"line 2 SYN-001 {field}:")

    def test_package_loader(self):
        # Direct invocation of this test file need not put the root on sys.path.
        output = subprocess.check_output([sys.executable, "-B", "-m", "src.read_facts", str(DATASET)],
                                         cwd=ROOT, timeout=30)
        self.assertCountEqual([r["laptop_id"] for r in json.loads(output)],
                              [f"SYN-{i:03d}" for i in range(1, 25)])

    def check(self, data, code, message, path="-"):
        proc = subprocess.run(
            [sys.executable, "-B", str(VALIDATOR), path],
            input=data, text=True, capture_output=True, check=False,
        )
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        self.assertIn(message, proc.stdout, proc.stdout)
        print(f"{message} -> exit {proc.returncode}")

    def test_controlled_csv(self):
        row = ROWS[0]
        header = list(row)
        valid = list(row.values())
        cases = [
            ([header, valid], 0, "rows=1 issues=0"),
            ([header, valid, valid], 1, "line 3 SYN-001 laptop_id: duplicate"),
            ([header[:-1], valid[:-1]], 1, "missing=['performance']"),
            ([header + ["model"]], 1, "duplicates=['model']"),
            ([header, valid[:-1]], 1, "line 2 columns"),
            ([header], 1, "rows: empty"),
            ([], 1, "header: missing"),
        ]
        for field, value in [
            ("data_origin", ""), ("data_origin", "REAL"), ("price_vnd", "-1"),
            ("price_vnd", "0"), ("battery_hours", ""), ("weight_kg", "NaN"),
            ("weight_kg", "3.1"), ("gpu_type", "dedicated"), ("gpu", "unknown"),
            ("performance", "101"), ("performance", "45"), ("ram_gb", "6"),
            ("srgb_pct", "110"), ("model", " "), ("laptop_id", "SYN-000"),
        ]:
            modified = list(dict(row, **{field: value}).values())
            cases.append(([header, modified], 1, f"line 2 {modified[0]} {field}:"))
        for records, code, message in cases:
            with self.subTest(records=records):
                data = io.StringIO()
                csv.writer(data, lineterminator="\n").writerows(records)
                self.check(data.getvalue(), code, message)
        self.check("", 2, "file:", str(DATASET / "missing"))


class DemoCoverage(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(ROWS), 24)
        self.assertEqual(len({r["model"] for r in ROWS}), 24)
        configurations = {tuple(v for k, v in r.items() if k not in
                          {"laptop_id", "model", "price_vnd"}) for r in ROWS}
        self.assertEqual(len(configurations), 24)
        for r in ROWS:
            self.assertEqual(r["data_origin"], "SYNTHETIC")
            for field in ("price_vnd", "ram_gb", "ssd_gb", "gpu_type", "srgb_pct",
                          "performance", "weight_kg", "battery_hours"):
                self.assertTrue(r[field], (r["laptop_id"], field))

    def test_expected_ids(self):
        # Danh sách đối chứng đọc từ từng mẫu, độc lập với CLI kiểm tra cấu trúc.
        cases = [
            ("office", 40_000_000, list(range(2, 25))),
            ("programming", 40_000_000, [*range(6, 13), *range(14, 25)]),
            ("gaming", 40_000_000, [14, 15, 16, 17, 18, 20, 22, 23, 24]),
            ("design", 40_000_000, [8, 9, 10, 11, 12, 16, *range(18, 25)]),
            ("office", 9_000_000, [2]),
            ("office", 15_000_000, [2, 3, 4, 5, 6, 7]),
            ("programming", 13_500_000, [6]),
            ("programming", 20_000_000, [6, 7, 8, 9, 10, 11, 14, 15, 16, 19]),
            ("gaming", 16_999_999, []),
            ("gaming", 17_000_000, [14]),
            ("gaming", 18_500_000, [14, 15]),
            ("gaming", 20_000_000, [14, 15, 16]),
            ("design", 18_500_000, [8, 9, 10, 19]),
        ]
        for purpose, budget, ids in cases:
            with self.subTest(purpose=purpose, budget=budget):
                expected = {f"SYN-{i:03d}" for i in ids}
                ram, disk = (8, 256) if purpose == "office" else (16, 512)
                observed = {
                    r["laptop_id"] for r in ROWS
                    if int(r["price_vnd"]) <= budget and int(r["ram_gb"]) >= ram
                    and int(r["ssd_gb"]) >= disk
                    and (purpose != "gaming" or r["gpu_type"] == "dedicated")
                    and (purpose != "design" or int(r["srgb_pct"]) >= 95)
                }
                self.assertEqual(observed, expected)
                print(purpose, budget, len(observed))

    def test_preference_tradeoff(self):
        by_id = {r["laptop_id"]: r for r in ROWS}
        mobile, fast = by_id["SYN-010"], by_id["SYN-016"]
        self.assertLess(int(mobile["performance"]), int(fast["performance"]))
        self.assertLess(float(mobile["weight_kg"]), float(fast["weight_kg"]))
        self.assertGreater(float(mobile["battery_hours"]), float(fast["battery_hours"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
