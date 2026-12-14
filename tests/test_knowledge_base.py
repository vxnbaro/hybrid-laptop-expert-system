"""P03: compare SWI results with independent CSV and P02 expectations."""
import ast
import csv
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "src/knowledge_base.pl"
CSV = ROOT / "data/laptops.csv"


def query(goal, cwd=ROOT):
    command = ["swipl", "-q", "-s", str(KB), "-g", goal, "-t", "halt"]
    result = subprocess.run(command, cwd=cwd, capture_output=True,
                            encoding="utf-8", timeout=20)
    if result.returncode or result.stderr:
        raise AssertionError((result.returncode, result.stderr, result.stdout))
    return result.stdout.strip()


class Facts(unittest.TestCase):
    def test_fb01_to_fb08_and_frames(self):
        with CSV.open(encoding="utf-8-sig", newline="") as stream:
            expected = list(csv.DictReader(stream))
        self.assertEqual(len(expected), 24)
        self.assertEqual({r["laptop_id"] for r in expected},
                         {f"SYN-{n:03}" for n in range(1, 25)})
        for row in expected:
            self.assertEqual(len(row), 13)
            self.assertEqual(row["data_origin"], "SYNTHETIC")
            for key in ("price_vnd", "ram_gb", "ssd_gb", "srgb_pct", "performance"):
                row[key] = int(row[key])
            for key in ("weight_kg", "battery_hours"):
                row[key] = float(row[key])
        goal = """
        load_facts(F), load_facts(G), F == G, ground(F),
        findall(X,laptop_fact(F,_,X),F),
        findall(H,laptop_fact(F,"SYN-014",H),[One]),
        get_dict(model,One,"SongDo C2"), get_dict(price_vnd,One,17000000),
        \\+ laptop_fact(F,"SYN-999",_), \\+ laptop_frame(F,"SYN-999",_),
        findall(D, (laptop_frame(F,Id,frame(laptop,Id,Groups)),
            Groups = [group(identity,_),group(hardware,_),group(display,_),
                      group(portability,_),group(performance,_),group(financial,_)],
            findall(K-V,(member(group(_,Slots),Groups),member(slot(K,V),Slots)),Pairs),
            length(Pairs,13),dict_create(D,laptop,Pairs),get_dict(laptop_id,D,Id)), Frames),
        knowledge_base:json_write_dict(current_output,F), nl,
        knowledge_base:json_write_dict(current_output,Frames,[width(0)])
        """
        with tempfile.TemporaryDirectory(prefix="thử P03 ") as folder:
            output = query(goal, folder)
        facts, end = json.JSONDecoder().raw_decode(output)
        self.assertEqual(expected, facts)
        self.assertEqual(expected, json.loads(output[end:]))
        for actual, ref in zip(facts, expected):
            for k in ref:
                self.assertIs(type(actual[k]), type(ref[k]))

    def test_fb09_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIn("missing.csv", query(
                "catch(load_facts('missing.csv',_),error(dataset_error(_,M),_),true),"
                "string(M),write(M)", folder))

    def test_fb10_invalid(self):
        lines = CSV.read_text(encoding="utf-8-sig").splitlines()
        for line, old, new, reason in [
            (0, "model", "bad", "header"), (1, ",25", "", "columns"),
            (2, "SYN-002", "SYN-001", "duplicate"),
            (1, "integrated", "broken", "gpu_type"),
            (1, "SYNTHETIC", "", "data_origin"),
            (1, "SYN-001", "SYN-900", "Expected SYN"),
        ]:
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as folder:
                bad = lines.copy()
                bad[line] = bad[line].replace(old, new)
                path = Path(folder) / "fixture.csv"
                path.write_text("\n".join(bad), encoding="utf-8")
                msg = query("catch(load_facts('fixture.csv',_),error(dataset_error(_,M),_),true),"
                            "string(M),write(M)", folder)
                self.assertIn(reason, msg)


class Definitions(unittest.TestCase):
    def test_d16_contract_against_mvp(self):
        # Read UI declarations without importing Streamlit or starting the app.
        tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8-sig"))
        values = {n.targets[0].id: n.value for n in ast.walk(tree)
                  if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
        purposes = ast.literal_eval(values["PURPOSE_MAP"])
        index = next(ast.literal_eval(k.value) for k in values["purpose_label"].keywords
                     if k.arg == "index")
        self.assertEqual(list(purposes.values())[index], "lap_trinh_ai")
        mappings = json.loads(query("""
            set_stream(current_output,encoding(utf8)),
            findall([Label,Id,Profile],purpose_map(Id,Label,Profile),Rows),
            knowledge_base:json_write_dict(current_output,Rows)
        """))
        self.assertEqual(mappings, [[label, key, profile] for (label, key), profile
                         in zip(purposes.items(), ["office","programming","design","gaming"], strict=True)])
        sliders = [[ast.literal_eval(x) for x in values[key].args[1:]]
                   for key in ("budget", "portability")]
        self.assertEqual(sliders, [[10,50,26,0.5],[1,2.8,1.6,0.05]])
        query("""
        findall(K,input_contract(K,_,_,_,_),[purpose,budget,max_weight,workload]),
        input_contract(purpose,atom,choices([van_phong,lap_trinh_ai,do_hoa,gaming]),lap_trinh_ai,none),
        input_contract(budget,million_vnd,range(10,50),26,0.5),
        input_contract(max_weight,kg,range(1.0,2.8),1.6,0.05),
        input_contract(workload,level,choices([light,medium,heavy]),heavy,none),
        findall(K-T-M,input_binding(K,T,M),[purpose-purpose-purpose_map,
            budget-budget-integer_vnd(1000000),max_weight-max_weight_kg-kg,
            workload-performance-context])
        """)

    def test_d18_workload_choices(self):
        tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8-sig"))
        values = {n.targets[0].id: n.value for n in ast.walk(tree)
                  if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
        expected = {"Nhẹ": 3.0, "Vừa": 5.5, "Nặng": 8.0}
        mapping = ast.literal_eval(values["WORKLOAD_MAP"])
        self.assertEqual(list(mapping.items()), list(zip(expected, ["light", "medium", "heavy"])))
        widget = values["workload_label"]
        self.assertEqual(ast.unparse(widget.func), "st.selectbox")
        self.assertEqual(ast.literal_eval(widget.args[0]), "Cường độ tác vụ")
        self.assertEqual(ast.unparse(widget.args[1]), "list(WORKLOAD_MAP.keys())")
        index = next(ast.literal_eval(k.value) for k in widget.keywords if k.arg == "index")
        self.assertEqual(list(mapping)[index], "Nặng")
        self.assertEqual(ast.unparse(values["workload"]), "WORKLOAD_MAP[workload_label]")
        self.assertEqual(ast.unparse(values["result"]), "recommend(purpose, budget, portability, workload)")
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        with patch("src.recommendation.recommend", return_value={"status": "error"}) as call:
            app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
            for label, level in mapping.items():
                app.selectbox[1].select(label).run()
                self.assertFalse(app.exception)
                call.assert_called_with("lap_trinh_ai", 26.0, 1.6, level)
        rows = json.loads(query("""
            set_stream(current_output,encoding(utf8)),
            findall([Level,Label,Value],workload_map(Level,Label,Value),Rows),
            knowledge_base:json_write_dict(current_output,Rows)
        """))
        self.assertEqual(rows, [[level, label, value] for level, (label, value)
                               in zip(["light", "medium", "heavy"], expected.items(), strict=True)])

    def test_d16_csv_oracles(self):
        with CSV.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        cases = [
            ("programming", 26, "1.60", [6,7,8,9,10,11,12,19,21]),
            ("gaming", 17, "2.15", [14]),
            ("gaming", 17, "2.10", []),
        ]
        for purpose, millions, kg, ids in cases:
            with self.subTest(purpose=purpose, kg=kg):
                base = [r for r in rows if int(r["price_vnd"]) <= millions * 1_000_000
                        and int(r["ram_gb"]) >= 16 and int(r["ssd_gb"]) >= 512
                        and (purpose != "gaming" or r["gpu_type"] == "dedicated")]
                if purpose == "programming":
                    self.assertEqual(len(base), 16)
                actual = {r["laptop_id"] for r in base if Decimal(r["weight_kg"]) <= Decimal(kg)}
                self.assertEqual(actual, {f"SYN-{i:03d}" for i in ids})

    def test_broken_references(self):
        # Only corrupt temporary copies. Both catalog checks must detect the fault.
        rules = "forall(production_rule(_,_,_,_,S,_),S=[_|_])"
        links = ("forall(knowledge_item(_,_,fact(I),_),"
                 "memberchk(I,[\"SYN-013\",\"SYN-014\"]))")
        mutations = [
            ('[a1], "Học', '[], "Học', rules),
            ('fact("SYN-013")', 'fact("SYN-999")', links),
        ]
        for original, broken, check in mutations:
            with self.subTest(original=original), tempfile.TemporaryDirectory() as folder:
                fixture = Path(folder) / KB.name
                code = KB.read_text(encoding="utf-8")
                self.assertIn(original, code)
                fixture.write_text(code.replace(original, broken), encoding="utf-8")
                query(check)
                result = subprocess.run(["swipl", "-q", "-s", str(fixture),
                                         "-g", check, "-t", "halt"], capture_output=True)
                self.assertEqual(result.stderr, b"")
                self.assertEqual(result.returncode, 1)

    def test_rules(self):
        query("""
        findall(I,production_rule(I,_,_,_,_,_),Ids),msort(Ids,[r01,r02,r03,r04,r05,r06,r07]),
        production_rule(r01,[purpose(office)],[min_ram_gb(8),min_ssd_gb(256)],[k005],[a1],_),
        production_rule(r02,[purpose(programming)],[min_ram_gb(16),min_ssd_gb(512)],[k006,k007],[a2],_),
        production_rule(r03,[purpose(gaming)],[min_ram_gb(16),min_ssd_gb(512),
            required_gpu_type("dedicated")],[k007,k008,k009],[a3],_),
        production_rule(r04,[purpose(design)],[min_ram_gb(16),min_ssd_gb(512),
            min_srgb_pct(95)],[k007,k010,k011],[a4],_),
        production_rule(r05,[le(price_vnd,budget)],[budget_ok],[k002],[br1],_),
        production_rule(r07,[le(weight_kg,max_weight_kg)],[weight_ok],[],[d16],_),
        production_rule(r06,[profile_selected,budget_ok,weight_ok,ge(ram_gb,min_ram_gb),
            ge(ssd_gb,min_ssd_gb),when_required(eq(gpu_type,required_gpu_type)),
            when_required(ge(srgb_pct,min_srgb_pct))],[eligible],
            [k001,k002,k005,k006,k007,k008,k009,k010,k011],[br1,a1,a2,a3,a4,d16],_),
        forall(production_rule(I,A,C,K,S,D),
            (ground([I,A,C,K,S,D]),string(D),D\\=="",(I==r07 -> K=[] ; K=[_|_]),S=[_|_],
             forall(member(Key,K),knowledge_item(Key,crisp,_,_)),
             forall(member(Source,S),memberchk(Source,[a1,a2,a3,a4,br1,d16]))))
        """)

    def test_trace_and_sources(self):
        expected = """
        [crisp-single_purpose-[br1],crisp-rule(r05)-[br1],
         factual-fact("SYN-013")-[br2,a5],factual-fact("SYN-014")-[br2,a5],
         crisp-rule(r01)-[a1,sw1],crisp-rule(r02)-[a2,sw2],
         crisp-rules([r02,r03,r04])-[a2,a3,a4],crisp-rule(r03)-[a3,sw3],
         crisp-rule(r03)-[a3],crisp-rule(r04)-[a4,sw4],crisp-rule(r04)-[a4],
         heuristic_fuzzy-variable(weight)-[a6,vk4],
         heuristic_fuzzy-variable(battery)-[a6,vk4],
         heuristic_fuzzy-variable(performance)-[a6,vk4],
         crisp-output_limit(3,eligible_with_valid_score)-[br1,vk4]]
        """
        keys = ",".join(f"k{i:03}" for i in range(1, 16))
        query(f"""
        findall(K,knowledge_item(K,_,_,_),[{keys}]),
        findall(T-R-S,knowledge_item(_,T,R,S),{expected}),
        load_facts(F),
        forall(knowledge_item(_,_,fact(Id),_),laptop_fact(F,Id,_)),
        forall(knowledge_item(_,_,variable(V),_),fuzzy_variable(V,input,_,_,_,_)),
        forall((knowledge_item(K,_,Ref,_),(Ref=rule(R);Ref=rules(Rs),member(R,Rs))),
               (production_rule(R,_,_,Ks,_,_),memberchk(K,Ks)))
        """)

    def test_fuzzy(self):
        query("""
        findall(V,fuzzy_variable(V,_,_,_,_,_),[performance,weight,battery,suitability]),
        fuzzy_variable(performance,input,performance,range(0,100),points,[weak,medium,strong]),
        fuzzy_variable(weight,input,weight_kg,range(0.9,3),kg,[light,medium,heavy]),
        fuzzy_variable(battery,input,battery_hours,range(2,16),hours,[poor,average,good]),
        fuzzy_variable(suitability,output,none,range(0,100),points,[low,medium,high]),
        input_binding(workload,performance,context),
        forall(fuzzy_variable(_,input,Key,_,_,_),(slot_group(_,Keys),memberchk(Key,Keys)))
        """)


if __name__ == "__main__":
    unittest.main()
