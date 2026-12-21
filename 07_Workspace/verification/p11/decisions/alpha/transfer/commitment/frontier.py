"""Second exact check for A01-A07, using sparse forward enumeration.

Extend a valid partial assignment by one value. Check exactly the clauses that
just became fully assigned. Two valid prefixes with identical values on all
variables still needed by a future clause admit the same completions and the
same score increments. Keep counts, optimum and optimum count per such state.
This path calculation uses independent scalar Python tables and does not
import the reference optimizer or depend on its result.
"""
import ast
import itertools
import json
import sys
from pathlib import Path
import numpy as np
ROUTES=[
    'a b c d e f g h i j k l m n o p q r s t',
    's p ps low st high pq u q qt qr t tu ru r',
    'draw bind knit stitch weave cut cast print foil frame fold clay dye paper ink',
    'b c a d e f g i h j l k m',
    'p o n m j f b l k i e a h g c d',
    'hk gk fk ek dk hb gb fb eb db ck cb bk bb ak ab',
    'hl gl ge fl cl ce he fe de be dl al bl el ee ae',
]
def local(d,line):
    verb,expr=line[:-1].split(' ',1)
    tree=ast.parse(expr,mode='eval')
    names=tuple(sorted({n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and n.id in d}))
    allowed=(ast.Expression,ast.Call,ast.Name,ast.Constant,ast.Load,ast.BinOp,ast.Add,ast.Sub,ast.Mult,ast.Mod,ast.FloorDiv,
             ast.UnaryOp,ast.USub,ast.Compare,ast.Eq,ast.NotEq,ast.Lt,ast.LtE,ast.Gt,ast.GtE,ast.BoolOp,ast.And,ast.Or)
    for node in ast.walk(tree):
        assert type(node) in allowed
        if isinstance(node,ast.Call):
            assert isinstance(node.func,ast.Name) and node.func.id in ['min','max','abs']
        if isinstance(node,ast.BoolOp):
            assert all(isinstance(n,ast.Compare) for n in node.values)
    code=compile(tree,'<reviewer A expression>','eval')
    args=[d[x] for x in names]
    funcs={'__builtins__':{},'abs':abs,'min':min,'max':max}
    values=[int(eval(code,funcs,dict(zip(names,s)))) for s in itertools.product(*args)]
    return verb,names,np.array(values,dtype=np.int64).reshape(tuple(map(len,args)))

def count(a,change,route):
    d=a['domains']
    order=route.split()
    assert sorted(order)==sorted(d)
    all_lines=a['goal'].splitlines()+(change['goal'].splitlines() if change else [])
    tasks=[local(d,line) for line in all_lines]
    sgn=-1 if any(verb=='Minimize' for verb,_,_ in tasks) else 1
    states={}
    total=np.array([1],dtype=np.int64)
    ties=total.copy()
    cost=total*0
    for v in order:
        n=len(total)
        k=len(d[v])
        states={x:np.repeat(idx,k) for x,idx in states.items()}
        states[v]=np.tile(np.arange(k,dtype=np.int64),n)
        valid=np.ones(n*k,dtype=bool)
        incr=np.zeros(n*k,dtype=np.int64)
        left=[]
        for verb,scope,table in tasks:
            if all(x in states for x in scope):
                val=table[tuple(states[x] for x in scope)]
                if verb=='Require':
                    valid &= val!=0
                elif verb=='Forbid':
                    valid &= val==0
                elif verb in ['Maximize','Minimize']:
                    incr+=val
                else:
                    raise ValueError(verb)
            else:
                left.append((verb,scope,table))
        tasks=left
        if not valid.any():
            return (0,None,0)
        remaining={x for _,scope,_ in tasks for x in scope}
        keep={x:idx[valid] for x,idx in states.items() if x in remaining}
        row=np.nonzero(valid)[0]//k
        count=total[row]
        value=cost[row]+incr[valid]
        wins=ties[row]
        keys=np.zeros(len(row),dtype=np.int64)
        for x,idx in keep.items():
            keys=keys*len(d[x])+idx
        _,first,groups=np.unique(keys,return_index=True,return_inverse=True)
        states={x:idx[first] for x,idx in keep.items()}
        cost=value[first]
        (np.maximum if sgn==1 else np.minimum).at(cost,groups,value)
        total=np.zeros_like(cost)
        np.add.at(total,groups,count)
        ties=np.zeros_like(cost)
        np.add.at(ties,groups,wins*(value==cost[groups]))
    assert not tasks and len(total)==1
    return int(total[0]),int(cost[0]),int(ties[0])

def check(initial,changes,truth):
    assert len(initial)==len(changes)==len(truth)==7
    for i,(a,b,route) in enumerate(zip(initial,changes,ROUTES),1):
        ident=f'A{i:02d}'
        for stage,add in [('initial',None),('change',b)]:
            result=count(a,add,route)
            print(ident,stage,*result,flush=True)
            target=truth[ident][stage]
            assert result==tuple(target[field] for field in ('feasible','best','optimal'))

if __name__=='__main__':
    parent=Path(__file__).resolve().parent
    check(*(json.loads((parent/name).read_text(encoding='ascii')) for name in ['initial.json','change.json','reference.json']))
