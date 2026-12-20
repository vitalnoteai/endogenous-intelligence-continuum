"""P3 one-use draw. The public service laws score plan feasibility and preference diversity."""
from pathlib import Path
from itertools import permutations,product
import hashlib,json,random,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import pilot_contract as service
import service_judge as judge

DOMAINS=('D21','D04','D17')
SIZE=12
GROUPS=32
FLOW=tuple(range(0,401,100))
PUMP_CHOICES=tuple(product(FLOW,repeat=5))


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def tests(r):
    # This stream has no access to task descriptions, offerings, scores or retry counts.
    rows=[]
    unique=set()
    while len(rows)<8:
        ones=set(r.sample(range(SIZE),r.randint(3,9)))
        row=tuple(int(i in ones) for i in range(SIZE))
        partner=tuple(1-bit for bit in row)
        if min(row,partner) not in unique:
            rows.append(list(row))
            unique.add(min(row,partner))
    return rows


def schedules(r,domain):
    track=domain=='D21'
    kind='track' if track else 'machine'
    labels=['j'+format(x,'012x') for x in r.sample(range(1<<48),5)]
    choices=r.sample(list(permutations(labels)),SIZE)
    nominal=[r.randint(3,7) for _ in labels]
    gap=r.choice([1,2])
    batches=r.sample([1,1,2,2,3],5)
    worlds=[]
    for _ in range(SIZE):
        jobs=[]
        for k,name in enumerate(labels):
            release=r.randint(0,4)
            duration=nominal[k]+r.choice([-1,0,1])
            job=dict(id=name,release=release,duration=duration,due=release+duration+r.randint(0,23))
            if not track:
                job.update(batch=batches[k],energy=r.randint(2,9),scrap=r.randint(0,1))
            jobs.append(job)
        horizon=4+sum(j['duration'] for j in jobs)+4*gap
        task=dict(version='service-1',kind=kind,unit=service.PROFILES[kind][0],jobs=jobs,horizon=horizon)
        if track:
            task.update(separation=gap,yard=4)
        else:
            task.update(setup=gap,energy_cap=sum(j['energy'] for j in jobs)+4*gap,
                        scrap_cap=sum(j['scrap'] for j in jobs))
        worlds.append(task)
    return worlds,[list(plan) for plan in choices]


def tanks(r):
    demand=[r.randint(1,4)*100 for _ in range(5)]
    worlds=[dict(version='service-1',kind='tank',unit=service.PROFILES['tank'][0],
                 demand=demand,flows=list(FLOW),minimum_head=2,capacity=900,
                 initial=r.choice([400,500,600]),rates=r.sample(range(1,17),5)) for _ in range(SIZE)]
    # Returning to the starting inventory requires equal totals. The common envelope
    # leaves room for every allowed starting inventory at all five boundaries.
    pool=[]
    for moves in PUMP_CHOICES:
        if sum(moves)!=sum(demand):
            continue
        delta=0
        for action,usage in zip(moves,demand):
            delta+=action-usage
            if delta < -200 or delta > 300:
                break
        else:
            pool.append(moves)
    if len(pool)<SIZE:
        return None
    return worlds,[list(p) for p in r.sample(pool,SIZE)]


def design(domain,r):
    while True:
        sample=tanks(r) if domain=='D04' else schedules(r,domain)
        if sample is None:
            continue
        worlds,plans=sample
        if len({encode(t) for t in worlds})!=SIZE:
            continue
        require(len({tuple(p) for p in plans})==SIZE,'Repeated plan')
        winners=set()
        for task in worlds:
            service.task(task)
            costs=[judge.evaluate(task,plan)[0] for plan in plans]
            best=min(costs)
            if costs.count(best)==1:
                winners.add(costs.index(best))
        if len(winners)>=4:
            return worlds,plans


def generate():
    raw=(HERE/'entropy.hex').read_bytes()
    require(hashlib.sha256(raw).hexdigest()=='ff3fde02ba64ba72bf889cbdd31a9cf69694ced6700d97516baeef6d235ab393','Entropy commitment')
    master=random.Random(int(raw.strip(),16))
    seeds=[master.getrandbits(192) for _ in range(len(DOMAINS)*GROUPS*2)]
    require(len(seeds)==len(set(seeds)),'Duplicate stream seed')
    streams=iter(seeds)
    rows=[]
    for domain in DOMAINS:
        for group in range(GROUPS):
            sensors=tests(random.Random(next(streams)))
            worlds,plans=design(domain,random.Random(next(streams)))
            rows.append(dict(domain=domain,group=group,worlds=worlds,plans=plans,sensors=sensors))
    require(len(rows)==96,'Wrong group count')
    require(len({encode(t) for row in rows for t in row['worlds']})==1152,'Overlapping worlds')
    return rows


if __name__=='__main__':
    payload=encode(generate())
    with Path(sys.argv[1]).open('xb') as handle:
        handle.write(payload)
    print('P3 input',len(payload),'bytes',hashlib.sha256(payload).hexdigest())
