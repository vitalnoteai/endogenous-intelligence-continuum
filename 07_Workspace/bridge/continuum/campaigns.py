"""EIC service planner. One nonadaptive batch, no task names or service laws.

An installation has six binary controls. Each of six outputs responds to
at most three controls. Which ones, the response functions, all the actual
losses and the feasible settings are unknown. The learned program stores
only the dependencies and a probe schedule. No observation survives a job.
"""
from functools import lru_cache
from itertools import combinations
from random import Random

from ..kit.engine import need, digest
from .generations import ancestor, revise, validate, _partition

SETTINGS = range(64)
PORTS = range(6)
SCOPES = tuple(sum(1 << j for j in cols) for cols in combinations(PORTS,3))


def _edges():
    # For each pair of possible projections, connect the two addresses that
    # would have to return identical readings after observing a setting.
    for u,v in combinations(SCOPES,2):
        yield ([x & u for x in SETTINGS], [64+(x & v) for x in SETTINGS],
               list(range(128)),16-(1 << (u & v).bit_count()))


def _advance(pending,x):
    remaining=[]
    for a,b,component,count in pending:
        i,j=component[a[x]],component[b[x]]
        if i!=j:
            count-=1
            if not count:
                continue
            for k,t in enumerate(component):
                if t==j:
                    component[k]=i
        remaining.append((a,b,component,count))
    return remaining


@lru_cache(maxsize=64)
def distinguishes(shots):
    pending=list(_edges())
    for x in shots:
        pending=_advance(pending,x)
    return not pending and all(len({x & u for x in shots})==8 for u in SCOPES)


def _universal(seed):
    order=list(SETTINGS)
    Random(seed).shuffle(order)
    pending=list(_edges())
    shots=[]
    while pending:
        benefit=[0]*64
        for a,b,component,_ in pending:
            for x in order:
                benefit[x]+=component[a[x]]!=component[b[x]]
        chosen=max(order,key=benefit.__getitem__)
        need(benefit[chosen]>0,"No distinguishing observation.")
        pending=_advance(pending,chosen)
        order.remove(chosen)
        shots.append(chosen)
    return sorted(shots)


def universal(packet):
    need(type(packet) is dict and not packet,"No service data allowed during baseline synthesis.")
    trials=[_universal(seed) for seed in range(32)]
    best=min(trials,key=lambda s:(len(s),s))
    need(distinguishes(tuple(best)),"Unidentified response model.")
    return dict(program=dict(features=None,probes=best),trials=trials,units=len(trials)+1)


def _observations(rows,n):
    need(type(rows) is list and len(rows)==n and
         all(type(r) is list and len(r)==6 and
             all(type(p) is list and len(p)==2 and type(p[0]) is int and 0<=p[0]<2**53
                 and type(p[1]) is int and p[1] in (0,1) for p in r) for r in rows),
         "Expected exactly the paid service readings.")


def check_program(program):
    need(type(program) is dict and set(program)=={"features","probes"},"Unknown program operation.")
    shots=program["probes"]
    need(type(shots) is list and 1<=len(shots)<=64 and all(type(i) is int and i in SETTINGS for i in shots)
         and sorted(set(shots))==shots,"Invalid or repeated probe.")
    masks=program["features"]
    if masks is None:
        need(distinguishes(tuple(shots)),"Ambiguous universal query set.")
    else:
        need(type(masks) is list and len(masks)==6 and
             all(type(m) is int and m in SETTINGS and 1<=m.bit_count()<=3 and
                 len({x & m for x in shots})==1<<m.bit_count() for m in masks),
             "Incomplete projection coverage.")
    return True


def _recover(column,shots,candidates):
    for mask in candidates:
        by_address={}
        for x,p in zip(shots,column,strict=True):
            if by_address.setdefault(x & mask,p)!=p:
                break
        else:
            return [by_address[x & mask] for x in SETTINGS]
    raise ValueError("None of the eligible hypotheses explains the readings.")


def reconstruct(program,rows):
    check_program(program)
    shots=program["probes"]
    _observations(rows,len(shots))
    scopes=program["features"]
    columns=[_recover(col,shots,SCOPES if scopes is None else [scopes[k]])
             for k,col in enumerate(zip(*rows,strict=True))]
    return [list(r) for r in zip(*columns,strict=True)]


def best_setting(table):
    # The choice of a legal plan depends entirely on measured responses.
    return min((x for x,r in enumerate(table) if not any(v for _,v in r)),
               key=lambda x:(sum(p[0] for p in table[x]),x),default=None)


def submit(job):
    need(type(job) is dict and set(job)=={"program","answers"},"Unknown solver input.")
    table=reconstruct(job["program"],job["answers"])
    return dict(setting=best_setting(table),forecast=digest(table),
                observed=digest(job["answers"]),queries=len(job["answers"]))


def _dev_tables(tables):
    need(type(tables) is list and len(tables)==2,"Require two separate development histories.")
    for table in tables:
        _observations(table,64)
        need(best_setting(table) is not None,"No feasible development service.")


def _specialize(tables,k):
    # A differing output with exactly one changed input is a witness that
    # the input is necessary. Keep both confirmations and counterexamples.
    contrasts=[]
    for col in PORTS:
        bit=1<<col
        differs=[[x for x in SETTINGS if not x & bit and t[x][k]!=t[x|bit][k]] for t in tables]
        contrasts.append(dict(column=col,changed=list(map(len,differs)),
                              witnesses=[r[0] if r else None for r in differs]))
    keep=[r["column"] for r in contrasts if any(r["changed"])]
    need(1<=len(keep)<=3,"Insufficient evidence or response outside the interface.")
    # Reuse the P7 reversible equality graph. An installation exposes six of
    # its coordinates. Multiple edits can be learned in one development round.
    graph=dict(ancestor(),features=list(PORTS))
    drop=[c for c in PORTS if c not in keep]
    trail=[]
    for j in range(0,len(drop),4):
        edit=dict(before=digest(graph),remove=drop[j:j+4],insert=[],priority="first")
        new=revise(graph,edit)
        undo=dict(before=digest(new),remove=[],insert=edit["remove"],priority=graph["priority"])
        need(revise(new,undo)==graph,"Non-reversible edit.")
        trail.append(dict(edit=edit,undo=undo))
        graph=new
    validate(graph)
    plan=_partition([[x>>c & 1 for c in PORTS] for x in SETTINGS],graph,"normal")
    mask=sum(1<<c for c in graph["features"])
    need(all(plan["order"][plan["owner"][x]]==x & mask for x in SETTINGS),"Projection disagreement.")
    return dict(mask=mask,contrasts=contrasts,trail=trail)


def _covers(masks):
    # Each trial builds a joint observation plan from the currently unmet
    # addresses. Tie order can affect which early choices block a short cover.
    demand=[sum(1<<(64*j+(x & m)) for j,m in enumerate(masks)) for x in SETTINGS]
    required=0
    for d in demand:
        required|=d
    minimum=max(1<<m.bit_count() for m in masks)
    order=list(SETTINGS)
    trials=[]
    rng=Random(0)
    for _ in range(24):
        rng.shuffle(order)
        left=required
        selected=[]
        while left:
            shot=max(order,key=lambda x:(left & demand[x]).bit_count())
            selected.append(shot)
            left &= ~demand[shot]
        trials.append(sorted(selected))
        if len(selected)==minimum:
            break
    return trials


def induce(packet):
    need(type(packet) is dict and set(packet)=={"tables"},"Unknown development input.")
    tables=packet["tables"]
    _dev_tables(tables)
    evidence=[_specialize(tables,k) for k in PORTS]
    masks=[item["mask"] for item in evidence]
    trials=_covers(masks)
    program=dict(features=masks,probes=min(trials,key=lambda s:(len(s),s)))
    prediction="Recover every service reading with one shared subset of probes."
    return dict(program=program,origin=digest(tables),prediction=prediction,
                evidence=evidence,trials=trials)


def examine(packet):
    need(type(packet) is dict and set(packet)=={"tables","program"},"Unknown challenge.")
    tables,program=packet["tables"],packet["program"]
    _dev_tables(tables)
    check_program(program)
    receipts=[]
    for t in tables:
        answers=[t[i] for i in program["probes"]]
        try:
            response=submit(dict(program=program,answers=answers))
        except ValueError:
            response=None
        receipts.append(dict(expected=digest(t),response=response,
                             passed=bool(response and response["forecast"]==digest(t)
                                         and response["setting"]==best_setting(t))))
    return dict(passed=all(t["passed"] for t in receipts),receipts=receipts)
