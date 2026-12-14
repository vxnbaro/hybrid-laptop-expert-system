import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


def _build_fuzzy_system():
    # 1. Định nghĩa miền giá trị cho biến đầu vào và đầu ra
    budget = ctrl.Antecedent(np.arange(10, 50.5, 0.5), "budget")
    portability = ctrl.Antecedent(np.arange(1.0, 2.85, 0.05), "portability")
    workload = ctrl.Antecedent(np.arange(1, 10.5, 0.5), "workload")
    spec_tier = ctrl.Consequent(np.arange(0, 101, 1), "spec_tier")

    # 2. Hàm thuộc mờ đầu vào
    budget["thap"] = fuzz.trapmf(budget.universe, [10, 10, 14, 18])
    budget["tam_trung"] = fuzz.trimf(budget.universe, [15, 21, 27])
    budget["cao"] = fuzz.trimf(budget.universe, [24, 31, 38])
    budget["cao_cap"] = fuzz.trapmf(budget.universe, [35, 40, 50, 50])

    portability["mong_nhe"] = fuzz.trapmf(portability.universe, [1.0, 1.0, 1.3, 1.55])
    portability["can_bang"] = fuzz.trimf(portability.universe, [1.4, 1.75, 2.1])
    portability["nang"] = fuzz.trapmf(portability.universe, [1.95, 2.2, 2.8, 2.8])

    workload["co_ban"] = fuzz.trapmf(workload.universe, [1, 1, 3, 4.5])
    workload["trung_binh"] = fuzz.trimf(workload.universe, [3.5, 5.5, 7.5])
    workload["nang"] = fuzz.trapmf(workload.universe, [6.5, 8, 10, 10])

    # 3. Hàm thuộc mờ đầu ra (Phân khúc cấu hình)
    spec_tier["pho_thong"] = fuzz.trapmf(spec_tier.universe, [0, 0, 20, 35])
    spec_tier["tam_trung"] = fuzz.trimf(spec_tier.universe, [25, 45, 65])
    spec_tier["hieu_nang_cao"] = fuzz.trimf(spec_tier.universe, [55, 72, 88])
    spec_tier["chuyen_nghiep"] = fuzz.trapmf(spec_tier.universe, [80, 90, 100, 100])

    # 4. Tập luật mờ phủ kín toàn bộ không gian đầu vào
    rules = [
        ctrl.Rule(workload["co_ban"] & budget["thap"], spec_tier["pho_thong"]),
        ctrl.Rule(workload["co_ban"] & (budget["tam_trung"] | budget["cao"] | budget["cao_cap"]), spec_tier["tam_trung"]),
        ctrl.Rule(workload["trung_binh"] & budget["thap"], spec_tier["pho_thong"]),
        ctrl.Rule(workload["trung_binh"] & budget["tam_trung"], spec_tier["tam_trung"]),
        ctrl.Rule(workload["trung_binh"] & (budget["cao"] | budget["cao_cap"]), spec_tier["hieu_nang_cao"]),
        ctrl.Rule(workload["nang"] & (budget["thap"] | budget["tam_trung"]), spec_tier["hieu_nang_cao"]),
        ctrl.Rule(workload["nang"] & (budget["cao"] | budget["cao_cap"]), spec_tier["chuyen_nghiep"]),
        ctrl.Rule(portability["mong_nhe"] & budget["cao_cap"], spec_tier["chuyen_nghiep"]),
        ctrl.Rule(portability["nang"] & workload["nang"], spec_tier["chuyen_nghiep"]),
    ]

    return ctrl.ControlSystem(rules), spec_tier


_SYSTEM, _SPEC_TIER = _build_fuzzy_system()


def evaluate_fuzzy(budget: float, portability: float, workload: float) -> dict:
    sim = ctrl.ControlSystemSimulation(_SYSTEM)
    sim.input["budget"] = float(np.clip(budget, 10.0, 50.0))
    sim.input["portability"] = float(np.clip(portability, 1.0, 2.8))
    sim.input["workload"] = float(np.clip(workload, 1.0, 10.0))
    sim.compute()

    score = round(float(sim.output["spec_tier"]), 2)
    memberships = {
        label: round(float(fuzz.interp_membership(_SPEC_TIER.universe, _SPEC_TIER[label].mf, score)), 2)
        for label in _SPEC_TIER.terms
    }
    best_tier = max(memberships, key=memberships.get)

    return {
        "score": score,
        "tier": best_tier,
        "memberships": memberships,
    }


if __name__ == "__main__":
    print(evaluate_fuzzy(budget=25.0, portability=1.5, workload=8.0))
    