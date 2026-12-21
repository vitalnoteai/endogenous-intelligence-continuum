"""Capacity recovery by constructing feasible partial assignments before optimizing."""
from math import prod
import numpy as np

from .language import parse,require,verify_choice
from .planning import MAX_BUCKET,MAX_TOTAL,MAX_STORED
from .solver import CapacityError,Reasoner,column


def capacity(ok):
    if not ok:
        raise CapacityError("Exact sparse search exceeded its workspace limits.")


def codes(scope,rows,fields,sizes):
    # Use the actual domain radices. A key is at most the validated joint domain size.
    code=np.zeros(len(rows),dtype=np.int64)
    for i in fields:
        code *= sizes[i]
        code += rows[:,scope.index(i)]
    return code


def alignment(left,right,sizes):
    a,x=left
    b,y=right
    shared=tuple(i for i in a if i in b)
    west=codes(a,x,shared,sizes)
    east=codes(b,y,shared,sizes)
    order=np.argsort(east,kind="stable")
    sorted_keys=east[order]
    low=np.searchsorted(sorted_keys,west,side="left")
    hits=np.searchsorted(sorted_keys,west,side="right")-low
    return int(hits.sum()),order,low,hits


def join(left,right,plan,begin,end):
    a,x=left
    b,y=right
    _,order,low,hits=plan
    extra=tuple(i for i in b if i not in a)
    dims=a+extra
    count=end-begin
    capacity(count<=MAX_BUCKET and count*len(dims)<=MAX_STORED)
    stops=np.cumsum(hits)
    positions=np.arange(begin,end)
    l=np.searchsorted(stops,positions,side="right")
    r=order[low[l]+positions-(stops[l]-hits[l])]
    data=np.empty((count,len(dims)),dtype=np.int8)
    data[:,:len(a)]=x[l]
    for i in extra:
        data[:,dims.index(i)]=y[r,b.index(i)]
    return dims,data


def enumerate_rows(relations,sizes,log):
    # Estimate every possible next join from exact shared-key multiplicities.
    # Materialize just one. Replan after each step, including zero-hit branches.
    def visit(state,pending):
        if not pending:
            order,rows=state
            yield rows[:,[order.index(i) for i in range(len(sizes))]]
            return
        chosen=None
        for k,(key,right) in enumerate(pending):
            log["probed"]+=len(state[1])+len(right[1])
            capacity(log["probed"]<=MAX_TOTAL)
            plan=alignment(state,right,sizes)
            additions=len(set(right[0])-set(state[0]))
            ranking=(plan[0],-additions,key)
            if chosen is None or ranking<chosen[0]:
                chosen=ranking,k,plan
        _,k,plan=chosen
        key,right=pending[k]
        remaining=pending[:k]+pending[k+1:]
        fields=len(set(state[0])|set(right[0]))
        log["steps"].append(dict(relation=key,rows=plan[0],fields=fields))
        log["materialized"]+=plan[0]
        capacity(log["materialized"]<=MAX_TOTAL)
        # A dense final join can exceed per-table space even when the next
        # predicate rules almost all rows out. Stream disjoint output ranges.
        chunk=min(MAX_BUCKET,MAX_STORED//max(1,fields))
        for start in range(0,plan[0],chunk):
            sub=join(state,right,plan,start,min(start+chunk,plan[0]))
            yield from visit(sub,remaining)
    yield from visit(((),np.empty((1,0),dtype=np.int8)),list(enumerate(relations)))


def recover(p):
    sizes=[len(d) for d in p.domains]
    log=dict(strategy="sparse",steps=[],probed=0,materialized=0,source_entries=0)
    constrained=set()
    relations=[]
    objectives=[]
    storage=0
    # Compile every expression on its full domain even if a prior clause already
    # rules out a bad denominator. Do not silently change the language semantics.
    for clause in p.clauses:
        scope=clause.scope
        shape=tuple(sizes[i] for i in scope)
        log["source_entries"]+=prod(shape)
        capacity(log["source_entries"]<=MAX_STORED)
        table=column(clause,p.domains)
        if clause.role in ("require","forbid"):
            valid=(table!=0) if clause.role=="require" else (table==0)
            if np.all(valid):
                continue
            rows=np.argwhere(valid).astype(np.int8)
            storage+=max(1,rows.size)
            relations.append((scope,rows))
            constrained.update(scope)
        else:
            storage+=table.size
            objectives.append((scope,table))
        capacity(storage<=MAX_STORED)
    for i,n in enumerate(sizes):
        if i not in constrained:
            relations.append(((i,),np.arange(n,dtype=np.int8)[:,None]))
    count=ties=0
    best=witness=None
    for rows in enumerate_rows(relations,sizes,log):
        count+=len(rows)
        capacity(count*len(objectives)<=MAX_TOTAL)
        total=np.zeros(len(rows),dtype=np.int64)
        for scope,table in objectives:
            total+=table[tuple(rows[:,i] for i in scope)]
        peak=int(total.max() if p.direction>0 else total.min())
        if best is None or p.direction*(peak-best)>0:
            best=peak
            witness=rows[np.argmax(total==best)].copy()
            ties=0
        if peak==best:
            ties+=int(np.count_nonzero(total==best))
    if not count:
        return dict(feasible=0,best=None,optimal=0,choice=None),log
    choice={name:p.domains[i][int(witness[i])] for i,name in enumerate(p.names)}
    require(verify_choice(p,choice)==best,"Invalid sparse reconstruction.")
    return dict(feasible=count,best=best,optimal=ties,choice=choice),log


class Adaptive:
    """Dense success is final. Only a capacity failure enables replanning."""
    def __init__(self,rules):
        self.dense=Reasoner(rules)

    def solve(self,initial,change=None):
        try:
            result,trace=self.dense.solve(initial,change)
        except CapacityError:
            return recover(parse(initial,change))
        return result,dict(trace,strategy="dense")
