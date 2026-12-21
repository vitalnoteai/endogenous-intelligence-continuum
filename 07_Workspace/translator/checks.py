"""Independent small-model checks. No expected action appears in the translator."""
from itertools import combinations, product
from random import Random

from .finite import reserve, synthesize, apply
from .logic import TRUE, FALSE, CONFLICT, UNKNOWN, evaluate, expression, instance, edge
from .proof import truth
from .records import registry, require


def circuits():
    d, count = registry(), 0
    signatures = 0
    for group in ("relations","axioms","predicates"):
        for key, row in d[group].items():
            formula = expression(row)
            names, n, bits, yes, no = truth(formula)
            for j in range(n):
                env = {k:bool(j & (1 << i)) for i,k in enumerate(names)}
                require(evaluate(formula, env) == (TRUE if bits & (1 << j) else FALSE), "Circuit " + key)
            count += n
            if group == "relations":
                src, dst = row["domain"][0], row["range"][0]
                ends = {"s":dict(state=TRUE,roles={src:"s1"}), "d":dict(state=TRUE,roles={dst:"s2"})}
                link = {"from":"s","to":"d","type":key,"origin":"check","context":"test","facts":yes,
                        "domain":src,"range":dst}
                require(edge(link, ends)["state"] == TRUE, "Directed positive " + key)
                require(edge(dict(link,facts=no), ends)["state"] == FALSE, "Directed negative " + key)
                for bad in (dict(link,domain="!"), dict(link,range="!"), dict(link,to="missing")):
                    try:
                        edge(bad, ends)
                    except ValueError:
                        continue
                    raise ValueError("Bad signature admitted " + key)
                signatures += 1
    return dict(boolean_valuations=count, directed_signatures=signatures)


def declarations():
    d = registry()
    # Isolate the class layer, holding the separately checked rule inputs fixed.
    checks = {k:dict(state=TRUE,mode=v["mode"]) for k,v in d["axioms"].items()}
    fields, clauses, mandatory = 0, 0, 0
    for key, row in d["classes"].items():
        slots = {k:[] if k.endswith("[]") else "sample" for k in row["slots"]}
        ev = {k:dict(status=True, revision=row["sha256"], source="fixture") for k in row["clauses"]}
        item = dict(type=key, id="i", origin="test", time="0", context="test", fields=slots,evidence=ev)
        require(instance(item, checks)["state"] == TRUE, "Positive " + key)
        for f in row["slots"]:
            value = slots.pop(f)
            require(instance(item, checks)["state"] == UNKNOWN, "Missing " + key + " " + f)
            slots[f] = value
            fields += 1
        for k, v in ev.items():
            for change, expected in ((dict(status=False),FALSE),(dict(status=CONFLICT),CONFLICT),
                                     (dict(revision="old"),UNKNOWN),(dict(source=""),UNKNOWN)):
                ev[k] = dict(v,**change)
                require(instance(item, checks)["state"] == expected, "Clause " + key + " " + k)
            ev[k] = v
            clauses += 1
        for k in row["axioms"]:
            if checks[k]["mode"] == "must":
                bad = {**checks, k:dict(mode="must", state=FALSE)}
                require(instance(item, bad)["state"] == FALSE, "Ignored rule " + key + " " + k)
                mandatory += 1
    return dict(class_contracts=len(d["classes"]), slot_omissions=fields, clauses=clauses,
                clause_mutations=clauses*4, mandatory_bindings=mandatory)


def allocations():
    # Enumerate all ways to spend at most two units from each of two lots.
    count = 0
    for a,b,x,y in product(range(3),repeat=4):
        for mask in range(16):
            lots = [dict(id=str(j),capacity=n,available=j,routes={
                    k:(0 if mask & 1 << (2*j+i) else 3) for i,k in enumerate("xy")})
                    for j,n in enumerate((a,b))]
            needs = [dict(id=k,units=n,deadline=2) for k,n in zip("xy",(x,y))]
            out = reserve(lots, needs, 2)
            best = max(sum(f) for f in product(*(range(3) if mask & 1 << i else [0] for i in range(4)))
                       if f[0]+f[1] <= a and f[2]+f[3] <= b and f[0]+f[2] <= x and f[1]+f[3] <= y)
            require(best == out["delivered"] == out["cut"]["capacity"] and
                    out["feasible"] == (best == x+y), "Flow disagreement")
            flow = out["flows"]
            for lot in lots:
                sent = [f for f in flow if f["lot"] == lot["id"]]
                require(sum(f["units"] for f in sent) <= lot["capacity"] and
                        all(lot["routes"][f["need"]] == 0 for f in sent), "Misrouted flow")
            require(sum(f["units"] for f in flow) == best, "Incorrect flow total")
            for job in needs:
                require(sum(f["units"] for f in flow if f["need"] == job["id"]) <= job["units"], "Overflow")
            count += 1
    return count


def decisions(count=512, seed=903):
    rng = Random(seed)
    tally = {}
    for _ in range(count):
        keys = list("abcdef"[:rng.randrange(7)])
        cost = {k:rng.randrange(4) for k in keys}
        trials = [{k:rng.randrange(3) for k in keys} for i in range(rng.randint(1,10))]
        actions = ["x","y","z"]
        options = [{k for k in actions if rng.randrange(2)} for row in trials]
        possible = []
        for n in range(len(keys)+1):
            for subset in combinations(keys, n):
                groups = {}
                for trial, opt in zip(trials, options):
                    values = tuple(trial[k] for k in subset)
                    groups.setdefault(values, set(actions)).intersection_update(opt)
                if all(groups.values()):
                    possible.append((sum(cost[k] for k in subset),n,list(subset)))
        out = synthesize(trials,options,cost,actions)
        state = out["state"]
        tally[state] = tally.get(state,0)+1
        if possible:
            require(state == "realized" and (out["cost"],len(out["measurements"]),out["measurements"])
                    == min(possible), "Observation search disagreement")
            for t, opts in zip(trials, options):
                require(apply(out["policy"], {k:t[k] for k in out["measurements"]}) in opts, "Unrealizable")
        else:
            require(state == ("indistinguishable" if all(options) else "infeasible"), "Bad counterexample")
            bad = out["witness"]
            require(not set.intersection(*(options[i] for i in bad)), "Witness has a solution")
            if all(options):
                require(all(trials[i] == trials[bad[0]] for i in bad), "Witness is distinguishable")
    return tally
