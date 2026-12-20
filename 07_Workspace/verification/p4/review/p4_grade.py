"""Regrade P4 calibration outcomes and group comparisons. Standalone standard library."""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
INTERPRETER = "9b278e371f1c96024d7176328818cbdeecf9092a6f0657cfe6cfc86f03325131"
SERVICE = "4e54eb84afde80edefe4d75c141200b9ef34dd18518120d914fa144d4d57bd91"
ARMS = ("original","old","raw","representation","procedure","disabled","substitute",
        "restored","full","withheld","conventional")
FULL_REQUIRED = ("full","restored","withheld")
CONTROLS = tuple(a for a in ARMS if a not in ("full","restored","conventional"))
PARTS = ("A","B","C")
BLOCK = 64
N, M, PER_GROUP = BLOCK*len(PARTS), 128, 24
GAIN, TOL = Fraction(1,25), Fraction(1,50)
ALPHA = Fraction(1,20*M)


def check(value, message):
    if not value:
        raise ValueError(message)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def module(filename, required):
    path = HERE / filename
    check(digest(path.read_bytes()) == required, "independent code changed " + filename)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


s = module("regrade.py", SERVICE)
p = module("p4_interpreter.py", INTERPRETER)


def bits(items, size):
    p.vector(items, size)
    for b in items:
        p.number(b, 0, 1)


def upper_tail(successes):
    return Fraction(sum(math.comb(N,j) for j in range(successes,N+1)), 1 << N)


CRITICAL = next(i for i in range(N+1) if upper_tail(i) <= ALPHA/2)
SIGN_ONLY = next(i for i in range(N+1) if upper_tail(i) <= ALPHA)
LOW_RANK = N+1-CRITICAL


def power(probability):
    return sum(math.comb(N,j)*probability**j*(1-probability)**(N-j)
               for j in range(CRITICAL,N+1))


def design():
    lo, hi = .5, 1.
    for _ in range(54):
        m = (lo+hi)/2
        if power(m) >= .9:
            hi = m
        else:
            lo = m
    return dict(groups=N, partitions=list(PARTS), groups_per_partition=BLOCK,
                comparisons_allowance=M, alpha=float(ALPHA),
                equal_tail_each=float(ALPHA/2), median_interval_ranks=[LOW_RANK,CRITICAL],
                strict_successes_for_sign_test=SIGN_ONLY, strict_successes_for_both=CRITICAL,
                strict_probability_required_for_90pct_directional_power=hi,
                design_alternative=.675, directional_power_at_design=power(.675),
                pilot_weakest_fraction="23/32", directional_power_at_0_65=power(.65))


def contrast(totals, comparator, candidate, threshold, direction=1):
    # Direction +1 demands comparator minus candidate > threshold.
    # Direction -1 demands comparator minus candidate < threshold.
    raw = [x[comparator]-x[candidate] for x in totals]
    ordered = sorted(Fraction(v, PER_GROUP) for v in raw)
    check(len(raw) == N, "incorrect comparison denominator")
    low, high = ordered[LOW_RANK-1], ordered[CRITICAL-1]
    wins = sum(direction*(x-threshold)>0 for x in ordered)
    prob = upper_tail(wins)
    endpoint = low if direction == 1 else high
    passed = prob <= ALPHA and direction*(endpoint-threshold)>0
    return dict(comparator=comparator, candidate=candidate,
                direction="above" if direction==1 else "below", threshold=float(threshold),
                strict_successes=wins, equal_threshold=ordered.count(threshold),
                favorable=sum(v>0 for v in raw), tied=raw.count(0), unfavorable=sum(v<0 for v in raw),
                mean_difference=float(Fraction(sum(raw),N*PER_GROUP)),
                median_interval=[float(low),float(high)], median_interval_exact=[str(low),str(high)],
                binomial_tail=float(prob), binomial_tail_exact=str(prob), passed=passed,
                difference_numerators_over_24=raw)


def decisions(totals):
    out = {arm:contrast(totals,arm,"full",GAIN) for arm in CONTROLS}
    out["conventional_harm"] = contrast(totals,"conventional","full",-TOL)
    out["restored_lower"] = contrast(totals,"restored","full",-TOL)
    out["restored_upper"] = contrast(totals,"restored","full",TOL,-1)
    out["disabled_vs_raw_upper"] = contrast(totals,"raw","disabled",GAIN,-1)
    return out


def native(task, plan):
    p.vector(plan,5)
    if task["kind"] == "tank":
        check(all(type(x) is int and x in task["flows"] for x in plan), "illegal pump setting")
        cost = s.water(task,plan)
    else:
        jobs = {j["id"]:j for j in task["jobs"]}
        check(all(type(x) is str for x in plan) and set(plan)==set(jobs), "job set mismatch")
        cost = s.jobs(task,[jobs[x] for x in plan])
    check(cost is not None, "service violation")
    return cost


def validate_training(records):
    p.vector(records,32)
    for r in records:
        p.exact(r,("graph","label"))
        p.validate_graph(r["graph"])
        p.number(r["label"],0,1)


def fits(program, records):
    return sum(p.interpret(program,r["graph"])["label"] == r["label"] for r in records)


def old_vector(graph):
    entries = []
    for i, values in enumerate(graph["values"]):
        entries.extend(values + [link[i] for link in graph["links"]])
    entries.extend([0]*(70-len(entries)))
    return entries


def representation(graph, parents):
    nodes = graph["values"]
    features = []
    for parent in parents:
        for link in p.interpret(parent,graph)["paths"]:
            pairs = sorted((nodes[i][parent["a"]],nodes[j][parent["b"]]) for i,j in enumerate(link))
            for x,y in pairs:
                features.extend((x,y))
            features.extend([0] * (2*(14-len(pairs))))
    return features


def nearest(training, graphs, transform):
    examples = [(transform(r["graph"]), r["label"]) for r in training]
    labels = []
    for q in graphs:
        u = transform(q)
        distances = [sum(abs(x-y) for x,y in zip(u,v,strict=True)) for v,_ in examples]
        labels.append(examples[distances.index(min(distances))][1])
    return labels


def orientations(test_graphs):
    out = []
    for t in test_graphs:
        out.append(t)
        out.append(dict(values=t["values"], links=list(reversed(t["links"]))))
    return out


def decode(predictions, measurement, calls, prior):
    # Absence of a reading or either tie leaves both service worlds equally likely.
    probe = predictions[0]
    return [prior if (not calls or probe is None or item is None) else measurement ^ probe ^ item
            for item in predictions[1:]]


def check_group(task, key, parent_row, candidate):
    d = task["domain"]
    p.vector(task["worlds"],2)
    p.vector(task["plans"],2)
    p.vector(task["sources"],3)
    p.vector(parent_row["programs"],3)
    for world in task["worlds"]:
        check(s.validate_task(world,d) is None, "incomplete service world")
    matrix = [[native(world,a) for a in task["plans"]] for world in task["worlds"]]
    check(matrix[0][0] < matrix[0][1] and matrix[1][1] < matrix[1][0], "wrong service orientation")
    prior = min(range(2), key=lambda i: matrix[0][i]+matrix[1][i])
    parents = parent_row["programs"]
    for i, (train,parent) in enumerate(zip(task["sources"],parents,strict=True)):
        validate_training(train)
        check(fits(parent,train) == 32, f"source program {i} fails its own training set")
    train = task["target"]
    validate_training(train)
    p.vector(task["tests"],6)
    graphs = [task["probe"]] + orientations(task["tests"])
    for graph in graphs:
        p.validate_graph(graph)
    p.number(key["probe"],0,1)
    bits(key["tests"],6)
    truth = [key["probe"]] + [b ^ swap for b in key["tests"] for swap in (0,1)]
    world_ids = [[truth[0]^m^item for item in truth[1:]] for m in (0,1)]
    check(sum(map(sum,world_ids))==12, "unbalanced world outcomes")
    p.exact(candidate["arms"], ARMS)
    old_labels = nearest(train,graphs,old_vector)
    learned_labels = nearest(train,graphs,lambda graph: representation(graph,parents))
    cache = {}
    out = dict(group=task["group"],cost_matrix=matrix,uniform_prior_plan=prior,
               minimum_sum=12*(matrix[0][0]+matrix[1][1]), losses={}, mistakes={}, calls={},
               target_fits={}, program_labels_matching_key={})
    for name in ARMS:
        a = candidate["arms"][name]
        p.exact(a,("program","actions","calls"))
        p.vector(a["actions"],2)
        bits(a["calls"],2)
        check(a["calls"][0] == a["calls"][1], f"{name} conditions a call on an unseen response")
        if name in ("original","withheld"):
            check(a["calls"] == [0,0], f"{name} must have no observations")
        if name in ("full","restored"):
            check(a["calls"] == [1,1], f"{name} missing calibration")
        code = a["program"]
        if code is not None:
            p.validate_program(code)
            program_key = s.canonical(code)
            if program_key not in cache:
                cache[program_key] = (fits(code,train),[p.interpret(code,q)["label"] for q in graphs])
            agreements, labels = cache[program_key]
            out["target_fits"][name] = agreements
            out["program_labels_matching_key"][name] = sum(x==y for x,y in zip(labels,truth))
            if name in FULL_REQUIRED:
                check(agreements==32 and None not in labels,f"{name} target training or tie")
                check(labels==truth, f"{name} program does not reproduce the raw key")
        else:
            check(name not in FULL_REQUIRED, f"required {name} program missing")
            labels = {"old":old_labels,"representation":learned_labels}.get(name, [None]*13)
        if name in ("original","old","representation"):
            check(code is None, f"unexpected program on {name}")
        if name in ("old","representation"):
            check(a["calls"] == [1,1], f"{name} missing calibration")
        loss = wrong = 0
        for m, branch in enumerate(a["actions"]):
            bits(branch,12)
            replay = decode(labels,m,a["calls"][m],prior)
            check(replay==branch, f"{name} action mismatch for reading {m}")
            for actual_world, plan in zip(world_ids[m],branch,strict=True):
                loss += matrix[actual_world][plan]
                wrong += int(plan != actual_world)
        out["mistakes"][name] = wrong
        out["calls"][name] = sum(a["calls"])
        out["losses"][name] = loss
        check(loss >= out["minimum_sum"], "impossible apparent gain")
    return out


def index(rows, fields):
    p.vector(rows,BLOCK*len(s.SERVICES))
    by_key = {}
    for r in rows:
        p.exact(r, ("domain","group",*fields))
        check(r["domain"] in s.SERVICES, "unknown service")
        p.number(r["group"],0,BLOCK-1)
        k = r["domain"],r["group"]
        check(k not in by_key, "duplicate service and group")
        by_key[k] = r
    return by_key


def index_part(task_rows, key_rows, parent_rows, decision_rows):
    tasks = index(task_rows,("worlds","plans","sources","target","probe","tests"))
    keys = index(key_rows,("probe","tests"))
    parents = index(parent_rows,("programs",))
    submitted = index(decision_rows,("arms",))
    check(list(tasks) == list(keys), "out-of-order keys")
    return tasks,keys,parents,submitted


def grade(partitions):
    check(set(partitions)==set(PARTS), "all three registered partitions required")
    tables = {name:index_part(*partitions[name]) for name in PARTS}
    seen = set()
    report = {}
    for domain in s.SERVICES:
        groups = []
        for seq in range(N):
            part, i = PARTS[seq//BLOCK],seq%BLOCK
            tasks,keys,parents,submitted = tables[part]
            k = domain,i
            data = tasks[k]
            signature = digest(s.canonical([data["sources"],data["target"],data["probe"],data["tests"]]).encode())
            check(signature not in seen, "duplicate graph lineage")
            seen.add(signature)
            try:
                groups.append(dict(partition=part,**check_group(data,keys[k],parents[k],submitted[k])))
            except (ValueError,KeyError,IndexError,TypeError) as exc:
                raise ValueError(f"partition {part} {domain} group {i}: {exc}") from exc
        contrasts = decisions([r["losses"] for r in groups])
        methods = {}
        for name in ARMS:
            costs = sum(g["losses"][name] for g in groups)
            regret = costs-sum(g["minimum_sum"] for g in groups)
            methods[name] = dict(total_loss=costs, mean_per_decision=costs/(N*PER_GROUP),
                                 total_regret=regret, wrong_plans=sum(g["mistakes"][name] for g in groups),
                                 reads_across_both_branches=sum(g["calls"][name] for g in groups))
        report[domain] = dict(passed=all(x["passed"] for x in contrasts.values()), methods=methods,
                              contrasts=contrasts, groups=groups, unit="kWh" if domain=="D04" else "late minutes")
    return {"comparison_checks_passed":all(v["passed"] for v in report.values()),
            "scope":"Paired service outcomes and independent program replay only. Production, pilot and access controls are separate.",
            "design":design(), "services":report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    locations = parser.add_mutually_exclusive_group(required=True)
    locations.add_argument("--partition", nargs=5, action="append",
                           metavar=("NAME","INPUT","KEYS","PARENTS","DECISIONS"),
                           help="repeat once for A, B and C, each with its four paths")
    locations.add_argument("--root", type=Path,
                           help="folder containing A, B and C with the four named JSON files in each")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    fields = ("input","keys","parents","decisions")
    sets = args.partition
    if args.root:
        sets = [[name] + [args.root/name/(item+".json") for item in fields] for name in PARTS]
    payload, hashes = {}, {}
    for name, *paths in sets:
        check(name in PARTS and name not in payload, "unknown or repeated partition")
        payload[name], hashes[name] = [], {}
        for key,path in zip(fields,paths,strict=True):
            data, sha = s.read(Path(path))
            payload[name].append(data)
            hashes[name][key] = sha
    result = grade(payload)
    hashes.update(service=SERVICE, interpreter=INTERPRETER, grader=digest(Path(__file__).read_bytes()))
    result["sha256"] = hashes
    text = json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n"
    if args.out:
        args.out.write_bytes(text.encode("ascii"))
        print("Comparison checks passed",result["comparison_checks_passed"])
    else:
        print(text,end="")
    if not result["comparison_checks_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (TypeError,ValueError,IndexError,KeyError,OSError,EOFError) as exc:
        sys.exit(f"HOLD {exc}")
