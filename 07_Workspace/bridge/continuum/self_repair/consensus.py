"""Learn whether to trust a recovered answer. Never replace a first-stage fit."""
from collections import Counter
from itertools import combinations
from .guard import checked
from .practice import digest,stream,episode
from .revision import size
from .search import PARENT


def searches(proposal,policy):
    paths=[]
    for rules in [[PARENT],*proposal["schedule"][1:],policy["active"],
                  *[[r["rule"]] for r in policy["generations"]]]:
        if rules not in paths and rules!=proposal["first"]:
            paths.append(rules)
    return paths


def choose(replies,quorum,distinct):
    # Group by the complete vector of predictions. Recurrence of identical syntax
    # is a weaker signal than agreement between different programs.
    votes=Counter()
    groups={}
    for answer in replies:
        if answer is None:
            continue
        key=tuple(answer["predictions"])
        votes[key]+=1
        groups.setdefault(key,{})[digest(answer["program"])]=answer
    if not votes:
        return None,{"support":0,"programs":0,"conflicts":0}
    leader,count=votes.most_common(1)[0]
    block=groups[leader]
    tied=sum(n==count for n in votes.values())>1
    answer=min(block.values(),key=lambda r:size(r["program"]))
    if tied or count<quorum or len(block)<distinct:
        answer=None
    return answer,dict(support=count,programs=len(block),conflicts=len(votes)-1)


def solve(data,policy):
    answer,log=checked(data,policy["first"])
    history=[log]
    if answer is not None or not policy["retry"]:
        return answer,history,{"decision":"initial" if answer else "withheld"}
    replies=[]
    for rule in policy["retry"]:
        result,stage=checked(data,rule)
        replies.append(result)
        history.append(stage)
    agreed,info=choose(replies,policy["quorum"],policy["distinct"])
    return agreed,history,dict(**info,decision="accepted" if agreed else "withheld")


def observe(args):
    data,expected,first,options=args
    reply,trace=checked(data,first)
    trials=[checked(data,rule) for rule in options] if reply is None else []
    return (reply is not None,int(reply is not None and reply["predictions"]==expected),
            trace["visits"],trials,expected)


def measure(cases,indices,quorum,distinct):
    work=correct=wrong=preserved=waiting=0
    outcomes=[]
    for present,passed,initial,trials,expected in cases:
        work+=initial
        if present:
            outcomes.append(passed)
            preserved+=passed
            continue
        work+=sum(trials[i][1]["visits"] for i in indices)
        result,_=choose([trials[i][0] for i in indices],quorum,distinct)
        if result is None:
            waiting+=1
            outcomes.append(0)
        elif result["predictions"]==expected:
            correct+=1
            outcomes.append(1)
        else:
            wrong+=1
            outcomes.append(0)
    return dict(indices=list(indices),quorum=quorum,distinct=distinct,gains=correct,new_errors=wrong,
                withheld=waiting,solved=correct+preserved,visits=work,cases=outcomes)


def train(proposal,policy,retired,mapper=map):
    rng=stream(retired["seed"],"guard confirmation")
    tasks=[episode(rng) for _ in retired["strategies"][0]["cases"]]
    if digest(tasks)!=retired["corpus"]:
        raise ValueError("Retired retry data changed.")
    options=searches(proposal,policy)
    cases=list(mapper(observe,[(d,t,proposal["first"],options) for d,t in tasks]))
    if [r[1] for r in cases]!=retired["strategies"][0]["cases"]:
        raise ValueError("Original first search changed")
    candidates=[]
    for length in (2,3):
        for indices in combinations(range(len(options)),length):
            for quorum in range(2,length+1):
                for distinct in (1,2):
                    record=measure(cases,indices,quorum,distinct)
                    record.pop("cases")
                    candidates.append(record)
    best=min(candidates,key=lambda r:(r["new_errors"]-r["gains"],r["new_errors"],r["visits"]))
    plan=dict(first=proposal["first"],retry=[options[i] for i in best["indices"]],
              quorum=best["quorum"],distinct=best["distinct"])
    return dict(policy=plan,decision=digest(plan),development=digest(tasks),options=options,candidates=candidates)


def confirm(record,seed,count,mapper=map):
    plan=record["policy"]
    if record["decision"]!=digest(plan):
        raise ValueError("Agreement strategy changed")
    rng=stream(seed,"independent agreement test")
    tasks=[episode(rng) for _ in range(count)]
    cases=list(mapper(observe,[(d,t,plan["first"],plan["retry"]) for d,t in tasks]))
    base=measure(cases,[],1,1)
    same_work=measure(cases,range(len(plan["retry"])),1,1)
    guarded=measure(cases,range(len(plan["retry"])),plan["quorum"],plan["distinct"])
    accepted=(guarded["gains"]>guarded["new_errors"] and guarded["new_errors"]<same_work["new_errors"]
              and guarded["gains"]-guarded["new_errors"]>same_work["gains"]-same_work["new_errors"]
              and all(a<=b for a,b in zip(base["cases"],guarded["cases"],strict=True)))
    rollback=dict(plan,retry=[])
    return dict(seed=seed,corpus=digest(tasks),decision=digest(plan),initial=base,plurality=same_work,
                consensus=guarded,retained=accepted,rollback=rollback,active=plan if accepted else rollback)
