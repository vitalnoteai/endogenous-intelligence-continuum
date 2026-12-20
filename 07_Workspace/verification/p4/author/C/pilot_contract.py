"""Versioned admission rules shared by the service worker and independent verifier."""
import json
import re

LIMIT = 48
PROFILES = {"track": ("late min/train", "separation"), "machine": ("late min/part", "setup"),
            "tank": ("kWh/1000 m3", "initial")}


def require(test, text):
    if not test:
        raise ValueError(text)


def loads(raw):
    def obj(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "Duplicate JSON key.")
        return result
    def reject(value):
        raise ValueError("Non-finite JSON constant.")
    return json.loads(raw, object_pairs_hook=obj, parse_constant=reject)


def integer(v, lo=0, hi=1_000_000):
    require(type(v) is int and lo <= v <= hi, "Invalid integer quantity.")


def canonical(t, *, family=False):
    """Ignore arbitrary names and ordering. Keep coupled periods and operating limits explicit."""
    copy = dict(t)
    if "jobs" in t:
        jobs = [{k: v for k, v in job.items() if k != "id"} for job in t["jobs"]]
        if t["kind"] == "machine":
            # Batch labels can be permuted. Compare the unordered partition of the orders.
            groups = {}
            for j in jobs:
                groups.setdefault(j.pop("batch"), []).append(json.dumps(j, sort_keys=True))
            jobs = sorted(sorted(group) for group in groups.values())
        else:
            jobs = sorted(json.dumps(j, sort_keys=True) for j in jobs)
        copy["jobs"] = jobs
    if family:
        keys = ("kind", "demand", "rates") if t["kind"] == "tank" else ("kind", "jobs")
        copy = {k: copy[k] for k in keys}
    return json.dumps(copy, sort_keys=True)


def task(t):
    require(type(t) is dict and type(t.get("kind")) is str and t["kind"] in PROFILES, "Invalid service.")
    kind = t["kind"]
    unit, sensor = PROFILES[kind]
    required = {"kind", "unit", "version"}
    if kind == "tank":
        required.update(("initial", "minimum_head", "demand", "rates", "flows", "capacity"))
    else:
        required.update(("jobs", "horizon"))
        required.update(("separation", "yard") if kind == "track" else ("setup", "energy_cap", "scrap_cap"))
    require(set(t) == required and t["unit"] == unit and t["version"] == "service-1", "Unregistered task schema.")
    for k in required - {"version", "kind", "unit", "jobs", "rates", "flows", "demand"}:
        if k != sensor or t[k] is not None:
            integer(t[k])
    if kind == "tank":
        for k in ("demand", "rates", "flows"):
            require(type(t[k]) is list and len(t[k]) == 5, "Five periods and pump settings required.")
            for value in t[k]:
                integer(value, 1 if k == "rates" else 0)
        require(t["flows"] == [0, 100, 200, 300, 400] and sum(t["demand"]) > 0 and t["capacity"] > 0
                and all(d % 100 == 0 for d in t["demand"]), "Invalid pump settings or demand.")
        require(t["minimum_head"]*100 <= t["capacity"] and
                (t["initial"] is None or t["minimum_head"]*100 <= t["initial"] <= t["capacity"]),
                "Invalid tank conditions.")
    else:
        require(type(t["jobs"]) is list and len(t["jobs"]) == 5 and t["horizon"] > 0, "Invalid service horizon.")
        fields = {"id", "release", "duration", "due"}
        if kind == "machine":
            fields.update(("batch", "energy", "scrap"))
        for job in t["jobs"]:
            require(type(job) is dict and set(job) == fields and type(job["id"]) is str
                    and re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", job["id"]), "Invalid order.")
            for field in fields - {"id"}:
                integer(job[field], 1 if field == "duration" else 0)
        require(len({j["id"] for j in t["jobs"]}) == 5, "Duplicate order ID.")


def batch(payload, fields):
    require(type(payload) is dict and set(payload) == set(fields), "Unexpected batch fields.")
    integer(payload["budget"], LIMIT, LIMIT)
    tasks = payload["tasks"]
    require(type(tasks) is list and 1 <= len(tasks) <= 256, "Empty or oversized batch.")
    seen = set()
    for t in tasks:
        task(t)
        key = canonical(t)
        require(key not in seen, "Repeated or renamed task.")
        seen.add(key)


def policy(expr):
    if type(expr) is list:
        require(len(expr) <= 2 and all(type(x) is int and 1 <= abs(x) <= 5 for x in expr)
                and (len(expr) < 2 or abs(expr[0]) < abs(expr[1])), "Unregistered ordering.")
        return
    fields = {"charge_spread", "amount_spread", "margin_spread", "level_spread", "overhead_spread", "count"}
    require(type(expr) is dict and set(expr) == {"field", "cut", "left", "right"}
            and type(expr["field"]) is str and expr["field"] in fields
            and type(expr["left"]) is list and type(expr["right"]) is list, "Unregistered policy.")
    integer(expr["cut"], 0, 200_000_000)
    policy(expr["left"])
    policy(expr["right"])
