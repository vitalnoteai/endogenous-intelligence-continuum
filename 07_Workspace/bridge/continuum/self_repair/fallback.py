"""Learn a bounded second-line search from the retained rule's own misses.

Generate candidate sequences from the signed-off development history only.
No named domains, test outcomes from reviewers or case dispatch enter the worker.
"""
from itertools import permutations
from .practice import digest,episode,stream,compare
from .search import solve

CAP=23000


def attempt(data,rule,width=7):
    reply,trace=solve(data,rule,width=width,rounds=3,branches=False)
    return reply,trace["expanded"]


def apply(data,rules):
    if not 1<=len(rules)<=3:
        raise ValueError("Search schedule exceeds the three-pass budget")
    visits=0
    trials=[]
    for rule in rules:
        answer,n=attempt(data,rule)
        visits+=n
        trials.append(dict(rule=rule,visits=n,fit=answer is not None))
        if visits>CAP:
            raise ValueError("Visit cap exceeded")
        if answer:
            return answer,trials
    return None,trials


def observations(rule,tasks,width=7):
    trials=[]
    for data,truth in tasks:
        reply,n=attempt(data,rule,width)
        trials.append((int(reply is not None and reply["predictions"]==truth),reply is not None,n))
    return trials


def chain(sequence,results):
    cases,work,paths=[],0,[0]*len(sequence)
    for i in range(len(results[0])):
        visits=0
        for step,j in enumerate(sequence):
            hit,fit,n=results[j][i]
            paths[step]+=1
            visits+=n
            if fit:
                break
        if visits>CAP:
            raise ValueError("Search trace exceeds the fixed budget")
        cases.append(hit)
        work+=visits
    return dict(cases=cases,passed=sum(cases),visits=work,calls=paths)


def propose(record):
    """Use the previous transfer batch as retired training data to discover complementary searches."""
    rng=stream(record["seed"],"fresh")
    retired=[episode(rng) for _ in record["after"]["cases"]]
    if digest(retired)!=record["test"]:
        raise ValueError("Retired task provenance changed")
    rules=[row["rule"] for row in record["ledger"]]
    results=[observations(r,retired) for r in rules]
    if chain([rules.index(record["active"])],results)["cases"]!=record["after" if record["retained"] else "before"]["cases"]:
        raise ValueError("Failed to replay prior capability")
    head=rules.index(record["active"])
    start=chain([head],results)
    misses=[i for i,(correct,fit,_) in enumerate(results[head]) if not correct and not fit]
    wrong=[i for i,(correct,fit,_) in enumerate(results[head]) if not correct and fit]
    # A training-perfect answer can still be ambiguous. An abstention can safely trigger another search.
    menu=[j for j in range(len(rules)) if j!=head and any(results[j][i][0] for i in misses)]
    roster=[]
    for depth in range(3):
        for suffix in permutations(menu,depth):
            order=[head,*suffix]
            trace=chain(order,results)
            roster.append(dict(order=order,hits=trace["passed"],visits=trace["visits"]))
    best=min(roster,key=lambda row:(-row["hits"],row["visits"],len(row["order"])))
    extended=chain(best["order"],results)
    plan=[rules[j] for j in best["order"]]
    return dict(parent_digest=digest(record),misses=misses,ambiguous=wrong,
                plans=roster,selected=plan,observed=compare(start,extended),
                forecast="Recover more held-out projects with no removed success relative to the retained narrow rule.",
                decision=digest(plan))


def validate(record,proposal,seed,count):
    if proposal["parent_digest"]!=digest(record) or digest(proposal["selected"])!=proposal["decision"]:
        raise ValueError("Candidate changed")
    rng=stream(seed,"replication")
    tasks=[episode(rng) for _ in range(count)]
    rules=proposal["selected"]
    results=[observations(r,tasks) for r in rules]
    old=chain([0],results)
    fixed=chain(range(len(rules)),results)
    wide=chain([0],[observations(record["active"],tasks,width=19)])
    change=compare(old,fixed)
    keep=bool(change["gains"] and not change["losses"])
    return dict(seed=seed,count=count,commitment=proposal["decision"],tests=digest(tasks),limit=CAP,
                single=old,wider=wide,composed=fixed,change=change,against_wide=compare(wide,fixed),
                retained_for_recovery=keep,active=rules if keep else [record["active"]],
                rollback=[record["active"]])
