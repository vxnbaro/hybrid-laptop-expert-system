"""P06. Compare the rendered Streamlit tree with live P05 responses."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from src.recommendation import ENGINE, integrate, recommend

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PURPOSE = {"van_phong": "Văn phòng / Học tập",
           "lap_trinh_ai": "Lập trình / Trí tuệ nhân tạo (AI)",
           "do_hoa": "Thiết kế đồ họa / Dựng phim", "gaming": "Chơi game (Gaming)"}
LOAD = {"light": "Nhẹ", "medium": "Vừa", "heavy": "Nặng"}
DEFAULT = ("lap_trinh_ai", 26, 1.6, "heavy")


def open_app():
    return AppTest.from_file(APP, default_timeout=60).run()


def change(app, purpose, budget, kg, load):
    app.selectbox[0].select(PURPOSE[purpose])
    app.selectbox[1].select(LOAD[load])
    app.slider[0].set_value(float(budget))
    app.slider[1].set_value(float(kg))
    return app.run()


def text(block):
    return "\n".join(m.value for m in block.markdown)


def shown(field, number):
    if field == "price_vnd":
        return f"{number:,} VNĐ".replace(",", ".")
    if field == "weight_kg":
        return f"{number:.2f} kg"
    if field in ("ram_gb", "ssd_gb"):
        return f"{number} GB"
    if field == "srgb_pct":
        return f"{number}%"
    return {"dedicated": "rời", "integrated": "tích hợp"}.get(number, str(number))


class ApplicationTests(unittest.TestCase):
    def check_evidence(self, line, item):
        if item["status"] == "skipped":
            self.assertIn("Bỏ qua", line)
            self.assertNotIn("Không đạt", line)
            return
        if "actual" in item:
            op = {"eq": "=", "le": "≤", "ge": "≥"}[item["op"]]
            actual, target = (shown(item["field"], item[k]) for k in ("actual", "expected"))
            self.assertIn(f"{actual} · yêu cầu {op} {target}", line)
        self.assertTrue(line.endswith("Không đạt" if item["status"] == "failed" else "Đạt"))

    def check_trace(self, block, trace):
        lines = [m.value for m in block.markdown]
        start = 1 if trace[0]["scope"] == "session" else 0
        for index, event in enumerate(trace):
            title, evidence, conclusion = lines[start+3*index:start+3*index+3]
            self.assertEqual(title, f"**{event['rule']}** · {event['scope']} · Tập xung đột: "
                             + ", ".join(event["conflict"]))
            self.assertIn("Kết luận", conclusion)
            self.assertIn("Nguồn: " + ", ".join(event["sources"]), block.caption[index].value)
            for line, item in zip(evidence.splitlines(), event["evidence"], strict=True):
                self.check_evidence(line, item)

    def check_live(self, app, args, expected):
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        result = recommend(*args)
        top = result["recommendations"]
        ids = [r["laptop_id"] for r in top]
        if expected is not None:
            self.assertEqual(ids, [f"SYN-{i:03d}" for i in expected])
        self.assertEqual([m.value for m in app.metric], [f"{r['score']:.2f}/100" for r in top])
        self.assertEqual([m.value.split("  ·  ")[1][:-1] for m in app.markdown
                          if m.value.startswith(":blue-badge[Hạng")], ids)
        eligible = {r["fact"]["laptop_id"]: r for r in result["eligible"]}
        self.assertIn(f"**24 máy** · {len(eligible)} đủ điều kiện · {len(result['rejected'])} bị loại"
                      f" · {len(eligible)} có điểm · 0 chưa có điểm", text(app))
        self.assertNotIn("fuzzy_tier", text(app))
        self.check_trace(app.expander[0], result["trace"])
        for index, item in enumerate(top, 1):
            key = item["laptop_id"]
            block = app.expander[index]
            self.assertIn(key, block.label)
            self.assertEqual(app.subheader[index-1].value, eligible[key]["fact"]["model"])
            self.check_trace(block, eligible[key]["trace"])
            content = text(block)
            for group in [*item["memberships"].values(), item["cuts"]]:
                self.assertIn(" · ".join(f"{k} {v:.4f}" for k, v in group.items()), content)
            self.assertIn(f"{item['score']:.6f}/100", content)
            self.assertEqual(content.count("· MIN "), len(item["active"]))
            for rule in item["active"]:
                self.assertIn(f"`{rule['id']}` · " + " ∧ ".join(rule["antecedents"].values())
                              + f" → **{rule['consequent']}** · MIN {rule['strength']:.4f}", content)
        outside = [r["laptop_id"] for r in result["scored"][len(ids):]]
        if outside:
            self.assertEqual([m.value[:7] for m in app.expander[len(ids)+1].markdown], outside)
        rejected = []
        if result["rejected"]:
            lines = app.expander[-1].markdown
            self.assertEqual(len(lines), 2*len(result["rejected"]))
            for i, row in enumerate(result["rejected"]):
                key = row["fact"]["laptop_id"]
                self.assertIn(key, lines[2*i].value)
                rejected.append(key)
                for line, reason in zip(lines[2*i+1].value.splitlines(), row["reasons"], strict=True):
                    self.assertIn(reason["rule"], line)
                    self.check_evidence(line, reason)
        self.assertCountEqual(ids + outside + rejected, [f"SYN-{i:03d}" for i in range(1, 25)])
        if not eligible:
            self.assertIn("Không có máy đủ điều kiện", app.info[0].value)
            self.assertFalse(app.subheader)

    def test_default_and_contract(self):
        app = open_app()
        self.assertEqual([(s.label, s.options, s.value) for s in app.selectbox], [
            ("Mục đích chính", list(PURPOSE.values()), PURPOSE[DEFAULT[0]]),
            ("Cường độ tác vụ", list(LOAD.values()), "Nặng")])
        self.assertEqual([(s.label, s.min, s.max, s.value, s.step) for s in app.slider], [
            ("Ngân sách tối đa (triệu VNĐ)", 10, 50, 26, .5),
            ("Trọng lượng tối đa (kg)", 1, 2.8, 1.6, .05)])
        self.assertIn("SYNTHETIC", " ".join(x.value for x in app.caption))
        self.assertTrue(any("hòa điểm" in x.value for x in app.caption))
        self.check_live(app, DEFAULT, [11, 12, 21])

    def test_workloads(self):
        app = open_app()
        for budget, kg, load, ids in [(26, 1.6, "light", [10, 12, 19]),
                                       (20, 1.85, "light", [10, 19, 9]),
                                       (20, 1.85, "medium", [10, 9, 8]),
                                       (20, 1.85, "heavy", [11, 16, 7])]:
            args = ("lap_trinh_ai", budget, kg, load)
            self.check_live(change(app, *args), args, ids)

    def test_profiles_boundaries_and_sessions(self):
        app, other = open_app(), open_app()
        for purpose, budget, kg, ids in [
                ("gaming", 17, 2.15, [14]), ("gaming", 17, 2.1, []),
                ("van_phong", 10.5, 1.45, [3]), ("do_hoa", 15.5, 1.2, [8]),
                ("do_hoa", 15.5, 1.15, []), ("van_phong", 10, 1, []),
                ("van_phong", 50, 2.8, None)]:
            args = (purpose, budget, kg, "heavy")
            self.check_live(change(app, *args), args, ids)
            if ids == [14]:
                self.assertIn("**r03**", text(app.expander[0]))
                self.assertIn("RAM · 8 GB · yêu cầu ≥ 16 GB · Không đạt",
                              text(app.expander[-1]).split("**SYN-013")[1].split("**SYN-")[0])
                self.assertIn("sRGB · Bỏ qua", text(app.expander[1]))
            if ids == [8]:
                self.assertIn("yêu cầu ≥ 95%", text(app.expander[1]))
                self.assertIn("Loại GPU · Bỏ qua", text(app.expander[1]))
        self.check_live(other.run(), DEFAULT, [11, 12, 21])
        self.assertEqual(app.slider[0].value, 50)

    def test_unscored_and_errors(self):
        result = recommend(*DEFAULT)
        snapshot = {k: copy.deepcopy(result[k]) for k in
                    ("context", "requirements", "stop", "trace", "eligible", "rejected")}
        app = open_app()
        with patch("src.recommendation.recommend") as call:
            for i in (1, len(snapshot["eligible"])):
                for row in snapshot["eligible"][:i]:
                    row["fact"].pop("performance", None)
                call.return_value = integrate(snapshot)
                app.run()
                self.assertFalse(app.exception)
                self.assertIn("hiệu năng", text(app))
                self.assertIn("một phần" if i == 1 else "không có điểm hợp lệ", app.warning[0].value)
                self.assertEqual(len(app.metric), 3 if i == 1 else 0)
            for error in ("invalid_schema", "timeout", "FileNotFoundError", "p04_failure", "invalid_json"):
                call.return_value = dict(status="error", error=error, detail="SECRET_PATH")
                app.run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.error), 1)
                self.assertNotIn("SECRET_PATH", app.error[0].value + text(app))
                self.assertFalse(app.expander)
                self.assertFalse(app.metric)
        self.check_live(app.run(), DEFAULT, [11, 12, 21])

    def test_weight_precision_in_explanations_and_cards(self):
        root = Path(APP).parent
        catalog = (root / "data/laptops.csv").read_text(encoding="utf-8")
        original = ",1.15,13,60"
        self.assertEqual(catalog.count(original), 1)
        with tempfile.NamedTemporaryFile(dir=root, suffix=".csv", delete=False) as stream:
            fixture = Path(stream.name)
        self.addCleanup(fixture.unlink)
        path = json.dumps(fixture.as_posix(), ensure_ascii=False)
        app = open_app()

        for weight, limit, accepted in (
                ("1.1500000000000001", "1.15", False),
                ("1.1499999999999997", "1.15", True),
                ("1.15", "1.60", True)):
            with self.subTest(weight=weight, limit=limit):
                fixture.write_text(catalog.replace(original, f",{weight},13,60"), encoding="utf-8")
                goal = ("set_stream(user_output,encoding(utf8)),"
                        f"knowledge_base:load_facts({path},F),"
                        f"inference_engine:context_for(lap_trinh_ai,18,{limit},light,C),"
                        "inference_engine:infer_snapshot(C,F,R),"
                        "inference_engine:json_write_dict(current_output,R,[width(0)])")
                # Redirect only the Prolog entry goal to load the isolated CSV fixture.
                command = ["swipl", "-q", "-s", str(ENGINE), "-g", goal, "-t", "halt"]
                with patch("src.recommendation.COMMAND", command):
                    change(app, "lap_trinh_ai", 18, float(limit), "light")
                self.assertFalse(app.exception)
                self.assertFalse(app.error)
                if accepted:
                    block = next(b for b in app.expander if b.label.startswith("Vì sao đề xuất SYN-010"))
                    explanation = text(block)
                else:
                    self.assertIn("Không có máy đủ điều kiện", app.info[0].value)
                    rejected = text(app.expander[-1])
                    explanation = rejected.split("**SYN-010", 1)[1].split("**SYN-", 1)[0]
                status = "Đạt" if accepted else "Không đạt"
                expected = f"Trọng lượng · {weight} kg · yêu cầu ≤ {limit} kg · {status}"
                weight_line = next(line for line in explanation.splitlines() if "Trọng lượng ·" in line)
                self.assertTrue(weight_line.endswith(expected), weight_line)
                if accepted:
                    self.assertIn(f"**18.000.000 VNĐ** · {weight} kg", [m.value for m in app.markdown])
