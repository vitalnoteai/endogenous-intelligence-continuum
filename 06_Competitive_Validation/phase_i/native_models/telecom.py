"""Bind historical radio admission, routed traffic, installation limits and cost."""

import ast
import csv
import gzip
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2] / "phase1" / "telecom"
MEMBER = "BCSO_UBSRL_Telecom_Science_v2/code/multilayer_engine.py"
KERNEL = "9b387e0adb9bd0547d7523963883b9885c0af54ee16d1158f32c5d9d6ca41dc6"
TOWERS = [f"T{i}" for i in range(12)]
SCALE = 10000
SRC, SNK = "_source", "_sink"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def source_radio(archive_path, protocol):
    if sha(archive_path.read_bytes()) != protocol["archive_sha256"]:
        raise ValueError("D28 archive differs")
    with ZipFile(archive_path) as z:
        source = z.read(MEMBER)
    if sha(source) != KERNEL:
        raise ValueError("D28 kernel differs")
    # Compile only native equipment constants and the deterministic radio stage.
    # No topology/event simulator, optimizer or archived result is invoked.
    tree = ast.parse(source)
    evaluate = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "evaluate")
    constants = [n for n in tree.body if 17 <= n.lineno <= 26 and isinstance(n, ast.Assign)]
    radio = [n for n in evaluate.body if 210 <= n.lineno <= 218]
    env = dict(math=math, TOWERS=TOWERS)
    for n in constants:
        exec(compile(ast.Module([n], []), "<native-equipment>", "exec"), env)
    code = compile(ast.Module(radio, []), "<native-radio>", "exec")

    def observe(event, seed, hour):
        state = dict(env, event=event, seed=seed, t=hour)
        exec(code, state)
        return state["offered"], state["radio_caps"]

    return observe, env["EDGE_PER_UNIT"], env["COMM_CLASSES"]


def flow_balance(problem):
    net = Counter()
    used = {}
    sinks = {}
    offered = {}
    for a, b, cap, _, flow in problem["arcs"]:
        if not 0 <= flow <= cap:
            raise ValueError("Arc violates a native capacity")
        net[a] -= flow
        net[b] += flow
        if a == SRC:
            offered[b] = cap
        elif b == SNK:
            sinks[a] = flow
        else:
            used[a,b] = (cap, flow)
    if any(value for n, value in net.items() if n not in (SRC, SNK)):
        raise ValueError("Routed traffic is not conserved")
    if net[SNK] != problem["reported_units"] or -net[SRC] != net[SNK]:
        raise ValueError("Terminal throughput differs")
    return offered, sinks, used


def run(archive):
    protocol = json.loads((ROOT / "protocol.json").read_bytes())
    radio, site_limit, share = source_radio(archive, protocol)
    directory = ROOT / "results"
    problems = json.loads(gzip.decompress((directory / "problems.json.gz").read_bytes()))
    for key, problem in problems.items():
        canonical = (json.dumps(problem, sort_keys=True, separators=(",", ":")) + "\n").encode()
        if sha(canonical) != key:
            raise ValueError("Captured network bytes differ from stage identity")
    flows = {k: flow_balance(v) for k, v in problems.items()}
    stages = read_csv(directory / "stages.csv")
    snapshots = read_csv(directory / "snapshots.csv")
    expected = set(itertools.product(protocol["selection"], protocol["events"],
                                     protocol["seeds"], protocol["hours_since_event"]))
    observed = set()
    cases, violations = [], []
    n_sites = n_gateway = n_link = 0
    for idx, s in enumerate(snapshots):
        design, event, seed, hour = key = (s["design"], s["event"], int(s["seed"]), int(float(s["time_h"])))
        if key in observed:
            raise ValueError("Duplicate snapshot")
        observed.add(key)
        block = stages[4*idx:4*idx+4]
        if len(block) != 4 or any((r["design"], r["event"], int(r["seed"]), int(r["hour"])) != key for r in block):
            raise ValueError("Mismatched stage cohort")
        hashes = [r["problem"] for r in block]
        stages_here = [flows[k] for k in hashes]
        offered, caps = radio(event, seed, hour)
        admitted = {n: min(offered[n], caps[n]) for n in stages_here[0][0]}
        if any(round(admitted[n] * share["critical"] * SCALE) != c for n,c in stages_here[0][0].items()):
            raise ValueError("Source admission disagrees with captured critical offers")
        sinks = stages_here[1][1]
        local = {n: min(site_limit, admitted.get(n, 0) * share["cacheable"]) for n in sinks}
        for n, routed in sinks.items():
            excess = local[n] + routed/SCALE - site_limit
            n_sites += 1
            if excess > 1e-10:
                violations.append(dict(design=design, event=event, seed=seed, hour=hour, site=n,
                                       site_rating_gbps=site_limit, local_gbps=local[n], routed_gbps=routed/SCALE,
                                       excess_gbps=excess, overload_fraction=excess/site_limit))
        physical = Counter()
        gateways = Counter()
        for stage,(offers, targets, arcs) in enumerate(stages_here):
            physical.update({e:f for e,(_,f) in arcs.items()})
            if stage != 1:
                gateways.update(targets)
        n_gateway += len(gateways)
        n_link += len(physical)
        directed_over = max((v - stages_here[0][2][e][0] for e,v in physical.items()), default=0)
        gateway_over = max((v - 7*SCALE for v in gateways.values()), default=0)
        rate = [problems[k]["reported_units"]/SCALE for k in hashes]
        delivered = min(sum(admitted.values()), sum(rate) + sum(local.values()))
        cash = float(s["energy_kwh"])*0.14 + 6200 + min(12, max(0,float(s["gen_fuel_liters"])))*1.3
        econ = cash + max(0,sum(offered.values())-delivered)*3600*4*0.0025
        checks = [(sum(offered.values()), s["offered_gbps"]), (sum(admitted.values()), s["radio_admitted_gbps"]),
                  (delivered,s["delivered_gbps"]), (cash,s["cash_usd"]), (econ,s["economic_usd"])]
        if any(not math.isclose(v,float(recorded),rel_tol=0,abs_tol=1e-8) for v,recorded in checks):
            raise ValueError(f"Native snapshot stock, service or cost identity failed at {key}")
        cases.append(dict(design=design,event=event,seed=seed,hour=hour,stage_sha256=hashes,
                          offered_gbps=sum(offered.values()),admitted_gbps=sum(admitted.values()),
                          stage_routed_gbps=rate,sites=[dict(site=n,local_gbps=local[n],
                          routed_gbps=v/SCALE,headroom_gbps=site_limit-local[n]-v/SCALE) for n,v in sorted(sinks.items())],
                          delivered_gbps=delivered, largest_directed_edge_excess_units=max(0,directed_over),
                          largest_gateway_excess_units=max(0,gateway_over),energy_kwh=float(s["energy_kwh"]),
                          modeled_cash_usd=cash,modeled_economic_usd=econ))
    if expected != observed or len(stages) != 4*len(cases):
        raise ValueError("Native D28 comparison incomplete")
    return cases, dict(source_sha256=KERNEL,archive_sha256=protocol["archive_sha256"],cases=len(cases),
                       site_checks=n_sites,directed_link_checks=n_link,gateway_checks=n_gateway,
                       maximum_directed_link_excess_units=max(r["largest_directed_edge_excess_units"] for r in cases),
                       maximum_gateway_excess_units=max(r["largest_gateway_excess_units"] for r in cases),
                       historical_inputs_sha256={n:sha((directory/n).read_bytes()) for n in
                                                 ["problems.json.gz","stages.csv","snapshots.csv"]},
                       shared_cache_violations=violations)
