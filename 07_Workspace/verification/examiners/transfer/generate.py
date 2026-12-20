"""Independent, deterministic case programs. Keep out of the predictor process."""
import json, math, random, secrets, string, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
N = 100
SPLITS = ('development', 'final')

def dump(p, obj):
    p.write_bytes((json.dumps(obj, separators=(',', ':'), allow_nan=False) + '\n').encode())

def zones(r, names, phase):
    # Route by interval. The probe lies between two observations in the same interval.
    channel = r.choice(names)
    x = r.uniform(-15, 2)
    events = []
    for label in names:
        w = r.uniform(1.8, 5.4)
        n = r.randint(12 + phase, 20 + phase)
        pts = [round(x + w * (i+r.uniform(.1, .9))/n, 4) for i in range(n)]
        if label == channel:
            j = r.randint(3, n - 4)
            query = round((pts[j - 1] + pts[j]) / 2, 4)
        events += [[label, v, r.randint(10, 500) / 10] for v in pts]
        x += w + r.uniform(.05, .8)
    r.shuffle(events)
    assert all(v != query for _, v, _ in events)
    assert max((v, s) for s, v, _ in events if v < query)[1] == channel
    assert min((v, s) for s, v, _ in events if v > query)[1] == channel
    return events, query, channel

def settings(r, m):
    return [x/4 for x in r.sample(range(-60, 100), m)]

def grants(r, names, phase):
    # Local support equals cumulative pledge amount, independent of transaction count.
    sites = settings(r, r.randint(2, 4))
    query = r.choice(sites)
    events = []
    for x in sites:
        slots = r.randint(12 + phase, 20 + phase)
        counts = dict.fromkeys(names, 2)
        for _ in range(slots - 2 * len(names)):
            counts[r.choice(names)] += 1
        amounts = dict(zip(names, r.sample(range(2400, 13500), len(names))))
        winner = max(amounts, key=amounts.get)
        amounts[winner] += r.randint(900, 2300)
        for label, total in amounts.items():
            weights = [r.uniform(.2, 2.4) for _ in range(counts[label])]
            parts = [int(total * w / sum(weights)) for w in weights]
            parts[-1] += total - sum(parts)
            events += [[label, x, part/100] for part in parts]
        if x == query:
            target = winner
    r.shuffle(events)
    totals = {label: sum(z for s, v, z in events if v == query and label == s) for label in names}
    assert max(totals, key=totals.get) == target
    return events, query, target

def rotation(r, names, phase):
    # Several interleaved independent duty rosters. Each observed prefix repeats >=3 times.
    sites = settings(r, r.randint(2, 3))
    query = r.choice(sites)
    streams = {}
    for x in sites:
        p = r.randint(max(3 + phase, len(names)), 7 + phase)
        while True:
            cycle = names[:] + r.choices(names, k=p-len(names))
            r.shuffle(cycle)
            if not any(all(cycle[i]==cycle[i%q] for i in range(p)) for q in range(1,p) if p%q==0):
                break
        n = max(12, 3 * p) + r.randrange(p)
        streams[x] = [[cycle[i%p], x, r.randint(1, 60)] for i in range(n)]
        if query == x:
            target = cycle[n%p]
    order = [x for x in sites for _ in streams[x]]
    r.shuffle(order)
    used = dict.fromkeys(sites, 0)
    events = []
    for x in order:
        events.append(streams[x][used[x]])
        used[x] += 1
    seq = [s for s, x, _ in events if x == query]
    k = next(q for q in range(1, len(seq)//3 + 1) if seq[q:] == seq[:-q])
    assert seq[-k] == target
    return events, query, target

def demand(r, names, phase):
    # Demand curves with a common unit. Forecast the largest beyond observed settings.
    center = r.uniform(-8, 10)
    span = r.uniform(1, 9)
    t = r.choice([-1, 1])*r.uniform(1.05, 1.45)
    query = round(center + t*span, 4)
    while True:
        curves = {s: (r.uniform(30, 55), r.uniform(-14, 14)) for s in names}
        order = sorted(((a+b*t, s) for s,(a,b) in curves.items()), reverse=True)
        if order[0][0] - order[1][0] >= 3:
            break
    target = order[0][1]
    events = []
    fitted = {}
    for s,(a,b) in curves.items():
        n = r.randint(12 + phase, 20 + phase)
        u = [-1 + 2*(j+r.random())/n for j in range(n)]
        data = [(round(center+v*span,4),round(a+b*v+r.uniform(-.65,.65),3)) for v in u]
        events += [[s, x, y] for x, y in data]
        xm = sum(x for x,_ in data)/n
        ym = sum(y for _,y in data)/n
        slope = sum((x-xm)*(y-ym) for x,y in data)/sum((x-xm)**2 for x,_ in data)
        fitted[s] = ym + slope*(query-xm)
    r.shuffle(events)
    assert max(fitted,key=fitted.get)==target
    assert all((x-query)*t<0 for _,x,_ in events)
    return events, query, target

PROGRAMS = (zones, grants, rotation, demand)

def generate(split, seeds, seen):
    phase = SPLITS.index(split)
    rows = []
    ids = set()
    for program in PROGRAMS:
        for seed in seeds[program.__name__]:
            r = random.Random(seed)
            names = r.sample(string.ascii_uppercase, r.randint(2,4))
            events, query, target = program(r, names, phase)
            assert 24<=len(events)<=96 and set(names)=={s for s,_,_ in events} and target in names
            assert math.isfinite(query) and all(math.isfinite(x) and 0<z<200 and abs(x)<100 for _,x,z in events)
            case = dict(events=events, query=query)
            key = json.dumps(case,sort_keys=True)
            assert key not in seen and seed not in ids
            seen.add(key)
            ids.add(seed)
            rows.append(dict(case=case,target=target,family=program.__name__))
    random.Random(seeds['shuffle']).shuffle(rows)
    return rows,ids

def main():
    path = ROOT / 'lineages.json'
    if not path.exists():
        dump(path,{s:{'shuffle':secrets.randbits(192),**{f.__name__:[secrets.randbits(192) for _ in range(N)] for f in PROGRAMS}} for s in SPLITS})
    lineage = json.loads(path.read_bytes())
    seen = set()
    sources = set()
    for split in SPLITS:
        rows, ids = generate(split,lineage[split],seen)
        assert len(ids)==len(PROGRAMS)*N and not ids & sources
        sources |= ids
        dump(ROOT / (split+'.inputs.json'),[d['case'] for d in rows])
        dump(ROOT / (split+'.key.json'),[dict(target=d['target'],family=d['family']) for d in rows])
        if split=='development':
            dump(ROOT / 'development.json',rows)
        print(split,len(rows),'validated')
    print('distinct programs',len(sources),'distinct cases',len(seen))

if __name__ == '__main__':
    main()
