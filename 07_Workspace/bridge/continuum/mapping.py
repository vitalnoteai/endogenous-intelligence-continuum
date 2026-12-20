"""Directed role alignment, target-only falsification and execution of two acquired procedures."""
from ..kit.engine import digest, need
from .procedures import primitives, syntax, evaluate
from .representations import graph_check


def profile():
    return dict(roles=[dict(name="route",kind="selector",unit="bank-index",order=0),
                       dict(name="reader",kind="reader",unit="world-index",order=1)],
                edge=["route","reader"],scope="offline",version=1)


def align(spec):
    need(type(spec) is dict and set(spec)==set(profile()) and type(spec["version"]) is int and
         spec["version"]==1 and spec["scope"]=="offline","Unknown profile or unsupported scope.")
    roles = spec["roles"]
    need(type(roles) is list and len(roles)==2,"Incomplete role assignment.")
    assignments = []
    for ref in profile()["roles"]:
        matches = [r["name"] for r in roles if type(r) is dict and set(r)==set(ref) and
                   type(r["name"]) is str and 0<len(r["name"])<=80 and type(r["order"]) is int
                   and all(r[k]==ref[k] for k in ("order","unit","kind"))]
        need(len(matches)==1,"Untyped or ambiguous edge.")
        assignments.extend(matches)
    need(len(set(assignments))==2 and assignments==spec["edge"],"Reversed or aliased dependency.")
    return assignments


def match_stage(rows, pool, adapt):
    need(type(rows) is list and len(rows)==16 and type(pool) is list and len(pool)<=12,
         "Invalid target or library size.")
    for body in pool:
        syntax(body)
    need(len({digest(body) for body in pool})==len(pool),"Duplicate source method.")
    observed = set()
    for r in rows:
        need(type(r) is dict and set(r)=={"graph","label"} and type(r["label"]) is int and
             r["label"] in (0,1),"Missing or inconsistent measurement.")
        graph_check(r["graph"])
        token = digest(r["graph"])
        need(token not in observed,"Duplicate or conflicting evidence.")
        observed.add(token)
    need(all({r["label"] for r in block}=={0,1} for block in (rows[:12],rows[12:])),
         "Positive and negative controls required.")
    log, compatible, ranked = [], [], []
    for body in pool:
        answers = [evaluate(body,r["graph"]) for r in rows]
        for polarity in range(1+int(adapt)):
            failed = [i for i,(answer,r) in enumerate(zip(answers,rows))
                      if answer is None or answer ^ polarity != r["label"]]
            fit = sum(i<12 for i in failed)
            entry = dict(body=body,flip=polarity,fit_errors=fit,checks=failed)
            log.append(entry)
            ranked.append((fit,len(failed),len(log)-1))
            if not failed:
                compatible.append(entry)
    match = compatible[0] if len(compatible)==1 else None
    return dict(exact=len(compatible),selected=match,attempts=log,tests=16*len(pool),
                tentative=log[min(ranked)[2]] if ranked else None, evidence=digest(rows))


def bind(spec,calibration,bodies,*,adapt=True,pools=None):
    role_map = align(spec)
    need(type(calibration) is list and len(calibration)==2 and type(adapt) is bool,
         "Two independent calibration sets required.")
    left,right = pools if pools is not None else (bodies,bodies)
    stages = [match_stage(rows,pool,adapt) for rows,pool in zip(calibration,(left,right))]
    matches = [s["selected"] for s in stages]
    winners = [r["body"] if r else None for r in matches]
    flip = [r["flip"] if r else None for r in matches]
    trusted = all(matches) and winners[0]!=winners[1]
    return dict(concept="BCSO:0205", profile=spec, roles=role_map, stages=stages,
                scope="offline",trusted=trusted, maturity="TM2" if trusted else "TM1",
                loss="only a binary comparison survives",causal=False,
                P012="supported" if trusted else "unknown", programs=winners, flip=flip,
                boundary="BCSO:0213", counterexample=None if trusted else "BCSO:0212")


def transfer_fit(job):
    spec = job["spec"]
    result = bind(job["profile"],job["calibration"],[],adapt=spec["adapt"],pools=spec["pools"])
    if spec["tentative"] and not result["trusted"]:
        for i,stage in enumerate(result["stages"]):
            if stage["tentative"]:
                result["programs"][i]=stage["tentative"]["body"]
                result["flip"][i]=stage["tentative"]["flip"]
    return result


def transfer_apply(job):
    m = job["mapping"]
    losses = job["losses"]
    need(len(losses)==2 and all(len(r)==2 and all(type(x) is int and x>=0 for x in r)
         and r[0]!=r[1] for r in losses) and (losses[0][0]<losses[0][1])!=(losses[1][0]<losses[1][1]),
         "Unsupported service choices.")
    fallback = min(range(2),key=lambda k:losses[0][k]+losses[1][k])
    p = m["programs"]
    polarity = m["flip"]
    allow = m["trusted"] or job["tentative"]
    if not allow and all(p):
        p,polarity = [None,None],[None,None]
    banks,worlds,actions = [],[],[]
    for x in job["tests"]:
        need(type(x) is dict and set(x)=={"selector","banks"} and len(x["banks"])==2,"Invalid bank.")
        for g in (x["selector"],*x["banks"]):
            graph_check(g)
        bank = world = None
        if all(p) and allow:
            a = evaluate(p[0],x["selector"])
            if a is not None:
                bank = a ^ polarity[0]
                b = evaluate(p[1],x["banks"][bank])
                if b is not None:
                    world = b ^ polarity[1]
        actions.append(fallback if world is None else min(range(2),key=losses[world].__getitem__))
        banks.append(bank)
        worlds.append(world)
    return dict(programs=p,flip=polarity,banks=banks,worlds=worlds,actions=actions)
