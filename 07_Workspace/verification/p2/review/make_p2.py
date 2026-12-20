"""Build fixed service-1 intervention fixtures without importing any candidate code."""
import copy
import hashlib
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRADER = "4e54eb84afde80edefe4d75c141200b9ef34dd18518120d914fa144d4d57bd91"
SEED = "41154592c5492252ec56130c8840403ed49e2421a29f407f4353092f98a0391a"


def pinned(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("changed " + path.name)
    return data


def service_grader():
    path = HERE / "regrade.py"
    pinned(path, GRADER)
    spec = importlib.util.spec_from_file_location("service_oracle", path)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    return oracle


g = service_grader()


def named(r):
    return f"n{r.getrandbits(64):016x}"


def measures(d, i):
    if d == "D21":
        return {"time": "s"}
    if d == "D17":
        return ({"time": "s", "energy": "Wh"}, {"time": "s"}, {"energy": "Wh"})[i % 3]
    return ({"volume": "L", "energy": "Wh"}, {"volume": "L"}, {"energy": "Wh"})[i % 3]


def converted(task, units):
    t = copy.deepcopy(task)
    if units.get("time") == "s":
        gap = "setup" if t["kind"] == "machine" else "separation"
        if t[gap] is not None:
            t[gap] *= 60
        t["horizon"] *= 60
        for j in t["jobs"]:
            for attr in ("release", "duration", "due"):
                j[attr] *= 60
    if units.get("volume") == "L":
        for k in ("capacity", "initial"):
            if t[k] is not None:
                t[k] *= 1000
        for k in ("flows", "demand"):
            t[k] = [1000*x for x in t[k]]
    if units.get("energy") == "Wh":
        if "rates" in t:
            t["rates"] = [1000*x for x in t["rates"]]
        else:
            t["energy_cap"] *= 1000
            for j in t["jobs"]:
                j["energy"] *= 1000
    return t


def make_problem(d, r):
    kind, unit, _ = g.SERVICES[d]
    t = dict(version="service-1", kind=kind, unit=unit)
    if d == "D04":
        t.update(capacity=900, initial=r.choice((400, 500)), minimum_head=2,
                 flows=[0, 100, 200, 300, 400],
                 demand=[r.randint(1, 3)*100 for _ in range(5)],
                 rates=[r.randint(3, 10) for _ in range(5)])
        tight = dict(t, capacity=600)
        price = dict(t, rates=[t["rates"][0]+r.randint(1, 4)] + t["rates"][1:])
        impossible = dict(t, demand=[500]*5)
    else:
        releases = [0, r.randint(1, 2), r.randint(3, 5), r.randint(7, 9), r.randint(10, 12)]
        r.shuffle(releases)
        t["jobs"] = [dict(id=named(r), release=x, duration=r.randint(3, 7), due=r.randint(3, 12))
                     for x in releases]
        duration = sum(j["duration"] for j in t["jobs"])
        if d == "D21":
            t.update(separation=r.randint(1, 3), yard=4)
            t["horizon"] = duration + 4*(t["separation"] + 2) + r.randint(3, 6)
            tight = dict(t, separation=t["separation"]+2)
        else:
            batches = [1, 1, 2, 2, 3]
            r.shuffle(batches)
            for j, batch in zip(t["jobs"], batches):
                j.update(batch=batch, energy=r.randint(2, 9), scrap=r.randint(0, 2))
            t.update(setup=r.randint(1, 2), horizon=duration+32,
                     scrap_cap=sum(j["scrap"] for j in t["jobs"]))
            t["energy_cap"] = sum(j["energy"] for j in t["jobs"]) + 3*(t["setup"]+2)
            tight = dict(t, setup=t["setup"]+2)
        price = copy.deepcopy(t)
        price["jobs"][0]["due"] += 7
        impossible = dict(t, horizon=duration-1)
    return t, tight, price, impossible


def plans(t):
    if t["kind"] == "tank":
        return {a: value for a in itertools.product(t["flows"], repeat=5)
                if (value := g.water(t, a)) is not None}
    return {tuple(j["id"] for j in a): value for a in itertools.permutations(t["jobs"])
            if (value := g.jobs(t, a)) is not None}


def probe(task, plan):
    if task["kind"] == "tank":
        if len(plan) != 5 or any(type(v) is not int or v not in task["flows"] for v in plan):
            return dict(valid=False, cost=None)
        cost = g.water(task, plan)
    else:
        jobs = {j["id"]: j for j in task["jobs"]}
        if len(plan) != 5 or set(plan) != set(jobs):
            return dict(valid=False, cost=None)
        cost = g.jobs(task, [jobs[k] for k in plan])
    return dict(valid=cost is not None, cost=cost)


def group(seed, domain, index):
    stream = hashlib.sha256(f"{seed}|{domain}|{index}".encode()).digest()
    r = random.Random(int.from_bytes(stream, "big"))
    for _ in range(128):
        t, tight, price, impossible = make_problem(domain, r)
        for x in (t, tight, price, impossible):
            g.validate_task(x, domain)
        basic, stricter, repriced = (plans(x) for x in (t, tight, price))
        lost = sorted(set(basic) - set(stricter))
        retained = sorted(p for p in stricter.keys() & basic.keys() if repriced[p] != basic[p])
        if len(stricter) >= 20 and len(lost) >= 5 and retained:
            break
    else:
        raise ValueError("failed to produce a separating intervention")
    assert not plans(impossible)
    probes = [list(r.choice(lost)), list(r.choice(retained))]
    missing = copy.deepcopy(t)
    missing[g.SERVICES[domain][2]] = None
    renamed = copy.deepcopy(t)
    if "jobs" in renamed:
        for j in renamed["jobs"]:
            j["id"] = named(r)
    scopes = [named(r) for _ in range(8)]
    units = measures(domain, index)
    allowed = {"base": t, "tight": tight, "price": price, "impossible": impossible}
    outcomes = {name: [probe(task, a) for a in probes] for name, task in allowed.items()}
    assert outcomes["base"][0]["valid"] and not outcomes["tight"][0]["valid"]
    assert outcomes["price"][1]["cost"] != outcomes["base"][1]["cost"]
    return dict(domain=domain, ordinal=index, scopes=scopes, tasks=allowed,
                units=units, implied_missing=missing, renamed=renamed,
                fixture_plans=probes, predictions=outcomes,
                feasible_counts={k: len(v) for k, v in zip(("base","tight","price","impossible"),
                                                           (basic, stricter, repriced, {}))})


def generate():
    seed = pinned(HERE / "seed.hex", SEED).decode("ascii").strip()
    fixtures = [group(seed, d, i) for i in range(16) for d in g.SERVICES]
    assert len({g.workload(q["tasks"]["base"]) for q in fixtures}) == 48
    return fixtures


if __name__ == "__main__":
    payload = (g.canonical(generate()) + "\n").encode("ascii")
    out = HERE / "fixtures.json"
    if out.exists() and out.read_bytes() != payload:
        raise ValueError("fixture bytes changed")
    out.write_bytes(payload)
    print(hashlib.sha256(payload).hexdigest())
