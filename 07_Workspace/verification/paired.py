"""Predeclared sign tests with simultaneous, equal-tailed median bounds."""
from functools import lru_cache
from math import comb, isfinite
from statistics import median


def tail(n,w,p=.5):
    return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(w,n+1))


@lru_cache(None)
def boundary(n,m):
    return next((i for i in range(n//2+1,n+1) if tail(n,i)<=.025/m),None)


def contrast(diffs,margin,m):
    d = sorted(diffs)
    n = len(d)
    if not n or not all(isfinite(x) for x in d):
        raise ValueError("Incomplete lineage.")
    w = sum(x>margin for x in d)
    b = boundary(n,m)
    low,high = (d[n-b],d[b-1]) if b else (None,None)
    p = tail(n,w)
    return dict(n=n,wins=w,ties=d.count(0),harm=sum(x<0 for x in d),median=median(d),mean=sum(d)/n,
                margin=margin,interval=[low,high],tail=p,pass_test=bool(b and low>margin and p<=.05/m))
