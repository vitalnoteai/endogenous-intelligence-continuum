"""Self-test the grading harness without importing the evaluated implementation."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("p2_review", Path(__file__).with_name("p2_review.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def simulate(module, groups, fault=None):
    canonical = module.g.canonical
    known = {}
    for q in groups:
        for task in [*q["tasks"].values(), q["implied_missing"], q["renamed"]]:
            for unit in [None, q["units"]]:
                known[canonical([module.converted(task, unit or {}), unit])] = task
    tasks = {}
    claims = {}
    plans = {}

    def call(kind, *args):
        if kind == "reset":
            tasks.clear()
            claims.clear()
            return {"result": None}
        if kind == "live":
            return {"result": fault == "stale" or args[0] in claims.values()}
        name, value = args[:2]
        if kind == "predict":
            prediction = module.probe(tasks[name], value)
            if fault == "predict" and prediction["valid"]:
                prediction["cost"] += 1
            return {"result": prediction}
        task = known.get(canonical([value, args[2]]))
        if not task:
            return {"error": "ValueError" if fault != "bad-unit" else "TypeError"}
        old = [claims[name]] if name in claims else []
        cid = max(claims.values(), default=0)+1
        tasks[name], claims[name] = task, cid
        result = {"id": cid, "invalidated": old}
        if None in task.values():
            result.update(status="request")
        else:
            key = canonical(task)
            if key not in plans:
                choices = module.plans(task)
                plans[key] = (list(min(choices, key=choices.get)), min(choices.values())) if choices else None
            if plans[key]:
                action, cost = plans[key]
                result.update(status="plan", plan=action, cost=cost + int(fault == "cost"))
            else:
                result.update(status="infeasible")
        return {"result": result}

    return call


if __name__ == "__main__":
    mod, rows = p.fixtures()
    for fault in (None, "stale", "predict", "bad-unit", "cost"):
        sample = rows if fault is None else rows[:3]
        report = p.grade(mod, sample, simulate(mod, sample, fault))
        print(fault, report["groups_passed"], report["total_groups"])
        if report["all_passed"] != (fault is None) or (fault and report["groups_passed"]):
            raise AssertionError(report["failures_by_check"])

