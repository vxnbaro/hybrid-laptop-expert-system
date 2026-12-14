"""Independent piecewise oracle, tolerance 0.1 points before running."""
import csv
from itertools import product
from pathlib import Path
import unittest

import numpy as np

from src.fuzzy_suitability import INPUTS, RULES, curves, evaluate, rules

AXES = ((0, 30, 45, 60, 70, 80, 100), (.9, 1.2, 1.5, 1.8, 2.1, 2.4, 3),
        (2, 4, 6, 8, 10, 12, 16), (0, 20, 35, 50, 65, 80, 100))
EXPECTED = {"light": "LMMLLMLLLMHHMMHLLMMHHMMHLMM",
            "medium": "LLMLLMLLLMMHMMMLLMMHHMHHMMH",
            "heavy": "LLLLLLLLLMMMLMMLLMHHHMHHMMH"}


def degrees(x, axis):
    a, b, c = axis[1::2]
    left = np.clip((b-x)/(b-a), 0, 1)
    right = np.clip((x-b)/(c-b), 0, 1)
    linear = (left, 1-left-right, right)
    if axis == AXES[-1]:
        return linear
    # Independent construction: double each old input ramp, saturate at one.
    return tuple(np.minimum(1, 2*term) for term in linear)


def oracle(values, load, samples=10001):
    mu = [degrees(x, axis) for x, axis in zip(values, AXES)]
    y = np.linspace(0, 100, samples)
    shapes = dict(zip("LMH", degrees(y, AXES[-1])))
    union = np.zeros_like(y)
    fired = {}
    for index, (i, j, k) in enumerate(product(range(3), repeat=3)):
        alpha = min(mu[0][i], mu[1][j], mu[2][k])
        if alpha > 1e-12:
            term = EXPECTED[load][index]
            fired[f"{load}-{i}{j}{k}"] = (alpha, term)
            union = np.maximum(union, np.minimum(alpha, shapes[term]))
    union[[0, -1]] *= .5
    return (union*y).sum()/union.sum(), fired


class FuzzyTests(unittest.TestCase):
    def check_point(self, values, load):
        result = evaluate(dict(zip(INPUTS, values)), load)
        score, fired = oracle(values, load)
        self.assertTrue(0 <= result["score"] <= 100)
        self.assertAlmostEqual(result["score"], score, delta=.1)
        self.assertTrue(result["active"])
        self.assertEqual({r["id"] for r in result["active"]}, set(fired))
        for r in result["active"]:
            strength, term = fired[r["id"]]
            self.assertGreater(r["strength"], 0)
            self.assertAlmostEqual(strength, r["strength"])
            self.assertEqual(term, r["consequent"][0].upper())

    def test_grid_and_rules(self):
        self.assertEqual(len(RULES), 81)
        self.assertEqual(len(set(RULES.values())), 81)
        for name, axis in zip((*INPUTS, "suitability"), AXES):
            x = np.array(axis)
            actual = np.array(list(curves(name, x).values()))
            self.assertTrue(((actual >= 0) & (actual <= 1)).all())
            np.testing.assert_allclose(actual, degrees(x, axis), atol=1e-12)
        for load in EXPECTED:
            for values in product(*AXES[:3]):
                self.check_point(values, load)

    def test_catalog(self):
        with (Path(__file__).resolve().parents[1]/"data/laptops.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 24)
        for row, load in product(rows, EXPECTED):
            self.check_point(tuple(float(row[k]) for k in INPUTS), load)

    def test_manual_and_convergence(self):
        result = evaluate(dict(zip(INPUTS, (45, 1.2, 8))), "light")
        self.assertEqual(result["cuts"], dict(low=0, medium=1, high=1))
        self.assertAlmostEqual(result["score"], 67.17391304347826)
        for n in (1001, 10001):
            self.assertAlmostEqual(oracle((45, 1.2, 8), "light", n)[0], result["score"], delta=.001)

    def test_directions(self):
        for load in EXPECTED:
            for point in product(*(a[1::2] for a in AXES[:3])):
                base = evaluate(dict(zip(INPUTS, point)), load)["score"]
                for key, best in zip(INPUTS, (80, 1.2, 12)):
                    fact = dict(zip(INPUTS, point))
                    fact[key] = best
                    self.assertGreaterEqual(evaluate(fact, load)["score"] + 1e-9, base)

    def test_dominance(self):
        path = Path(__file__).resolve().parents[1]/"data/laptops.csv"
        with path.open(encoding="utf-8-sig") as stream:
            catalog = {r["laptop_id"]: tuple(float(r[k]) for k in INPUTS)
                       for r in csv.DictReader(stream)}
        pairs = [(i, j) for i, a in catalog.items() for j, b in catalog.items()
                 if a != b and a[0] >= b[0] and a[1] <= b[1] and a[2] >= b[2]]
        self.assertEqual(len(pairs), 83)
        for load in EXPECTED:
            scores = {k: evaluate(dict(zip(INPUTS, v)), load)["score"]
                      for k, v in catalog.items()}
            for i, j in pairs:
                self.assertGreaterEqual(scores[i], scores[j], (load, i, j))

    def test_adjacent_steps(self):
        for load in EXPECTED:
            grid = {p: evaluate(dict(zip(INPUTS, p)), load)["score"]
                    for p in product(*AXES[:3])}
            for i, axis in enumerate(AXES[:3]):
                order = axis[::-1] if i == 1 else axis
                for x, y in zip(order, order[1:]):
                    for p, score in grid.items():
                        if p[i] == x:
                            better = p[:i] + (y,) + p[i+1:]
                            self.assertGreaterEqual(grid[better] + 1e-9, score, (load, p, better))
        for p in ((37.5, 1.35, 7), (52.5, 1.95, 9), (65, 2.25, 11), (75, 1.65, 5)):
            for load in EXPECTED:
                self.check_point(p, load)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            list(rules({"light": ()}))
        fact = dict(zip(INPUTS, (45, 1.2, 8)))
        self.assertIsNone(evaluate(fact, "unknown")["score"])
        for key, axis in zip(INPUTS, AXES):
            for value in (True, "2", None, np.nan, np.inf, -np.inf, axis[0]-.01, axis[-1]+.01):
                self.assertEqual(evaluate({**fact, key: value}, "light"),
                                 {"score": None, "error": "invalid_"+key})
