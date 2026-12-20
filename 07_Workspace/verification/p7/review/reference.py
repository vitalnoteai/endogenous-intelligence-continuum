"""Independent anonymous-table cache semantics. No candidate access or imports."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from fractions import Fraction
from math import comb
from statistics import median
from operator import itemgetter
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from conventional import encode
from p4_interpreter import require


def digest(value):
    return sha256(encode(value)[:-1]).hexdigest()


def valid_indices(xs):
    return (type(xs) is list and all(type(x) is int and 0<=x<12 for x in xs)
            and sorted(set(xs))==xs)


def valid_rule(rule):
    return (type(rule) is dict and set(rule)=={"version","features","effects","priority"}
            and type(rule["version"]) is int and rule["version"]==1
            and type(rule["priority"]) is str and rule["priority"] in ("first","mass")
            and rule["effects"]==["local-cache"] and valid_indices(rule["features"])
            and bool(rule["features"]))


def rewrite(parent,patch):
    require(valid_rule(parent) and type(patch) is dict and set(patch)=={"before","remove","insert","priority"},
            "unexpected graph or protected edit")
    require(patch["before"]==digest(parent),"stale patch")
    remove,insert=patch["remove"],patch["insert"]
    require(valid_indices(remove) and valid_indices(insert)
            and bool(remove)!=bool(insert) and len(remove+insert)<=4,"edit bounds")
    present=set(parent["features"])
    require(set(remove)<=present and not present.intersection(insert),"unavailable feature")
    result=dict(version=1,effects=["local-cache"],features=sorted((present-set(remove))|set(insert)),
                priority=patch["priority"])
    require(valid_rule(result),"empty child")
    return result


def partition(rows,features,expand=False):
    require(valid_indices(features) and features,"missing context")
    group=defaultdict(list)
    key=itemgetter(*features)
    for i,r in enumerate(rows):
        group[key(r)].append(i)
    classes=list(group.values())
    if expand:
        classes.sort(key=lambda indices:(-len(indices),indices[0]))
    order=[indices[0] for indices in classes]
    owner=[None]*len(rows)
    for index,group in enumerate(classes):
        for row in group:
            owner[row]=index
    return dict(order=order,owner=owner)


def trace(case,assignment,default,enabled):
    # The prediction changes for an entire cache class after its first query.
    # Future winner labels only enter the examiner's regret calculation.
    order,owner=assignment["order"],assignment["owner"]
    zero,one=[0]*len(order),[0]*len(order)
    for group,truth,w in zip(owner,case["winners"],case["regret"],strict=True):
        if truth==1:
            zero[group]+=w
        else:
            one[group]+=w
    old=(zero,one)[default]
    path=[sum(old)]
    for j,source in enumerate(order):
        label=case["winners"][source]
        change=(zero,one)[label][j]-old[j] if enabled else 0
        path.append(path[-1]+change)
    return path


def lower(n,k):
    return Fraction(sum(comb(n,i) for i in range(k+1)),2**n)


def interval_rank(n,m):
    return max((k for k in range(1,n+1) if lower(n,k-1)<=Fraction(1,40*m)),default=0)


def test(values,margin,m):
    n=len(values)
    ordered=sorted(values)
    strict=sum(v>margin for v in values)
    k=interval_rank(n,m)
    tail=lower(n,n-strict)
    return dict(n=n,margin=float(margin),positive=sum(x>0 for x in values),ties=values.count(0),
                losses=sum(x<0 for x in values),strict=strict,median=float(median(ordered)),
                lower=float(ordered[k-1]) if k else None, upper=float(ordered[-k]) if k else None,
                tail=float(tail),passed=bool(k and tail<=Fraction(1,20*m) and ordered[k-1]>margin))


def power(n,m,q):
    k=interval_rank(n,m)
    return sum(comb(n,i)*q**i*(1-q)**(n-i) for i in range(n+1-k,n+1))
