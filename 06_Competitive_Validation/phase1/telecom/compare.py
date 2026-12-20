"""Capture native D28 flow problems and independently solve their two objectives."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import platform
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import scipy
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())
SRC, SNK = "_source", "_sink"


def capture_problem(graph, loads, targets, remaining, result):
    throughput, used, weighted_cost, injections = result
    balance = {n: round(10000 * injections.get(n, 0)) for n in graph}
    arcs = []
    for u, v, edge in graph.edges(data=True):
        cap = remaining.get((u, v), edge["capacity"])
        flow = round(10000 * used.get((u, v), 0))
        if cap > 1e-8 or flow:
            arcs.append((u, v, round(10000 * max(0, cap)), round(100 * edge["weight"]), flow))
        balance[v] += flow
        balance[u] -= flow
    for node in graph:
        if loads.get(node, 0) > 1e-8:
            arcs.append((SRC, node, round(10000 * loads[node]), 0, round(10000 * injections.get(node, 0))))
        if targets.get(node, 0) > 0:
            arcs.append((node, SNK, round(10000 * targets[node]), 0, balance[node]))
    return {"arcs": sorted(arcs), "reported_units": round(10000 * throughput),
            "reported_cost_units": round(1000000 * weighted_cost)}


def compare(problem):
    arcs = problem["arcs"]
    if not arcs:
        return {"optimal_units": 0, "optimal_cost_units": 0,
                "agreement": problem["reported_units"] == problem["reported_cost_units"] == 0}
    nodes = sorted({n for arc in arcs for n in arc[:2]} - {SRC, SNK})
    node_indices = {node: i for i, node in enumerate(nodes)}
    incidence = np.zeros((len(nodes), len(arcs)))
    for col, (u, v, _, _, _) in enumerate(arcs):
        if u in node_indices:
            incidence[node_indices[u], col] -= 1
        if v in node_indices:
            incidence[node_indices[v], col] += 1
    sources = np.array([int(a[0] == SRC) for a in arcs])
    capacities, costs, native = np.array([a[2:] for a in arcs]).T
    limits = list(zip(np.zeros(len(arcs)), capacities))
    rhs = np.zeros(len(nodes))
    first = linprog(-sources, A_eq=incidence, b_eq=rhs, bounds=limits, method="highs-ds")
    if not first.success:
        raise ValueError(first.message)
    second = linprog(costs, A_eq=np.vstack((incidence, sources)), b_eq=np.append(rhs, -first.fun),
                     bounds=limits, method="highs-ds")
    if not second.success:
        raise ValueError(second.message)
    feasible = bool(np.all(native >= 0) and np.all(native <= capacities) and np.all(incidence @ native == 0))
    totals_agree = (sources @ native == problem["reported_units"] and costs @ native == problem["reported_cost_units"])
    parity = abs(-first.fun - problem["reported_units"]) <= 1e-5 and abs(second.fun - problem["reported_cost_units"]) <= 1e-5
    return {"optimal_units": -first.fun, "optimal_cost_units": second.fun, "agreement": bool(feasible and totals_agree and parity)}


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def capture(archive, output):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != P["archive_sha256"]:
        raise ValueError("D28 archive hash differs")
    import networkx
    import pandas

    with tempfile.TemporaryDirectory() as folder, ZipFile(archive) as z:
        module_dir = Path(folder) / "code"
        module_dir.mkdir()
        for name in ("legacy_reference_engine", "multilayer_engine", "run_study", "final_redesign"):
            (module_dir / f"{name}.py").write_bytes(z.read(f"BCSO_UBSRL_Telecom_Science_v2/code/{name}.py"))
        sys.path.insert(0, str(module_dir))
        import final_redesign
        import multilayer_engine as engine
        selections = [engine.generate("modern", 6), final_redesign.build_candidate("bcso", 41)]
        if [d["id"] for d in selections] != P["selection"]:
            raise ValueError("Unexpected designs")
        original = engine.max_minflow
        cases, stages, problems = [], [], {}

        def observed(graph, loads, targets, remaining):
            result = original(graph, loads, targets, remaining)
            problem = capture_problem(graph, loads, targets, remaining, result)
            key = hashlib.sha256(json_bytes(problem)).hexdigest()
            problems[key] = problem
            stages.append(dict(design=design["id"], event=event, seed=seed, hour=hour, problem=key))
            return result

        engine.max_minflow = observed
        for design, event, seed, hour in itertools.product(selections, P["events"], P["seeds"], P["hours_since_event"]):
            cases.append(engine.evaluate(design, event, seed, t=hour))
    output.mkdir(parents=True, exist_ok=False)
    (output / "problems.json.gz").write_bytes(gzip.compress(json_bytes(problems), mtime=0))
    write_csv(output / "stages.csv", stages)
    write_csv(output / "snapshots.csv", cases)
    (output / "environment.json").write_bytes(json_bytes({
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
        "networkx": networkx.__version__, "pandas": pandas.__version__, "platform": platform.platform(),
        "protocol_sha256": hashlib.sha256((HERE / "protocol.json").read_bytes()).hexdigest()
    }))


def replay(output):
    problems = json.loads(gzip.decompress((output / "problems.json.gz").read_bytes()))
    with (output / "stages.csv").open(encoding="utf-8") as fp:
        stages = list(csv.DictReader(fp))
    with (output / "snapshots.csv").open(encoding="utf-8") as fp:
        snapshots = list(csv.DictReader(fp))
    required = set(itertools.product(P["selection"], P["events"], P["seeds"], P["hours_since_event"]))
    observed = [(r["design"], r["event"], int(r["seed"]), int(float(r["time_h"]))) for r in snapshots]
    if set(observed) != required or len(observed) != len(required):
        raise ValueError("Snapshot coverage differs")
    stage_cases = [(s["design"], s["event"], int(s["seed"]), int(s["hour"])) for s in stages]
    if set(stage_cases) != required or set(s["problem"] for s in stages) != problems.keys():
        raise ValueError("Stage coverage differs")
    for key, problem in problems.items():
        if hashlib.sha256(json_bytes(problem)).hexdigest() != key:
            raise ValueError("Problem hash differs")
    checked = {key: compare(p) for key, p in problems.items()}
    return {"evidence": "independent_solver_on_simulated_inputs", "snapshot_count": len(snapshots),
            "native_stage_calls": len(stages), "distinct_captured_problems": len(problems),
            "stage_failures": sum(not checked[s["problem"]]["agreement"] for s in stages),
            "disagreements": {key: r for key, r in checked.items() if not r["agreement"]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path, help="Capture fresh native outputs in a new directory")
    args = parser.parse_args()
    if args.archive:
        capture(args.archive, args.output)
    summary = replay(args.output)
    if args.archive:
        (args.output / "summary.json").write_bytes(json_bytes(summary))
    elif summary != json.loads((args.output / "summary.json").read_bytes()):
        raise SystemExit("Replay differs from captured summary")
    print(json.dumps(summary))
