"""Reconstruct the learner's development decisions from paid observations alone."""
from functools import lru_cache
from itertools import combinations
from random import Random

from independent import TRIPLES
from laws import check, canonical, sha, FAMILIES, table, optimum, ints, seq


def same(actual, expected, field):
    check(canonical(actual) == canonical(expected), field)


@lru_cache(maxsize=1)
def universal():
    # Recompute the sequence of greedy edge additions by labeling connected
    # components independently for each competing pair of supports.
    edges = []
    for l, r in combinations(TRIPLES,2):
        edges.append([(x & l, 64 | (x & r)) for x in range(64)])
    trials = []
    for seed in range(32):
        priorities = list(range(64))
        Random(seed).shuffle(priorities)
        components = [list(range(128)) for e in edges]
        chosen = []
        while True:
            rewarded = [sum(c[i] != c[j] for c, (i,j) in zip(components, endpoints))
                        for endpoints in zip(*edges)]
            best = max(priorities, key=rewarded.__getitem__)
            if not rewarded[best]:
                break
            chosen.append(best)
            for c, e in zip(components, edges):
                i, j = map(c.__getitem__, e[best])
                if i != j:
                    c[:] = [i if value == j else value for value in c]
        trials.append(sorted(chosen))
    p = min(trials, key=lambda shots: (len(shots), shots))
    return dict(program=dict(features=None, probes=p), trials=trials, units=33)


def contrasts(tables, block):
    tests = []
    for k in range(6):
        bit = 1 << k
        changed = [[x-bit for x in range(64) if (x & bit) and t[x][block] != t[x-bit][block]]
                   for t in tables]
        tests.append(dict(column=k, changed=list(map(len, changed)),
                          witnesses=[next(iter(row), None) for row in changed]))
    mask = sum(1 << c["column"] for c in tests if any(c["changed"]))
    check(1 <= mask.bit_count() <= 3 and all(all(t["changed"]) or not any(t["changed"]) for t in tests),
          "unstable or unidentified response")
    graph = dict(version=1, features=list(range(6)), priority="first", effects=["local-cache"])
    absent = [i for i in range(6) if not (mask >> i & 1)]
    trail = []
    while absent:
        removed, absent = absent[:4], absent[4:]
        edit = dict(before=sha(graph), remove=removed, insert=[], priority="first")
        graph["features"] = sorted(set(graph["features"])-set(removed))
        undo = dict(before=sha(graph), remove=[], insert=removed, priority="first")
        trail.append(dict(edit=edit, undo=undo))
    check(sum(1 << i for i in graph["features"]) == mask)
    return dict(mask=mask, contrasts=tests, trail=trail)


def trials(masks):
    rng = Random(0)
    ids = list(range(64))
    candidates = []
    target = 1 << max(mask.bit_count() for mask in masks)
    rows = [{(i, x & mask) for i, mask in enumerate(masks)} for x in ids]
    for _ in range(24):
        rng.shuffle(ids)
        todo = set().union(*rows)
        chosen = []
        while todo:
            x = max(ids, key=lambda i: len(rows[i] & todo))
            todo -= rows[x]
            chosen.append(x)
        candidates.append(sorted(chosen))
        if len(chosen) == target:
            break
    return candidates


def synthesize(observations):
    evidence = [contrasts(observations,k) for k in range(6)]
    masks = [c["mask"] for c in evidence]
    runs = trials(masks)
    plan = dict(features=masks, probes=min(runs,key=lambda row:(len(row),row)))
    return dict(program=plan, origin=sha(observations), evidence=evidence, trials=runs,
                prediction="Recover every service reading with one shared subset of probes.")


def response(program, data, best, forecast):
    samples = [data[x] for x in program["probes"]]
    return dict(setting=best, forecast=forecast, observed=sha(samples), queries=len(samples))


def examine(observations, rule):
    receipts = []
    for data in observations:
        verify_rule(rule, data)
        r = response(rule, data, optimum(data), sha(data))
        receipts.append(dict(expected=r["forecast"], response=r, passed=True))
    return dict(passed=True, receipts=receipts)


def verify_rule(rule, data):
    check(set(rule) == {"features","probes"}, "program schema")
    probes = rule["probes"]
    check(0 < len(probes) <= 64 and probes == sorted(set(ints(probes,len(probes),0,63))),
          "probe validity")
    if rule["features"] is None:
        same(rule, universal()["program"], "unknown general rule")
        return
    for j,m in enumerate(ints(rule["features"],6,1,63)):
        projected = {x & m : data[x][j] for x in probes}
        check(1 <= m.bit_count() <= 3 and len(projected) == (1 << m.bit_count())
              and all(projected[x & m] == row[j] for x,row in enumerate(data)),
              "missing or contradictory projection")


def address(t):
    return t["family"], t["group"], t["site"]


def programs(seal, prior=None):
    g = seal["generation"]
    check(set(seal) == {"generation","development","previous","eligible","universal","domains"}
          and seal["eligible"] is True, "seal structure")
    check(type(g) is int and 1 <= g <= 3 and set(seal["domains"]) == set(FAMILIES), "campaign coverage")
    same(seal["universal"], universal(), "baseline synthesis")
    if prior is not None:
        check(prior["generation"]+1 == g, "parent generation")
        same(prior["universal"], seal["universal"], "changed comparator")
    for f in FAMILIES:
        row = seal["domains"][f]
        check(set(row) == {"parent","child","site","prior","proposal","validation","audit",
                           "units","cumulative","eligible"} and row["eligible"] is True
              and row["validation"]["passed"] is True and row["audit"]["passed"] is True,
              "invalid or unapproved plan")
        p, child = row["parent"], row["child"]
        site, prop = row["site"], row["proposal"]
        check(type(site) is int and site in range(3) and str(site) not in p and len(p) == g-1,
              "site order or reuse")
        check(set(p) <= set("012") and type(row["prior"]) is int and type(row["cumulative"]) is int)
        if prior is not None:
            same(p,prior["domains"][f]["child"],"incorrect parent")
            check(row["prior"] == prior["domains"][f]["cumulative"], "missing prior fee")
        check(33+(g-1)*434 <= row["prior"] <= 33+(g-1)*457, "prior fee")
        same(child,dict(p, **{str(site):prop["program"]}), "unrelated rule changed")
        check(1 <= len(prop["trials"]) <= 24 and type(row["units"]) is int
              and row["units"] == 433+len(prop["trials"]) and row["cumulative"] == row["prior"]+row["units"],
              "proposal fee")


def preparation(tasks, seal, prior):
    programs(seal, prior)
    check(seal["previous"] == sha(prior) and seal["development"] == sha(tasks), "lineage mismatch")
    check((prior is None) == (seal["generation"] == 1), "required previous seal")
    check(len(tasks) == 30*6, "development task count")
    jobs = {phase:[] for phase in ("proposal", "validation", "audit")}
    sorted_tasks = sorted(tasks, key=address)
    for i, f in enumerate(FAMILIES):
        row = seal["domains"][f]
        local = sorted_tasks[i*6:(i+1)*6]
        for j, task in enumerate(local):
            same(address(task), (f,j,row["site"]), "training identity")
        data = [table(t) for t in local]
        for t in data:
            optimum(t)
        proposal = synthesize(data[:2])
        same(row["proposal"], proposal, "induction or proposal history")
        jobs["proposal"].append(dict(tables=data[:2]))
        for phase, parts in (("validation",data[2:4]), ("audit",data[4:])):
            same(row[phase], examine(parts,proposal["program"]), "challenge result")
            jobs[phase].append(dict(tables=parts,program=proposal["program"]))
    return jobs

