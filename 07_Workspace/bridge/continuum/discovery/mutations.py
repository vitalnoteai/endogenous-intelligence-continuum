"""Use structural mutations around a leading hypothesis, blind to task and source."""
import itertools
import numpy as np
from .grammar import ONE, Projection, X, const, add, sub, div, transforms, build, analyze
from .search import arrays, coordinates, score
from .graph import eligible
from .fit import fit


def trial(packet, facts, phi, z, d, splits):
    data = coordinates(packet, facts, phi, z, d)
    if data is None:
        return
    t, adj, weights, _, _ = data
    for p,q in splits:
        size = len(p)+len(q)-1-int(phi.fixed is not None)
        if not eligible(build(phi,z,d,p,q,np.arange(41.,41.+size)), packet["limits"]):
            continue
        coeff = fit(t,adj,weights,p,q,phi.fixed)
        peak = np.inf
        if coeff is not None:
            graph = build(phi,z,d,p,q,coeff)
            if eligible(graph,packet["limits"]):
                peak = score(graph,packet)
        yield peak,(phi,z,d,p,q),coeff


def translate(packet, starts):
    """Move and invert coordinates, then refine the best offsets at successively finer scales."""
    x,y,_ = arrays(packet)
    facts = analyze(x,y)
    best, (initial,z,_,p,q),_ = starts[0]
    if facts or min(x)<=0 or not np.isfinite(best):
        return []
    span = len(p)+len(q)-2
    splits = [(tuple(range(i+1)),tuple(range(span-i+1))) for i in range(1,span)]
    lo,hi = np.log(x.min()/16),np.log(x.max())
    coarse = np.linspace(lo,hi,41)
    step = coarse[1]-coarse[0]
    seen,results = set(),[]

    def grow(shift):
        a = float(np.exp(shift))
        if a in seen:
            return
        seen.add(a)
        value = const(a)
        phi = Projection(initial.baseline,add(X,value),0,None,"translated")
        for coord,d in itertools.product((z,div(value,z)),transforms(facts,packet["limits"])):
            results.extend(trial(packet,facts,phi,coord,d,splits))

    with np.errstate(all="ignore"):
        for v in coarse:
            grow(v)
        for _ in range(5):
            leaders = []
            for e,(phi,*_),_weights in sorted(results,key=lambda item:item[0]):
                if not np.isfinite(e):
                    break
                v = np.log(phi.scale[2][1])
                if all(abs(v-a) > .75*step for a in leaders):
                    leaders.append(v)
                    if len(leaders)==3:
                        break
            for v in leaders:
                for k in (-3,-2,-1,1,2,3):
                    grow(v+k*step/4)
            step /= 4
    return results


def gaps(packet, starts):
    """Try nonconsecutive exponents and root coordinates while keeping inferred boundary values."""
    x,y,_ = arrays(packet)
    facts = analyze(x,y)
    _, (phi,z,_,p,q),_ = starts[0]
    if phi.fixed is None:
        return []
    span = min(9,len(p)+len(q)-2)
    results = []
    with np.errstate(all="ignore"):
        # Nonuniform gaps allow independent parity changes inside either polynomial.
        for width in range(span,max(span-2,1),-1):
            def splits():
                for gaps in itertools.product((1,2),repeat=width):
                    for i in range(1,width+1):
                        yield (tuple(itertools.accumulate(gaps[:i],initial=0)),
                               tuple(itertools.accumulate(gaps[i:],initial=0)))
            for d in ((1,2,.5) if phi.fixed==1 else (1,)):
                results.extend(trial(packet,facts,phi,X,d,splits()))
            dense = [(tuple(range(i+1)),tuple(range(width-i+1))) for i in range(1,width+1)]
            for v in (X,z):
                warped = sub(ONE,("sqrt",sub(ONE,v)))
                results.extend(trial(packet,facts,phi,warped,1,dense))
    return results


def expand(packet, starts):
    return translate(packet,starts)+gaps(packet,starts)
