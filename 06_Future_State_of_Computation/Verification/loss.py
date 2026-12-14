"""Day 1. Independent search and optional execution of the author runtime."""
from itertools import product,combinations
from pathlib import Path
from collections import Counter
import numpy as np,sys,json
native='--native' in sys.argv
laws=list(product([-1,0,1],[0,1,3]))
points=list(product([-3,0,3],[1,2,3]))
actions={str(i):str(law) for i,law in enumerate(laws)}
def reading(law,p):
 m,b=law;x,t=p
 return m*x-b*t
def price(p):return 1+p[1]+abs(p[0])//3
def fits(obs,P):
 return [law for law in laws if all(abs(y-reading(law,p))<=1 for y,p in zip(obs,P))]
menu=[];eligible=[]
for n in [1,2]:
 for P in combinations(points,n):
  menu.append(P)
  outputs={i:tuple(reading(law,p)for p in P) for i,law in enumerate(laws)}
  if all(max(abs(x-y) for x,y in zip(a,b))>2 for a,b in combinations(outputs.values(),2)):
   eligible.append((sum(map(price,P)),str(P),P,outputs))
cost,name,probe,_=min(eligible)
sources=['BCSO:0049','BCSO:0056','BCSO:0052']
registry={'net':lambda a,d:a-d,'signed':lambda x,m:x*m,'drain':lambda t,b:t*b,'stock':lambda opening,change,waste:opening+change-waste}
ops=[('net',['BCSO:0056','BCSO:0052'],'net'),('signed',['net','m'],'change'),('drain',['t','b'],'loss'),('stock',['BCSO:0049@open','change','loss'],'BCSO:0049@close')]
caps=[dict(inputs=ins,output=out,executor=k,cost=1,sources=sources)for k,ins,out in ops]
inputs=['BCSO:0049@open','BCSO:0056','BCSO:0052','m','b','t']
if native:
 from engine.science import Active
 from engine.native import compile_obligations,execute_obligations
 from engine.language import normative
 src=Active()
 for key in sources:assert src.require(key)['id']==key
 probes=[dict(name=n,cost=c,predictions={str(k):str(y)for k,y in o.items()})for c,n,p,o in eligible]
 picked=normative('S10',dict(probes=probes,actions=actions,budget=14))['result']
 assert picked==name
 assert normative('S10',dict(probes=probes,actions=actions,budget=cost-1))['result']=='skip'
 plan=compile_obligations(['BCSO:0049@close'],inputs,caps,4)
 assert plan['ok'] and len(plan['steps'])==4
def simulator(m,b,x,t):
 stock=100
 for k in range(abs(x)):stock+=m if x>0 else -m
 for j in range(t):stock-=b
 return stock
cases=[];summary=Counter()
for true in laws+[(m,2)for m in (-1,0,1)]:
 for noise in product([-1,0,1],repeat=len(probe)):
  obs=[simulator(*true,*p)-100+e for p,e in zip(probe,noise)]
  found=fits(obs,probe)
  theta=np.linalg.lstsq([[x,-t]for x,t in probe],obs,rcond=None)[0]
  # Deterministic lexicographic handling of round-off at ties.
  ols=min(laws,key=lambda c:round(float(sum((theta-np.asarray(c))**2)),10))
  inside=true in laws
  summary['in_menu' if inside else 'omitted']+=1
  if inside:
   assert found==[true]
   summary['identified']+=1;summary['rounded_fit_correct']+=int(ols==true)
  else:summary['deferred' if len(found)!=1 else 'false_accept']+=1
  preds=[]
  if len(found)==1:
   m,b=found[0]
   for x,t in product([-7,7],[4,5]):
    vals=dict(zip(inputs,[100,12+x,12,m,b,t]))
    yy=execute_obligations(plan,vals,registry)['BCSO:0049@close'] if native else 100+m*x-b*t
    actual=simulator(*true,x,t);preds.append([x,t,yy,actual])
    if inside:assert yy==actual;summary['forecasts']+=1
  cases.append([true,noise,obs,found,ols,preds])
res=dict(probe=probe,cost=cost,n_menu=len(menu),eligible=len(eligible),summary=summary,cases=cases)
filename=Path('loss.json')
if native:filename.write_text(json.dumps(res,separators=(',',':'))+'\n')
else:assert json.loads(filename.read_text())==json.loads(json.dumps(res))
print('Day 01 loss',probe,cost,len(menu),len(eligible),summary)
