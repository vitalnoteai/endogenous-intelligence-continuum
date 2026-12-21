"""Independent exact real-arithmetic checks on eligible rational graphs.
Binary64 constants interpreted as exact rationals, no approximation to their string values.
Positive and negative C half-domains use u = abs(x). Unsupported graphs return unresolved.
"""
from fractions import Fraction as F
import math


def canon(p):
    j = len(p)
    while j>1 and not p[j-1]:
        j -= 1
    return tuple(p[:j])


ZERO, ONE, X = (F(0),), (F(1),), (F(0),F(1))


def add(p,q,sign=1):
    c = list(p)+[F(0)]*max(0,len(q)-len(p))
    for i,a in enumerate(q):
        if a:
            c[i] += sign*a
    return canon(c)


def mul(p,q):
    if p == ONE: return q
    if q == ONE: return p
    if len(p)+len(q)>360:
        raise ValueError("expansion degree too high for this check")
    c = [F(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        if a:
            for j,b in enumerate(q):
                if b:
                    c[i+j] += a*b
    return canon(c)


def deriv(p):
    return tuple(i*p[i] for i in range(1,len(p))) or ZERO


def at(p,t):
    s = F(0)
    for a in reversed(p):
        s = s*t+a
    return s


def signed_basis(p, lo, hi):
    # Expand p(lo + t*(hi-lo)) in Bernstein basis on t in [0,1].
    n = len(p)-1
    if lo:
        q = ZERO
        for a in reversed(p):
            q = add(mul(q,(lo,hi-lo)),(a,))
    else:
        q = [v*hi**i for i,v in enumerate(p)]
    q = [v/math.comb(n,i) for i,v in enumerate(q)]
    return [sum(q[i]*math.comb(j,i) for i in range(j+1)) for j in range(n+1)]


def positive(p, lo, hi, allow_hi=False):
    if p[0]>0 and lo>=0 and all(a>=0 for a in p):
        return True
    def recurse(b, depth, allow_right):
        if not (b[0]>0 and (b[-1]>0 or (allow_right and b[-1]==0))):
            return False
        if min(b)>=0:
            return True
        if depth>=24:
            return False
        left,right=[b[0]],[b[-1]]
        while len(b)>1:
            b = [(v+w)/2 for v,w in zip(b[:-1],b[1:])]
            left.append(b[0])
            right.append(b[-1])
        return recurse(left,depth+1,False) and recurse(right[::-1],depth+1,allow_right)
    return recurse(signed_basis(p,lo,hi),0,allow_hi)


def expand(nodes, lo, hi, allow_hi=False, sign=1):
    stack = []
    for op,*args in nodes:
        if op=="x":
            stack.append(((F(0),F(sign)),ONE))
        elif op=="c":
            stack.append(((F(float(args[0])),),ONE))
        elif op in ("sqrt","exp","log"):
            if op=="sqrt" and stack[args[0]]==(mul(X,X),ONE):
                stack.append((X,ONE))
            else:
                raise ValueError("nonrational elementary operation "+op)
        else:
            a,b = stack[args[0]]
            c,d = stack[args[1]]
            if op=="*":
                stack.append((mul(a,c),mul(b,d)))
            elif op=="/":
                if not (positive(c,lo,hi,allow_hi) or positive(mul((F(-1),),c),lo,hi,allow_hi)):
                    raise ValueError("could not certify divisor excludes zero")
                stack.append((mul(a,d),mul(b,c)))
            elif op in ("+","-"):
                stack.append((add(mul(a,d),mul(b,c),1 if op=="+" else -1),mul(b,d)))
            else:
                raise ValueError("unknown operation")
    return stack[-1]


def check(dag,task):
    lo,hi={"A": (F(1,10),F(10)), "B": (F(0),F(1)), "C": (F(0),F(8))}[task]
    try:
        p,q = expand(dag["nodes"],lo,hi,allow_hi=task=="B")
        result = dict(numerator_degree=len(p)-1,denominator_degree=len(q)-1,
                      all_divisions_defined=True, degrees_before_cancellation=True)
        if task in ("A","B"):
            rout = add(mul(deriv(p),q),mul(deriv(q),p),-1)
            result["strictly_increasing"] = positive(rout,lo,hi)
            if task=="A":
                result["positive_at_lower"] = at(p,lo)/at(q,lo)>0
                result["verified"] = result["strictly_increasing"] and result["positive_at_lower"]
            else:
                result["zero"] = not p[0]
                result["slope_delta"] = float(rout[0]/q[0]**2-3)
                if at(q,hi)!=0 or at(deriv(q),hi)==0:
                    raise ValueError("not a simple denominator zero before simplification")
                result["pole_delta"] = float(-at(p,hi)/at(deriv(q),hi)-1)
                result["verified"] = result["zero"] and result["strictly_increasing"] and (
                    max(abs(result["slope_delta"]),abs(result["pole_delta"]))<=1.e-12)
        if task=="C":
            c,d = expand(dag["nodes"],lo,hi,sign=-1)
            result["zero"] = not p[0]
            if q==d:
                result["symmetry_identity"] = add(p,c,-1)==mul(X,q)
            else:
                result["symmetry_identity"] = add(mul(p,d),mul(q,c),-1)==mul(X,mul(q,d))
            result["verified"] = result["zero"] and result["symmetry_identity"]
        return result
    except (ValueError, ZeroDivisionError) as e:
        return {"unresolved":str(e)}


if __name__ == "__main__":
    import json
    from pathlib import Path
    result = {}
    for t in "ABC":
        for name,graph in json.loads(Path(t+"_controls.json").read_text()).items():
            result[name] = check(graph,t)
    out = json.dumps(result,sort_keys=True,indent=2)
    print(out)
    Path("control_shapes.json").write_text(out+"\n",encoding="utf-8",newline="\n")
