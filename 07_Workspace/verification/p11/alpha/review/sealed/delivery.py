"""Evaluate the open deliverables by exact checks, geometry, automata and rational proofs."""
from collections import deque
from fractions import Fraction
from math import gcd
from contracts import Invalid, fields, integer, array, require


def same(a,b):
    if type(a) is not type(b): return False
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a, dict):
        return set(a) == set(b) and all(same(a[k],b[k]) for k in a)
    return a==b


def report(checks, **detail):
    failed = [name for name,ok in checks.items() if not ok]
    return {"pass": not failed, "failed": failed, "checks": checks, "detail": detail}


def layout(data, target, a):
    rect=a["layout"]
    fields(rect, data["plates"])
    require(integer(a["H"]), "integer height")
    checks={key:same(a[key],target[key]) for key in ("H","imbalance","ties")}
    W,H=data["W"],a["H"]
    blocks=[]
    for name,spec in data["plates"].items():
        require(array(rect[name],4,integer), "integer rectangles")
        x,y,w,h=rect[name]
        require(sorted([w,h])==sorted(spec), "plate dimensions")
        blocks.append((x,y,w,h))
    checks["within_strip"]=all(x>=0 and y>=0 and x+w<=W and y+h<=H for x,y,w,h in blocks)
    checks["no_overlap"]=all(
        x+w<=u or u+r<=x or y+h<=v or v+s<=y
        for i,(x,y,w,h) in enumerate(blocks) for u,v,r,s in blocks[:i]
    )
    checks["pins_clear"]=all(not (x<=i<x+w and y<=j<y+h)
                             for x,y,w,h in blocks for i,j in data["pins"])
    actual=abs(sum(w*h*(2*x+w-W) for x,y,w,h in blocks))
    checks["measured"]=actual==a["imbalance"]
    return report(checks)


def minimized(a):
    rows=a["transitions"]
    partition=[int(i in a["accept"]) for i in range(len(rows))]
    while True:
        sig=[(partition[i], *(partition[v] for v in row)) for i,row in enumerate(rows)]
        refined=[sig.index(x) for x in sig]
        if partition==refined: return len(set(refined))
        partition=refined


def automaton(reference, a):
    size=minimized(reference)
    table=a["transitions"]
    state=lambda x: integer(x) and 0<=x<size
    require(array(table,size,lambda row: array(row,3,state)), "minimal total transition table")
    cert=a["accept"]
    require(type(cert) is list and all(state(x) for x in cert) and sorted(set(cert))==cert,
            "ordered accepting state list")
    queue=deque([(0,0,"")])
    seen={(0,0)}
    counter=None
    while queue:
        r,z,w=queue.popleft()
        if (r in reference["accept"]) != (z in cert):
            counter=w
            break
        for k,letter in enumerate("x|'"):
            pair=reference["transitions"][r][k],table[z][k]
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair,w+letter))
    return report({"equivalent": counter is None, "minimal": minimized(a)==size},
                  pairs_visited=len(seen), separating_word=counter)


def fraction(value):
    require(array(value,2,integer), "integer fraction")
    n,d=value
    require(d>0 and gcd(n,d)==1, "reduced fraction with positive denominator")
    return Fraction(n,d)


def certificate(data, a):
    require(array(a["p"],8) and array(a["abc"],3), "certificate lengths")
    p=list(map(fraction,a["p"]))
    b,c,d=map(fraction,a["abc"])
    bound=fraction(a["upper"])
    support=range(len(p))
    return report({
        "probabilities": min(p)>=0 and sum(p)==1,
        "mean": sum(i*p[i] for i in support)==data["m"],
        "moment": sum(i*i*p[i] for i in support)==data["q"],
        "attains": sum(p[i]*data["payoff"][i] for i in support)==bound,
        "majorizes": all(b+c*i+d*i*i>=data["payoff"][i] for i in support),
        "upper": b+c*data["m"]+d*data["q"]==bound,
    })


def grade_delivery(task, oracle, answer):
    expected=oracle["answer"]
    fields(answer,expected)
    if task["id"]=="A09": return layout(task["data"], expected, answer)
    if task["id"]=="A11": return automaton(expected,answer)
    if task["id"]=="A12": return certificate(task["data"],answer)
    if task["id"]=="A14":
        checks={}
        for phase,values in expected.items():
            fields(answer[phase],values)
            checks.update({phase+"."+k:same(answer[phase][k],v) for k,v in values.items()})
        return report(checks)
    return report({k:same(answer[k],v) for k,v in expected.items()})
