"""Run SWI, checking results against independent P02/D16 expectations."""
import csv
import itertools
import json
import shutil
import subprocess
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "src/inference_engine.pl"
with (ROOT / "data/laptops.csv").open(encoding="utf-8-sig") as stream:
    CSV = {r["laptop_id"]: r for r in csv.DictReader(stream)}

PROFILES = {
    "van_phong": ("office", "r01", 8, 256),
    "lap_trinh_ai": ("programming", "r02", 16, 512),
    "gaming": ("gaming", "r03", 16, 512),
    "do_hoa": ("design", "r04", 16, 512),
}
LEVELS = ("light", "medium", "heavy")
DEFAULT = dict(purpose="lap_trinh_ai", budget=26, max_weight=1.6, workload="heavy")


def reasons(row, purpose, budget, kg):
    _, _, ram, ssd = PROFILES[purpose]
    violations = {
        "price_vnd": int(row["price_vnd"]) > Decimal(str(budget)) * 1_000_000,
        "weight_kg": Decimal(row["weight_kg"]) > Decimal(str(kg)),
        "ram_gb": int(row["ram_gb"]) < ram,
        "ssd_gb": int(row["ssd_gb"]) < ssd,
        "gpu_type": purpose == "gaming" and row["gpu_type"] != "dedicated",
        "srgb_pct": purpose == "do_hoa" and int(row["srgb_pct"]) < 95,
    }
    return {field for field, failed in violations.items() if failed}


def run(goal, payload="", engine=ENGINE, code=0):
    proc = subprocess.run(["swipl", "-q", "-s", str(engine), "-g", goal, "-t", "halt"],
                          cwd=engine.parent, input=payload, capture_output=True,
                          encoding="utf-8", timeout=45)
    if proc.returncode != code or proc.stderr:
        raise AssertionError((proc.returncode, proc.stderr, proc.stdout[:300]))
    return proc.stdout


def request(data, engine=ENGINE, code=0):
    payload = data if isinstance(data, str) else json.dumps(data)
    return json.loads(run("infer_json", payload, engine, code))


def ids(rows):
    return [row["fact"]["laptop_id"] for row in rows]


class InferenceTests(unittest.TestCase):
    def test_examples_and_trace(self):
        cases = [
            ("lap_trinh_ai", 26, 1.6, [6, 7, 8, 9, 10, 11, 12, 19, 21]),
            ("gaming", 17, 2.15, [14]), ("gaming", 17, 2.10, []),
            ("van_phong", 10.5, 1.45, [3]), ("do_hoa", 15.5, 1.20, [8]),
            ("do_hoa", 15.5, 1.15, []), ("gaming", 20.5, 1.65, [20]),
        ]
        sources = {"r01": ["a1"], "r02": ["a2"], "r03": ["a3"], "r04": ["a4"],
                   "r05": ["br1"], "r07": ["d16"],
                   "r06": ["br1", "a1", "a2", "a3", "a4", "d16"]}
        for purpose, budget, kg, wanted in cases:
            with self.subTest(case=(purpose, budget, kg)):
                result = request(dict(DEFAULT, purpose=purpose, budget=budget, max_weight=kg))
                self.assertEqual(ids(result["eligible"]), [f"SYN-{i:03d}" for i in wanted])
                self.assertEqual(result["stop"], "fixed_point")
                profile, rule, ram, ssd = PROFILES[purpose]
                req = dict(min_ram_gb=ram, min_ssd_gb=ssd)
                if profile == "gaming":
                    req["required_gpu_type"] = "dedicated"
                if profile == "design":
                    req["min_srgb_pct"] = 95
                self.assertEqual(result["requirements"], req)
                self.assertEqual(result["context"], dict(purpose=purpose, profile=profile,
                                 workload="heavy", budget=int(budget*1_000_000), max_weight_kg=kg))
                session, = result["trace"]
                self.assertEqual(session["scope"], "session")
                self.assertEqual(session["rule"], rule)
                self.assertEqual(session["sources"], sources[rule])
                self.assertEqual(session["added"], dict(req, profile_selected=True))
                self.assertEqual(session["evidence"][0]["actual"], profile)
                rows = result["eligible"] + result["rejected"]
                self.assertCountEqual(ids(rows), CSV.keys())
                for row in rows:
                    fact = row["fact"]
                    key = fact["laptop_id"]
                    original = CSV[key]
                    self.assertEqual(fact.keys(), original.keys())
                    for field, value in fact.items():
                        expected = original[field]
                        if isinstance(value, str):
                            self.assertEqual(value, expected)
                        else:
                            self.assertEqual(Decimal(str(value)), Decimal(expected))
                    bad = reasons(original, purpose, budget, kg)
                    self.assertEqual(row["status"], "rejected" if bad else "eligible")
                    self.assertCountEqual([e["field"] for e in row["reasons"]], bad)
                    for e in row["reasons"]:
                        self.assertEqual(e["status"], "failed")
                        self.assertEqual(e["actual"], fact[e["field"]])
                    ready = []
                    if "price_vnd" not in bad:
                        ready.append("r05")
                    if "weight_kg" not in bad:
                        ready.append("r07")
                    order = ready + ([] if bad else ["r06"])
                    self.assertEqual([s["rule"] for s in row["trace"]], order)
                    for step in row["trace"]:
                        rid = step["rule"]
                        self.assertEqual(step["scope"], key)
                        self.assertEqual(step["sources"], sources[rid])
                        self.assertEqual(step["conflict"], ready or ["r06"])
                        flag = {"r05": "budget_ok", "r07": "weight_ok", "r06": "eligible"}[rid]
                        self.assertEqual(step["added"], {flag: True})
                        if ready:
                            ready.pop(0)
                        for e in step["evidence"]:
                            self.assertIn(e["status"], ("pass", "skipped"))
                            if "actual" in e:
                                self.assertEqual(e["actual"], fact[e["field"]])
                            if e["status"] == "skipped":
                                self.assertNotIn(e["requirement"], req)

    def test_grid_in_one_process(self):
        # Test-only batch reuses one static P03 snapshot, with fresh WM for each case.
        cases = list(itertools.product(PROFILES, [10, 15.5, 17, 26, 50],
                                       [1, 1.2, 1.6, 2.1, 2.15, 2.8], LEVELS))
        expected = [sorted(k for k, r in CSV.items() if not reasons(r, p, b, w))
                    for p, b, w, _ in cases]
        goal = """
        knowledge_base:load_facts(F),
        forall((member(P,[van_phong,lap_trinh_ai,gaming,do_hoa]),
                member(B,[10,15.5,17,26,50]),member(W,[1,1.2,1.6,2.1,2.15,2.8]),
                member(L,[light,medium,heavy])),
               (inference_engine:context_for(P,B,W,L,C),
                inference_engine:infer_snapshot(C,F,R),
                get_dict(context,R,C),get_dict(workload,C,L),
                findall(Ids,(member(Key,[eligible,rejected]),get_dict(Key,R,Rows),
                    findall(Id,(member(Row,Rows),get_dict(fact,Row,D),get_dict(laptop_id,D,Id)),Ids)),Groups),
                json_write(current_output,Groups,[width(0)]),nl))
        """
        lines = run("use_module(library(http/json))," + goal).splitlines()
        self.assertEqual(len(lines), len(cases))
        for line, want, case in zip(lines, expected, cases):
            yes, no = json.loads(line)
            self.assertEqual(yes, want, case)
            self.assertEqual(no, sorted(CSV.keys()-set(want)), case)

    def test_sessions_and_noise(self):
        run("infer(gaming,17,2.15,light,A),infer(do_hoa,50,2.8,medium,_),"
            "infer(gaming,17.000000000000004,2.1499999999999995,light,B),A==B")

    def test_slider_steps(self):
        run("""
        forall((between(20,100,B),between(20,56,W)),
               (M is B/2, Kg is W*0.05,
                inference_engine:context_for(van_phong,M,Kg,medium,C),
                get_dict(budget,C,V), V =:= B*500000,
                get_dict(max_weight_kg,C,K), K =:= W/20))
        """)

    def test_bad_inputs(self):
        for field, value in [("budget", 9.5), ("budget", 50.5), ("budget", "26"),
                             ("budget", 26.01), ("max_weight", 1.601),
                             ("max_weight", 2.85), ("max_weight", 0.95),
                             ("max_weight", None), ("purpose", "halt(0)"),
                             ("workload", 8), ("workload", "unknown")]:
            with self.subTest(field=field, value=value):
                self.assertIn("error", request({**DEFAULT, field: value}, code=1))
        for payload in [{}, dict(DEFAULT, other=True), json.dumps(DEFAULT)+" extra"]:
            self.assertIn("error", request(payload, code=1))
        run("forall(member(X,[1.0Inf,1.5NaN]),"
            "(catch(infer(gaming,X,1,heavy,_),error(domain_error(budget,_),_),E=yes),E==yes))")

    def test_missing_and_unknown(self):
        run("""
        inference_engine:context_for(do_hoa,26,1.6,heavy,C),
        knowledge_base:load_facts(F),knowledge_base:laptop_fact(F,"SYN-008",D),
        del_dict(srgb_pct,D,_,Missing),
        catch(inference_engine:infer_snapshot(C,[Missing],_),error(existence_error(laptop_field,srgb_pct),_),A=yes),
        A==yes,
        inference_engine:check(wm{derived:state{}},when_required(ge(srgb_pct,min_srgb_pct)),E),
        get_dict(status,E,waiting),
        catch(inference_engine:check(wm{},bogus(x,y),_),error(domain_error(operator,bogus),_),B=yes),
        B==yes
        """)

    def test_modified_rule_fixture(self):
        with tempfile.TemporaryDirectory(prefix="P04 thử ") as tmp:
            src = Path(tmp)/"src"
            src.mkdir()
            for name in ["inference_engine.pl", "knowledge_base.pl", "read_facts.py", "validate_dataset.py"]:
                shutil.copyfile(ROOT/"src"/name, src/name)
            data = Path(tmp)/"data"
            data.mkdir()
            csv_path = data/"laptops.csv"
            shutil.copyfile(ROOT/"data"/"laptops.csv", csv_path)
            kb = src/"knowledge_base.pl"
            kb.write_text(kb.read_text(encoding="utf-8").replace("min_srgb_pct(95)", "min_srgb_pct(96)"),
                          encoding="utf-8")
            case = dict(DEFAULT, purpose="do_hoa", budget=15.5, max_weight=1.2)
            engine = src/ENGINE.name
            result = request(case, engine)
            self.assertEqual(result["requirements"]["min_srgb_pct"], 96)
            self.assertEqual(result["eligible"], [])
            csv_path.write_text("bad,header\n", encoding="utf-8")
            self.assertIn("error", request(case, engine, code=1))
