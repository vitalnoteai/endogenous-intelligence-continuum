"""Optional private planner rerun. PYTHONPATH should include the author engine."""
from verify import *
from engine.optimize import solve
def evaluate(p):
 r=solve(p);return {'status':r['status'],'plan':r.get('plan',[])}
with open('planner.jsonl','w')as f:
 for r in get(28):
  p=r['problem'];p['actions']=p['actions'][:-1]
  for k in ['capacity','initial']:del p[k]['p7']
  print(json.dumps(evaluate(p)),file=f)
 for mask in range(4096):
  a=[dict(id=f'{i}_{j}',consume={f'r{i}':1,f'c{j}':1},produce={'done':1},cost=2+(j*3+i)%7)for i,j in product(range(3),range(4))if mask>>(4*i+j)&1]
  start={f'r{i}':1 for i in range(3)}|{f'c{j}':1 for j in range(4)}
  problem={'capacity':start|{'done':3},'initial':start,'goal':{'done':3},'actions':a,'budget':30,'max_steps':3}
  print(json.dumps(evaluate(problem) if mask else dict(status='empty',plan=[])),file=f)
