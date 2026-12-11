"""Validate all 80 Taillard job-shop reference bounds and solve FT06 locally."""
import argparse
import concurrent.futures
import hashlib
import itertools
import json
import platform
from collections import defaultdict, deque
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import scipy
from scipy.optimize import Bounds, LinearConstraint, milp

REVISION = "68e5de6ecf1627425f3e3cbf896341aa053c4846"
BASE = f"https://raw.githubusercontent.com/ScheduleOpt/benchmarks/{REVISION}/jobshop"


def fetch(relative):
    with urlopen(f"{BASE}/{relative}", timeout=30) as response:
        payload = response.read()
    return json.loads(payload), hashlib.sha256(payload).hexdigest()


def evaluate_order(instance, schedule):
    operations = instance["operations"]
    durations = {op["operation"]: op["duration"] for op in operations}
    arcs = {(r["before"], r["after"]) for r in instance["precedences"]}
    if len(schedule) != instance["machines"]:
        raise ValueError("Wrong machine count")
    for machine, order in enumerate(schedule):
        expected = sorted(op["operation"] for op in operations if op["machine"] == machine)
        if sorted(order) != expected:
            raise ValueError("Machine assignment or operation coverage differs")
        arcs.update(zip(order, order[1:]))
    indegree = dict.fromkeys(durations, 0)
    children = defaultdict(list)
    for u, v in arcs:
        indegree[v] += 1
        children[u].append(v)
    queue = deque(node for node in indegree if indegree[node] == 0)
    starts = dict.fromkeys(durations, 0)
    count = 0
    while queue:
        node = queue.popleft()
        count += 1
        for child in children[node]:
            starts[child] = max(starts[child], starts[node] + durations[node])
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if count != len(operations):
        raise ValueError("Cyclic schedule")
    return max(starts[node] + durations[node] for node in durations)


def load_bound(instance):
    machine_load, job_length = defaultdict(int), defaultdict(int)
    for op in instance["operations"]:
        machine_load[op["machine"]] += op["duration"]
        job_length[op["job"]] += op["duration"]
    return max(max(machine_load.values()), max(job_length.values()))


def solve_ft06(instance):
    # Disjunctive makespan MILP. Use one binary order variable per same-machine pair.
    operations = instance["operations"]
    machines = defaultdict(list)
    durations = {}
    for op in operations:
        machines[op["machine"]].append(op["operation"])
        durations[op["operation"]] = op["duration"]
    pairs = [pair for ids in machines.values() for pair in itertools.combinations(ids, 2)]
    makespan = len(operations)
    dim = makespan + 1 + len(pairs)
    horizon = sum(durations.values())
    rows, lower, upper = [], [], []

    def add(terms, lb, ub):
        row = np.zeros(dim)
        for col, coef in terms.items():
            row[col] = coef
        rows.append(row)
        lower.append(lb)
        upper.append(ub)

    for edge in instance["precedences"]:
        u, v = edge["before"], edge["after"]
        add({v: 1, u: -1}, durations[u], np.inf)
    for i, duration in durations.items():
        add({makespan: 1, i: -1}, duration, np.inf)
    for offset, (a, b) in enumerate(pairs, start=makespan + 1):
        add({b: 1, a: -1, offset: horizon}, durations[a], np.inf)
        add({a: 1, b: -1, offset: -horizon}, durations[b] - horizon, np.inf)
    cost = np.zeros(dim)
    cost[makespan] = 1
    upper_bounds = np.ones(dim)
    upper_bounds[:makespan + 1] = horizon
    integrality = np.ones(dim)
    integrality[:makespan + 1] = 0
    res = milp(cost, integrality=integrality, bounds=Bounds(np.zeros(dim), upper_bounds),
               constraints=LinearConstraint(rows, lower, upper), options={"mip_rel_gap": 0, "time_limit": 120})
    if not res.success:
        raise ValueError(res.message)
    order = [sorted(machines[m], key=lambda op: res.x[op]) for m in range(instance["machines"])]
    achieved = evaluate_order(instance, order)
    if abs(res.fun - achieved) > 1e-5 or abs(res.mip_dual_bound - achieved) > 1e-5:
        raise ValueError("FT06 optimality check failed")
    return dict(objective=achieved, mip_dual_bound=float(res.mip_dual_bound), machine_operation_order=order)


def run():
    bounds, bounds_hash = fetch("solutions/bks.json")
    schedules, schedules_hash = fetch("solutions/solutions.json")
    by_name = {r["instance"]: r for r in bounds}
    witnesses = {r["instance"]: r for r in schedules}

    def inspect(name):
        instance, digest = fetch(f"instances/json/{name}.json")
        record = by_name[name]
        lower, upper = record["lower_bound"], record["upper_bound"]
        trivial = load_bound(instance)
        witness = witnesses.get(name)
        checked = None if witness is None else evaluate_order(instance, witness["solution"])
        if (trivial > upper or lower > upper or (witness and checked != witness["makespan"])
                or (checked is not None and checked < lower)):
            raise ValueError(f"Conflicting bound or witness for {name}")
        return dict(instance=name, instance_sha256=digest, published_lower=lower, published_upper=upper,
                    verified_witness=checked, job_machine_load_bound=trivial,
                    independently_closed=checked is not None and checked == trivial)

    names = [f"ta{i:02d}js" for i in range(1, 81)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(inspect, names))
    ft06, ft_hash = fetch("instances/json/ft06.json")
    local = solve_ft06(ft06)
    if local["objective"] != by_name["ft06"]["upper_bound"]:
        raise ValueError("FT06 reference value differs")
    return dict(scope="External deterministic finite-batch scheduling subtask. D17 native policy was unavailable.",
                source=f"https://github.com/ScheduleOpt/benchmarks/tree/{REVISION}/jobshop", bounds_sha256=bounds_hash,
                witnesses_sha256=schedules_hash, taillard_records=records, ft06_instance_sha256=ft_hash, ft06=local,
                python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = run()
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    rows = result["taillard_records"]
    print(f"Verified {sum(r['verified_witness'] is not None for r in rows)} schedules across {len(rows)} instances; "
          f"load-bound proofs {sum(r['independently_closed'] for r in rows)}; FT06 optimum {result['ft06']['objective']}")
