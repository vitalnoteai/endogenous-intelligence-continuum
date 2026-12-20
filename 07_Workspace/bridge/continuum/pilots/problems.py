"""Public development tasks. The versions describe small integer models of fictional operations."""
import random
from copy import deepcopy

PROFILES = {"D21": ("track", "late min/train", "separation"),
            "D04": ("tank", "kWh/1000 m3", "initial"),
            "D17": ("machine", "late min/part", "setup")}
VERSION = "service-1"


def workload(domain, key):
    randomizer = random.Random(key)
    draw = randomizer.randint
    kind, unit, _ = PROFILES[domain]
    task = dict(version=VERSION, kind=kind, unit=unit)
    if kind == "tank":
        # One period of pumping, then delivery. Levels are post-delivery. A pressure unit
        # in this toy model requires 100 m3 of usable volume.
        task.update(initial=100*draw(3, 6), capacity=900, minimum_head=2,
                    demand=[100*draw(1, 3) for _ in range(5)], rates=[draw(2, 9) for _ in range(5)],
                    flows=[0, 100, 200, 300, 400])
    else:
        jobs = []
        for i in range(5):
            release = draw(0, 7)
            duration = draw(2, 8)
            job = dict(id=f"j{draw(1, 9999)}_{i}", release=release, duration=duration,
                       due=release + duration + draw(1, 16))
            if kind == "machine":
                job.update(batch=draw(1, 3), energy=draw(2, 8), scrap=draw(0, 1))
            jobs.append(job)
        task.update(jobs=jobs, horizon=sum(j["duration"] for j in jobs)+25)
        if kind == "track":
            task.update(separation=draw(1, 2), yard=4)
        else:
            task.update(setup=draw(1, 2), energy_cap=sum(j["energy"] for j in jobs)+10,
                        scrap_cap=sum(j["scrap"] for j in jobs))
    return task


def variant(task, change):
    t = deepcopy(task)
    if change == "tighter":
        if t["kind"] == "track":
            t["separation"] += 2
        elif t["kind"] == "machine":
            t["setup"] += 1
            t["energy_cap"] -= 3
        else:
            t["capacity"] -= 200
    elif change == "impossible":
        if t["kind"] == "tank":
            t["demand"] = [max(t["flows"])+100] * len(t["demand"])
        else:
            t["horizon"] = sum(j["duration"] for j in t["jobs"]) - 1
    elif change != "base":
        raise ValueError("Unknown service variant.")
    return t


def training(seed):
    return [variant(workload(d, f"{seed}/development/{d}/{i}"), "tighter" if i % 2 else "base")
            for d in PROFILES for i in range(8)]


def exam(seed):
    for domain, (_, _, sensor) in PROFILES.items():
        shared = workload(domain, f"{seed}/exam/{domain}/0")
        yield domain, "base", shared, None
        yield domain, "tighter", variant(shared, "tighter"), None
        impossible = workload(domain, f"{seed}/exam/{domain}/1")
        yield domain, "impossible", variant(impossible, "impossible"), None
        partial = workload(domain, f"{seed}/exam/{domain}/2")
        hidden = partial[sensor]
        partial[sensor] = None
        yield domain, "missing", partial, (sensor, hidden)
