"""One editable choice in a learner, expressed as a bounded equality graph.

An experiment may join or split observation classes. It cannot install code,
select its objective, set an answer or retain a task's readouts in the graph.
"""
from collections import Counter
from ..kit.engine import digest, need
from .procedures import bindings
from .diagnosis import mismatch


def ancestor():
    return dict(version=1, features=list(range(12)), effects=["local-cache"], priority="first")


def _coordinates(xs):
    return (type(xs) is list and len(xs)<=12 and
            all(type(i) is int and 0<=i<12 for i in xs) and xs==sorted(set(xs)))


def validate(rule):
    need(type(rule) is dict and set(rule)=={"version","features","effects","priority"}
         and rule["priority"] in ("first","mass")
         and type(rule["version"]) is int and rule["version"]==1
         and _coordinates(rule["features"]) and rule["features"]
         and type(rule["effects"]) is list and rule["effects"]==["local-cache"],
         "Invalid learner or protected operation.")
    return True


def revise(rule,edit):
    validate(rule)
    need(type(edit) is dict and set(edit)=={"before","insert","remove","priority"} and
         edit["priority"] in ("first","mass") and
         edit["before"]==digest(rule) and _coordinates(edit["insert"]) and
         _coordinates(edit["remove"]),"Stale or malformed edit.")
    add,drop,old=map(set,(edit["insert"],edit["remove"],rule["features"]))
    need(1<=len(add or drop)<=4 and not (add and drop) and not add & old and drop<=old,
         "Expected one local change.")
    out=dict(ancestor(),features=sorted((old-drop)|add),priority=edit["priority"])
    validate(out)
    return out


def prior(memory):
    need(type(memory) is list and len(memory)==2 and
         all(type(i) is int and 0<=i<=1_000_000 for i in memory),"Invalid prior.")
    return int(memory[1]>memory[0])


def _table(rows):
    need(type(rows) is list and 1<=len(rows)<=3072 and
         all(type(r) is list and len(r)==12 and
             all(type(v) is int and 0<=v<=255 for v in r) for r in rows),
         "Expected a finite table of twelve byte measurements.")


def _partition(rows,rule,mode):
    """Compile a probe order and a read dependency per row, before any answers."""
    validate(rule)
    need(mode in ("normal","neutral","expanded"),"Invalid search variant.")
    cols=rule["features"]
    keys=[tuple(row[i] for i in cols) for row in rows]
    if mode=="neutral":
        keys=[tuple((v+1)%256 for v in k) for k in keys]
    groups={}
    for i,k in enumerate(keys):
        groups.setdefault(k,[]).append(i)
    blocks=list(groups.values())
    if mode=="expanded" or rule["priority"]=="mass":
        blocks.sort(key=lambda group:(-len(group),group[0]))
    owner=[None]*len(rows)
    for k,group in enumerate(blocks):
        for i in group:
            owner[i]=k
    return dict(order=[group[0] for group in blocks],owner=owner)


def schedule(job):
    need(type(job) is dict and set(job)=={"rule","rows","mode"},"Unknown learner input.")
    _table(job["rows"])
    return _partition(job["rows"],job["rule"],job["mode"])


def panel(job):
    need(type(job) is dict and set(job)=={"learners","observations"} and
         type(job["learners"]) is list and 1<=len(job["learners"])<=8,"Invalid batch.")
    wire=job["observations"]
    need(type(wire) is str and 0<len(wire)<=3072*24 and len(wire)%24==0,"Invalid input length.")
    data=bytes.fromhex(wire)
    need(len(data)*2==len(wire),"Malformed byte stream.")
    rows=[data[i:i+12] for i in range(0,len(data),12)]
    return [_partition(rows,rule,mode) for rule,mode in job["learners"]]


def readout(plan,observations,memory):
    """Apply only the probe answers already observed. No implicit lookahead."""
    fallback=prior(memory)
    need(len(observations)<=len(plan["order"]) and
         all(type(x) is int and x in (0,1) for x in observations),"Invalid prefix.")
    return [observations[k] if k<len(observations) else fallback for k in plan["owner"]]


def _examples(tasks):
    need(type(tasks) is list and len(tasks)==2,"Two independent tables required.")
    for task in tasks:
        need(type(task) is dict and set(task)=={"rows","winners","regret"},"Development only.")
        _table(task["rows"])
        need(len(task["rows"])==256 and all(type(task[name]) is list and len(task[name])==256
             and all(type(i) is int and lo<=i<=hi for i in task[name])
             for name,lo,hi in (("winners",0,1),("regret",1,65535))),"Invalid development history.")
    need(digest(tasks[0]["rows"])!=digest(tasks[1]["rows"]),"Duplicate development table.")


def _bottlenecks(task,rule):
    """Contrast observed pairs. Generalize only a minimal observed difference.

    A pair already aliased with different outcomes calls for a split instead.
    """
    observed=rule["features"]
    absent=set(range(12))-set(observed)
    joins=Counter()
    splits=Counter()
    why={}
    rows,labels=task["rows"],task["winners"]
    for i,a in enumerate(rows):
        for j in range(i):
            b=rows[j]
            delta=tuple(k for k in observed if a[k]!=b[k])
            if not delta and labels[i]!=labels[j]:
                for col in absent:
                    if a[col]!=b[col]:
                        splits[(col,)]+=1
                        why.setdefault(("insert",(col,)),(i,j))
            elif 1<=len(delta)<=4:
                joins[delta]+=1
                why.setdefault(("remove",delta),(i,j))
    found={}
    for operation,counts in (("remove",joins),("insert",splits)):
        for change in sorted(counts,key=lambda c:(len(c),c)):
            if any((op==operation and set(sub)<set(change)) for op,sub in found):
                continue
            i,j=why[operation,change]
            expected=labels[i]==labels[j]
            actual=all(rows[i][k]==rows[j][k] for k in observed)
            check=mismatch(expected,actual)
            # A differing witness with different actions supports keeping the split.
            found[(operation,change)]=dict(support=counts[change],pair=[i,j],
                disagreement=check,same_action=expected)
    return found


def _fork(task,rule,phase,mode="normal"):
    """Start with no task memory and collect the alternative's own observations."""
    plan=_partition(task["rows"],rule,mode)
    y,w=task["winners"],task["regret"]
    probes=plan["order"][:42]
    answers=[y[i] for i in probes]
    loss=sum(price for price,label in zip(w,y) if label)
    gains=[0]*len(probes)
    symmetric=[0]*len(probes)
    conflicts=0
    for i,k in enumerate(plan["owner"]):
        if y[plan["order"][k]]!=y[i]:
            conflicts+=1
        if k<len(answers) and answers[k]:
            gains[k]+=w[i] if y[i] else -w[i]
        if k<len(answers):
            symmetric[k]+=w[i] if y[i]==answers[k] else -w[i]
    curve=[loss]
    both=[sum(w)]
    for gain,credit in zip(gains,symmetric):
        curve.append(curve[-1]-gain)
        both.append(both[-1]-credit)
    curve.extend([curve[-1]]*(43-len(curve)))
    both.extend([both[-1]]*(43-len(both)))
    reached=next((i for i in range(2,43) if 10*max(curve[i-1:i+1])<=9*loss),None)
    return dict(phase=phase,rule=digest(rule),task=digest(task),mode=mode,queries=len(probes),
                probes=probes,answers=answers,curve=curve,both=both,conflicts=conflicts,
                classes=len(plan["order"]),schedule=digest(plan),target=reached)


def _wins(a,b):
    # On small histories, swapping the names of the two actions should not
    # flip an acquisition preference. Score both priors on the same probe log.
    return (a["conflicts"]<=b["conflicts"] and a["both"][-1]<=b["both"][-1]
            and sum(a["both"])<sum(b["both"]))


def develop(job):
    """Fit a local graph edit on two histories. No generation index or domain ID."""
    need(type(job) is dict and set(job)=={"rule","tasks"},"Unknown proposal input.")
    parent,tasks=job["rule"],job["tasks"]
    validate(parent)
    _examples(tasks)
    options=[_bottlenecks(t,parent) for t in tasks]
    shared=sorted(options[0].keys() & options[1].keys(),
                  key=lambda k:(-min(t[k]["support"] for t in options),len(k[1]),k))
    base=[_fork(t,parent,"proposal") for t in tasks]
    trials=base.copy()
    alternatives=[]
    for op,cols in shared[:12]:
        evidence=[t[op,cols] for t in options]
        # Fit the equality pattern to the actual observations. Repeated columns
        # that disagree in a pair are the variables in this local production.
        scope=sorted(set(parent["features"]) | set(cols))
        changed=None
        for item,task in zip(evidence,tasks):
            a,b=[{str(k):task["rows"][i][k] for k in scope} for i in item["pair"]]
            pattern={k:a[k] if a[k]==b[k] else dict(var=k) for k in a}
            left,right=[bindings(dict(pattern=pattern),row) for row in (a,b)]
            differing=sorted(int(k) for k in left if left[k]!=right[k])
            need(differing==list(cols) and (changed is None or changed==differing),
                 "Incompatible local contractions.")
            changed=differing
            item.update(pattern=pattern,bindings=[left,right])
        for priority in ("first","mass"):
            edit=dict(before=digest(parent),insert=[],remove=[],priority=priority)
            edit[op]=changed
            child=revise(parent,edit)
            forks=[_fork(t,child,"proposal") for t in tasks]
            key=[int(all(_wins(a,b) for a,b in zip(forks,base))),
                 min((sum(b["both"])-sum(a["both"]))*10000//max(1,sum(b["both"]))
                     for a,b in zip(forks,base)), -len(cols), -sum(sum(f["both"]) for f in forks)]
            alternatives.append(dict(edit=edit,child=digest(child),cause=evidence,rank=key,
                                     trials=[len(trials),len(trials)+1]))
            trials.extend(forks)
    best=max(alternatives,key=lambda opt:opt["rank"],default=None)
    chosen=best["edit"] if best and best["rank"][0] else None
    return dict(edit=chosen,alternatives=alternatives,trials=trials,
                frontier=[[k[0],list(k[1])] for k in shared[12:]],
                prediction="Lower loss after equal observations without more conflicting assignments.",
                origin=digest(job),bound=24)


def challenge(job):
    """One frozen choice. Validation and audit can only veto it."""
    need(type(job) is dict and set(job)=={"rule","edit","tasks","phase"}
         and job["phase"] in ("validation","audit"),"Unknown challenge.")
    tasks,parent,edit=job["tasks"],job["rule"],job["edit"]
    _examples(tasks)
    child=revise(parent,edit)
    undo=dict(before=digest(child),insert=edit["remove"],remove=edit["insert"],priority=parent["priority"])
    removed=revise(child,undo)
    need(removed==parent,"Invalid reversal.")
    trials=[]
    passed=True
    for t in tasks:
        forks=[_fork(t,r,job["phase"],m) for r,m in (
            (parent,"normal"),(parent,"neutral"),(parent,"expanded"),
            (removed,"normal"),(child,"normal"))]
        trials.extend(forks)
        passed &= all(_wins(forks[-1],b) for b in forks[:-1])
    return dict(passed=passed,trials=trials,reversal=undo)
