"""Learn a second search that can recover abstentions without replacing any existing fit."""
from .subgoals import infer,WIDTH,ROUNDS,BRANCH_LIMIT
from .practice import digest,stream,episode,compare
from .search import PARENT

# At most 14 leaves. The frontier joins leaves, itself, and up to one retained width.
MAX_VISITS=10*(14**2+(ROUNDS-1)*(WIDTH**2+2*WIDTH*(14+WIDTH)))


def checked(data,rules):
    answer,record=infer(data,rules)
    if record["visits"]>MAX_VISITS or record["branches"]>BRANCH_LIMIT:
        raise ValueError("Search exceeded its limits.")
    return answer,record


def guarded(data,schedule):
    if not 1<=len(schedule)<=2:
        raise ValueError("Expected one or two searches.")
    history=[]
    for rules in schedule:
        reply,trace=checked(data,rules)
        history.append(trace)
        if reply is not None:
            break
    return reply,history


def options(policy):
    alternatives=[None,[PARENT],policy["active"]]
    for generation in policy["generations"]:
        trial=[generation["rule"]]
        if trial not in alternatives:
            alternatives.append(trial)
    return alternatives


def observe(case):
    index,table,target,first,alternatives=case
    answer,trace=checked(table,first)
    initial=int(answer is not None and answer["predictions"]==target)
    stages=[]
    for plan in alternatives:
        reply=None
        extra=dict(visits=0,branches=0)
        if answer is None and plan:
            reply,extra=checked(table,plan)
        stages.append(dict(correct=initial if reply is None else int(reply["predictions"]==target),
                           calls=int(answer is None and bool(plan)),wrong=int(reply is not None and
                           reply["predictions"]!=target),visits=extra["visits"],branches=extra["branches"]))
    return dict(index=index,initial=initial,unresolved=answer is None,visits=trace["visits"],
                branches=trace["branches"],stages=stages)


def benchmark(tasks,first,alternatives,mapper=map):
    entries=[(i,d,y,first,alternatives) for i,(d,y) in enumerate(tasks)]
    observed=list(mapper(observe,entries))
    records=[]
    for j,rules in enumerate(alternatives):
        stages=[row["stages"][j] for row in observed]
        cases=[r["correct"] for r in stages]
        records.append(dict(extra=rules,cases=cases,passed=sum(cases),retries=sum(r["calls"] for r in stages),
                            visits=sum(r["visits"] for r in stages)+sum(r["visits"] for r in observed),
                            branches=sum(r["branches"] for r in stages)+sum(r["branches"] for r in observed),
                            wrong_retries=sum(r["wrong"] for r in stages)))
    return dict(corpus=digest(tasks),first=first,unresolved=[r["index"] for r in observed if r["unresolved"]],
                misleading=[r["index"] for r in observed if not r["unresolved"] and not r["initial"]],
                strategies=records)


def design(policy,retired,mapper=map):
    rng=stream(policy["seed"],"post-freeze validation")
    tasks=[episode(rng) for _ in retired["arms"]["breadth"]["cases"]]
    if digest(tasks)!=retired["data"]:
        raise ValueError("Development stream changed")
    findings=benchmark(tasks,[policy["incumbent"]],options(policy),mapper)
    records=findings["strategies"]
    if records[0]["cases"]!=retired["arms"]["breadth"]["cases"]:
        raise ValueError("Development comparison changed")
    best=min(records,key=lambda r:(-r["passed"],r["wrong_retries"],r["visits"]))
    schedule=[findings["first"]]+([best["extra"]] if best["extra"] else [])
    return dict(**findings,schedule=schedule,decision=digest(schedule),gain=compare(records[0],best))


def confirm(proposal,seed,count,mapper=map):
    schedule=proposal["schedule"]
    if proposal["decision"]!=digest(schedule):
        raise ValueError("Changed search")
    rng=stream(seed,"guard confirmation")
    tasks=[episode(rng) for _ in range(count)]
    outcomes=benchmark(tasks,schedule[0],[None,[PARENT],schedule[1] if len(schedule)>1 else None],mapper)
    base,control,chosen=outcomes["strategies"]
    change=compare(base,chosen)
    challenge=compare(control,chosen)
    accept=bool(change["gains"] and not change["losses"] and chosen["passed"]>control["passed"]
                and chosen["wrong_retries"]<=control["wrong_retries"])
    return dict(**outcomes,decision=digest(schedule),seed=seed,change=change,versus_control=challenge,
                retained=accept,active=schedule if accept else schedule[:1],rollback=schedule[:1])
