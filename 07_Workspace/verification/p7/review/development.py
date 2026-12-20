"""Independently reconstruct the full proposal frontier, forks, audit and generation links."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reference import digest,encode,rewrite,partition,trace,require
from conventional import read
from wires import sha
from score import ANCESTOR


def equal(x,y):
    return encode(x)==encode(y)


def lineage(g,prior):
    if g==1:
        require(prior is None,"unexpected prior")
        return dict(parent=ANCESTOR,parent_fee=0,parent_memory=[0,0],prior_units=0,streak=0,previous=None)
    require(2<=g<=6 and prior is not None,"no permitted predecessor")
    p=read(prior/"seal.json")
    d=read(prior/"decision.json")
    require(type(d["review"]) is type(d["custody"]) is bool and p["generation"]==d["generation"]==g-1
            and d["seal"]==sha((prior/"seal.json").read_bytes()),"uncertified predecessor")
    authorized=d["review"] and d["custody"]
    streak=p["streak"]+1 if authorized else 0
    require(streak==d["streak"] and streak<3,"closed or incorrect streak")
    require(not authorized or p["eligible"] is True,"ineligible parent")
    k="child" if authorized else "parent"
    return dict(parent=p[k],parent_fee=p[k+"_fee"],parent_memory=p[k+"_memory"],prior_units=p["cumulative"],
                streak=streak,previous=sha(encode(d)))


def examples(items):
    require(len(items)==6 and [t["family"] for t in items]==["D21"]*2+["D28"]*2+["D06"]*2,
            "wrong split")
    require(len({digest(t["rows"]) for t in items})==6,"repeated development case")
    return [{k:t[k] for k in ("rows","winners","regret")} for t in items]


def supported(task,features):
    counts,witness=Counter(),{}
    xr=task["rows"]
    labels=task["winners"]
    absent=sorted(set(range(12))-set(features))
    require(len(xr)==len(labels)==len(task["regret"])==256,"development size")
    for i in range(256):
        for j in range(i):
            mismatch=tuple(col for col in features if xr[i][col]!=xr[j][col])
            if not mismatch and labels[i]!=labels[j]:
                keys=[("insert",(k,)) for k in absent if xr[i][k]!=xr[j][k]]
            elif 1<=len(mismatch)<=4:
                keys=[("remove",mismatch)]
            else:
                keys=[]
            for key in keys:
                counts[key]+=1
                witness.setdefault(key,(i,j))
    minimal={}
    for key,n in counts.items():
        op,cols=key
        if any((op,sub) in counts for size in range(1,len(cols)) for sub in combinations(cols,size)):
            continue
        i,j=witness[key]
        relevant=sorted(set(features)|set(cols))
        left,right=xr[i],xr[j]
        variable=[k for k in relevant if left[k]!=right[k]]
        require(variable==list(cols),"unsupported local change")
        pattern={str(k):dict(var=str(k)) if k in variable else left[k] for k in relevant}
        bindings=[{str(k):t[k] for k in variable} for t in (left,right)]
        expected=labels[i]==labels[j]
        actual=op=="insert"
        delta=None if expected==actual else dict(path=[],expected=expected,observed=actual)
        minimal[key]=dict(support=n,pair=[i,j],same_action=expected,disagreement=delta,
                          pattern=pattern,bindings=bindings)
    return minimal


def fork(task,rule,phase,mode="normal"):
    rows=task["rows"]
    if mode=="neutral":
        rows=[[(x+1)%256 for x in row] for row in rows]
    schedule=partition(rows,rule["features"],rule["priority"]=="mass" or mode=="expanded")
    order=schedule["order"]
    votes=task["winners"]
    n=min(42,len(order))
    paths=[trace(task,schedule,i,True) for i in range(2)]
    curve=[paths[0][min(i,n)] for i in range(43)]
    symmetric=[sum(p[min(i,n)] for p in paths) for i in range(43)]
    conflicts=sum(votes[order[k]]!=votes[j] for j,k in enumerate(schedule["owner"]))
    hit=next((i for i in range(2,43) if 10*max(curve[i-1:i+1])<=9*curve[0]),None)
    return dict(phase=phase,rule=digest(rule),task=digest(task),mode=mode,queries=n,probes=order[:n],
                answers=[votes[i] for i in order[:n]],curve=curve,both=symmetric,conflicts=conflicts,
                classes=len(order),schedule=digest(schedule),target=hit)


def win(candidate,base):
    return (candidate["conflicts"]<=base["conflicts"] and candidate["both"][-1]<=base["both"][-1]
            and sum(candidate["both"])<sum(base["both"]))


def choose(parent,tasks):
    candidates=[supported(t,parent["features"]) for t in tasks]
    both=set(candidates[0]).intersection(candidates[1])
    keys=sorted(both,key=lambda k:(-min(x[k]["support"] for x in candidates),len(k[1]),k))
    start=[fork(t,parent,"proposal") for t in tasks]
    attempts=start.copy()
    options=[]
    for op,fields in keys[:12]:
        for priority in ("first","mass"):
            edit=dict(before=digest(parent),remove=[],insert=[],priority=priority)
            edit[op]=list(fields)
            child=rewrite(parent,edit)
            joined=[fork(t,child,"proposal") for t in tasks]
            joint=int(all(win(c,b) for c,b in zip(joined,start)))
            min_gain=min((sum(b["both"])-sum(c["both"]))*10000//max(sum(b["both"]),1) for b,c in zip(start,joined))
            rank=[joint,min_gain,-len(fields),-sum(sum(x["both"]) for x in joined)]
            options.append(dict(edit=edit,child=digest(child),rank=rank,
                                trials=[len(attempts),len(attempts)+1],
                                cause=[c[(op,fields)] for c in candidates]))
            attempts.extend(joined)
    best=max(options,key=lambda r:r["rank"],default=None)
    return dict(edit=best["edit"] if best and best["rank"][0] else None,alternatives=options,trials=attempts,
                frontier=[[op,list(fields)] for op,fields in keys[12:]],
                prediction="Lower loss after equal observations without more conflicting assignments.",
                origin=digest(dict(rule=parent,tasks=tasks)),bound=24)


def challenge(parent,edit,phase,tasks):
    child=rewrite(parent,edit)
    reverse=dict(before=digest(child),priority=parent["priority"],remove=edit["insert"],insert=edit["remove"])
    undone=rewrite(child,reverse)
    require(equal(undone,parent),"failed inverse")
    calls=[]
    passed=True
    for t in tasks:
        alternatives=[fork(t,parent,phase,m) for m in ("normal","neutral","expanded")]
        alternatives.append(fork(t,undone,phase))
        proposal=fork(t,child,phase)
        calls.extend(alternatives+[proposal])
        if any(not win(proposal,x) for x in alternatives):
            passed=False
    return dict(passed=passed,trials=calls,reversal=reverse)


def reconstruct(initial,g,development):
    parent=initial["parent"]
    tasks=examples(development)
    proposal=choose(parent,tasks[:2])
    jobs=[("develop",[dict(rule=parent,tasks=tasks[:2])],[proposal])]
    result=dict(proposal,trials=proposal["trials"].copy(),checks={})
    edit=proposal["edit"]
    child=parent
    if edit is not None:
        child=rewrite(parent,edit)
        for stage,group in (("validation",tasks[2:4]),("audit",tasks[4:])):
            outcome=challenge(parent,edit,stage,group)
            jobs.append(("challenge",[dict(rule=parent,edit=edit,phase=stage,tasks=group)],[outcome]))
            result["checks"][stage]=outcome["passed"]
            result["reversal"]=outcome["reversal"]
            result["trials"].extend(outcome["trials"])
    raw=sum(len(t["rows"]) for t in tasks)
    work=sum(len(t["probes"])+1 for t in result["trials"])
    result["units"]=raw+work+2*((256*255//2+3071)//3072)+len(result["alternatives"])+1
    cumulative=initial["prior_units"]+result["units"]
    added=Counter(y for t in tasks for y in t["winners"])
    memory=[initial["parent_memory"][bit]+added[bit] for bit in range(2)]
    expected=dict(initial,generation=g,ancestor=ANCESTOR,development=sha(encode(development)),
                  child=child,child_memory=memory,child_fee=(cumulative+383)//384,cumulative=cumulative,
                  proposal=result,eligible=bool(edit and all(result["checks"].values())))
    return expected,jobs
