"""Synthetic failures for the post-retirement P5 grading path. Supply public set B pilot input."""
from copy import deepcopy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from conventional import evaluate, library, read, encode, predict
from paired import N, K, GAIN, ARMS, compare, summarize
from p5_grade import check_arm, check_inputs, replay, require
from p4_interpreter import interpret, programs
from collections import Counter


def reject(name, fn):
    try:
        fn()
    except ValueError:
        return
    raise ValueError("checker missed " + name)


def run(pilot):
    bodies = library()
    case = read(pilot)[0]
    baseline, _ = evaluate([case], bodies)
    correct = {k:v for k,v in baseline[0].items() if k not in ("domain","group")}
    source = correct["programs"]
    key = dict(domain=case["domain"], group=case["group"], worlds=correct["worlds"],
               source=[bodies.index(p) for p in source], flip=correct["flip"])
    require(check_inputs(case, key, bodies, set()) == source, "valid input refused")

    def validate(arm, name="full"):
        return check_arm(name, arm, case, key, source, bodies)
    best, _ = validate(correct)
    fallback = replay(case, [None, None], [None, None])
    no_right = replay(case, [source[0], None], [correct["flip"][0], None])
    prior, _ = validate(fallback, "prior")
    require(best < prior and validate(no_right, "no_reader")[0] == prior, "missing-stage fallback")
    reject("broken removal switch", lambda: validate(correct, "no_selector"))
    reject("undeclared active prior", lambda: validate(correct, "prior"))
    for field in ("banks", "worlds", "actions", "flip"):
        for extra in (False, 0.0, 1-correct[field][0], None):
            failed = deepcopy(correct)
            failed[field][0] = extra
            reject("invalid " + field, lambda: validate(failed))
    malformed = dict(correct, actions=correct["actions"][:-1])
    reject("omitted score", lambda: validate(malformed))
    reject("malformed rival", lambda: validate(malformed, "conventional"))
    reject("extra field", lambda: validate(dict(correct, extra=1)))
    reject("wrong service label", lambda: check_inputs(case, dict(key, worlds=key["worlds"][::-1]
           if key["worlds"][::-1] != key["worlds"] else [1-i for i in key["worlds"]]), bodies, set()))
    reject("bad costs", lambda: check_inputs(dict(case, losses=[[True, 0], [0, 1]]), key, bodies, set()))
    reject("reused role", lambda: validate(dict(correct, programs=[source[0]]*2)))
    for graph in (case["tests"][0]["selector"], *case["tests"][0]["banks"]):
        for p in programs():
            require(predict(p, graph, Counter(), "probe") == interpret(p, graph)["label"], "reader mismatch")
    require(N == 96 and K == 29, "incorrect ranks")
    def gain(n):
        return compare([dict(a=int(i < n), b=0) for i in range(N)], "a", "b", GAIN)
    require(not gain(67)["passed"] and gain(68)["passed"], "borderline sign/median rule")
    draws = [{arm: int(arm not in ("full","restored","conventional")) for arm in ARMS} for _ in range(N)]
    by_domain = {d: deepcopy(draws) for d in ("D28", "D06", "D18", "D20")}
    passed = summarize(by_domain)
    require(passed["passed"] and passed["drop"] == "D06", "ranking tie")
    for row in by_domain["D06"]:
        row["restored"] = 1
    require(not summarize(by_domain)["passed"], "protected regression hidden by exclusion")
    for row in by_domain["D06"]:
        row["restored"] = 0
    for row in by_domain["D20"]:
        row["fresh"] = 0
    require(not summarize(by_domain)["passed"], "null credited as gain")
    print("Reference, schema, removal, tie, confidence and protected-regression tests passed")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
