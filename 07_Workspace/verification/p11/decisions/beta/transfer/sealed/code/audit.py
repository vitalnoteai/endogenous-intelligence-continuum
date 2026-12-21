"""Exact replay for the two blinded suites, using arbitrary-precision Python for references in recurrence()."""
from __future__ import annotations
import ast
from collections import defaultdict
from functools import cache
from math import prod
import keyword, itertools, operator, json, re, sys, time
from pathlib import Path
import numpy as np

BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}
CMP={ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Gt:operator.gt,ast.GtE:operator.ge,ast.Lt:operator.lt,ast.LtE:operator.le}
def numeric(node,env):
    def sub(n):return numeric(n,env)
    t=type(node)
    if t is ast.Constant:
        assert type(node.value) is int and abs(node.value)<=10**8
        out=np.asarray(node.value,dtype=np.int64)
    elif t is ast.Name:
        out=env[node.id]
    elif t is ast.UnaryOp:
        assert type(node.op) in (ast.Not,ast.USub)
        a=sub(node.operand)
        out=-a if type(node.op) is ast.USub else (a==0).astype(np.int64)
    elif t is ast.BinOp:
        a,b=sub(node.left),sub(node.right)
        if type(node.op) in (ast.FloorDiv,ast.Mod):assert np.all(b!=0)
        out=BIN[type(node.op)](a,b)
    elif t is ast.Compare:
        assert len(node.ops)==1
        out=CMP[type(node.ops[0])](sub(node.left),sub(node.comparators[0])).astype(np.int64)
    elif t is ast.BoolOp:
        vals=[sub(x)!=0 for x in node.values]
        r=vals[0]
        for v in vals[1:]: r=(r&v) if type(node.op) is ast.And else (r|v)
        out=r.astype(np.int64)
    elif t is ast.Call:
        assert type(node.func) is ast.Name and not node.keywords
        op=node.func.id
        assert len(node.args)==(1 if op=='abs' else 2)
        out={'abs':np.abs,'min':np.minimum,'max':np.maximum}[op](*(sub(x) for x in node.args))
    else:raise ValueError(t)
    assert np.max(np.abs(out))<=10**8
    return out

def validate_domains(dom):
    assert type(dom) is dict and 1<=len(dom)<=48
    for k,v in dom.items():
        assert re.fullmatch('[a-z][a-z0-9_]{0,23}',k) and not keyword.iskeyword(k) and k not in ('min','max','abs')
        assert type(v) is list and len(v)==len(set(v)) and 1<=len(v)<=12
        assert all(type(q) is int and abs(q)<=10000 for q in v)
    assert prod(map(len,dom.values()))<=10**17

def read(first,chg=None):
    assert set(first)=={'context','domains','goal'}
    if chg is not None:assert set(chg)=={'context','goal'}
    dom=first['domains']; validate_domains(dom)
    lines=first['goal'].splitlines()+(chg['goal'].splitlines() if chg else [])
    assert 0<len(lines)<=256
    objective=None; tests=[]
    for line in lines:
        m=re.fullmatch(r'(Require|Forbid|Minimize|Maximize) (.*)\.',line)
        assert m,line
        verb,src=m.groups()
        if verb.endswith('imize'):
            if objective is None:objective=verb
            assert objective==verb
        node=ast.parse(src,mode='eval')
        assert len(list(ast.walk(node)))<=160
        keys=tuple(sorted({n.id for n in ast.walk(node) if type(n) is ast.Name and n.id not in ('min','max','abs')}))
        assert prod(len(dom[v]) for v in keys)<=256000
        shape=tuple(len(dom[v]) for v in keys)
        env={v:np.asarray(dom[v],dtype=np.int64).reshape((1,)*i+(-1,)+(1,)*(len(keys)-i-1)) for i,v in enumerate(keys)}
        table=np.broadcast_to(numeric(node.body,env),shape)
        tests.append((keys,verb,src,table))
    assert objective is not None
    return dom,tests,1 if objective=='Maximize' else -1

class Logical(ast.NodeTransformer):
    """Normalize nonzero inputs to ordinary Python Booleans before and/or."""
    def visit_BoolOp(self,node):
        terms=[ast.Compare(self.visit(e),[ast.NotEq()],[ast.Constant(0)]) for e in node.values]
        return ast.BoolOp(node.op,terms)

def independent(tests):
    result=[]
    for keys,verb,src,_ in tests:
        # read() validates every node and call before this second implementation.
        node=ast.fix_missing_locations(Logical().visit(ast.parse(src,mode='eval')))
        result.append((keys,verb,compile(node,'<checked expression>','eval')))
    return result

safe={'__builtins__':{},'abs':abs,'min':min,'max':max}
def value(terms,env):
    objective=0
    for _,v,c in terms:
        x=eval(c,safe,env)
        if v=='Require':
            if not x:return None
        elif v=='Forbid':
            if x:return None
        else:objective+=int(x)
    return objective

def result(feasible,score,count,witness):
    return dict(feasible=int(feasible),best=int(score) if feasible else None,optimal=int(count),choice=witness if feasible else None)
def recurrence(dom,tests,sign,order):
    """Depth-first chronological enumeration, coalescing histories only when indistinguishable to all remaining clauses."""
    assert set(dom)==set(order) and len(dom)==len(order)
    terms=independent(tests)
    n=len(order)
    finish=[[] for _ in order]
    index={v:i for i,v in enumerate(order)}
    last=index.copy()
    for term in terms:
        j=max((index[v] for v in term[0]),default=0)
        finish[j].append(term)
        for v in term[0]:last[v]=max(last[v],j)
    keep=[tuple(v for v in order[:i] if last[v]>=i) for i in range(n+1)]
    choices={}
    @cache
    def visit(i,boundary):
        if i==n:return 1,0,1
        env=dict(zip(keep[i],boundary))
        key=order[i]
        total=ways=best=0
        for x in dom[key]:
            env[key]=x
            gain=value(finish[i],env)
            if gain is None:continue
            c,s,w=visit(i+1,tuple(env[v] for v in keep[i+1]))
            if not c:continue
            total+=c
            s+=gain
            if not ways or sign*(s-best)>0:
                best=s; ways=w; choices[i,boundary]=x
            elif s==best:ways+=w
        return total,best,ways
    c,s,w=visit(0,())
    witness={}
    if c:
        for i,k in enumerate(order):
            bd=tuple(witness[v] for v in keep[i])
            witness[k]=choices[i,bd]
        assert value(terms,witness)==s
    info=visit.cache_info()
    visit.cache_clear();choices.clear()
    return result(c,s,w,witness),info.misses

def work_order(dom,tests):
    graph={x:set() for x in dom}
    for keys,_,_,_ in tests:
        for x in keys:graph[x].update(set(keys)-{x})
    order=[]
    while graph:
        def score(x):
            ns=graph[x]
            fill=sum(1 for a,b in itertools.combinations(ns,2) if b not in graph[a])
            return (prod(len(dom[y]) for y in ns)*len(dom[x])*(fill+1),len(ns),x)
        x=min(graph,key=score);order.append(x)
        ns=graph.pop(x)
        for v in ns:
            graph[v].remove(x)
            graph[v].update(ns-{v})
    return order

def arrays(dom,tests,sign,order=None):
    """Combine simultaneous constraints by exact int64 tensor contractions.
    Counts are bounded by 10**17 and scores by 256*10**8. Discarded rows are masked before maxima.
    """
    if order is None:order=work_order(dom,tests)
    rank={x:i for i,x in enumerate(order)}
    assert set(rank)==set(dom)
    pending=defaultdict(list)
    def push(keys,n,s,w):
        i=min((rank[x] for x in keys),default=len(order))
        pending[i].append((keys,n,s,w))
    for keys,v,_,raw in tests:
        if v in ('Require','Forbid'):
            count=((raw!=0) if v=='Require' else (raw==0)).astype(np.int64)
            push(keys,count,None,count)
        else:push(keys,None,sign*raw,None)
    back=[]; peak=0
    for i,k in enumerate(order):
        factors=pending.pop(i,[])
        axes=tuple(sorted(set().union(*(row[0] for row in factors))-{k}))
        full=tuple(sorted((k,)+axes))
        shape=tuple(len(dom[v]) for v in full)
        peak=max(peak,prod(shape))
        if prod(shape)>9_000_000:raise MemoryError((k,shape))
        n=np.ones(shape,np.int64);w=np.ones(shape,np.int64);s=np.zeros(shape,np.int64)
        for keys,nn,ss,ww in factors:
            subshape=tuple(len(dom[x]) if x in keys else 1 for x in full)
            if nn is not None:n*=nn.reshape(subshape)
            if ww is not None:w*=ww.reshape(subshape)
            if ss is not None:s+=ss.reshape(subshape)
        axis=full.index(k)
        s[n==0]=-10**14
        idx=s.argmax(axis=axis)
        m=s.max(axis=axis)
        w[s!=np.expand_dims(m,axis)]=0
        cnt=n.sum(axis=axis)
        opt=w.sum(axis=axis)
        push(axes,cnt,np.where(cnt,m,0),opt)
        back.append((k,axes,idx))
    c,w,s=1,1,0
    for keys,nn,ss,ww in pending[len(order)]:
        assert not keys
        if nn is not None:c*=int(nn)
        if ww is not None:w*=int(ww)
        if ss is not None:s+=int(ss)
    env={};wi={}
    if c:
        for k,axes,idx in reversed(back):
            wi[k]=int(idx[tuple(wi[v] for v in axes)])
            env[k]=dom[k][wi[k]]
        assert value(independent(tests),env)==sign*s
    return result(c,sign*s,w,env),peak
def load(root,n):return json.loads((root/(n+'.json')).read_bytes())
def summary(a):return tuple(a[x] for x in ['feasible','best','optimal'])
def run(root,order_file=True):
    initial=load(root,'initial')
    change=load(root,'change')
    assert len(initial)==len(change) and len(initial) in (7,8)
    orders=load(root,'orders') if order_file else [None]*len(initial)
    refs=[]
    for i,first in enumerate(initial):
        r={}
        for stage,update in [('initial',None),('change',change[i])]:
            t=time.monotonic()
            d=read(first,update)
            a,peak=arrays(*d)
            r[stage]=dict(answer=a,peak=peak)
            print(i+1,stage,summary(a),peak,'rows',end=' ',flush=True)
            if orders[i]:
                b,visits=recurrence(*d,orders[i])
                assert summary(a)==summary(b),(a,b)
                r[stage].update(second=b,visited=visits)
                print(visits,'states',end=' ',flush=True)
            print(round(time.monotonic()-t,2),'s',flush=True)
        g=independent(read(first,change[i])[1])
        if r['initial']['answer']['choice']:
            print('old witness under change',value(g,r['initial']['answer']['choice']),flush=True)
        refs.append(r)
    return refs
if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    refs=run(root)
    (root/'evidence'/'truth.json').write_text(json.dumps(refs,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
