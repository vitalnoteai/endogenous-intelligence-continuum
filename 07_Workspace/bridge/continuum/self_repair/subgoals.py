"""Retain intermediate computations using an ordered portfolio of learned ranking expressions."""
import numpy as np
from .language import validate,examine,LIMIT
from .search import combine,evidence

WIDTH=56
ROUNDS=6
BRANCH_LIMIT=80
COMMUTATIVE={"+","*","min","max","=="}


def signals(mat,target,cost):
    values=mat.astype(float)
    y=target.astype(float)
    raw=evidence(values,y,cost)
    # A constant residual or a repeated ratio suggests another possible step.
    delta=values-y
    raw["balance"]=1/(1+np.abs(np.mean(delta,axis=1)))
    raw["parallel"]=np.abs(raw["alignment"])
    raw["distance"]=1/(1+np.abs(delta).max(axis=1))
    raw["relative"]=np.mean(1/(1+np.abs(delta)/(1+np.abs(y))),axis=1)
    raw["nonzero"]=np.minimum(np.mean(values==0,axis=1),np.mean(values!=0,axis=1))
    raw["scaled"]=np.mean(np.abs(values)==np.abs(y),axis=1)
    return raw


def score_rule(rule,features):
    if isinstance(rule,str):
        return features[rule]
    op,l,r=rule
    fn={"+":np.add,"-":np.subtract,"*":np.multiply,"min":np.minimum,"max":np.maximum}[op]
    return fn(score_rule(l,features),score_rule(r,features))


def order(rule,features,cost,limit):
    # Resolve near ties by description length, then construction order.
    score=np.round(score_rule(rule,features),11)
    if len(cost)>limit:
        cut=np.partition(score,-limit)[-limit]
        pool=np.flatnonzero(score>=cut)
    else:
        pool=np.arange(len(cost))
    return pool[np.lexsort((pool,cost[pool],-score[pool]))[:limit]]


def select(rules,features,cost,width):
    from .practice import digest
    cache={}
    for rule in rules:
        name=digest(rule)
        if name not in cache:
            cache[name]=iter(order(rule,features,cost,width))
    streams=[cache[digest(rule)] for rule in rules]
    chosen={}
    # Spend an equal number of slots per entry, recycling duplicate hits.
    while len(chosen)<min(width,len(cost)):
        for stream in streams:
            pick=next(i for i in stream if i not in chosen)
            chosen[pick]=None
            if len(chosen)==min(width,len(cost)):
                break
    return list(chosen)


class Population:
    """One value vector per observed behavior. Query inputs never participate in ranking."""

    def __init__(self,rows,n):
        self.y=np.array([r[-1] for r in rows],dtype=np.int64)
        self.mat=np.array(rows,dtype=np.int64).T[:n].copy()
        self.mat=np.vstack([self.mat,np.repeat(np.arange(-4,5)[:,None],len(rows),axis=1)])
        self.expr=["x"+str(i) for i in range(n)]+list(range(-4,5))
        self.cost=np.ones(len(self.expr),dtype=np.int32)
        self.seen={v.tobytes() for v in self.mat}
        self.visits=0
        self.branches=0

    def expand(self,front,pool):
        left=np.repeat(front,len(pool))
        right=np.tile(pool,len(front))
        # Include reverse operations against old nodes only.
        old=~np.isin(right,front)
        a,b=np.r_[left,right[old]],np.r_[right,left[old]]
        values,items,costs=[],[],[]
        for op,v in combine(self.mat,a,b):
            valid=(np.abs(v)<=LIMIT).all(axis=1)
            self.visits+=len(v)
            if op=="abs":
                valid&=(np.arange(len(a))%len(pool)==0)&(np.arange(len(a))<len(left))
            elif op in COMMUTATIVE:
                valid&=np.arange(len(a))<len(left)
            for j in np.flatnonzero(valid):
                row=v[j]
                key=row.tobytes()
                if key in self.seen:
                    continue
                l,r=a[j],b[j]
                size=1+int(self.cost[l])+(int(self.cost[r]) if op!="abs" else 0)
                if size>128:
                    continue
                self.seen.add(key)
                costs.append(size)
                items.append([op,self.expr[l]] if op=="abs" else [op,self.expr[l],self.expr[r]])
                values.append(row)
        start=len(self.expr)
        if items:
            self.expr.extend(items)
            self.mat=np.vstack((self.mat,np.array(values)))
            self.cost=np.r_[self.cost,np.array(costs,dtype=np.int32)]
        return start

    def conditional(self):
        # A partition must cover every observed row. The two branches may overlap.
        match=self.mat==self.y
        support=match.sum(axis=1)
        parts=np.lexsort((self.cost,-support))[:512]
        truth=self.mat!=0
        candidates=np.flatnonzero(truth.any(axis=1)&~truth.all(axis=1))
        _,unique=np.unique(np.packbits(truth[candidates],axis=1),axis=0,return_index=True)
        tests=candidates[unique]
        best=None
        for i in parts[:96]:
            ok=parts[np.all(match[parts]|match[i],axis=1)]
            for j in ok[:12]:
                if self.branches>=BRANCH_LIMIT:
                    break
                self.branches+=1
                req=~(match[i]&match[j])
                options=tests[(truth[tests][:,req]==match[i,req]).all(axis=1)]
                if len(options):
                    cond=options[np.argmin(self.cost[options])]
                    length=1+int(self.cost[cond]+self.cost[i]+self.cost[j])
                    item=(length,int(cond),int(i),int(j))
                    if length<=128 and (best is None or item<best):
                        best=item
            if self.branches>=BRANCH_LIMIT:
                break
        if best:
            return ["if",*(self.expr[i] for i in best[1:])]
        return None


def infer(data,rules,width=WIDTH,rounds=ROUNDS):
    if not rules:
        raise ValueError("A search must have a ranking.")
    pop=Population(data["train"],validate(data))
    leaves=list(range(len(pop.expr)))
    front=leaves
    keep=[]
    start=0
    trajectory=[]
    answer=None
    for step in range(rounds+1):
        if len(pop.expr)==start:
            break
        exact=np.flatnonzero((pop.mat[start:]==pop.y).all(axis=1))+start
        if len(exact):
            best=exact[np.argmin(pop.cost[exact])]
            answer,_=examine(pop.expr[best],data)
            break
        if step==rounds:
            expr=pop.conditional()
            if expr is not None:
                answer,_=examine(expr,data)
            break
        if step:
            cost=pop.cost[start:]
            f=signals(pop.mat[start:],pop.y,cost)
            front=[int(idx+start) for idx in select(rules,f,cost,width)]
            trajectory.append(int(np.max(np.rint(f["matches"]*len(pop.y)))))
        start=pop.expand(front,leaves+keep+(front if step else []))
        if step:
            keep=front[:width//2]+keep[:width//2]
    return answer,dict(rule=rules,visits=pop.visits,branches=pop.branches,unique=len(pop.seen),
                       hits=trajectory,fit=answer is not None)
