"""Reviewer Alpha's exact evaluator and independent scalar witness audit.

A sentence table uses only its named domains. For a fixed assignment to the
remaining variables, independent components multiply counts and sum scores.
Partition by a forgotten coordinate, then add the counts and sum multiplicities
only for scores equal to the optimum. Storing an attaining coordinate at each
partition allows a complete witness to be recovered in reverse. Counts never
exceed the contract product bound of 10^17. Score magnitudes are at most
256 * 10^8, so signed 64-bit operations suffice.
"""
from __future__ import annotations
import ast
import functools
import json
import keyword
import math
import operator
import re
import sys
from pathlib import Path
import numpy as np

OPS = {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,
       ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,
       ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,
       ast.LtE:operator.le,ast.Gt:operator.gt,ast.GtE:operator.ge}
FUN = {'min':(2,np.minimum),'max':(2,np.maximum),'abs':(1,np.abs)}

def _object(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError('duplicate JSON key')
        result[k]=v
    return result

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=_object)

def clause(node, grid):
    def walk(child):
        return clause(child,grid)
    if type(node) is ast.Name:
        val=grid[node.id]
    elif type(node) is ast.Constant:
        assert type(node.value) is int
        val=node.value
    elif type(node) is ast.UnaryOp:
        op = {ast.USub:np.negative,ast.Not:np.logical_not}[type(node.op)]
        val=op(walk(node.operand))
    elif type(node) is ast.BoolOp:
        op = {ast.And:np.logical_and,ast.Or:np.logical_or}[type(node.op)]
        val=functools.reduce(op,[walk(x) for x in node.values])
    elif type(node) is ast.BinOp:
        a,b=walk(node.left),walk(node.right)
        if type(node.op) in (ast.FloorDiv,ast.Mod):
            assert not np.any(b==0)
        val=OPS[type(node.op)](a,b)
    elif type(node) is ast.Compare:
        assert len(node.ops)==len(node.comparators)==1
        val=OPS[type(node.ops[0])](walk(node.left),walk(node.comparators[0]))
    elif type(node) is ast.Call:
        assert type(node.func) is ast.Name and not node.keywords
        argc,fun=FUN[node.func.id]
        assert len(node.args)==argc
        val=fun(*(walk(x) for x in node.args))
    else:
        raise ValueError(type(node))
    val=np.asarray(val,dtype=np.int64)
    assert np.max(val)<=10**8 and np.min(val)>=-10**8
    return val

def requirements(initial,change=None):
    assert set(initial)=={'context','domains','goal'}
    assert isinstance(initial['context'],str) and initial['context'].strip()
    domains=initial['domains']
    assert type(domains) is dict and 1<=len(domains)<=48
    for name,vals in domains.items():
        assert re.fullmatch('[a-z][a-z0-9_]{0,23}',name)
        assert not keyword.iskeyword(name) and name not in FUN
        assert type(vals) is list and 1<=len(vals)<=12 and len(set(vals))==len(vals)
        assert all(type(x) is int and -10000<=x<=10000 for x in vals)
    assert math.prod(map(len,domains.values()))<=10**17
    lines=initial['goal'].splitlines()
    assert any(line.startswith(('Maximize ','Minimize ')) for line in lines)
    if change is not None:
        assert set(change)=={'context','goal'}
        assert isinstance(change['context'],str) and change['context'].strip()
        lines.extend(change['goal'].splitlines())
    assert 1<=len(lines)<=256
    direction=0
    clauses=[]
    for line in lines:
        kind,expr=re.fullmatch(r'(Require|Forbid|Maximize|Minimize) (.+)\.',line).groups()
        assert '#' not in expr
        if kind in ('Maximize','Minimize'):
            sign=1 if kind=='Maximize' else -1
            assert direction in (0,sign)
            direction=sign
        tree=ast.parse(expr,mode='eval')
        assert len(list(ast.walk(tree)))<=160
        used=tuple(sorted({n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and n.id not in FUN}))
        assert math.prod(len(domains[x]) for x in used)<=256000
        clauses.append((kind,tree.body,used))
    return domains,direction,clauses

def solve(initial,change=None,peak=8_000_000):
    d,direction,clauses=requirements(initial,change)
    def shape(used):
        return tuple(len(d[x]) for x in used)
    factors=[]
    for kind,tree,used in clauses:
        grid={x:np.asarray(d[x],dtype=np.int64).reshape(tuple(len(d[y]) if x==y else 1 for y in used)) for x in used}
        val=np.broadcast_to(clause(tree,grid),shape(used))
        if kind in ('Require','Forbid'):
            ok=(val!=0) if kind=='Require' else (val==0)
            factors.append((used,ok,None,ok))
        else:
            factors.append((used,None,direction*val,None))
    free=set(d)
    history=[]
    while free:
        def group(x):
            return {x}.union(*(s for s,*_ in factors if x in s))
        budget=lambda x:math.prod(shape(group(x)))
        x=min(free,key=lambda x:(budget(x),x))
        if budget(x)>peak:
            raise MemoryError(f'split needed at {x}: {budget(x)}')
        used=tuple(sorted(group(x)))
        axis=used.index(x)
        remaining=tuple(y for y in used if x!=y)
        count=np.ones(shape(used),dtype=np.int64)
        value=np.zeros_like(count)
        ways=np.ones_like(count)
        keep=[]
        for scope,c,v,w in factors:
            if x not in scope:
                keep.append((scope,c,v,w))
                continue
            view=tuple(len(d[y]) if y in scope else 1 for y in used)
            if c is not None:
                count*=c.reshape(view)
                ways*=w.reshape(view)
            if v is not None:
                value+=v.reshape(view)
        value[count==0]=-10**14
        best=value.max(axis=axis)
        history.append((x,remaining,value.argmax(axis=axis)))
        ways[value!=np.expand_dims(best,axis)]=0
        best=np.where(best==-10**14,0,best)
        keep.append((remaining,count.sum(axis=axis),best,ways.sum(axis=axis)))
        factors=keep
        free.remove(x)
    count=ways=1
    best=0
    for scope,c,v,w in factors:
        assert not scope
        if c is not None:
            count*=int(c)
            ways*=int(w)
        if v is not None:
            best+=int(v)
    if count==0:
        return dict(feasible=0,best=None,optimal=0,choice=None)
    pos={}
    for x,scope,which in reversed(history):
        pos[x]=int(which[tuple(pos[z] for z in scope)])
    return dict(feasible=count,best=direction*best,optimal=ways,choice={x:d[x][pos[x]] for x in d})

class Scalar(ast.NodeTransformer):
    """Python booleans become explicit integers. Arithmetic is over Python ints."""
    def visit_BoolOp(self,node):
        # Each operand is reduced to truth first, yielding the specified 0/1.
        children=[self.visit(n) for n in node.values]
        norm=[ast.Compare(left=v,ops=[ast.NotEq()],comparators=[ast.Constant(0)]) for v in children]
        return ast.BoolOp(op=node.op,values=norm)

def scalar_forms(initial,change=None):
    d,direction,items=requirements(initial,change)
    forms=[]
    for kind,tree,scope in items:
        # clause() accepts only arithmetic nodes, names and the three functions.
        clause(tree,{x:np.int64(d[x][0]) for x in scope})
        checked=ast.fix_missing_locations(ast.Expression(body=Scalar().visit(tree)))
        forms.append((kind,compile(checked,'<written requirement>','eval'),scope))
    return d,forms

def scalar(code,choice):
    return int(eval(code,{'__builtins__':{},'abs':abs,'min':min,'max':max},choice))

def audit(initial,change,answer,truth):
    if type(answer) is not dict or set(answer)!={'feasible','best','optimal','choice'}:
        return False,'missing or malformed answer'
    for field in ('feasible','best','optimal'):
        actual,expect=answer[field],truth[field]
        if type(actual) is not type(expect) or actual!=expect:
            return False,field+' incorrect'
    w=answer['choice']
    if answer['feasible']==0:
        return (True,'pass') if w is None else (False,'non-null infeasible witness')
    d,forms=scalar_forms(initial,change)
    if type(w) is not dict or set(w)!=set(d):
        return False,'incorrect choice schema'
    for x,values in d.items():
        if type(w[x]) is not int or w[x] not in values:
            return False,'out-of-domain choice'
    score=0
    for i,(kind,code,_) in enumerate(forms,1):
        val=scalar(code,w)
        if kind=='Require' and not val or kind=='Forbid' and val:
            return False,f'violated clause {i}'
        if kind in ['Maximize','Minimize']:
            score+=val
    return (True,'pass') if score==truth['best'] else (False,'witness does not attain objective')

def references(initial,changes,prefix,log=False):
    assert len(initial)==len(changes)==7
    out={}
    for i,(a,b) in enumerate(zip(initial,changes),1):
        ident=f'{prefix}{i:02d}'
        result={}
        for stage,add in [('initial',None),('change',b)]:
            ans=solve(a,add)
            assert audit(a,add,ans,ans)==(True,'pass')
            result[stage]=ans
            if log:
                print(ident,stage,ans['feasible'],ans['best'],ans['optimal'],flush=True)
        out[ident]=result
    return out

def grade(initial,changes,truth,answers,prefix):
    out={}
    for slot,raw in answers.items():
        entry=out[slot]={}
        for i,(a,b) in enumerate(zip(initial,changes),1):
            ident=f'{prefix}{i:02d}'
            decisions={}
            for stage,add in [('initial',None),('change',b)]:
                ans=raw.get(stage,{}).get(ident)
                ok,note=audit(a,add,ans,truth[ident][stage])
                decisions[stage]=ok
                decisions[stage+'_reason']=note
            decisions['pass']=decisions['initial'] and decisions['change']
            entry[ident]=decisions
    return out

def render(x):
    return (json.dumps(x,ensure_ascii=True,indent=2,sort_keys=True,allow_nan=False)+'\n').encode('ascii')

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('prefix',choices=['A','B'])
    p.add_argument('initial',type=Path)
    p.add_argument('changes',type=Path)
    p.add_argument('--sealed-reference',type=Path)
    p.add_argument('--write-reference',type=Path)
    p.add_argument('--answers',type=Path)
    p.add_argument('--write-grades',type=Path)
    args=p.parse_args()
    initial,changes=read(args.initial),read(args.changes)
    truth=references(initial,changes,args.prefix,log=True)
    if args.sealed_reference:
        assert truth==read(args.sealed_reference)
    if args.write_reference:
        args.write_reference.write_bytes(render(truth))
    if args.answers:
        assert args.write_grades
        grades=grade(initial,changes,truth,read(args.answers),args.prefix)
        args.write_grades.write_bytes(render(grades))

if __name__=='__main__':
    main()
