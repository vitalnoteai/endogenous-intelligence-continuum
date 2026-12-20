"""Independent T41/T42 fixtures and black-box API checks, separate from the custody draw."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("oracle", HERE / "p4_interpreter.py")
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
PROGRAM = dict(reduce="sum", op="abs", hop=1, a=1, b=1)


def contrasts():
    rng = random.Random(4011976)
    rows = []
    for n in range(7, 15):
        v = [[i%3, i+1, rng.randint(1,20)] for i in range(n)]
        a, b = list(range(n)), list(reversed(range(n)))
        for links in ([a,b], [b,a]):
            graph = dict(values=copy.deepcopy(v), links=copy.deepcopy(links))
            label = ref.interpret(PROGRAM, graph)["label"]
            rows.append(dict(graph=graph, label=label))
    return rows


def diagnostics():
    pairs = contrasts()
    yield "four-row collision", pairs[:4], "gap"
    yield "cross-size collision", pairs, "gap"
    yield "permuted evidence", pairs[1::2] + pairs[::2], "gap"
    yield "constant zero", [dict(graph=x["graph"], label=0) for x in pairs[:8]], "ordinary"
    yield "constant one", [dict(graph=x["graph"], label=1) for x in pairs], "ordinary"
    yield "observable size parity", [dict(graph=x["graph"], label=len(x["graph"]["values"])%2)
                                     for x in pairs[::2]], "ordinary"
    yield "prior collision with conflicting outcome", pairs[:4] + [dict(graph=pairs[0]["graph"], label=0)], "unresolved"
    yield "duplicate pair", pairs[:4] + [pairs[0]], "invalid"
    yield "too few", pairs[:3], "invalid"
    yield "too many", pairs*4+[pairs[0]], "invalid"
    yield "wrong collection", {"training":pairs}, "invalid"
    yield "extra field", pairs[:3]+[dict(pairs[3], answer=0)], "invalid"
    yield "missing field", pairs[:3]+[dict(graph=pairs[3]["graph"])], "invalid"
    for value in (True, False, 2, -1, "0", None, 1.0):
        yield "bad label " + repr(value), pairs[:3]+[dict(pairs[3],label=value)], "invalid"
    for path, bad in ((("values",0,0),True), (("values",0,1),0), (("values",1,2),21),
                      (("links",1,0),-1), (("links",1,3),True), (("links",0,0),7)):
        rows = copy.deepcopy(pairs[:4])
        field, i, j = path
        rows[0]["graph"][field][i][j] = bad
        yield "bad observation " + str(path), rows, "invalid"


def valuation():
    # Plan 0 wins prior ties. The informative signal resolves 50 loss units per world.
    losses = [[0,100],[0,100],[100,0],[100,0]]
    good, irrelevant, fixed = [0,0,1,1], [0,1,0,1], [0,0,0,0]
    # name, losses, sensors, budget, price, response, expected reads, expected plan.
    yield "informative after nuisance", losses, [irrelevant,good], 1, 0, 1, [1], 1
    yield "informative first response", losses, [good], 1, 0, 0, [0], 0
    yield "under price threshold", losses, [good], 1, 49, 1, [0], 1
    yield "price equals gain", losses, [good], 1, 50, 1, [], 0
    yield "price above gain", losses, [good], 1, 51, 1, [], 0
    yield "balanced but irrelevant", losses, [irrelevant], 1, 0, 1, [], 0
    yield "constant sensor", losses, [fixed], 1, 0, 0, [], 0
    yield "withheld measurement", losses, [good], 0, 0, 1, [], 0
    yield "empty menu", losses, [], 1, 0, 1, [], 0
    yield "denied response", losses, [good], 1, 0, None, [0], 0
    yield "tie between sensors", losses, [good,list(reversed(good))], 1, 1, 1, [0], 1
    yield "always first plan", [[3,7],[0,6]], [[0,1]], 1, 0, 1, [], 0
    yield "denial favors neither signal value", [[8,0],[8,0],[0,9]], [[0,0,1]], 1, 0, None, [0], 1
    yield "asymmetric three plans", [[0,7,3],[9,0,4],[8,0,4]], [[0,1,1]], 1, 1, 0, [0], 0


def audit(diagnose, investigate):
    diagnoses, probes = [], []
    for name, rows, expected in diagnostics():
        try:
            result = diagnose(copy.deepcopy(rows))
            actual = result.get("status") if isinstance(result,dict) else None
        except Exception as exc:
            actual = type(exc).__name__
        diagnoses.append(dict(case=name, expected=expected, actual=actual, passed=actual == expected))
    for name, losses, sensors, budget, price, response, desired, plan in valuation():
        events = []
        errors = []

        def log(entry):
            events.append(("log", copy.deepcopy(entry)))

        def read(i):
            prior = events[-1] if events else None
            if not prior or prior[0] != "log" or not isinstance(prior[1],dict):
                errors.append("no log before read")
            elif not {"test","alternatives","predictions","rival_plans","net_gain","authorized_by"} <= prior[1].keys():
                errors.append("incomplete authorization")
            elif type(prior[1]["test"]) is not int or prior[1]["test"] != i:
                errors.append("log identifies another test")
            events.append(("read", i))
            return response

        try:
            result = investigate(copy.deepcopy(losses), copy.deepcopy(sensors), read, log,
                                 budget=budget, price=price)
            if not {"plan","reason","history","calls","seal"} <= result.keys():
                errors.append("missing result fields")
            if type(result.get("plan")) is not int or result.get("plan") != plan:
                errors.append("wrong decision")
            if type(result.get("calls")) is not int or result.get("calls") != len(desired):
                errors.append("incorrect call count")
        except Exception as exc:
            result = {}
            errors.append(type(exc).__name__)
        seen = [a[1] for a in events if a[0] == "read"]
        if seen != desired or any(type(i) is not int for i in seen):
            errors.append("wrong call sequence")
        probes.append(dict(case=name, expected_plan=plan, actual_plan=result.get("plan"),
                           expected_tests=desired, reads=seen, errors=errors, passed=not errors))
    return dict(T41=diagnoses,T42=probes,passed=all(x["passed"] for x in diagnoses+probes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.workspace.resolve()))
    from bridge.continuum.gaps import diagnose
    from bridge.continuum.investigation import investigate
    report = audit(diagnose,investigate)
    report["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.out.write_bytes((json.dumps(report,sort_keys=True,indent=2)+"\n").encode("ascii"))
    for section in ("T41","T42"):
        rows=report[section]
        print(section, sum(r["passed"] for r in rows), len(rows), [r["case"] for r in rows if not r["passed"]])
    if not report["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
