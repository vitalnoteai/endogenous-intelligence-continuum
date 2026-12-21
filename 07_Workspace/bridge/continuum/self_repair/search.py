"""Population search, ranked by an executable rule over observational evidence."""
import numpy as np
from .language import LIMIT,validate,examine

PARENT = "closeness"
FEATURES = ("closeness","matches","offset","alignment","opposite","spread","cost","low","high","variation")


def priorities(policy,f):
    if type(policy) is str and policy in FEATURES:
        return f[policy]
    if type(policy) is not list or len(policy)!=3 or policy[0] not in ("+","-","*","min","max"):
        raise ValueError("Bad priority expression.")
    op,a,b=policy
    return {"+":np.add,"-":np.subtract,"*":np.multiply,"min":np.minimum,"max":np.maximum}[op](
        priorities(a,f),priorities(b,f))


def evidence(m,y,cost):
    d=m-y
    c=d.mean(axis=1)
    centered=m-m.mean(axis=1,keepdims=True)
    norm=np.sqrt(np.sum(centered**2,axis=1))
    t=y-y.mean()
    mag=np.sqrt(np.sum(t**2))
    corr=(centered*t).sum(axis=1)/np.maximum(1.e-8,norm*mag)
    return dict(closeness=1/(1+abs(d).mean(axis=1)),matches=(d==0).mean(axis=1),
                offset=1/(1+abs(d-c[:,None]).mean(axis=1)),alignment=corr,opposite=-corr,
                spread=1/(1+abs(mag-norm)),cost=1/np.asarray(cost,dtype=float),
                low=(d<=0).mean(axis=1),high=(d>=0).mean(axis=1),variation=norm/(norm+1))


def combine(values,left,right):
    """Apply the same primitive set to every pair. Mask invalid eager branches."""
    a,b=values[left],values[right]
    for op,fn in (("+",np.add),("-",np.subtract),("*",np.multiply),("min",np.minimum),
                  ("max",np.maximum),("//",np.floor_divide),("%",np.remainder),
                  ("<",np.less),("==",np.equal)):
        with np.errstate(all="ignore"):
            v=fn(a,b).astype(np.int64,copy=False)
        if op in ("//","%"):
            v[(b==0).any(axis=1),0]=LIMIT+1
        yield op,v
    yield "abs",abs(a)


def solve(data,policy=PARENT,width=16,rounds=4,branches=True):
    count=validate(data)
    rows=data["train"]
    y=np.asarray([r[-1] for r in rows],dtype=np.int64)
    features=np.asarray(rows,dtype=np.int64).T[:-1]
    nodes,values,costs,depths,seen=[],[],[],[],{}
    receipt=dict(policy=policy,expanded=0,unique=0,rounds=[],branch_tests=0)
    winner=None

    def store(v,expr,size=1,depth=1):
        nonlocal winner
        k=v.tobytes()
        if k in seen or size>128 or depth>24:
            return
        i=len(nodes)
        seen[k]=i
        nodes.append(expr)
        values.append(v)
        costs.append(size)
        depths.append(depth)
        if k==wanted and winner is None:
            winner=i

    wanted=y.tobytes()
    for i,v in enumerate(features):
        store(v,"x"+str(i))
    for n in range(-4,5):
        store(np.full(len(y),n,dtype=np.int64),n)

    leaves=list(range(len(nodes)))
    frontier=leaves
    elite=[]
    for step in range(rounds):
        if winner is not None or not frontier:
            break
        previous=len(nodes)
        pool=leaves+elite
        a=np.repeat(frontier,len(pool))
        b=np.tile(pool,len(frontier))
        if step:
            a,b=np.r_[a,b],np.r_[b,a]
        mat=np.asarray(values)
        for op,series in combine(mat,a,b):
            receipt["expanded"]+=len(series)
            valid=np.flatnonzero((abs(series)<=LIMIT).all(axis=1))
            for j in valid:
                v=series[j]
                if v.tobytes() in seen:
                    continue
                p,q=a[j],b[j]
                if op=="abs":
                    store(v,[op,nodes[p]],1+costs[p],1+depths[p])
                else:
                    store(v,[op,nodes[p],nodes[q]],1+costs[p]+costs[q],1+max(depths[p],depths[q]))
        indices=np.arange(previous,len(nodes))
        if not len(indices):
            break
        signals=evidence(np.asarray(values[previous:],dtype=float),y.astype(float),costs[previous:])
        rank=priorities(policy,signals)
        choice=indices[np.argsort(-rank,kind="stable")[:width]]
        frontier=choice.tolist()
        elite=frontier[:width//2]+elite[:width//2]
        receipt["rounds"].append(dict(new=len(indices),best_hits=int(np.max(np.rint(
            signals["matches"]*len(rows)))),frontier=nodes[frontier[0]]))

    # Synthesize a conditional only when observed error sets can be separated.
    if branches and winner is None:
        raw=np.asarray(values)
        match=raw==y
        support=match.sum(axis=1)
        parts=np.lexsort((np.asarray(costs),-support))[:256]
        masks=np.packbits(raw!=0,axis=1)
        lookup={}
        for i,m in enumerate(masks):
            lookup.setdefault(m.tobytes(),i)
        best=None
        for i in parts[:100]:
            other=np.flatnonzero(np.all(match[parts]|match[i],axis=1))
            for j in parts[other[:16]]:
                receipt["branch_tests"]+=1
                mask=lookup.get(np.packbits(~match[j]).tobytes())
                if mask is None:
                    # Some rows are consistent with either branch.
                    req=(~match[j])|(~match[i])
                    keys=raw[:,req]!=0
                    ok=np.flatnonzero((keys==match[i,req]).all(axis=1))
                    if not len(ok):
                        continue
                    mask=int(ok[0])
                size=1+costs[mask]+costs[i]+costs[j]
                if best is None or size<best[0]:
                    best=(size,mask,i,j)
                if receipt["branch_tests"]>=80:
                    break
            if receipt["branch_tests"]>=80:
                break
        if best:
            size,m,i,j=best
            store(y,["if",nodes[m],nodes[i],nodes[j]],size,1+max(depths[m],depths[i],depths[j]))
    receipt["unique"]=len(nodes)
    best=winner if winner is not None else int(np.argmax((np.asarray(values)==y).sum(axis=1)))
    result,check=examine(nodes[best],data)
    receipt.update(candidate=nodes[best],check=check)
    return result,receipt
