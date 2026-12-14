import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src import recommendation as api

ROOT = Path(__file__).resolve().parents[1]
PAIR = ("lap_trinh_ai", 20, 1.85)
LOADS = ("light", "medium", "heavy")


def direct(args):
    payload = dict(zip(("purpose", "budget", "max_weight", "workload"), args))
    output = subprocess.check_output(
        ["swipl", "-q", "-s", "inference_engine.pl", "-g", "infer_json", "-t", "halt"],
        input=json.dumps(payload), cwd=ROOT/"src", encoding="utf-8", timeout=45)
    return json.loads(output)


class HybridTests(unittest.TestCase):
    def test_nested_invalid_request(self):
        budget = None
        for _ in range(3000):
            budget = [budget]
        with patch.object(subprocess, "run") as run:
            result = api.recommend("gaming", budget, 2.15, "heavy")
            self.assertEqual(result, {"status": "error", "error": "invalid_input"})
            run.assert_not_called()

    def check_session(self, args):
        p04 = direct(args)
        with patch.object(api, "evaluate", wraps=api.evaluate) as spy:
            result = api.recommend(*args)
        self.assertEqual({k: result[k] for k in p04}, p04)
        facts = [row["fact"] for row in p04["eligible"]]
        self.assertEqual([c.args for c in spy.call_args_list], [(f, args[-1]) for f in facts])
        self.assertEqual(result["status"], "ok" if facts else "no_eligible")
        self.assertFalse(result["unscored"])
        scored = result["scored"]
        self.assertCountEqual([f["laptop_id"] for f in facts], [r["laptop_id"] for r in scored])
        order = [(-r["score"], r["laptop_id"]) for r in scored]
        self.assertEqual(order, sorted(order))
        self.assertEqual(result["recommendations"], scored[:3])
        return result

    def test_p04_examples(self):
        for purpose, budget, kg, count in (
                ("lap_trinh_ai", 26, 1.6, 9), ("gaming", 17, 2.15, 1),
                ("gaming", 17, 2.1, 0), ("van_phong", 10.5, 1.45, 1),
                ("do_hoa", 15.5, 1.2, 1), ("do_hoa", 15.5, 1.15, 0),
                ("gaming", 20.5, 1.65, 1)):
            self.assertEqual(len(self.check_session((purpose, budget, kg, "heavy"))["eligible"]), count)

    def test_sensitivity_and_stability(self):
        for args in (PAIR, ("gaming", 40, 2.8), ("van_phong", 40, 2.8), ("do_hoa", 40, 2.8)):
            sessions = [self.check_session((*args, load)) for load in LOADS]
            for result in sessions[1:]:
                for key in ("eligible", "rejected"):
                    self.assertEqual(result[key], sessions[0][key])
            if args == PAIR:
                self.assertEqual(sessions[0], api.recommend(*args, "light"))
                for result, sign in zip(sessions, (1, 0, -1)):
                    scores = {r["laptop_id"]: r["score"] for r in result["scored"]}
                    delta = scores["SYN-010"] - scores["SYN-016"]
                    if sign:
                        self.assertGreater(sign*delta, 0)

    def test_missing_and_schema(self):
        data = direct((*PAIR, "heavy"))
        for key in data:
            self.assertEqual(api.integrate({k: v for k, v in data.items() if k != key})["status"], "error")
        bad = copy.deepcopy(data)
        bad["eligible"].append(bad["eligible"][0])
        self.assertEqual(api.integrate(bad)["error"], "invalid_schema")
        for i, row in enumerate(data["eligible"]):
            del row["fact"]["performance"]
            out = api.integrate(data)
            self.assertEqual(len(out["unscored"]), i+1)
            self.assertEqual(out["unscored"][0]["error"], "invalid_performance")
            self.assertEqual(len(out["recommendations"]), min(3, len(data["eligible"])-i-1))
            self.assertEqual(out["status"], "partial" if out["scored"] else "no_valid_score")

    def test_rank(self):
        rows = [dict(laptop_id=k, score=s) for k, s in zip("DCAB", [0, 1.0002, 1.0001, 0])]
        self.assertEqual([r["laptop_id"] for r in api.rank(rows)], list("CABD"))
        self.assertTrue(api.valid_number(0, 0, 100))

    def test_errors(self):
        self.assertEqual(api.recommend("invalid", 20, 1.85, "light")["error"], "p04_failure")
        for exc, reason in [(FileNotFoundError(), "FileNotFoundError"),
                            (subprocess.TimeoutExpired("swipl", 45), "timeout")]:
            with patch.object(subprocess, "run", side_effect=exc):
                self.assertEqual(api.recommend(*PAIR, "heavy")["error"], reason)
        for code, output, reason in [(1, "{}", "p04_failure"), (0, "{", "invalid_json"),
                                     (0, "{}", "invalid_schema")]:
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], code, output)):
                self.assertEqual(api.recommend(*PAIR, "heavy")["error"], reason)

    def test_other_cwd(self):
        with tempfile.TemporaryDirectory(prefix="kiểm thử ") as folder:
            code = (f"import sys; sys.path.insert(0, {str(ROOT)!r}); "
                    "from src.recommendation import recommend; "
                    "print(recommend('gaming',17,2.15,'light')['status'])")
            self.assertEqual(subprocess.check_output([sys.executable, "-B", "-c", code],
                                                     cwd=folder, timeout=60).strip(), b"ok")


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = ("gaming", 17, 2.15, "heavy")
        cls.original = direct(cls.args)

    def rejected(self, data):
        with patch.object(api, "evaluate", wraps=api.evaluate) as spy:
            self.assertEqual(api.integrate(data), {"status": "error", "error": "invalid_schema"})
            spy.assert_not_called()

    def test_review_findings(self):
        for case in range(5):
            data = copy.deepcopy(self.original)
            row = data["eligible"][0]
            if case == 0:
                data["rejected"].pop()
            elif case == 1:
                row["fact"]["laptop_id"] = "UNKNOWN"
            elif case == 2:
                row["trace"].clear()
            elif case == 3:
                data["context"].update(budget=0, max_weight_kg=0, purpose="unknown")
            else:
                row["fact"]["ram_gb"] = "bad"
            with self.subTest(case=case):
                self.rejected(data)

    def test_inventory_context_and_evidence(self):
        for path, bad in [
                (("context", "budget"), [True, 10_010_000, 51_000_000, 0]),
                (("context", "max_weight_kg"), [True, 1.11, 0, 2.85]),
                (("context", "profile"), ["office", []]),
                (("context", "workload"), ["other", {}]),
                (("requirements", "min_ram_gb"), [8, False]),
                (("trace", 0, "scope"), ["SYN-014"]),
                (("trace", 0, "rule"), ["r04"]),
                (("eligible", 0, "fact", "ssd_gb"), [0, "512", 512.0]),
                (("eligible", 0, "fact", "weight_kg"), [None, True, 3.1, float("nan")]),
                (("eligible", 0, "fact", "srgb_pct"), [101, False]),
                (("eligible", 0, "fact", "gpu_type"), ["none", "integrated"]),
                (("eligible", 0, "fact", "price_vnd"), [1, 41_000_000, 18_000_000]),
                (("eligible", 0, "trace", 0, "scope"), ["SYN-002"]),
                (("eligible", 0, "trace", 0, "conflict"), [[]]),
                (("eligible", 0, "trace", 2, "added"), [{"eligible": 1}]),
                (("eligible", 0, "trace", 2, "evidence"), [[]]),
                (("rejected", 0, "reasons"), [[], [{}]]),
                (("rejected", 0, "reasons", 0, "rule"), ["r01"]),
                (("rejected", 0, "reasons", 0, "actual"), [True, -1]),
                (("rejected", 0, "reasons", 0, "sources"), [[]])]:
            for value in bad:
                with self.subTest(path=path, value=value):
                    data = copy.deepcopy(self.original)
                    node = data
                    for key in path[:-1]:
                        node = node[key]
                    node[path[-1]] = value
                    self.rejected(data)
        data = copy.deepcopy(self.original)
        del data["eligible"][0]["fact"]["weight_kg"]
        self.rejected(data)
        data = copy.deepcopy(self.original)
        data["rejected"].append(copy.deepcopy(data["rejected"][0]))
        self.rejected(data)
        data["rejected"][-1]["fact"]["laptop_id"] = "SYN-025"
        self.rejected(data)

    def test_soft_fields(self):
        for field in ("performance", "battery_hours"):
            for invalid in (None, "bad", False, 101):
                data = copy.deepcopy(self.original)
                fact = data["eligible"][0]["fact"]
                if invalid is None:
                    del fact[field]
                else:
                    fact[field] = invalid
                result = api.integrate(data)
                self.assertEqual(result["status"], "no_valid_score")
                self.assertEqual(result["unscored"][0]["error"], "invalid_" + field)
                self.assertFalse(result["recommendations"])

    def test_response_binding(self):
        proc = subprocess.CompletedProcess([], 0, json.dumps(self.original))
        with patch.object(subprocess, "run", return_value=proc):
            for pos, value in enumerate(("do_hoa", 17.5, 2.1, "light")):
                args = list(self.args)
                args[pos] = value
                self.assertEqual(api.recommend(*args)["error"], "invalid_schema")
            self.assertEqual(api.recommend("gaming", 17, 2.1500000000000004, "heavy")["status"], "ok")
            for output in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":1e999}', '{}{}'):
                proc.stdout = output
                self.assertEqual(api.recommend(*self.args)["error"], "invalid_json")

    def test_live_ties_and_tradeoff(self):
        result = api.recommend("lap_trinh_ai", 26, 1.6, "light")
        self.assertEqual(len(result["eligible"]), 9)
        self.assertEqual([r["laptop_id"] for r in result["recommendations"]],
                         ["SYN-010", "SYN-012", "SYN-019"])
        scores = {r["laptop_id"]: r for r in result["scored"]}
        for key in ("SYN-010", "SYN-012", "SYN-019", "SYN-021"):
            self.assertAlmostEqual(scores[key]["score"], 81.42857142857)
            self.assertEqual(scores[key]["cuts"], dict(low=0, medium=0, high=1))
        for load, top in zip(LOADS, [(10, 19, 9), (10, 9, 8), (11, 16, 7)]):
            result = api.recommend(*PAIR, load)
            self.assertEqual([r["laptop_id"] for r in result["recommendations"]],
                             [f"SYN-{i:03d}" for i in top])
        item = result["recommendations"][1]
        self.assertEqual(item["cuts"], dict(low=.4, medium=.5, high=1))
        self.assertAlmostEqual(item["score"], 60.01821192053)
        self.assertEqual([r["id"] for r in item["active"] if r["strength"] == 1], ["heavy-211"])
