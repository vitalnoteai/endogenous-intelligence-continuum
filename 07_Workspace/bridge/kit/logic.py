"""Narrow local executables for the integrated design. No trained model or cloud service."""
from pathlib import Path
from decimal import Decimal as D, InvalidOperation
from itertools import combinations
import json, csv, io, hashlib, math
HERE=Path(__file__).parent
def verify(root=HERE):
    for rel,digest in json.loads((root/'fixtures/integrity.json').read_text()).items():
        if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=digest:raise ValueError('binding revision mismatch: '+rel)
    with (root/'operations.csv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f))
    ops={r['id']:r for r in rows}
    if len(rows)!=60 or len(ops)!=60:raise ValueError('reviewed inventory incomplete')
    for row in rows:
        if not all(row[k] for k in ('owner','reads','writes','acceptance_test','trigger')):raise ValueError('missing contract')
        if set(row['consumers'].split())-ops.keys():raise ValueError('unknown consumer')
    return ops,json.loads((root/'fixtures/rc3-subset.json').read_text('utf8'))
OPS,SEM=verify()
def use(*ids):
    for num in ids:
        r=OPS['OP%02d'%num]
        if not r['example']:raise ValueError('specification only')
def edge(source,relation,target):
    profile={'078':('0097','0241'),'079':('0241','0242'),'046':('0133','0147'),'047':('0133','0148')}
    for k in ('BCSO:'+source,'BCSOR:'+relation,'BCSO:'+target):
        if k not in SEM:raise ValueError('unresolved type')
    if profile.get(relation)!=(source,target):raise ValueError('relation not entitled in this direction')
    return True
def combine(statuses):
    rank=['outside','conflict','refuted','unknown','supported']
    if not statuses or any(k not in rank for k in statuses):raise ValueError('incomplete rule')
    return min(statuses,key=rank.index)
def load_series(text,unit_edge=('0241','079','0242')):
    use(24,50)
    edge('0097','078','0241')
    if tuple(unit_edge)!=('0241','079','0242'):raise ValueError('missing unit edge')
    edge(*unit_edge)
    if 'A43' not in SEM:raise ValueError('unit rule unavailable')
    rows=list(csv.reader(io.StringIO(text),strict=True))
    if len(rows)!=25 or rows[0] not in (['hour','load_W'],['hour','load_kW']):raise ValueError('24 hourly means and explicit W or kW required')
    scale=D('0.001') if rows[0][1]=='load_W' else D(1)
    out=[]
    for i,row in enumerate(rows[1:]):
        if len(row)!=2 or row[0]!=str(i):raise ValueError('missing, repeated or disordered interval')
        try:x=D(row[1])
        except InvalidOperation as err:raise ValueError('invalid power') from err
        if not x.is_finite() or x<0 or x>10**9 or x.as_tuple().exponent < -12:raise ValueError('outside numeric profile')
        out.append(x*scale)
    return tuple(out)
def number(x):
    v=D(str(x))
    if not v.is_finite() or v<0 or v>10**9:raise ValueError('outside numeric profile')
    return v
def calculate(series,capacity=18,reserve=.2,eff=.9,limit=None):
    use(3,10,18)
    if len(series)!=24:raise ValueError('requires one simulated day')
    a,r,e=map(number,[capacity,reserve,eff])
    if r>1 or not 0<e<=1:raise ValueError('invalid assumptions')
    series=tuple(map(number,series))
    margin=a*(1-r)*e-sum(series)
    lost=None if limit is None else sum(max(D(0),x-number(limit)) for x in series)
    return dict(capacity_kwh=float(a),reserve=float(r),efficiency=float(e),load_kwh=float(sum(series)),
                margin_kwh=float(margin),energy='supported' if margin>=0 else 'refuted',
                delivery_limit_kw=limit,rate_only_shortfall_kwh=None if lost is None else float(lost),
                hourly_power='unknown' if lost is None else 'refuted' if lost else 'supported',
                field_performance='unknown',scope='24 one-hour means, zero generation, full initial charge, simulated')
def pack(window,reply,tools,pins,required,optional):
    use(20,42,43)
    items=list(required)+list(optional)
    if len({k for k,n in items})!=len(items):raise ValueError('duplicate evidence')
    if not all(type(n) is int and n>=0 for n in [window,reply,tools,pins]+[n for k,n in items]):raise ValueError('invalid size')
    left=window-reply-tools-pins
    if left<sum(n for k,n in required):return {'status':'split','required':[k for k,n in required],'included':[]}
    kept=[];deferred=[]
    for k,n in items:
        if n<=left:kept.append(k);left-=n
        else:deferred.append(k)
    return {'status':'ready','included':kept,'deferred':deferred,'free':left}
def route(*,obligation=False,permitted=True,gap='none',benefit=0,cost=0,remaining=1,stalled=False):
    use(37,45)
    if not permitted:return 'hold'
    if obligation:return 'reconcile'
    if gap=='none':return 'answer'
    if gap=='authority':return 'ask'
    if stalled or min(remaining-cost,remaining)<0 or remaining==0 or benefit<=cost:return 'narrow'
    return {'missing':'retrieve','contradiction':'verify','unexplained':'discover','method':'invent'}[gap]
def plan(items,capacity,terms=(),max_visits=None):
    """Finite known-score comparator only. Search work is distinct from an action cap."""
    use(25,52)
    if capacity is not None and (type(capacity)!=int or capacity<0):raise ValueError('invalid capacity')
    if max_visits is not None and (type(max_visits)!=int or max_visits<1):raise ValueError('invalid visit budget')
    if any(type(c)!=int or c<0 or not math.isfinite(v) for c,v in items.values()):raise ValueError('invalid item')
    terms=[(frozenset(group),delta) for group,delta in terms]
    if any(not group or group-set(items) or not math.isfinite(d) for group,d in terms):raise ValueError('unknown term')
    best=None;count=0
    for n in range(len(items)+1):
        for names in combinations(sorted(items),n):
            if count==max_visits:return {**best,'exact':False,'visited':count}
            count+=1
            c=sum(items[k][0] for k in names)
            if capacity is not None and c>capacity:continue
            score=sum(items[k][1] for k in names)+sum(d for group,d in terms if group.issubset(names))
            key=(score,-c,-n,names)
            if best is None or key>high:
                high=key;best={'plan':list(names),'cost':c,'forecast':score}
    return {**best,'exact':True,'visited':count}
def manifest(run,rev,source_values,source_id='loads-v1',**params):
    use(59)
    s=load_series(source_values)
    return dict(run=run,revision=rev,source=source_id,source_sha256=hashlib.sha256(source_values.encode()).hexdigest(),
                profile='field-1',binding='BCSO-UBSRL-RC-3.0/subset',claims=calculate(s,**params),
                limits=['Hourly means cannot establish startup power.','No field observation.'])
def render(m):
    f=m['claims']
    if m['profile']=='queue-1':
        return (f"{m['run']} / r{m['revision']} / {m['source']} / {m['profile']} | "
                f"Completed {f['completed']} jobs. Missed {f['total_missed']} one-minute deadlines. "
                f"Backlog {f['backlog']}. "+' '.join(m['limits']))
    if m['profile']!='field-1':raise ValueError('unknown profile')
    return (f"{m['run']} / r{m['revision']} / {m['source']} / {m['profile']} | "
            f"At {f['capacity_kwh']:g} kWh and {100*f['reserve']:g}% reserve, modeled energy margin "
            f"{f['margin_kwh']:+.2f} kWh. Hourly power {f['hourly_power']}. Field performance {f['field_performance']}. "
            + ' '.join(m['limits']))

def queue_manifest(run,rev,arrivals,capacity=10,reserve=2,source_id='jobs-v1'):
    """Unit jobs, one arrival batch at the start of each minute, FIFO. Drains reported separately."""
    use(3,10,59)
    if not arrivals or any(type(x)!=int or x<0 for x in [*arrivals,capacity,reserve]) or reserve>capacity:raise ValueError('queue profile')
    service=capacity-reserve
    backlog=0;rows=[];late=0
    for minute,n in enumerate(arrivals,1):
        # Older jobs have missed their one-minute deadline already. Do not count them twice.
        newly_late=max(0,n-max(0,service-backlog))
        served=min(service,backlog+n)
        backlog+=n-served
        late+=newly_late
        rows.append(dict(minute=minute,arrivals=n,served=served,backlog=backlog,missed=newly_late))
    digest=hashlib.sha256(json.dumps(arrivals,separators=(',',':')).encode()).hexdigest()
    return dict(run=run,revision=rev,source=source_id,source_sha256=digest,profile='queue-1',
                binding='simulated FIFO / 1-minute deadline',
                claims=dict(capacity=capacity,reserve=reserve,trace=rows,total_missed=late,backlog=backlog,completed=sum(arrivals)-backlog),
                limits=['Synthetic one-minute batches.','No production service measurement.'])
