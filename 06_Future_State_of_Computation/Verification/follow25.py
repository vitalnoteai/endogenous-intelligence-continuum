"""Additional separate native run. Supply private compiler path in EIC_COMPILER."""
import os,sys,json
from pathlib import Path
root=Path(os.environ['EIC_COMPILER'])
sys.path[:0]=[str(root/'robust_iteration'),str(root)]
from run_envelope import scalar,original,compact,LOADS,construct_catalog,choose,evaluate_batch,admissible
import numpy as np
x=construct_catalog()
integers=np.all(x%1==0,axis=1)
assert len(x)==2433
with open('second25.jsonl','w') as out:
 for seed in range(219101,219125):
  for family in original.FAMILIES:
   p=original.make_profile(seed,family,'final')
   obs=[evaluate_batch(p,x,arrival_scale=l) for l in LOADS]
   base=min(np.flatnonzero(integers),key=lambda i:original.rank(obs[0]['aggregates'][i]))
   a=choose(obs,x,admissible(obs,x,base)&integers)
   b=choose(obs,x,admissible(obs,x,a))
   rec={'seed':seed,'family':family,'origin':p,'old':x[a].tolist(),'new':x[b].tolist(),'values':{}}
   for stream in [202,303,304,305,306,401,402,403,404,405,701,702,703,704,705]:
    force=original.forcing(p,stream)
    vals=[]
    for l in LOADS:
     f={'arrival':force['arrival']*l,'shock':force['shock'].copy()}
     vals.append([compact(scalar(p,x[v].tolist(),f,False)) for v in (a,b)])
    rec['values'][str(stream)]=vals
   print(json.dumps(rec,default=lambda y:y.item(),separators=(',',':')),file=out,flush=True)
  print(seed,flush=True)
