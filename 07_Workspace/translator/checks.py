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


def all_classes():
    """Use the public binder. Perturb every class with all other goals held true."""
    from .model import translate
    from .operators import probes
    base, edits, goals, laws = {}, [], [], []
    for key, test in probes().items():
        label = "c"+key[-4:]
        mapping = {k:label+"_"+k for k in test["positive"]}
        laws.append([label,key,mapping])
        goals.append(label)
        base.update({mapping[k]:v for k,v in test["positive"].items()})
        diff = {mapping[k]:v for k,v in test["negative"].items() if test["positive"][k]!=v}
        require(len(diff)==1, "Expected a single-port change")
        edits.append(diff)
    base.update(ok=True,forbidden=False)
    needs = [dict(id="compute",deadline=1,units=1)]
    lots = [dict(id="pool",capacity=1,available=0,routes={"compute":0})]
    spec = dict(context="Formal conjunction of 880 independent questions",horizon=1,
                costs={},actions=[dict(id="admit",values={},lots=lots)],
                facts=dict(safety="ok",authority="ok",preconditions="ok",hard_contraindication="forbidden"),
                laws=laws,goals=goals)
    for i in range(0,len(goals),50):
        group = edits[i:i+50]
        changed = {k:base[k] for edit in group for k in edit}
        worlds = [dict(values={**changed,**edit},needs=needs) for edit in [{},*group]]
        out = translate(dict(spec,worlds=worlds,base={k:v for k,v in base.items() if k not in changed}))
        require(out["alternatives"][0]==["admit"] and len(out["modules"])==28,
                "Failed to join all class bindings")
        for j,(trial,) in enumerate(out["trials"][1:]):
            require(trial["blockers"]=={goals[i+j]:FALSE}, "Ineffective class "+goals[i+j])
    return len(goals)


def connected():
    """Exercise directed evidence with the actual graph shape and artificial endpoint roles."""
    from .logic import case, inputs
    d = registry()
    records, links = {}, []
    for key,row in d["classes"].items():
        records[key] = dict(type=key,id=key,context="graph test",time="t",origin="fixture",roles={},
            fields={k:[] if k.endswith("[]") else "fixture" for k in row["slots"]},
            evidence={k:dict(status=True,revision=row["sha256"],source="fixture") for k in row["clauses"]})
    witnesses = {k:truth(row["require"])[3] for k,row in d["relations"].items()}
    cross, parents = 0, 0
    for key,row in d["classes"].items():
        for e in row["edges"]:
            if e["relation"]=="is_a":
                require(e["target"]==row["ancestors"][0], "Wrong inheritance")
                parents += 1
                continue
            target = e["target"]
            cross += row["module"]!=d["classes"][target]["module"]
            r = d["relations"][e["relation"]]
            left,right = r["domain"][0],r["range"][0]
            records[key]["roles"][left] = "fixture"
            records[target]["roles"][right] = "fixture"
            links.append({"type":r["id"],"from":key,"to":target,"domain":left,"range":right,
                          "origin":"fixture","context":"graph test","facts":witnesses[r["id"]]})
    # Isolate connectivity. Test guarded activations separately in circuits().
    inputs_off = {k:False for row in d["axioms"].values() for k in inputs(row["when"])}
    result = case(inputs_off,records.values(),links)
    require(result["contract"]==TRUE and len(result["links"])==len(links), "Broken graph")
    hub = max(records,key=lambda k:len(d["classes"][k]["edges"]))
    record = records[hub]
    record["evidence"][next(iter(record["evidence"]))]["status"] = False
    result = case(inputs_off,records.values(),links)
    failed = sum(x["state"]!=TRUE for x in result["links"])
    require(failed>0 and all((hub in (x["source"],x["target"]))==(x["state"]==FALSE)
                             for x in result["links"]), "Lost or spurious propagation")
    return dict(parent_links=parents,role_links=len(links),cross_module_links=cross,
                populated_relations=len({x["type"] for x in links}),withdrawn_type=hub,affected_links=failed)


def perturbations():
    from .model import example, translate
    baseline = translate(example())
    require(baseline["state"]=="realized" and len(baseline["modules"])==28, "Application not realized")
    changes = [
        ("boundary","remote"), ("queue_limit",1), ("controller_limit",2), ("floor",2),
        ("effort_before",4), ("fault",True), ("age",2), ("retained",1),
        ("max_intensity",2), ("response_min",3), ("grant_end",1), ("end",4),
        ("supported_limit",3), ("latency",3), ("unit","time"), ("minimum_effect",3),
        ("loss_limit",4), ("route_delay",4), ("escape_routes",1), ("half_level",5),
        ("arrival_fraction",50), ("gain",2), ("trace_before",0), ("service_capacity",2),
        ("damage_rate",2), ("group_n",0), ("reference_n",7), ("closing",0)]
    evidence = {}
    for m, (k,v) in zip(registry()["modules"],changes,strict=True):
        spec = example()
        if k=="route_delay":
            for a in spec["actions"]:
                a["lots"][0]["routes"]["protected"] = v
        else:
            require(k in spec["base"], "Unknown perturbation")
            spec["base"][k] = v
        out = translate(spec)
        require(out["state"]=="infeasible" and not any(out["alternatives"]), "Unused input "+k)
        before, after = baseline["trials"][0][0], out["trials"][0][0]
        affected = {p:[before["trace"][p],after["trace"][p]] for p,ref in out["bindings"].items()
                    if registry()["classes"][ref]["module"]==m and before["trace"][p]!=after["trace"][p]}
        require(affected, "Missing local effect "+m)
        evidence[m] = dict(change={k:v}, affected=affected, blockers=after["blockers"])
    return evidence
