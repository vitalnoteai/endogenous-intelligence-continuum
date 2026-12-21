"""Local fault isolation and expression edits. No access to a scorer or hidden targets."""
from .language import examine,validate,BINARY
from .search import solve,PARENT


def size(expr):
    return 1+sum(size(v) for v in expr[1:]) if type(expr) is list else 1


def neighbors(expr,leaves):
    """Replace operands, change operations or remove part of a computation."""
    if type(expr) is list and expr and type(expr[0]) is str:
        if len(expr)==3:
            for op in BINARY:
                if op!=expr[0]:
                    yield [op,*expr[1:]]
        for j,v in enumerate(expr[1:],start=1):
            yield v
            for revised in neighbors(v,leaves):
                yield [*expr[:j],revised,*expr[j+1:]]
    else:
        for v in leaves:
            if v!=expr:
                yield v


def inspect(data,answer):
    validate(data)
    if type(answer) is not dict or "program" not in answer:
        return None,dict(error="missing program")
    rebuilt,check=examine(answer["program"],data)
    if rebuilt:
        p=answer.get("predictions")
        check["consistent"]=(set(answer)==set(rebuilt) and type(p) is list and
                             all(type(x) is int for x in p) and p==rebuilt["predictions"])
    return rebuilt,check


def standalone(data,rule):
    """Preserve first successful fit and increase breadth on failure."""
    runs=[]
    for width,rounds in ((7,3),(32,5)):
        answer,record=solve(data,rule,width=width,rounds=rounds,branches=width>7)
        runs.append(record)
        if answer:
            return answer,runs
    return None,runs


def repair(data,draft,local,second=None):
    width=validate(data)
    variants=[]
    audit=[]
    for name,choice in (("draft",draft),("review",second),("local",local)):
        if choice is None:
            continue
        fixed,check=inspect(data,choice)
        trace=dict(source=name,diagnosis=check,edits=0)
        audit.append(trace)
        if fixed:
            variants.append((size(fixed["program"]),name,fixed))
            continue
        if "failures" not in check or type(choice) is not dict:
            continue
        leaves=[*range(-4,5),*("x"+str(i) for i in range(width))]
        for mutant in neighbors(choice["program"],leaves):
            trace["edits"]+=1
            rebuilt,_=examine(mutant,data)
            if rebuilt:
                variants.append((size(mutant),name+" edit",rebuilt))
            if trace["edits"]>=1536:
                break
    if not variants:
        return None,dict(audit=audit,state="held",reason="No program satisfies every public example.")
    length,source,answer=min(variants,key=lambda v:v[0])
    return answer,dict(audit=audit,state="fit",nodes=length,selected=source,
                       changed=answer!=draft,consistent_options=len(variants))


def diagnose(tasks,drafts):
    """Send back only locally reproducible counterexamples, never an examiner signal."""
    messages={}
    for key,body in tasks.items():
        if body["kind"]!="structured":
            continue
        _,check=inspect(body["data"],drafts.get(key))
        if not check.get("consistent"):
            messages[key]=check
    return messages


def revise(tasks,drafts,second,policy):
    logs,arms={},{"local_parent":{},"local_learned":{},"eic":{}}
    for key,t in tasks.items():
        first=drafts.get(key)
        again=second.get(key)
        if t["kind"]=="structured":
            data=t["data"]
            parent,baseline=standalone(data,PARENT)
            learned,child=standalone(data,policy)
            replacement,proof=repair(data,first,learned,again)
            arms["local_parent"][key]=parent
            arms["local_learned"][key]=learned
            logs[key]=dict(parent=baseline,learned=child,repair=proof)
        else:
            arms["local_parent"][key]=arms["local_learned"][key]=None
            replacement=again if again is not None else first
            logs[key]=dict(source="model review" if again is not None else "draft",
                           changed=first!=replacement,local_check=False)
        arms["eic"][key]=replacement
    return arms,logs
