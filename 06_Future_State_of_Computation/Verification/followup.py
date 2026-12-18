from verify import *
z=zipfile.ZipFile('panel25.zip')
new=[json.loads(t)for t in z.read('second25.jsonl').splitlines()]
assert len(new)==96 and set(t['seed'] for t in new)==set(range(219101,219125))
res=defaultdict(Counter)
for r in new:
 v={int(k):w for k,w in r['values'].items()}
 train=[t for k,t in v.items() if k<700];ok=min(map(grade,train))>=0
 cap=all(y['reserve_capacity']>=x['reserve_capacity'] for t in train for x,y in t)
 for s in range(701,706):
  g=grade(v[s])
  for k,h in {'unrestricted':True,'screen':ok,'reserve':ok and cap}.items():
   res[k][('loss','tie','gain')[1+g*h]]+=1
print('day25',dict(res))
records=[json.loads(t)for t in open('planner.jsonl')];assert len(records)==4216
for r,w in zip(get(28),records):
 v=math.inf
 for j in range(128):
  have=0;bill=0
  for k in range(7):
   if j&(1<<k):have|=r['parts'][k];bill+=r['prices'][k]
  if have&r['need']==r['need']:v=min(v,bill)
 if math.isinf(v):assert w['status']=='impossible'
 else:
  assert w['status']=='solved'
  ids=[int(c[1:])for c in w['plan']]
  assert len(set(ids))==len(ids) and max(ids)<7 and sum(r['prices'][i]for i in ids)==v
  m=0
  for i in ids:m|=r['parts'][i]
  assert m&r['need']==r['need']
for mask,w in enumerate(records[120:]):
 a=[[2+(j*3+i)%7 if mask>>(4*i+j)&1 else None for j in range(4)]for i in range(3)]
 v=match(a)
 if v==None:assert w['status']==('impossible' if mask else 'empty')
 else:
  assert w['status']=='solved'
  plan=[tuple(map(int,c.split('_')))for c in w['plan']]
  assert len(plan)==len(set(j for i,j in plan))==3 and set(i for i,j in plan)=={0,1,2}
  assert sum(a[i][j]for i,j in plan)==v
print('day28',Counter(r['status']for r in records[:120]))
print('day29',Counter(r['status']for r in records[120:]))
# Examine Day 03 across median blocks and archive the source shape
print('day03',len(list(csv.DictReader(open('matrix.csv')))))
# Can a second quantity resolve ambiguity without reference to the training observations?
for z in product(range(3),repeat=3):
 stock,addition,release=z
 end=stock+addition-release
 if end<0:continue
 assert end+release-stock==addition
print('all follow-up checks passed')
