"""Search and challenge budgeted arithmetic graphs using observations only."""
import itertools
import numpy as np
from .fit import fit,refine
from .graph import evaluate, cost, eligible, identity,serialize
from .grammar import analyze, projections, abscissas, transforms, transform, backward, build


def arrays(packet):
    x,y,w = (np.asarray(packet[k],dtype=np.float64) for k in ("x","y","w"))
    if (x.ndim!=1 or y.shape!=x.shape or x.shape!=w.shape or len(x)<4 or not np.isfinite([x,y,w]).all()
            or not np.all(w>0) or not np.all(np.diff(x)>0)):
        raise ValueError("Provide sorted weighted scalar observations.")
    return x,y,w


def coordinates(packet, facts, phi, z, d):
    x,y,w = arrays(packet)
    if getattr(phi,"lift",None):
        degree = 2**phi.lift
        w = w/(degree*abs(y)**(degree-1))
        y = y**degree
    if phi.odd:
        positive = x>0
        x,y,w=x[positive],y[positive],w[positive]
        y = y/phi.odd-x
        w = w*abs(phi.odd)
    t = evaluate(serialize(z),x)
    base = evaluate(serialize(phi.baseline),x)
    scale = evaluate(serialize(phi.scale),x)
    target = (y-base)/scale
    w = w * abs(scale)
    adj = transform(target,d)
    inv,grad = backward(d)
    weights = abs(grad(adj))*w
    if not np.isfinite([t,adj,weights]).all() or max(weights)==0:
        return
    return t,adj,weights,target,w


def topologies(phi,z,d,limits):
    for terms in range(limits["constants"]-1,2,-1):
        for m in range(terms+1):
            p,q = tuple(range(m+1)),tuple(range(terms-m+1))
            if phi.fixed is not None and m==0:
                continue
            count = terms+1-int(phi.fixed is not None)
            graph = build(phi,z,d,p,q,np.arange(11.,11.+count))
            if eligible(graph,limits):
                yield p,q


def score(nodes, packet, dtype=np.float64):
    x,y,w = arrays(packet)
    out = evaluate(nodes,x,dtype)
    if not np.all(np.isfinite(out)):
        return float('inf')
    return float(np.max(abs(out-y)*w))


def scan(packet, verbose=False):
    facts=analyze(*arrays(packet)[:2])
    limits=packet["limits"]
    results=[]
    with np.errstate(all="ignore"):
        for phi,z,d in itertools.product(projections(facts),abscissas(facts,limits),transforms(facts,limits)):
            data = coordinates(packet,facts,phi,z,d)
            if data is None:
                continue
            t,adj,weights,target,w=data
            for p,q in topologies(phi,z,d,limits):
                coeff=fit(t,adj,weights,p,q,phi.fixed)
                merit = float("inf")
                if coeff is not None:
                    graph=build(phi,z,d,p,q,coeff)
                    if eligible(graph,limits):
                        merit=score(graph,packet)
                results.append((merit,(phi,z,d,p,q),coeff))
    return sorted(results,key=lambda item:item[0])


def polish(packet, choices, n=10):
    results=[]
    facts=analyze(*arrays(packet)[:2])
    with np.errstate(all="ignore"):
        for peak,plan,coeff in choices[:n]:
            if not np.isfinite(peak):
                continue
            phi,z,d,p,q = plan
            t,_,_,target,w=coordinates(packet,facts,phi,z,d)
            refined = refine(t,target,w,p,q,phi.fixed,coeff,*backward(d))
            graph = build(phi,z,d,p,q,refined)
            if eligible(graph,packet["limits"]):
                results.append((score(graph,packet),graph,plan,refined))
    return sorted(results,key=lambda r:r[0])
