"""P04 JSON transport and P05 ranking. P04 owns all hard constraints."""
import json
from operator import eq, ge, le
from pathlib import Path
import subprocess

from .validate_dataset import CHOICES, FIELDS, INVENTORY, PROFILES, RANGES
from .fuzzy_suitability import TABLE, evaluate, valid_number

ENGINE = Path(__file__).resolve().with_name("inference_engine.pl")
COMMAND = ["swipl", "-q", "-s", str(ENGINE), "-g", "infer_json", "-t", "halt"]


SOFT = {"performance", "battery_hours"}
# P03/P04 wire vocabulary. Check reported comparisons against the snapshot values.
PURPOSES = {
    "van_phong": ("office", "r01", ["k005"], ["a1"]),
    "lap_trinh_ai": ("programming", "r02", ["k006", "k007"], ["a2"]),
    "gaming": ("gaming", "r03", ["k007", "k008", "k009"], ["a3"]),
    "do_hoa": ("design", "r04", ["k007", "k010", "k011"], ["a4"]),
}
LOCAL = {
    "r05": ("budget_ok", ["k002"], ["br1"]),
    "r07": ("weight_ok", [], ["d16"]),
    "r06": ("eligible", ["k001", "k002", "k005", "k006", "k007", "k008",
                         "k009", "k010", "k011"], ["br1", "a1", "a2", "a3", "a4", "d16"]),
}
COMPARISONS = {
    "price_vnd": ("r05", "le", "budget"),
    "weight_kg": ("r07", "le", "max_weight_kg"),
    "ram_gb": ("r06", "ge", "min_ram_gb"),
    "ssd_gb": ("r06", "ge", "min_ssd_gb"),
    "gpu_type": ("r06", "eq", "required_gpu_type"),
    "srgb_pct": ("r06", "ge", "min_srgb_pct"),
}
OPERATORS = {"le": le, "ge": ge, "eq": eq}


def normalized(value, scale, low, high, step):
    if not valid_number(value, low - 1e-12, high + 1e-12):
        return None
    units = round(value * scale)
    if units % step or abs(value - units / scale) > 4 * 2**-52 * max(1, abs(value)):
        return None
    return units


def valid_context(ctx, request):
    if not isinstance(ctx, dict) or set(ctx) != {
            "purpose", "profile", "workload", "budget", "max_weight_kg"}:
        return False
    purpose, load = ctx["purpose"], ctx["workload"]
    if (not isinstance(purpose, str) or purpose not in PURPOSES
            or ctx["profile"] != PURPOSES[purpose][0]
            or not isinstance(load, str) or load not in TABLE
            or type(ctx["budget"]) is not int or not 10_000_000 <= ctx["budget"] <= 50_000_000
            or ctx["budget"] % 500_000):
        return False
    kg = normalized(ctx["max_weight_kg"], 100, 1, 2.8, 5)
    if kg is None or kg / 100 != ctx["max_weight_kg"]:
        return False
    if request is None:
        return True
    return (isinstance(request, dict) and request.get("purpose") == purpose
            and request.get("workload") == load
            and normalized(request.get("budget"), 1_000_000, 10, 50, 500_000) == ctx["budget"]
            and normalized(request.get("max_weight"), 100, 1, 2.8, 5) == kg)


def valid_fact(fact):
    if not isinstance(fact, dict) or not FIELDS - SOFT <= fact.keys() <= FIELDS:
        return False
    if not isinstance(fact["laptop_id"], str) or fact["laptop_id"] not in INVENTORY:
        return False
    model = fact["model"]
    if not isinstance(model, str) or not model or model.strip() != model or not model.isprintable():
        return False
    for name, options in CHOICES.items():
        kind = int if name in ("ram_gb", "ssd_gb") else str
        if type(fact[name]) is not kind or str(fact[name]) not in options:
            return False
    for name in RANGES.keys() - SOFT:
        kind, lo, hi = RANGES[name]
        if kind is int and type(fact[name]) is not int:
            return False
        if not valid_number(fact[name], lo, hi):
            return False
    return ((fact["cpu"], fact["gpu"]) in PROFILES
            and fact["gpu"].startswith("SimD") == (fact["gpu_type"] == "dedicated"))


def matches(value, expected):
    """Match JSON evidence without accepting True for 1 or 1 for True."""
    if isinstance(expected, dict):
        return (isinstance(value, dict) and value.keys() == expected.keys()
                and all(matches(value[k], v) for k, v in expected.items()))
    if isinstance(expected, list):
        return (isinstance(value, list) and len(value) == len(expected)
                and all(matches(a, b) for a, b in zip(value, expected)))
    return type(value) is type(expected) and value == expected


def valid_profile(ctx, req, trace):
    profile, rule, knowledge, sources = PURPOSES[ctx["purpose"]]
    if not isinstance(req, dict):
        return False
    fields = {"min_ram_gb", "min_ssd_gb"}
    for key in ("ram_gb", "ssd_gb"):
        value = req.get("min_" + key)
        if type(value) is not int or str(value) not in CHOICES[key]:
            return False
    if profile == "gaming":
        fields.add("required_gpu_type")
        if req.get("required_gpu_type") != "dedicated":
            return False
    if profile == "design":
        fields.add("min_srgb_pct")
        value = req.get("min_srgb_pct")
        if type(value) is not int or not 50 <= value <= 100:
            return False
    expected = dict(rule=rule, scope="session", conflict=[rule], knowledge=knowledge,
                    sources=sources, added=dict(req, profile_selected=True),
                    evidence=[dict(field="purpose", actual=profile, expected=profile,
                                   op="eq", status="pass")])
    return req.keys() == fields and matches(trace, [expected])


def valid_row(row, status, values):
    if (not isinstance(row, dict) or set(row) != {"status", "fact", "trace", "reasons"}
            or row["status"] != status or not valid_fact(row["fact"])
            or not isinstance(row["trace"], list) or not isinstance(row["reasons"], list)):
        return False
    fact = row["fact"]
    evidence = {rule: [] for rule in LOCAL}
    evidence["r06"] = [dict(field=k, status="pass")
                       for k in ("profile_selected", "budget_ok", "weight_ok")]
    failures = {}
    for field, (rule, op, key) in COMPARISONS.items():
        if key not in values:
            evidence[rule].append(dict(field=field, requirement=key, status="skipped"))
            continue
        item = dict(field=field, actual=fact[field], expected=values[key], op=op)
        if OPERATORS[op](item["actual"], item["expected"]):
            evidence[rule].append(dict(item, status="pass"))
        else:
            failures[field] = dict(item, status="failed", rule=rule, sources=LOCAL[rule][2])

    # Every failed comparison must be explained, including on rows with no firings.
    if bool(failures) != (status == "rejected") or len(row["reasons"]) != len(failures):
        return False
    failed = set()
    for reason in row["reasons"]:
        if not isinstance(reason, dict) or not isinstance(reason.get("field"), str):
            return False
        field = reason["field"]
        if field in failed or not matches(reason, failures.get(field)):
            return False
        failed.add(field)
    pending = [r for r, field in (("r05", "price_vnd"), ("r07", "weight_kg"))
               if field not in failures]
    events = []
    for rule in pending + (["r06"] if status == "eligible" else []):
        flag, knowledge, sources = LOCAL[rule]
        conflict = pending[pending.index(rule):] if rule in pending else [rule]
        events.append(dict(scope=fact["laptop_id"], rule=rule, conflict=conflict,
                           added={flag: True}, evidence=evidence[rule],
                           knowledge=knowledge, sources=sources))
    return matches(row["trace"], events)


def valid_session(data, request=None):
    if (not isinstance(data, dict) or set(data) != {
            "stop", "context", "requirements", "trace", "eligible", "rejected"}
            or data["stop"] != "fixed_point" or not valid_context(data["context"], request)
            or not valid_profile(data["context"], data["requirements"], data["trace"])):
        return False
    values = {**data["context"], **data["requirements"]}
    seen = set()
    for status in ("eligible", "rejected"):
        if not isinstance(data[status], list):
            return False
        for row in data[status]:
            if not valid_row(row, status, values):
                return False
            key = row["fact"]["laptop_id"]
            if key in seen:
                return False
            seen.add(key)
    return seen == INVENTORY


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def invalid_constant(value):
    raise ValueError(value)


def rank(scored):
    return sorted(scored, key=lambda row: (-row["score"], row["laptop_id"]))


def integrate(data, request=None):
    if not valid_session(data, request):
        return {"status": "error", "error": "invalid_schema"}
    scored, unscored = [], []
    for row in data["eligible"]:
        fact = row["fact"]
        performance = fact.get("performance")
        if type(performance) in (int, float) and performance == PROFILES[fact["cpu"], fact["gpu"]]:
            result = evaluate(fact, data["context"]["workload"])
        else:
            result = {"score": None, "error": "invalid_performance"}
        entry = dict(laptop_id=fact["laptop_id"], **result)
        if valid_number(result["score"], 0, 100):
            scored.append(entry)
        else:
            unscored.append(entry)
    ordered = rank(scored)
    if not data["eligible"]:
        status = "no_eligible"
    elif not ordered:
        status = "no_valid_score"
    else:
        status = "partial" if unscored else "ok"
    return {**data, "status": status, "scored": ordered, "unscored": unscored,
            "recommendations": ordered[:3]}


def finite_float(value):
    number = float(value)
    if not -float("inf") < number < float("inf"):
        raise ValueError(value)
    return number


def recommend(purpose, budget, max_weight, workload):
    try:
        request = dict(purpose=purpose, budget=budget, max_weight=max_weight, workload=workload)
        payload = json.dumps(request, allow_nan=False)
    except (TypeError, ValueError, RecursionError):
        return {"status": "error", "error": "invalid_input"}
    try:
        proc = subprocess.run(COMMAND, cwd=ENGINE.parent, input=payload, timeout=45,
                              capture_output=True, encoding="utf-8")
    except subprocess.TimeoutExpired:
        return {"status": "error", "error": "timeout"}
    except OSError as exc:
        return {"status": "error", "error": type(exc).__name__}
    except UnicodeError:
        return {"status": "error", "error": "invalid_encoding"}
    if proc.returncode:
        return {"status": "error", "error": "p04_failure", "code": proc.returncode,
                "detail": proc.stdout or proc.stderr}
    try:
        data = json.loads(proc.stdout, object_pairs_hook=unique_object,
                          parse_float=finite_float, parse_constant=invalid_constant)
    except (ValueError, RecursionError):
        return {"status": "error", "error": "invalid_json"}
    return integrate(data, request)
