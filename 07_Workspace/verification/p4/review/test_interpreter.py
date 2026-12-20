"""Independent program, trace, invalid-input and resource tests for P4."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("grading_interpreter", HERE / "p4_interpreter.py")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


def graph_bank():
    rng = random.Random(478169)
    for n in range(7, 15):
        fields = [[rng.randrange(3), rng.randint(1,20), rng.randint(1,20)] for _ in range(n)]
        fields[0], fields[-1] = [0,1,20], [2,20,1]
        # Deliberately non-permuting successor maps, cycles, loops and a guaranteed tie.
        repeated = [rng.randrange(n) for _ in range(n)]
        repeated[1] = repeated[0]
        cycle = [(k + 1) % n for k in range(n)]
        yield dict(values=fields, links=[repeated, cycle])
        yield dict(values=fields, links=[[n-1]*n, [0]*n])
        yield dict(values=fields, links=[cycle, list(cycle)])


def separate_math(p, graph):
    """Evaluate whole columns by repeated vector composition and sorted reductions."""
    x = [r[p["a"]] for r in graph["values"]]
    y = [r[p["b"]] for r in graph["values"]]
    paths, terms, scores = [], [], []
    for vector in graph["links"]:
        index = list(vector)
        for _ in range(1, p["hop"]):
            index = [index[j] for j in vector]
        pair = [(u, y[j]) for u, j in zip(x, index)]
        row = []
        for a, b in pair:
            if p["op"] == "abs":
                t = max(a, b) - min(a, b)
            elif p["op"] == "mul":
                t = sum([a] * b)
            elif p["op"] == "sub":
                t = a + (-b)
            elif p["op"] == "lt":
                t = 1 if b-a > 0 else 0
            elif p["op"] == "eq":
                t = 0 if a-b else 1
            else:
                raise ValueError("unknown operation in control")
            row.append(t)
        order = sorted(row)
        scores.append({"sum": sum(order), "min": order[0], "max": order[-1]}[p["reduce"]])
        paths.append(index)
        terms.append(row)
    label = None if len(set(scores)) == 1 else scores.index(max(scores))
    return dict(scores=scores, label=label, paths=paths, terms=terms,
                steps=1+sum(len(row)*p["hop"]+4*len(row) for row in paths))


def same(a, b):
    if type(a) is not type(b):
        return False
    if type(b) is dict:
        return set(a) == set(b) and all(same(a[k], b[k]) for k in b)
    if type(b) is list:
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    return a == b


def malformed():
    base = next(oracle.programs())
    graph = next(graph_bank())
    for bad in (None, [], (), False, 0, "sum", {"unused": 1}):
        yield "program type", bad, graph, 225
        yield "graph type", base, bad, 225
    for key in base:
        yield "missing field", {k:v for k,v in base.items() if k != key}, graph, 225
    for k in graph:
        yield "missing field", base, {a:b for a,b in graph.items() if a != k}, 225
    yield "extra program field", dict(base, extra=0), graph, 225
    yield "extra graph field", base, dict(graph, label=1), 225
    for key, vals in {
        "reduce":["mean", "MIN", [], {}, True, 1, None, "sum "],
        "op":["+", "LT", [], {}, False, 0, None, " abs"],
        "hop":[0,-1,5,True,1.0,"2",None,[]],
        "a":[-1,3,True,False,2.0,"1",None],
        "b":[-1,3,True,False,0.0,"0",None]
    }.items():
        for value in vals:
            yield "bad " + key, base | {key:value}, graph, 225
    for value in (None, False, True, -1, 0, 70, 225.0, "225", [], {}):
        yield "limit", base, graph, value
    for path, values in (
        (("values",), [None, [], [[0,1,2]]*6, [[0,1,2]]*15, tuple(graph["values"])]),
        (("values",1), [None, [], [0,1], [0,1,1,1], (0,1,2)]),
        (("values",0,0), [-1,3,False,2.0,"0",None]),
        (("values",2,1), [0,21,True,1.0,"1",None]),
        (("values",6,2), [-1,0,21,True,2.0,None]),
        (("links",), [None,[],[graph["links"][0]],graph["links"]*2,tuple(graph["links"])]),
        (("links",1), [None,[],[0]*6,[0]*8,tuple(range(7))]),
        (("links",0,2), [-1,7,True,False,4.0,"2",None]),
        (("links",1,6), [-1,7,True,1.0,[]]),
    ):
        for value in values:
            task = copy.deepcopy(graph)
            node = task
            for j in path[:-1]:
                node = node[j]
            node[path[-1]] = value
            yield "invalid " + str(path), base, task, 225


def audit(run):
    ps, graphs = list(oracle.programs()), list(graph_bank())
    if len(ps) != 540 or len({json.dumps(p, sort_keys=True) for p in ps}) != 540:
        raise AssertionError("grammar count")
    counts = dict(programs=len(ps), graphs=len(graphs), exact_limit=0, under_limit=0, swapped=0,
                  default_limit=0, surplus=0, malformed=0, label_ties=0)
    failures = []

    def fail(reason):
        if len(failures) < 12:
            failures.append(reason)

    def reject(reason, p, q, budget):
        try:
            run(copy.deepcopy(p), copy.deepcopy(q), budget)
        except ValueError:
            return
        except Exception as exc:
            fail(reason + " raised " + type(exc).__name__)
        else:
            fail(reason + " accepted")

    def verify(p, graph, expected, limit, where):
        left, right = copy.deepcopy(p), copy.deepcopy(graph)
        try:
            actual = run(left, right) if limit is None else run(left, right, limit)
        except Exception as exc:
            fail(f"{where} {p} {type(exc).__name__}")
            return
        if not same(actual, expected):
            fail(f"{where} trace mismatch {p}")
        if not same(left, p) or not same(right, graph):
            fail(f"{where} input mutation")

    for p in ps:
        for graph in graphs:
            expected = separate_math(p, graph)
            if not same(oracle.interpret(p, graph), expected):
                raise AssertionError("independent implementations disagree")
            counts["label_ties"] += int(expected["label"] is None)
            steps = expected["steps"]
            verify(p, graph, expected, steps, "exact limit")
            counts["exact_limit"] += 1
            reject("one below", p, graph, steps-1)
            counts["under_limit"] += 1
            swapped = dict(values=graph["values"], links=list(reversed(graph["links"])))
            rev = dict(expected)
            for k in ("paths", "terms", "scores"):
                rev[k] = list(reversed(rev[k]))
            if rev["label"] is not None:
                rev["label"] = 1-rev["label"]
            verify(p, swapped, rev, None, "link swap")
            counts["swapped"] += 1
        check_graph = graphs[-3]
        exp = separate_math(p, check_graph)
        verify(p, check_graph, exp, None, "default")
        counts["default_limit"] += 1
        verify(p, check_graph, exp, 226, "surplus")
        counts["surplus"] += 1
    for name, p, graph, limit in malformed():
        reject(name,p,graph,limit)
        counts["malformed"] += 1
    return {"pass": not failures, "counts": counts, "first_failures": failures}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workspace", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.workspace:
        sys.path.insert(0, str(args.workspace.resolve()))
        from bridge.continuum.procedures import interpret
    else:
        interpret = oracle.interpret
    report = audit(interpret)
    report["target"] = "candidate" if args.workspace else "independent interpreter"
    report["source_sha256"] = {
        p.name:hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (HERE/"p4_interpreter.py", Path(__file__))
    }
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_bytes(text.encode("ascii"))
    print(text)
    if not report["pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
