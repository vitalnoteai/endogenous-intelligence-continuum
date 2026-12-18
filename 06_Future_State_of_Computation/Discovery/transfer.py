"""Synthetic signed-law identification and compilation. No network. Run with Python 3.12 and numpy.
Default: reference reconstruction. --native: also requires author's engine in PYTHONPATH.
"""
from pathlib import Path
from itertools import product
import sys,random,json,csv
import numpy as np
native='--native' in sys.argv
if native:
 from engine.science import Active
 from engine.native import compile_obligations,execute_obligations
 from engine.language import normative
 source=Active()
roles=['BCSO:0049@open','BCSO:0056','BCSO:0052','BCSO:0049@close']
if native:
 for r in roles: assert source.require(r.split('@')[0])['id']==r.split('@')[0]
def simulator(x):
 q,incoming,demand=x
 for _ in range(incoming):q+=1
 for _ in range(demand):q-=1
 return q
def learn(samples):
 return [c for c in product((-1,0,1),repeat=3) if all(sum(a*b for a,b in zip(c,x))==y for x,y in samples)]
def observe(candidates,tests,budget):
 opts=[]
 for name,cost,x in tests:
  predictions={str(i):sum(a*b for a,b in zip(c,x)) for i,c in enumerate(candidates)}
  opts.append(dict(name=name,cost=cost,predictions=predictions))
 name=min([(p['cost'],p['name']) for p in opts if p['cost']<=budget and len(set(p['predictions'].values()))==len(candidates)],default=(0,'skip'))[1]
 if native:
  actual=normative('S10',dict(probes=opts,actions={str(i):str(c) for i,c in enumerate(candidates)},budget=budget))['result']
  assert actual==name
  return actual
 return name
def compile_law(c,mask,scales):
 # Invert a homogeneous identity by moving all other terms to the right.
 co=(*c,-1)
 ops={};caps=[]
 def reg(output,inputs,name,fn):
  ops[name]=fn
  caps.append(dict(output=output,inputs=inputs,executor=name,sources=[x.split('@')[0] for x in roles],cost=1))
 for j,k in enumerate(roles):
  reg(k,['raw'+str(j)],'decode'+str(j),lambda v,s=scales[j]:v//s)
  if co[j]:
   ix=[i for i,n in enumerate(co) if i!=j and n]
   weights=[-co[i]//co[j] for i in ix]
   reg(k,[roles[i] for i in ix],'solve'+str(j),lambda *vs,w=weights:sum(a*b for a,b in zip(w,vs)))
 inputs=['raw'+str(j) for j in range(4) if j not in mask]
 if native:
  p=compile_obligations([roles[mask[0]]],inputs,caps,4)
  if not p['ok']:return None
  return lambda v:execute_obligations(p,v,ops)[roles[mask[0]]]
 if len(mask)!=1:return None
 return lambda v:ops['solve'+str(mask[0])](*(ops['decode'+k[-1]](v[k]) for k in inputs))
def main():
 rng=random.Random(140267)
 tests=[('balanced',1,(20,3,3)),('add',2,(20,4,1)),('draw',3,(20,1,4))]
 records=[]; cache={};plans=hits=refused=0
 for panel in range(40):
  xs=[(rng.randrange(12,33),j,j) for j in range(1,9)]
  base=[(x,simulator(x)) for x in xs]
  cand=learn(base);assert len(cand)==3
  assert observe(cand,tests,1)=='skip'
  pick=observe(cand,tests,3)
  probe=next(x for n,_,x in tests if n==pick)
  plus=base+[(probe,simulator(probe))]
  unique=learn(plus);assert len(unique)==1
  c=unique[0]
  def ols(samples):return np.linalg.lstsq([x for x,y in samples],[y for x,y in samples],rcond=None)[0]
  passive=ols(base);active=ols(plus)
  for schema,scales in enumerate([(1,1,1,1),(2,5,3,2),(10,2,4,10)]):
   assert compile_law(c,[1,2],scales) is None
   refused+=1
   for missing in range(4):
    key=(c,missing,scales)
    if key in cache:hits+=1
    else:cache[key]=compile_law(c,[missing],scales);plans+=1
    fn=cache[key];assert fn
    for case in range(25):
     x=(rng.randrange(40,81),rng.randrange(1,15),rng.randrange(1,15))
     values=(*x,simulator(x))
     raw={'raw'+str(j):v*scales[j] for j,v in enumerate(values) if j!=missing}
     value=fn(raw)
     def solve(coeff):
      w=[*coeff,-1]
      if abs(w[missing])<1e-9:return ''
      return -sum(v*k for j,(v,k) in enumerate(zip(values,w)) if j!=missing)/w[missing]
     def success(r):return int(r!='' and abs(r-values[missing])<1e-8)
     records.append([panel,schema,missing,case,*values,pick,*c,value,success(value),success(solve(passive)),success(solve(active))])
 name='native' if native else 'reference'
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('panel schema missing case opening added demand closing probe c0 c1 c2 prediction exact passive_ols active_ols'.split());w.writerows(records)
 print(name,plans,'bindings',hits,'reuses',refused,'unresolved double masks')
 for m in [0,1,2,3,None]:
  rs=[r for r in records if m==None or r[2]==m]
  print(m,len(rs),[sum(r[i] for r in rs)for i in (-3,-2,-1)])
if __name__=='__main__':main()
