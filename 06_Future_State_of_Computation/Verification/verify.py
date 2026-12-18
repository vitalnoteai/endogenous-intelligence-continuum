"""Run from this directory. Independent numerical checks of Series II.
No engine imports. All tolerances, seeds and policies below are part of this edition."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,permutations,combinations
from statistics import mean,median
from functools import lru_cache
import csv,hashlib,io,json,math,random,sys,zipfile,os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from scipy.optimize import linear_sum_assignment,linprog
from scipy.stats import hypergeom
if not __debug__:raise RuntimeError('Run without -O')
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('..')
if not (base/'Data').exists():base=Path('../base')
def pinned(path,key):
 b=(base/path).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==key,path
 return b
zipdata=zipfile.ZipFile(io.BytesIO(pinned('Data/Observations.zip','03f26cb8a7db1b76644531b44392f92a0ce99b60')))
observed=pinned('Discovery/native.csv','6ee3e2e77c9a4841be818a0a091ff4acacfe93b5')
tables=pinned('Data/Tables.csv','fd715d27ffa8017a46a7c6b2c6410f70f0a0ca09')
def get(n):return [json.loads(x) for x in zipdata.open('records/'+str(n).zfill(2)+'.jsonl')]
def section(n):return zipdata.read('Section10/'+n).decode()
def flat(x):return list(x)
def truth(v):return int(bool(v))
def cost(a):return 2*int(a[0])+int(a[1])+int(a[2]) if a!='-' else 0
results={}
def out(n,**kw):
 s=json.dumps(kw,sort_keys=True,default=lambda a:a.item(),allow_nan=False)
 print(n,s,flush=True);results[str(n).zfill(2)]=json.loads(s)
def close(x,y,tol=1e-8):assert abs(x-y)<=tol,(x,y)
def day1():
 p=json.loads(section('profiles.json'));rs=list(csv.DictReader(io.StringIO(section('dispatch.csv'))))
 assert len(rs)==14400==len(set((r['profile'],r['condition'],r['method'])for r in rs))
 @lru_cache(None)
 def lost(i,z,a):
  d=p[i];path,lag,stock=map(int,z);alt,stage,feed=map(int,a)
  power=d['p']-d['shared']*(path and not alt)
  t0=d['lag'] if lag and not stage else 0
  inc=d['feed'] if feed or not stock else 0
  demand=[max(0,v-power)for v in d['load']]
  # Cumulative withdrawals bounded by both replenishment and the service envelope
  served=0
  for t,v in enumerate(demand):
   served=min(d['store']+inc*t,served+(min(v,d['rate']) if t>=t0 else 0))
  return sum(demand)-served
 groups=defaultdict(list);totals=defaultdict(Counter)
 for r in rs:
  i=int(r['profile']);z=r['condition'];a=r['action'];m=r['method']
  y=0 if a=='-'else lost(i,z,a)
  assert cost(a)==int(r['price'])<=3 and y==int(r['lost']) and (a!='-' and not y)==(r['complete']=='True')
  totals[m].update(done=int(r['complete']=='True'),inspections=int(r['tests']),charge=cost(a),loss=y)
  if m=='reuse':groups[i,r['seen']].append(r)
 options=[format(k,'03b') for k in range(7)]
 for (i,seen),rr in groups.items():
  a=rr[0]['action'];assert all(r['action']==a for r in rr)
  assert min((cost(q) for q in options if all(lost(i,r['condition'],q)==0 for r in rr)),default=9)==(9 if a=='-'else cost(a))
 assert totals['reuse']==totals['conventional']==dict(done=1040,inspections=1976,charge=1272,loss=0)
 assert totals['AB']['inspections']==3200
 traces=json.loads(section('rewired.json'))['runs'];assert sum(z['used']for z in traces)==52 and sum(z['expanded']for z in traces)==1300
 rows=list(csv.DictReader(io.StringIO(observed.decode())))
 assert len(rows)==12000
 for r in rows:
  vals=[int(r[k])for k in ('opening','added','demand','closing')]
  j=int(r['missing']);coeff=[1,1,-1,-1]
  assert int(r['prediction'])==vals[j]==-sum(c*v for k,(c,v) in enumerate(zip(coeff,vals))if k!=j)*coeff[j]
 # A second probe with the opposite sign gives a lack-of-fit check. Residual threshold 1.
 # One-unit constant loss is outside the proposed model but can be hidden by noise.
 stats=Counter()
 for law,leak,e,h in product([-1,0,1],[0,1,3],range(-1,2),range(-1,2)):
  y=3*law-leak+e;w=-3*law-leak+h
  a=[k for k in [-1,0,1]if abs(3*k-y)<=1 and abs(-3*k-w)<=1]
  stats[str(leak)+'_loss_'+('defer' if not a else 'correct_slope' if a==[law] else 'incorrect')]+=1
 out(1,dispatch=len(rs),groups=len(groups),law_checks=len(rows),probe=stats,conventional=totals['conventional'])
def day2():
 rows=get(2);qset={(r['q'],r['extra']) for r in rows}
 assert len(qset)==20
 for r in rows:
  q,p=r['q'],r['extra'];delta=100*q*(1-q)-p
  close(r['regret'],max(0,delta if r['selection']=='shared'else -delta))
 rr={}
 for rho in [0,.25,.5,.75,1]:
  # Joint failure q² + rho*q*(1-q). Assume marginal q for each source.
  gain=[(100*q*(1-q)-p,100*q*(1-q)*(1-rho)-p) for q,p in sorted(qset)]
  rr[str(rho)]=[sum(y>0 for x,y in gain),round(sum(max(0,-y)for x,y in gain if x>0),4)]
 out(2,regret=round(sum(x['regret']for x in rows),4),distinct=len(qset),splits_regret=rr)
def day3():
 a=get(3);assert len(a)==248
 m={n:median(r['us']for r in a if r['n']==n)for n in [1,2,4,8,16,32,64,128]}
 interp=np.polyfit([1,2,4,8],list(m.values())[:4],1)
 close(m[16],66.64,.01);close(np.polyval(interp,16),40.9,.01)
 x=[r for r in get('03_repair') if r['block']>=2];start=2
 v=[1,2,4,8,16,32,64,128]
 def med(j):return [median(r['us'] for r in x if (r['block']<start+12)==j and r['n']==n)for n in v]
 y,z=med(True),np.array(med(False))[4:]
 def err(a,b):return round(100*np.mean(np.abs(a-b)/b),3)
 observed=[err(np.polyval(np.polyfit(v[:4],y[:4],1),v[4:]),z),err(y[4:],z)]
 assert abs(observed[0]-28.34)<.01 and abs(observed[1]-3.27)<.01
 rows=list(csv.DictReader(open('matrix.csv')))
 test={}
 for w in sorted({int(r['width']) for r in rows}):
  rec=[r for r in rows if int(r['width'])==w]
  def gett(n,train):return median(float(r['us'])for r in rec if int(r['size'])==n and (int(r['block'])<12)==train)
  sizes=[4,8,16,32,64,128]; unseen=[6,12,24,48,96]
  yy=[gett(n,True)for n in sizes];held=np.array([gett(n,False)for n in sizes]);un=np.array([gett(n,False)for n in unseen])
  f=np.polyfit(sizes,yy,1)
  test[w]=[err(yy,held),err(np.polyval(f,sizes),held),err(np.interp(unseen,sizes,yy),un),err(np.polyval(f,unseen),un)]
 out(3,original=observed,per_width=test)
def day4():
 counts=[];sensitive=0
 for r in get(4):
  x=r['requests'];n=len(x);conflict=[0]*n
  for i,j in permutations(range(n),2):
   if max(x[i]['minimum']-x[j]['maximum'],x[j]['minimum']-x[i]['maximum'])>abs(x[i]['time']-x[j]['time']):conflict[i]|=1<<j
  def color(order):
   bins=[]
   for i in order:
    k=next((j for j,z in enumerate(bins) if z&conflict[i]==0),len(bins))
    if k==len(bins):bins.append(0)
    bins[k]|=1<<i
   return len(bins)
  arr=list(map(color,permutations(range(n))))
  # Every minimum coloring admits a greedy order grouped by color class.
  assert min(arr)==r['engine'] and arr[0]==r['greedy']
  sensitive+=max(arr)>min(arr);best=min(arr);counts.extend(z>best for z in arr)
 out(4,permutations=len(counts),over_min=sum(counts),sensitive=sensitive)
def day5():
 x=get(5);z=get('05_replay');g=Counter()
 for i,r in enumerate(x):
  tests=[]
  for j,m in enumerate(['batch','adaptive']):
   row=z[2*i+j];o=row['outcome']
   assert row['pathway']==r['pathway'] and o['spent']+o['burden']==r['total_cost'][m] and o['verified']==r['verified'][m]
   tests.append(sum(len(t['probes_requested']) for t in row['trace']))
  assert r['verified']['batch']==r['verified']['adaptive'] and tests[0]-tests[1]==r['extra_batch_work']
  g[r['pathway']]+=tests[0]-tests[1]
 assert len(g)==20 and sum(g.values())==4
 out(5,policy_tags=Counter(z0['policy']for z0 in z),leave_out=Counter(4-v for v in g.values()),break_even=[3.8/4,3.8/3])
def day6():
 cnt=Counter()
 for r in get(6):
  need=r['q']*r['v']**2/r['n'];q=r['limit'];close(need,r['required']);assert (need<=q)==r['ok']
  if r['ok']:
   for v in r['commands'].values():close(v['value'],need)
  # inlet and outlet capacities of paired lines. Need separate allocation at each end.
  capacities=[(q,q/2),(q/2,q),(2*q,q),(q,2*q)]
  subsets=[ids for k in range(5) for ids in combinations(range(4),k) if min(sum(capacities[i][j]for i in ids)for j in range(2))>=need]
  m=min(map(len,subsets),default=None)
  z=linprog([0]*8,A_eq=[[1]*4+[0]*4,[0]*4+[1]*4],b_eq=[need]*2,bounds=[(0,c[j])for j in range(2)for c in capacities])
  assert z.success==(m!=None)
  cnt[str(m)]+=1
 out(6,min_channels=cnt)
def day7():
 grid=get('07_grid');X=np.array([r['x'] for r in grid]);costs=X@[3,2,1,2,2,2]
 assert len(grid)==len(set(map(tuple,X)))==2433 and all(c==r['c']for c,r in zip(costs,grid))
 results={}
 for cohort in ['Initial','Fresh']:
  stale=total=static=work=0
  for r in get('07_'+cohort):
   assert r['bounded']['selected']==r['exhaustive']['selected']
   a,b=map(set,[r['static_exclusions'],r['utility_exclusions']]);assert not a&b
   work+=r['bounded']['candidate_rollouts'];assert len(a)+len(b)+r['bounded']['candidate_rollouts']==len(X)
   if not r['early_incumbent']:continue
   p=r['profile'];n=p['need'];l=p['split'];m=min(l,1-l);h=1-m
   t=p['cut']+.29*X[:,1];d=.045*X[:,1]
   cap=np.minimum.reduce((p['supply']+.27*X[:,0],t+2*d,(t+d)/h,1.65*n+d/h))
   u=np.maximum(.2,p['rho']-.085*X[:,3]);v=np.maximum(.2,p['rho']-.10*X[:,3])
   q=p['coupling']*(1-.25*X[:,5])
   # Positive Perron eigenvalue below threshold iff both diagonal margins and determinant are positive.
   stable=(u<.995)&(v<.995)&((.995-u)*(.995-v)>.7*q*q)
   enough=(18-p['activation_delay'])*np.minimum(.055+.1*X[:,4],.18*cap)>=p['initial_debt']-.3
   assert set(np.where((cap<n*(1-1e-10))|~stable|~enough)[0])==a
   static+=len(a);total+=len(b);inc=r['early_incumbent']['utility']
   for j in b:
    bound=6-.025*costs[j]+1e-9
    assert bound<inc
    stale+=bound+.05>=inc
  results[cohort]=[work,static,total,int(stale)]
 out(7,panels=results)
def day8():
 outliers=[];diff=0
 for i,r in enumerate(get(8)):
  # All withdrawals nonnegative. The last constraint is binding since the state never increases.
  L=r['leak'];space=r['voltage']**2-.5/L**4
  w=[1/r['eta']/L**(k+1) for k in range(4)];v=r['prices']
  @lru_cache(None)
  def search(j,b):
   if j==4:return 0
   return max(a*v[j]+search(j+1,b-a*w[j])for a in range(r['loads'][j]+1)if a*w[j]<=b+1e-10)
  best=search(0,space);close(best,r['integer'])
  if abs(best-r['default'])>1e-6:outliers.append(i+1)
  value=0
  for j in sorted(range(4),key=lambda j:-v[j]/w[j]):
   used=min(space,r['loads'][j]*w[j]);space-=used;value+=used*v[j]/w[j]
  close(value,r['continuous'],1e-6);diff+=value>best+1e-7
 out(8,default_miss=outliers,continuous_better=diff)
def day9():
 edges=get('09_edges');adj=defaultdict(set)
 for z in edges:
  for node in z['depends']:adj[node].add(z['record'])
 def closure(x):
  seen=set();stack=[x]
  while stack:
   n=stack.pop()
   if n not in seen:seen.add(n);stack.extend(adj[n])
  return seen
 for r in get(9):assert closure(r['changed'])==set(r['affected'])
 counts=[len(closure(t['record'])) for t in edges]
 out(9,roots=len(counts),only_self=counts.count(1),median=median(counts),worst=max(counts),total=sum(counts))
def day10():
 D={tuple(r['x']):r for r in get(10)};names=D[(-1,)*6]['missing']
 updates=wrong=bad=0
 for x,r in D.items():
  for i,new in product(range(6),[-1,0,1]):
   if new==x[i]:continue
   fail=set(r['failed'])-{names[i]};missing=set(r['missing'])-{names[i]}
   if new==0:fail.add(names[i])
   if new<0:missing.add(names[i])
   t=D[x[:i]+(new,)+x[i+1:]]
   assert t['state']==('block' if fail else 'defer' if missing else 'permit') and set(t['failed'])==fail and set(t['missing'])==missing
   wrong+=('block' if fail or r['state']=='block' else 'defer' if missing else 'permit')!=t['state']
   bad+=t['state']!='permit' and r['state']=='permit';updates+=1
 out(10,changes=updates,sticky_block_errors=wrong,sticky_permit_errors=bad)
def day11():
 from sklearn.datasets import load_digits
 from sklearn.model_selection import StratifiedKFold
 x,y=load_digits(return_X_y=True)
 def predict(tr,te,v):
  c=np.stack([x[tr[y[tr]==i]].mean(0)for i in range(10)])
  def dist(w):return (v**2).sum(1)[:,None]+(w**2).sum(1)-2*v@w.T
  d=dist(x[tr]);near=y[tr[d.argmin(1)]];a=dist(c).argmin(1)
  other=np.where(y[tr][None,:]!=near[:,None],d,np.inf).min(1)
  return near,a,d.min(1)/other
 for noise in (0,4):
  te=np.arange(1200,len(x));v=(x[te]+np.random.default_rng(2601225).normal(0,noise,x[te].shape)).clip(0,16)
  p,c,_=predict(np.arange(1200),te,v)
  for r in get(11):
   if r['noise']==noise:
    j=r['id']-1200
    assert r['nearest']==p[j] and r['centroid']==c[j] and r['truth']==y[r['id']]
 stats=[]
 for tr,te in StratifiedKFold(5,shuffle=True,random_state=7001).split(x,y):
  p,c,ratio=predict(tr,te,x[te]);m=p==c
  k=np.argsort(ratio,kind='stable')[:m.sum()]
  stats.append([len(te),int(m.sum()),int(sum(p!=y[te])),int(sum((p!=y[te])&m)),int(sum(p[k]!=y[te[k]]))])
 out(11,folds=stats,totals=np.sum(stats,0).tolist())
def day12():
 d=get('12_machine')[0];transition={(s,c):t for s,c,t in d['delta']}
 def step(h):
  s=d['initial']
  for c in h:s=transition[s,c]
  return d['output'][str(s)]
 def answer(h):
  z=''.join(h).replace('wait','')
  return 'use_'+z[-1] if z else 'defer'
 for r in get(12):assert step(r['h'])==r['prediction']==answer(r['h'])
 bins=defaultdict(Counter);fails=0
 for h in product(['x','y','wait'],repeat=10):
  p=step(h);assert p==answer(h)
  bins[h[-3:]][p]+=1
  fails+=p!=answer(h[-3:])
 out(12,N=3**10,suffix_errors=3**10-sum(max(z.values())for z in bins.values()),expiration_errors=fails)
def day13():
 def run(env,mode,cap=999):
  booked=defaultdict(int);due=defaultdict(int);q=2;v=[]
  for t,(d,drop) in enumerate(env):
   q=max(0,q+due.pop(t,0));booked.pop(t,0)
   z=q+sum(booked.values());goal=6 if t<12 else 2
   u=int(z<goal)-int(z>goal)
   v.append([q,goal,u])
   if mode!='react':booked[t+min(d,cap)]+=u
   if not drop:due[t+d]+=u
  return v
 x=get(13)
 for r in x:assert r['log']==run(r['env'],r['mode'],3 if r['mode']=='expire'else 999)
 results={}
 g=random.Random(113)
 series=[[(g.randint(1,12),g.random()<.25)for i in range(30)] for j in range(1000)]
 for name,cap in [('react',1),('pending',3),('pending',6),('pending',12)]:
  traces=[run(e,name,cap)for e in series]
  results[str(cap)]=[sum(max(0,t-q)for v in traces for q,t,u in v),sum(max(0,q-t)for v in traces for q,t,u in v),sum(abs(u)for v in traces for q,t,u in v)]
 out(13,stress=results)
def day14():
 x=get(14);a=get('14_replay');deltas=[]
 for i,r in enumerate(x):
  for j,m in enumerate(['candidate','reference']):
   rr=a[2*i+j];assert r[m+'_charge']==rr['charged'] and r[m+'_time']==rr['at']
  deltas.append([r['candidate_'+k]-r['reference_'+k]for k in ('charge','time')])
 y=[r for r in get('14_hold')if r['answer']==None]
 assert len(y)==98
 for r,v in zip(y,get('14_recovery')):assert r['k']==v['k'] and (r['cause']=='clock')==(v['response']=='resync')
 # True offset is zero or greater than 3. Control must decide at 1.5. Guard accepts only one compatible class.
 s={}
 for b in (.25,1,2,4):
  e=Counter()
  for r,sign in product(y,[-1,1]):
   truth=r['cause']=='clock';m=(-min(r['stamp']) if truth else 0)+sign*b
   only_clock=abs(m)>b;only_zero=m+b<3
   e['unconditional_errors']+=int((m>1.5)!=truth)
   if not (only_clock or only_zero):e['abstain']+=1
   else:e['guard_errors']+=int(only_clock!=truth)
  s[str(b)]=e
 out(14,net=np.sum(deltas,0).tolist(),stress=s)
def day15():
 import threading
 for r in get(15):assert set(map(sum,r['results']))=={1 if r['mode']=='atomic' else 2}
 def count(n,c):
  # Model each worker as a read followed by a commit. Every schedule is counted with its multiplicity.
  @lru_cache(None)
  def f(left,ok,no,used):
   if not (left+ok+no):return int(used>c),1
   states=[]
   if left:states.append((left,f(left-1,ok+(used<c),no+(used>=c),used)))
   if ok:states.append((ok,f(left,ok-1,no,used+1)))
   if no:states.append((no,f(left,ok,no-1,used)))
   return tuple(sum(k*v[j]for k,v in states)for j in range(2))
  ans=f(n,0,0,0);assert ans[1]==math.factorial(2*n)//2**n
  return ans
 cases={f'{n}/{c}':count(n,c)for n in range(2,7)for c in range(1,n)}
 import concurrent.futures
 def run(atomic):
  seen=threading.Barrier(4);guard=threading.Lock();pool=[2];wins=[]
  def enter():
   read=pool[0];seen.wait(timeout=10)
   with guard:
    if (pool[0] if atomic else read)>0:pool[0]-=1;wins.append(1)
  with concurrent.futures.ThreadPoolExecutor(4)as ex:list(ex.map(lambda _:enter(),range(4)))
  return len(wins)
 out(15,schedules=cases,thread_grants=[sum(run(flag) for _ in range(50))for flag in [False,True]])
def day16():
 def optimum(p,price):
  # Bellman relaxation over full inventory. Keep the least expensive path per state and step.
  fields=sorted(p['capacity']);v=lambda d:tuple(d.get(k,0)for k in fields)
  caps=v(p['capacity']);goal=v(p['goal'])
  arcs=[(v(z['consume']),v(z['produce']),price if z['id']=='step5' else z['cost']) for z in p['actions']]
  current={v(p['initial']):0}
  for _ in range(p['max_steps']):
   new=current.copy()
   for state,c in current.items():
    for a,b,extra in arcs:
     if c+extra>p['budget'] or any(q>w for q,w in zip(a,state)):continue
     w=tuple(z-m+n for z,m,n in zip(state,a,b))
     if all(z<=m for z,m in zip(w,caps))and c+extra<new.get(w,1e9):new[w]=c+extra
   if new==current:break
   current=new
  return min((v for k,v in current.items()if all(q>=w for q,w in zip(k,goal))),default=None)
 results={}
 for price in [1,2,3,4,6,9]:
  gaps=[]
  for a,b in get(16):
   f,h=[optimum(z['problem'],price) for z in [a,b]]
   if price==3:assert [f,h]==[a['bill'],b['bill']]
   gaps.append(h-f)
  results[price]=gaps
 out(16,price_gaps=results)
def day17():
 x=get(17);totals={}
 for scale in (1,.95,.9,.8):
  total=Counter();ids=Counter()
  for r in x:
   def feasible(m):return all(cost<=scale*b+1e-10 for cost,b in zip(r['actual_'+m+'_cost'],r['budgets']))
   old,new,selected=map(feasible,['old','new',r['selected_action']])
   if scale==1:assert [old,new,selected]==[r[k]for k in ('old_feasible','fixed_new_feasible','selected_feasible')]
   total.update(old=old,alternate=new,selected=selected,lost=old and not selected,gained=selected and not old)
   if old and not selected:ids[r['case_id']]+=1
  total['clusters_with_loss']=len(ids);totals[str(scale)]=total
 out(17,by_scale=totals)
def day18():
 import sqlite3,tempfile
 rows=get(18);counts=Counter()
 for r in rows:
  expected=1 if r['keyed'] or r['stage']==3 else 3+int(r['stage']==2)
  assert expected==r['deliveries'];counts[r['keyed']]+=expected
 with tempfile.TemporaryDirectory()as d:
  file=Path(d)/'receiver.sqlite';c=sqlite3.connect(file)
  c.execute('CREATE TABLE events(id text PRIMARY KEY NOT NULL, quantity integer NOT NULL)');c.close()
  def accept(k,v):
   if not k:return 'missing'
   c=sqlite3.connect(file)
   try:
    with c:
     r=c.execute('INSERT OR IGNORE INTO events VALUES(?,?)',(k,v))
     if r.rowcount:return 'insert'
     return 'replay' if c.execute('SELECT quantity FROM events WHERE id=?',(k,)).fetchone()==(v,) else 'conflict'
   finally:c.close()
  y=Counter()
  for i in range(40):
   k=str(i)
   for key,v in [(k,1),(k,1),(k,2),(None,1)]:y[accept(key,v)]+=1
  assert y==dict(insert=40,replay=40,conflict=40,missing=40)
 out(18,original=[counts[0],counts[1]],reopen=y)
def day19():
 rs=get(19)
 def solve(r,lags):
  a=[[w*max(0,t+1+l-d) for t in range(4)]for w,l,d in zip(r['weights'],lags,r['due'])]
  _,t=linear_sum_assignment(a)
  return sum(a[i][j]for i,j in enumerate(t)),a
 def score(r,o):return sum(r['weights'][j]*max(0,t+1+r['realized'][j]-r['due'][j])for t,j in enumerate(o))
 for r in rs:
  v,c=solve(r,{'Forecast':r['lag'],'Ignore':[0]*4,'Hindsight':r['realized']}[r['mode']])
  assert sum(c[j][t] for t,j in enumerate(r['order']))==v and score(r,r['order'])==r['loss']
 total=[]
 for k in range(4):
  loss=0
  for r in rs:
   if r['mode']!='Forecast':continue
   lag=r['lag'];v,c=solve(r,lag[k:]+lag[:k])
   o=min(permutations(range(4)),key=lambda o:sum(c[j][t]for t,j in enumerate(o)))
   loss+=score(r,o)
  total.append(loss)
 assert total[0]==3073
 out(19,lag_rotation=total)
def day20():
 deltas=Counter()
 for r in get(20):
  a=r['arms'];deltas[r['task'].split('-')[0]]+=a['K1L1']-a['K1L0']-a['K0L1']+a['K0L0']
 assert list(deltas.values())==[1,0,0,1]
 # P(cut)=.5; same error probability in each direction. Conditional risk given the signal.
 loss=defaultdict(Counter)
 for r in get('20_policy'):
  p=r['calibrated'];h=r['forecast'];a=r['alt'];l=r['loss']
  z=loss[r['q']];w=r['cut']*l
  assert w==r['idle'] and (a if h and a<l*p else w)==r['new']
  z.update(never=w,positive=r['new'],both_signals=a if a<l*(p if h else 1-p)else w)
 out(20,leave_one_graph_out=[sum(deltas.values())-v for v in deltas.values()],costs={str(k):v for k,v in loss.items()})
def day21():
 for r in get(21):
  v=r['loss_draws'];c=[30]*4 if r['design']=='Spread'else [70,50,0,0]
  assert min(100,sum(q for i,q in enumerate(c)if min(v[2*i:2*i+2])>r['prob']))==r['delivered']
 for r in get('21_repair'):assert min(100,sum(c*l for c,l in zip(r['design'],r['mask'])))==r['flow']
 stats={}
 for p in [.05,.22]:
  designs={r['method']:r['design']for r in get('21_repair')if r['p']==p}
  for method,c in designs.items():
   v=Counter()
   for z in product(range(2),repeat=8):
    w=p**(8-sum(z))*(1-p)**sum(z)
    f=min(100,sum(c[j]*z[j*2]*z[j*2+1]for j in range(4)))
    for floor in [90,95,100]:v[floor]+=w*(f>=floor)
   stats[str(p)+'_'+method]=[round(v[k],6)for k in (90,95,100)]+[round(.9*v[95],6)]
 out(21,exact=stats)
def day22():
 x=get(22);a=np.array([[int(k)for k in r['hazards'][1:3]]for r in x])
 waits=sum(r['wait']for r in x)
 assert waits==sum(r['shuffle']for r in x)==1184
 totals={}
 for k in ['always','wait','old','shuffle']:
  cost=[r[k]+10*a[j,r[k]]for j,r in enumerate(x)]
  assert all(r[k+'_cost']==v for r,v in zip(x,cost))
  totals[k]=int(sum(cost))
 g=np.random.default_rng(227);diff=a[:,1]-a[:,0];obs=totals['wait']
 values=[int(a[:,0].sum()+g.choice(diff,waits,replace=False).sum())*10+waits for _ in range(9999)]
 out(22,charges=totals,placebos_at_or_better=sum(v<=obs for v in values),switch_price=waits/(916-355),mean_shuffle=mean(values))
def match(a):
 # Dynamic program over available columns. None denotes an infeasible assignment.
 states={0:0}
 for row in a:
  nxt={}
  for m,v in states.items():
   for j,c in enumerate(row):
    if c is None or m>>j&1:continue
    q=m|(1<<j);nxt[q]=min(nxt.get(q,math.inf),v+c)
  states=nxt
 return min(states.values(),default=None)
def day23():
 stats=defaultdict(Counter);byworker=[]
 for j in range(6):
  x=get('23_run'+str(j));d=defaultdict(dict)
  for r in x:
   assert r['cost']==match(r['matrix'])
   d[r['case']][r['method']]=r['ms']
  wins=0
  for k,v in d.items():
   n=len(next(r['matrix']for r in x if r['case']==k))
   z=v['Optimized']<v['A*'];wins+=z
   stats[n].update(pairs=1,beats_Astar=z,beats_dedicated=v['Optimized']<v['Assignment'])
  byworker.append(wins)
 assert len(x)==144 and sum(byworker)==127
 for r in get('23_dispatch'):assert match(r['a'])==r['cost']
 out(23,by_n=dict(stats),wins=byworker)
def day24():
 x=get(24);err=0;outcomes=Counter()
 for r in x:
  def needed(k):
   if r['domain']=='Orders':
    z=0.
    for q in r['increments'][::-1]:z=max(0,z+q*k)
    return z
   z=r['floor'];dt=.125;l=r['leak'];d=r['drain']*k
   for j in range(64):z+=math.expm1(l*dt)*(z+d/l)
   return z
  err=max(err,abs(needed(1)-r['estimate']))
  close(needed(1),r['reference'],1e-6)
  if needed(10)>100:
   outcomes[r['domain']]+=1
   upper=100;steps=0
   while needed(10)>upper:upper*=2;steps+=1
   outcomes['max_doublings']=max(steps,outcomes['max_doublings'])
 assert err<1e-6
 out(24,max_error=err,bracket_failure=outcomes)
def grade(pairs):
 signs={'safe':1,'feasible':1,'sustained_recovery':1,'service_fraction':1,'terminal_reserve_fraction':1,'minimum_reserve_fraction':1,'capital_cost':-1,'operating_work':-1,'terminal_debt':-1,'terminal_queue':-1,'maximum_burden':-1}
 delta=[s*(b[k]-a[k])for a,b in pairs for k,s in signs.items()]
 return -1 if min(delta)<-1e-9 else int(max(delta)>1e-9)
def day25():
 x=get('25_Fresh')
 assert Counter(grade([(t['envelope_integer'],t['envelope_subdivision'])for t in r['test'].values()]) for r in x)=={1:38,-1:1,0:57}
 old=Counter(grade(r['pairs']) if r['admit']else 0 for r in get('25_confirm'));assert old=={1:175,0:305}
 data=zipfile.ZipFile('panel25.zip').read('new25.jsonl')
 new=[json.loads(t)for t in data.splitlines()];assert len(new)==96 and not {r['seed']for r in x}&{r['seed']for r in new}
 admit=0;raw=Counter();screen=Counter();clusters=set();avoidable=0
 for r in new:
  score={int(k):grade(v) for k,v in r['values'].items()}
  ok=min(v for k,v in score.items()if k<600)>=0
  admit+=ok
  for k in range(601,606):
   b=score[k];raw[str(b)]+=1;screen[str(b*int(ok))]+=1
   if b<0 and ok:clusters.add(r['seed'])
   if b>0 and not ok:avoidable+=1
 out(25,admitted=admit,raw=raw,screen=screen,declined_gains=avoidable,loss_seeds=sorted(clusters))
def day26():
 # Reconstruct the subset choice with QR on each training split. Test data do not enter selection.
 def fit(A,y):
  q,r=np.linalg.qr(A,mode='reduced');return np.linalg.solve(r,q.T@y)
 def rmse(a,b):return float(np.sqrt(np.mean((a-b)**2)))
 for r in get(26):
  x,y=np.array(r['x']),np.array(r['y']);A=np.c_[np.ones(len(x)),x,y,x*x,x*y,y*y]
  masks=[63] if r['method']=='Direct' else range(1,64)
  def price(m):
   M=A[:36,[i for i in range(6)if m>>i&1]];v=M@fit(M,r['train'])
   return 36*math.log(max(1e-24,rmse(v,r['train'])**2))+M.shape[1]*math.log(36)
  mask=min(masks,key=price);assert mask==r['mask']
  u=A[:,[i for i in range(6)if mask>>i&1]];close(rmse(u[36:]@fit(u[:36],r['train']),r['test']),r['rmse'])
 g=np.random.default_rng(2607);stats=defaultdict(Counter);errors=defaultdict(list)
 for trial in range(100):
  x,y=g.uniform(-2,2,(2,144));A=np.c_[x**0,x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3]
  for kind,t in [('mixed',x*x*y),('quadratic',x*y),('outside',np.sin(3*x))]:
   z=1+2*x+.5*t
   vs=[]
   for n in [6,10]:
    beta=fit(A[:36,:n],z[:36]);vs.append(A[:,:n]@beta)
   k=int(rmse(vs[0][36:72],z[36:72])>1e-8);err=rmse(vs[k][72:],z[72:])
   stats[kind].update(expanded=k,exact=int(err<1e-8));errors[kind].append(err)
 out(26,selection=dict(stats),mean_error={k:float(np.mean(v))for k,v in errors.items()})
def day27():
 def calc(p,plan):
  c=Counter(p['initial']);bill=0
  for name in plan:
   a=next(i for i in p['actions']if i['id']==name)
   c.subtract(a['consume']);assert min(c.values())>=0
   c.update(a['produce']);assert all(c[k]<=p['capacity'][k] for k in c)
   bill+=a['cost']
  assert bill<=p['budget'] and len(plan)<=p['max_steps'] and all(c[k]>=v for k,v in p['goal'].items())
  return bill
 def oracle(p):
  # One source, path or shortcut, no shared resource constraints.
  d={'0':0}
  for _ in p['capacity']:
   for a in p['actions']:
    u=next(iter(a['consume']));v=next(iter(a['produce']))
    if u in d:d[v]=min(d.get(v,math.inf),d[u]+a['cost'])
  return sum(v*d[k] for k,v in p['goal'].items())
 for r in get(27):
  p=r['problem'];assert calc(p,r['plan'])==oracle(p)==r['cost']
 loss=Counter();memory={};valid={}
 for r in get('27_repeat'):
  p=r['p'];best=oracle(p);assert calc(p,r['plan'])==best==r['cost']
  if r['mode']!='memo':continue
  key=json.dumps(p,sort_keys=True)
  structure=json.loads(key)
  for a in structure['actions']:del a['cost']
  sig=json.dumps(structure,sort_keys=True)
  for name,db,k in [('structure',memory,sig),('priced',valid,key)]:
   if k in db:
    extra=calc(p,db[k])-best
    loss.update({name+'_hits':1,name+'_misses':int(extra>0),name+'_regret':extra})
   else:db[k]=r['plan']
 out(27,pooled=loss)
def day28():
 def search(parts,prices,need):
  # Branch on the lowest unsatisfied bit, not the list of subsets.
  @lru_cache(None)
  def f(m):
   if not m:return 0
   return min((c+f(m&~a)for a,c in zip(parts,prices) if a&(m&-m)),default=math.inf)
  return f(need)
 x=get(28);without=Counter()
 for r in x:
  p,c,m=r['parts'],r['prices'],r['need']
  assert search(p,c,m)==r['engine']==r['minimum']
  new=search(p[:-1],c[:-1],m)
  # second check by exhaustive mask
  costs={}
  for z in range(128):
   y=0;v=0
   for i in range(7):
    if z>>i&1:y|=p[i];v+=c[i]
   if y&m==m:costs[z]=v
  assert new==min(costs.values(),default=math.inf)
  without.update(unreachable=math.isinf(new),increased=new<math.inf and new>r['minimum'],same=new==r['minimum'])
 out(28,without=without,total=sum(r['minimum']for r in x))
def day29():
 import ast,scipy
 file=Path(scipy.__path__[0])/'sparse/csgraph/tests/test_matching.py'
 b=file.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='735ad1cdf283427283d762e16c4e7b51429576c2'
 expr=b.decode().split('linear_sum_assignment_test_cases = product(')[1].split('@pytest.mark')[0].strip()
 fixtures=ast.literal_eval('('+expr.replace('float("inf")','None'))[1]
 for r in get(29):
  x=r['values'];assert x==fixtures[r['fixture']][0]
  n=max(y for row in x for y in row if y!=None)+1
  if r['maximize']:x=[[n-y if y!=None else None for y in row]for row in x]
  if r['reverse']:x=[v[::-1]for v in x[::-1]]
  assert match(x)==r['cost']
 for r in get('29_edges'):
  c=[(3*i+4)%7+1 if r['mask']>>i&1 else None for i in range(9)]
  assert match([c[i:i+3]for i in range(0,9,3)])==r['cost']
 solved=0
 for mask in range(4096):
  a=[[2+(j*3+i)%7 if mask>>(4*i+j)&1 else None for j in range(4)]for i in range(3)]
  v=match(a)
  try:
   z=np.array([[np.inf if h==None else h for h in row]for row in a]);opt=z[linear_sum_assignment(z)].sum()
  except ValueError:opt=None
  assert opt==v;solved+=int(v!=None)
 out(29,feasible=solved,impossible=4096-solved)
def day30():
 info=get('30_probe')[0]
 def signal(l):
  g,a,b=l
  return 4*(-math.expm1(-.05*g/3**b))/.05 if a else g/3**b
 C=[signal(l)for l in info['laws']]
 for a,b in zip(C,info['centers']):close(a,b)
 for r in get('30_laws'):
  k=min(range(8),key=lambda i:abs(r['reading']-C[i]));assert k==r['i']==r['k']
  g,a,b=info['laws'][k];close(r['command'],r['q']*r['v']**b/(g*r['x']**a))
  assert r['ports']==math.ceil(r['command']/r['limit'])
  close(r['target'],r['observed'])
 d=min(abs(x-y)for x,y in combinations(C,2));res={}
 for e in (.01,.08,.09,.17):
  z=Counter()
  for k,y in enumerate(C):
   for sign in [-1,1]:
    q=y+sign*e
    z['nearest_errors']+=int(min(range(8),key=lambda j:abs(C[j]-q))!=k)
    matches=[j for j,b in enumerate(C)if abs(b-q)<=.02]
    z['wrong_accepted']+=int(len(matches)==1 and matches[0]!=k);z['refused']+=int(len(matches)!=1)
  res[str(e)]=z
 missing=0
 for r in get('30_laws'):
  missing+=not any(abs(r['reading']-y)<=.02 for k,y in enumerate(C) if k!=r['i'])
 # Deliberate alias at the diagnostic point. Constant and first-order laws agree at this one pulse.
 alias=signal((.5,1,0));target=.5*7
 out(30,min_gap=d,noise=res,leave_out_deferred=missing,alias=[alias,target,abs(alias-target)])
if __name__=='__main__':
 for i in range(1,31):globals()['day'+str(i)]()
 Path('results.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
