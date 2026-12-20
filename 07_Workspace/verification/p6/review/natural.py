"""Natural P5 coverage failures, independent finite search and statistical regrading."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import library, read, encode, predict
import p4_interpreter as pg

FAMILIES = ("D06", "D18", "D20", "D28")
ARMS = ("baseline", "sham", "reversed", "retry", "repair")
N = 128
M = 128
CATALOGUE = "c2d7f098c3eb384d00e766797ab83ac9ff43a7aa0e4a0dbae6cd1a03d7520e81"
check = pg.require


def digest(record):
    return sha256(encode(record)[:-1]).hexdigest()


def remedies():
    file = HERE/"eligible.json"
    check(sha256(file.read_bytes()).hexdigest() == CATALOGUE, "changed catalogue")
    eligible = read(file)
    active = library()
    archived = active+eligible
    check(len(set(map(digest, archived))) == len(archived) == 227, "source coverage")
    primitive = sorted(pg.programs(), key=digest)
    retry = primitive[:227]
    overlap = sum(p in retry for p in eligible)
    check(overlap == 86, "retry coverage drift")
    return active, retry, archived, eligible


def infer(rows, pool, count):
    # Both orientations share one execution. Satisfy the fit block before validation.
    survivors = []
    for candidate in pool:
        values = [predict(candidate, r["graph"], count, "fit" if i < 12 else "validate")
                  for i, r in enumerate(rows)]
        for polarity in (0, 1):
            correct = [x == (r["label"] ^ polarity) for x,r in zip(values, rows, strict=True)]
            if all(correct[:12]) and all(correct[12:]):
                survivors.append((candidate,polarity))
    return survivors[0] if len(survivors) == 1 else (None, None)


def search(calibration, tests, losses, pool):
    count = Counter()
    pair = [infer(rows, pool, count) for rows in calibration]
    (route, first), (reader, second) = pair
    ready = route is not None and reader is not None and route != reader
    prior = min(range(2), key=lambda j: losses[0][j] + losses[1][j])
    banks, worlds, actions = [], [], []
    for item in tests:
        bank, world = None, None
        if ready:
            i = predict(route, item["selector"], count, "test")
            if i is not None:
                bank = first ^ i
                j = predict(reader, item["banks"][bank], count, "test")
                if j is not None:
                    world = second ^ j
        banks.append(bank)
        worlds.append(world)
        actions.append(prior if world is None else int(losses[world][0] > losses[world][1]))
    check(count["fit_calls"]+count["validate_calls"] == len(pool)*32 and count["test_calls"] <= 16, "cap")
    return dict(programs=[route,reader], flip=[first,second], actions=actions, banks=banks, worlds=worlds), count


def reference(cases):
    active, retry, archived, _ = remedies()
    decisions, meter = [], {k: Counter() for k in ("baseline","retry","repair")}
    for case in cases:
        pg.exact(case, ("domain","group","calibration","tests","losses"))
        arms = {}
        for name, pool in (("baseline",active),("retry",retry),("repair",archived)):
            arms[name], charge = search(case["calibration"], case["tests"], case["losses"], pool)
            meter[name].update(charge)
        arms["sham"] = arms["reversed"] = arms["baseline"]
        decisions.append(dict(domain=case["domain"],group=case["group"],arms=arms))
    return decisions, meter


def lower(n, k):
    return Fraction(sum(comb(n, j) for j in range(k+1)), 2**n)


def contrast(rows, a, b, margin):
    differences = [Fraction(line["errors"][a]-line["errors"][b], 8) for line in rows]
    n = len(rows)
    passed = sum(v > margin for v in differences)
    k = max((j for j in range(1,n+1) if lower(n,j-1) <= Fraction(1,40*M)), default=0)
    ordered = sorted(differences)
    p = lower(n, n-passed)
    return dict(a=a, b=b, n=n, median=float(median(ordered)), wins=passed,
                ties=differences.count(0), negative=sum(v < 0 for v in ordered),
                margin=float(margin), lower=float(ordered[k-1]) if k else None,
                upper=float(ordered[-k]) if k else None, ranks=[k,n+1-k] if k else None,
                p=float(p), passed=bool(n == N and k and p <= Fraction(1,20*M) and ordered[k-1] > margin))


def score(cases, keys, records, reference_records, replay, pilot=False):
    expected = [(d, i) for d in FAMILIES for i in range((24 if pilot else N)//4)]
    _, _, _, catalogue = remedies()
    families = {domain:{name:Counter() for name in ARMS} for domain in FAMILIES}
    outcomes, summary = [], {name:Counter() for name in ARMS}
    for (domain,i), case,key,record,ref,older in zip(expected,cases,keys,records,reference_records,replay, strict=True):
        for obj in (case,key,record,ref,older):
            check(obj["domain"] == domain and type(obj["group"]) is int and obj["group"] == i, "roster")
        pg.exact(record, ("domain","group","arms"))
        pg.exact(record["arms"], ARMS)
        pg.exact(key, ("domain","group","source","flip","worlds"))
        check(older["trusted"] is False and older["calibration_runs"] == 384 and
              older["stage_matches"] == [0,0], "natural failure absent")
        check(encode(older["decision"]) == encode(ref["arms"]["baseline"]), "deployed P5 differs")
        repair = ref["arms"]["repair"]
        check(repair["programs"] == [catalogue[k] for k in key["source"]]
              and repair["flip"] == key["flip"] and repair["worlds"] == key["worlds"], "repair oracle")
        line, errors = {}, {}
        for name, val in record["arms"].items():
            check(encode(val) == encode(ref["arms"][name]), f"unexpected {domain}/{i} {name} response")
            cost = 0
            counts = Counter(groups=1, uses=int(all(val["programs"])),
                             partial=int(sum(v is not None for v in val["programs"]) == 1))
            for action,world in zip(val["actions"], key["worlds"],strict=True):
                row = case["losses"][world]
                diff = row[action]-min(row)
                counts.update(decisions=1, errors=int(diff>0), excess=diff)
                cost += row[action]
            if name in ("baseline","sham","reversed"):
                check(counts["errors"] == 4, "expected four strict prior errors")
            if name == "repair":
                check(not counts["errors"], "remaining service error")
            families[domain][name].update(counts)
            summary[name].update({k:v for k,v in counts.items() if k!="excess"})
            line[name] = cost
            errors[name] = counts["errors"]
        outcomes.append(dict(domain=domain,group=i,errors=errors,native_costs=line))
    tests = {name: contrast(outcomes,name,"repair",Fraction(1,10)) for name in ARMS if name!="repair"}
    for name in ("sham","reversed"):
        tests[name+"_lower"] = contrast(outcomes,name,"baseline",Fraction(-1,20))
        tests[name+"_upper"] = contrast(outcomes,"baseline",name,Fraction(-1,20))
    return dict(groups=len(outcomes), tests=tests, totals=summary, by_family=families, lineages=outcomes, M=M,
                scale="wrong-choice fraction per lineage", score=(
                    "PILOT" if pilot else "PASS" if all(t["passed"] for t in tests.values()) else "HOLD"))


def run(folder, previous, decisions, output):
    cases = read(folder/"input.json")
    ref, charged = reference(cases)
    pilot = decisions is None
    answer = score(cases, read(folder/"key.json"), ref if pilot else read(decisions), ref, read(previous), pilot)
    answer.update(counters=charged, references_sha256=sha256(encode(ref)).hexdigest())
    output.write_bytes(encode(answer))
    print(answer["score"], answer["totals"], "retry wins", answer["tests"]["retry"]["wins"])
    check(answer["score"] != "HOLD", "statistical rejection")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_dir", type=Path)
    p.add_argument("previous", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--decisions", type=Path)
    args = p.parse_args()
    run(args.input_dir, args.previous, args.decisions, args.output)
