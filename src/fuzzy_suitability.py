"""P05: Mamdani inference for one configuration, independent of eligibility."""
from itertools import product
from math import isfinite

import numpy as np
import skfuzzy as fuzz

# Domain, three knots, linguistic labels (P03).
SETS = {
    "performance": ((0, 100), (30, 60, 80), ("weak", "medium", "strong")),
    "weight_kg": ((0.9, 3), (1.2, 1.8, 2.4), ("light", "medium", "heavy")),
    "battery_hours": ((2, 16), (4, 8, 12), ("poor", "average", "good")),
    "suitability": ((0, 100), (20, 50, 80), ("low", "medium", "high")),
}
INPUTS = ("performance", "weight_kg", "battery_hours")
OUTPUTS = SETS["suitability"][2]
# K012–014, A6, D18/D22. Performance slices, weight rows, battery columns.
TABLE = {
    "light":  (("LMM", "LLM", "LLL"), ("MHH", "MMH", "LLM"), ("MHH", "MMH", "LMM")),
    "medium": (("LLM", "LLM", "LLL"), ("MMH", "MMM", "LLM"), ("MHH", "MHH", "MMH")),
    "heavy":  (("LLL", "LLL", "LLL"), ("MMM", "LMM", "LLM"), ("HHH", "MHH", "MMH")),
}


def rules(table):
    if set(table) != {"light", "medium", "heavy"}:
        raise ValueError("invalid workloads")
    for load, slices in table.items():
        if (len(slices) != 3 or any(len(rows) != 3 for rows in slices)
                or any(len(row) != 3 for rows in slices for row in rows)):
            raise ValueError("incomplete rule table")
        for i, j, k in product(range(3), repeat=3):
            labels = tuple(SETS[x][2][n] for x, n in zip(INPUTS, (i, j, k)))
            yield (load, *labels), (f"{load}-{i}{j}{k}", OUTPUTS["LMH".index(slices[i][j][k])])


RULES = dict(rules(TABLE))


def curves(field, x):
    (lo, hi), (a, b, c), labels = SETS[field]
    if field in INPUTS:
        # Adjacent cores meet. At least one input term always has degree 1,
        # so agreement between adjacent rules cannot weaken a lone consequent.
        left, right = (a+b)/2, (b+c)/2
        return dict(zip(labels, (fuzz.trapmf(x, [lo, lo, left, b]),
                                 fuzz.trapmf(x, [a, left, right, c]),
                                 fuzz.trapmf(x, [b, right, hi, hi]))))
    return dict(zip(labels, (fuzz.trapmf(x, [lo, lo, a, b]),
                             fuzz.trimf(x, [a, b, c]),
                             fuzz.trapmf(x, [b, c, hi, hi]))))


GRID = np.linspace(0, 100, 1001)
OUTPUT = curves("suitability", GRID)


def valid_number(value, lo, hi):
    return type(value) in (int, float) and lo <= value <= hi and isfinite(value)


def evaluate(fact, workload):
    if not isinstance(workload, str) or workload not in TABLE:
        return {"score": None, "error": "invalid_workload"}
    memberships = {}
    for field in INPUTS:
        value = fact.get(field) if isinstance(fact, dict) else None
        if not valid_number(value, *SETS[field][0]):
            return {"score": None, "error": "invalid_" + field}
        degrees = curves(field, np.array([value], dtype=float))
        memberships[field] = {key: float(v[0]) for key, v in degrees.items()}

    active = []
    cuts = dict.fromkeys(OUTPUTS, 0.0)
    for labels in product(*(memberships[x] for x in INPUTS)):
        rule = RULES.get((workload, *labels))
        if not rule or rule[1] not in cuts:
            return {"score": None, "error": "invalid_rule_base"}
        strength = min(memberships[x][label] for x, label in zip(INPUTS, labels))
        if strength > 0:
            rid, term = rule
            cuts[term] = max(cuts[term], strength)
            active.append(dict(id=rid, antecedents=dict(zip(INPUTS, labels)),
                               strength=strength, consequent=term))
    aggregate = np.maximum.reduce([np.minimum(cuts[t], OUTPUT[t]) for t in OUTPUTS])
    if not aggregate.any():
        return {"score": None, "error": "no_activation"}
    score = float(fuzz.defuzz(GRID, aggregate, "centroid"))
    # Equal shoulder cuts give exact reflection symmetry about the middle knot.
    # Avoid breaking real ties through floating point quadrature noise.
    if cuts["low"] == cuts["high"]:
        score = 50.0
    if not valid_number(score, 0, 100):
        return {"score": None, "error": "invalid_centroid"}
    return dict(score=score, workload=workload, memberships=memberships, active=active,
                cuts=cuts, centroid=dict(start=0, end=100, samples=len(GRID)))
