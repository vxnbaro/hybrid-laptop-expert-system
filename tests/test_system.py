"""P07 regressions at the dataset and P04 response boundaries."""
import copy
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src import recommendation as api

ROOT = Path(__file__).resolve().parents[1]


class PrecisionTests(unittest.TestCase):
    def fixture_path(self):
        with tempfile.NamedTemporaryFile(dir=ROOT, prefix="p07-", suffix=".csv", delete=False) as stream:
            path = Path(stream.name)
        self.addCleanup(path.unlink)
        return path

    def test_catalog_precision(self):
        with (ROOT / "data/laptops.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        path = self.fixture_path()
        for field, value, valid in (
                ("weight_kg", "1.15000000000000000000000000001", False),
                ("weight_kg", "1.1499999999999999", False),
                ("weight_kg", "1.1499999999999997", True),
                ("weight_kg", "1.1500000000000001", True),
                ("weight_kg", "1.15000000000000000000000000000", True),
                ("battery_hours", "13.00000000000000000000000000001", False),
                ("battery_hours", "12.99999999999999999999999999999", False),
                ("battery_hours", "13.00000000000000000000000000000", True),
                ("price_vnd", "18000000.00000000000000000000001", False),
                ("price_vnd", "0" * 4400 + "18000000", True),
                ("price_vnd", "17999999", True),
                ("price_vnd", "18000001", True)):
            with self.subTest(field=field, valid=valid, digits=len(value)):
                records = rows.copy()
                records[9] = dict(rows[9], **{field: value})
                self.assertEqual(records[9]["laptop_id"], "SYN-010")
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, records[0].keys())
                    writer.writeheader()
                    writer.writerows(records)
                for tool in ("validate_dataset.py", "read_facts.py"):
                    result = subprocess.run([sys.executable, "-B", str(ROOT / "src" / tool),
                                             str(path)], capture_output=True, text=True,
                                            encoding="utf-8", timeout=30)
                    self.assertEqual(result.returncode, int(not valid), (tool, result.stdout))
                    if not valid:
                        self.assertIn(field, result.stdout)

    def test_precision_fails_closed_through_prolog(self):
        target = self.fixture_path()
        text = (ROOT / "data/laptops.csv").read_text(encoding="utf-8")
        original = ",1.15,13,60"
        self.assertEqual(text.count(original), 1)
        path = json.dumps(target.as_posix(), ensure_ascii=False)
        goal = (f"knowledge_base:load_facts({path},F),"
                "inference_engine:context_for(lap_trinh_ai,18,1.15,light,C),"
                "inference_engine:infer_snapshot(C,F,R),"
                "inference_engine:json_write_dict(current_output,R,[width(0)])")
        for value, expected in (
                ("1.15000000000000000000000000001", "dataset_error"),
                ("1.1500000000000001", "weight_kg"),
                ("1.1499999999999997", "eligible"),
                ("1.15000000000000000000000000000", "eligible")):
            with self.subTest(value=value):
                target.write_text(text.replace(original, f",{value},13,60"), encoding="utf-8")
                result = subprocess.run(["swipl", "-q", "-s", str(api.ENGINE), "-g", goal, "-t", "halt"],
                                        capture_output=True, encoding="utf-8", errors="replace", timeout=45)
                if expected == "dataset_error":
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertIn("dataset_error", result.stderr)
                    self.assertIn("weight_kg", result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    snapshot = json.loads(result.stdout)
                    if expected == "eligible":
                        self.assertIn("SYN-010", [row["fact"]["laptop_id"] for row in snapshot["eligible"]])
                    else:
                        rejected = next(row for row in snapshot["rejected"]
                                        if row["fact"]["laptop_id"] == "SYN-010")
                        self.assertEqual([item["field"] for item in rejected["reasons"]], [expected])


class EvidenceTests(unittest.TestCase):
    def test_inconsistent_performance_is_unscored(self):
        data = api.recommend("van_phong", 26, 1.6, "heavy")
        self.assertEqual(data["status"], "ok")
        for key in ("status", "scored", "unscored", "recommendations"):
            del data[key]
        fact = next(row["fact"] for row in data["eligible"] if row["fact"]["laptop_id"] == "SYN-002")
        self.assertEqual(fact["performance"], 25)
        fact["performance"] = 100
        result = api.integrate(data)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["unscored"], [
            {"laptop_id": "SYN-002", "score": None, "error": "invalid_performance"}])

    def test_semantic_inconsistencies_stop_before_fuzzy(self):
        result = api.recommend("lap_trinh_ai", 26, 1.6, "heavy")
        self.assertEqual(result["status"], "ok")
        for key in ("status", "scored", "unscored", "recommendations"):
            del result[key]
        for mutation in ("false_pass", "false_rejection", "missing_reason", "duplicate_reason",
                         "bool_actual", "string_expected", "bad_skipped", "bad_requirements"):
            with self.subTest(mutation=mutation):
                data = copy.deepcopy(result)
                row = next(row for row in data["eligible"] if row["fact"]["laptop_id"] == "SYN-011")
                evidence = row["trace"][-1]["evidence"]
                ram = next(item for item in evidence if item["field"] == "ram_gb")
                if mutation == "false_pass":
                    row["fact"]["ram_gb"] = ram["actual"] = 4
                elif mutation == "false_rejection":
                    data["eligible"].remove(row)
                    row["status"] = "rejected"
                    row["trace"].pop()
                    row["reasons"] = [dict(ram, status="failed", rule="r06",
                                           sources=["br1", "a1", "a2", "a3", "a4", "d16"])]
                    data["rejected"].append(row)
                elif mutation in ("missing_reason", "duplicate_reason"):
                    rejected = next(row for row in data["rejected"] if row["fact"]["laptop_id"] == "SYN-001")
                    self.assertGreater(len(rejected["reasons"]), 1)
                    if mutation == "missing_reason":
                        rejected["reasons"].pop()
                    else:
                        rejected["reasons"].append(rejected["reasons"][0])
                elif mutation == "bool_actual":
                    ram["actual"] = True
                elif mutation == "string_expected":
                    ram["expected"] = "16"
                elif mutation == "bad_skipped":
                    next(item for item in evidence if item["status"] == "skipped")["status"] = "pass"
                else:
                    data["requirements"]["min_ram_gb"] = 8
                with patch.object(api, "evaluate", wraps=api.evaluate) as evaluate:
                    actual = api.integrate(data)
                    self.assertEqual(actual.get("error"), "invalid_schema",
                                     (actual["status"], [r["laptop_id"] for r in
                                                         actual.get("recommendations", [])]))
                    evaluate.assert_not_called()
