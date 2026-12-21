"""Estimate leading powers on both ends and search for how to interpolate between them."""
from dataclasses import dataclass
from fractions import Fraction
import itertools
import numpy as np
from .graph import X, const, power
from .grammar import Projection, mul, transforms, analyze
from .search import arrays, topologies
from .mutations import trial


@dataclass(frozen=True)
class Balance(Projection):
    lift: int


def leading(x,y):
    """Infer simple power laws on local log-log slopes. Return no law on poor fits."""
    lx,ly = np.log(x),np.log(y)
    slope = (ly[-1]-ly[0])/(lx[-1]-lx[0])
    exponent = Fraction(float(slope)).limit_denominator(4)
    if exponent.denominator not in (1,2,4) or not 0<=exponent<=4:
        return
    logc = ly-float(exponent)*lx
    if np.ptp(logc)>.035:
        return
    c = np.exp(np.median(logc))
    if not 1e-6<c<1e6:
        return
    simple = float(Fraction(float(c)).limit_denominator(12))
    return exponent, simple if abs(simple-c)<.005*c else float(c)


def monomial(exp):
    if exp.denominator==1:
        return power(X,int(exp))
    return ("sqrt",monomial(2*exp))


def balances(packet, starts):
    x,y,_ = arrays(packet)
    if not np.all(x>0) or not np.all(y>0):
        return []
    width = max(4,len(x)//12)
    left = leading(x[:width],y[:width])
    right = leading(x[-width:],y[-width:])
    if not left or not right or left==right:
        return []
    facts = analyze(x,y)
    limits = packet["limits"]
    results = []
    def hypotheses():
        # Transform either end into a leading monomial and fit the residual.
        for lift in range(min(2,limits.get("roots",limits.get("unary",2)))+1):
            h = 2**lift
            for (exponent,factor),(other,_) in ((left,right),(right,left)):
                base = mul(const(factor**h),monomial(h*exponent))
                for scale in dict.fromkeys([monomial(h*other),const(1),X,monomial(h*exponent)]):
                    yield Balance(base,scale,0,None,"balance",lift)
                    yield Balance(const(0),scale,0,None,"balance",lift)

    coordinates = list(dict.fromkeys([X,monomial(left[0]),monomial(right[0]),starts[0][1][1]]))
    with np.errstate(all="ignore"):
        powers = list(dict.fromkeys([*transforms(facts,limits),*range(1,9)]))
        for phi,z,d in itertools.product(dict.fromkeys(hypotheses()),coordinates,powers):
            options = topologies(phi,z,d,limits)
            results.extend(trial(packet,facts,phi,z,d,options))
    return results
