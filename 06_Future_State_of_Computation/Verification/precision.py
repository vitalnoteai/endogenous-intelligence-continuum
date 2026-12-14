"""Complementary checks on stronger alternative explanations. Reuse only the public input reader."""
from verify import *
# stronger Day 01 reference for model comparison: exact minimax branch values for all two-test policies
p=json.loads(section('profiles.json'));rows=list(csv.DictReader(io.StringIO(section('dispatch.csv'))))
actions=[format(i,'03b')for i in range(7)]
faults=[format(i,'03b')for i in range(8)]
def safe(q,h,a):
 main=q['p']-int(h[0]=='1' and a[0]=='0')*q['shared'];spent=0
 for i,d in enumerate(q['load']):
  short=max(0,d-main)
  if short>q['rate'] or (short and i<q['lag'] and h[1]=='1'and a[1]=='0'):return False
  spent+=short
  if spent>q['store']+i*q['feed']*int(h[2]=='0' or a[2]=='1'):return False
 return True
groups=defaultdict(list)
for r in rows:
 if r['method']=='reuse':groups[int(r['profile'])].append(r)
opt=0;bill=0;gap=[]
for i,q in enumerate(p):
 @lru_cache(None)
 def value(H,available,budget):
  k=min((cost(a)for a in actions if all(safe(q,h,a)for h in H)),default=None)
  candidates=[(len(H),-(len(H)*k)) if k!=None else (0,0)]
  if budget:
   for j in available:
    z=[value(tuple(h for h in H if h[j]==u),tuple(x for x in available if x!=j),budget-1)for u in '01']
    candidates.append(tuple(map(sum,zip(*z))))
  return max(candidates)
 m,v=value(tuple(faults),(0,1,2),2);opt+=m;bill-=v
 g=groups[i]
 assert sum(t['complete']=='True'for t in g)<=m
 if sum(t['complete']=='True'for t in g)<m:gap.append(i)
print('Day 01, exact two-reading decision tree optimum, cost, suboptimal profiles',opt,bill,gap)
# Upper/lower score toggles on 25: audit denominators, load comparability and loss in reserve
for cohort in ['Initial','Fresh']:
 x=get('25_'+cohort)
 for z in ['1.0','1.25','1.5']:
  pairs=[(r['test'][z]['envelope_integer'],r['test'][z]['envelope_subdivision']) for r in x]
  print('Day 25',cohort,z,round(mean(b['service_fraction']-a['service_fraction']for a,b in pairs)*100,3),sum(a['feasible']for a,b in pairs),sum(b['feasible']for a,b in pairs))
# Recheck all historic outcomes and initial service floor in Day 21
for p0 in [.05,.22]:
 for k in ['Concentrated','Spread']:
  vals=[r['delivered']for r in get(21)if r['prob']==p0 and r['design']==k]
  print('Day 21',k,p0,len(vals),mean(vals),sum(x>=95 for x in vals))
# Check reported mean latency tradeoff and order/recovery counts for 13.
for name in ['react','pending','expire']:
 x=[r for r in get(13)if r['mode']==name]
 print('Day 13',name,len(x),mean(r['orders']for r in x),sum(r['stable']<18 for r in x))
# Verify exact role commission and coverage on Day 04
for r in get(4):
 seen=set()
 for v in r['roles']:
  sl=v['slots']
  for s in sl:
   for key in s['serves']:
    h=r['requests'][int(key)]
    assert h['time']==s['time'] and h['minimum']<=s['value']<=h['maximum']
    seen.add(key)
  for x,y in zip(sl,sl[1:]):assert abs(x['value']-y['value'])<=y['time']-x['time']
 assert len(seen)==6 and len(r['roles'])==r['engine']
print('Day 04 all 960 role obligations satisfied')
# Independent reconstruction of Day 14 decisions and Day 22 nuisance measurement cost.
for r in get('14_hold'):
 a,b=r['stamp'];v=r['receipt']
 prediction='cache' if b>=-2 else 'parent' if a>=-2 else None if v is None else 'clock' if v>=-2 else 'both'
 assert prediction==r['answer']
for r in get(22):
 assert r['old']==r['signals'][0] and r['wait']==r['signals'][1]
print('Day 14 and 22 observations consistent')
