"""Native selection optional. The comparison path works without the private engine."""
import sys,json,itertools,math,random
from collections import Counter
from pathlib import Path
native='--native' in sys.argv
if native:from engine.language import normative
def read(law,probe):
 g,a,b=law;x,v,u=probe
 return x*(-math.expm1(-g*u*.05/v**b))/.05 if a else g*u/v**b
laws=list(itertools.product([.5,1],[0,1],[0,1]))
laws.append((read((.5,1,0),(4,3,1)),0,0))
probes=list(itertools.product([1,2,4,8],[1,2,3,4],[1,2,4]))
bounds=.17;actions={str(i):str(i)for i in range(len(laws))}
def catalog(p):
 values=[read(l,p)for l in laws];price=p[0]*p[2]+p[1];gap=min(abs(a-b)for a,b in itertools.combinations(values,2))
 return dict(name=str(p),cost=price,predictions={str(i):v for i,v in enumerate(values)},gap=gap,point=p)
menu=list(map(catalog,probes))
# The adapter filters overlapping intervals. The native rule chooses among sufficient tests.
allow=[v for v in menu if v['gap']>2*bounds]
best=min(allow,key=lambda v:(v['cost'],v['name']))
if native:
 result=normative('S10',{'actions':actions,'probes':[{k:p[k]for k in ['name','cost','predictions']}for p in allow],'budget':36})['result']
 assert result==best['name']
g=random.Random(570302)
scores={}
for b in [bounds,2*bounds]:
 z=Counter()
 for i in actions:
  for _ in range(1000):
   reading=best['predictions'][i]+g.uniform(-b,b)
   hits=[k for k,v in best['predictions'].items() if abs(reading-v)<=bounds]
   z['abstain' if len(hits)!=1 else 'correct' if hits[0]==i else 'wrong']+=1
 scores[str(b)]=z
data={'choice':best,'available':len(allow),'scores':scores}
print(data)
dest=Path('pulse.json')
if native:dest.write_text(json.dumps(data,indent=2)+'\n')
else:
 original=json.loads(dest.read_text())
 assert original['scores']==scores and original['choice']['point']==list(best['point']) and original['available']==len(allow)
