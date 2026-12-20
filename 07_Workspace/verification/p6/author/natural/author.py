"""Draw P6 natural failures from the custodian's entropy. Service metadata stays examiner-only."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import p4_interpreter as pg

DOMAINS = ("D06","D18","D20","D28")
LIBRARY = "c2d7f098c3eb384d00e766797ab83ac9ff43a7aa0e4a0dbae6cd1a03d7520e81"


def encoded(x):
    return (json.dumps(x, sort_keys=True, separators=(",",":"), ensure_ascii=True)+"\n").encode("ascii")


def materials(r):
    # Alternative qualified blends for 1 m3. Binder sourcing dominates footprint.
    options = []
    for i in range(2):
        cement, water = r.randint(325,350),r.randint(140,159)
        options.append(dict(lot=i, binder=cement, water=water, aggregate=2400-cement-water,
                            strength=r.randint(36,52), durability=r.randint(75,94), price=r.randint(91,130)))
    worlds = []
    for cheap in range(2):
        g = [r.randint(760,865) for _ in range(2)]
        g[cheap] = r.randint(405,530)
        worlds.append(dict(binder_g=g, transport_g=[r.randint(3200,7200) for _ in range(2)],
                           stock=[r.randint(360,505) for _ in range(2)]))
    def score(x,w):
        grams = x["binder"]*w["binder_g"][x["lot"]] + 5*x["aggregate"] + x["water"]
        return (grams+w["transport_g"][x["lot"]]+999)//1000
    return finish(r,"kg CO2e/m3",options,worlds,
                  dict(min_strength=35,min_durability=70,max_price=135),score)


def supplies(r):
    # One fictional crew-day, two stores and sealed packages.
    fast, slow = r.randint(10,13),r.randint(2,4)
    options = [dict(recovery=amounts, energy=sum(amounts)+r.randint(1,3), quality=r.randint(96,100))
               for amounts in ([fast,slow],[slow,fast])]
    package_qty = [r.randint(2,3),r.randint(2,3)]
    package_kg = [r.randint(2,4),r.randint(2,4)]
    worlds=[]
    for hub in range(2):
        demand = [r.randint(1,2),r.randint(1,2)]
        demand[hub] = r.randint(15,19)
        worlds.append(dict(demand=demand, initial=[r.randint(3,5),r.randint(3,5)]))
    def score(x,w):
        mass=0
        for i in range(2):
            need=max(0, w["demand"][i]+3-w["initial"][i]-x["recovery"][i])
            mass += ((need+package_qty[i]-1)//package_qty[i])*package_kg[i]
        return mass
    return finish(r,"kg/crew-day",options,worlds,
                  dict(reserve=3,max_energy=21,min_quality=95,max_mass=40,
                       pack_units=package_qty,pack_kg=package_kg),score)


def transit(r):
    # Two corridors with unequal demand. Both receive a complete service.
    options = [dict(buses=[6,3]),dict(buses=[3,6])]
    worlds = []
    for corridor in range(2):
        riders=r.randint(25,64)
        load=[riders,riders]
        load[corridor]*=3
        worlds.append(dict(passengers=load, baseline=r.randint(1,6)))
    cycle=24*r.randint(1,3)
    def score(x,w):
        delay=[w["baseline"]+cycle//b for b in x["buses"]]
        return sum(d*n for d,n in zip(delay,w["passengers"]))//sum(w["passengers"])
    return finish(r,"passenger-weighted min/trip",options,worlds,
                  dict(cycle=cycle,capacity_per_bus=72,max_priority=31,max_spill=0,
                       emissions_per_bus=r.randint(3,5),max_emissions=45),score)


def cache(r):
    # 100 requests per service class. Each missing cache slot causes one slow request.
    large,small = r.randint(52,60),r.randint(18,24)
    options = [dict(slots=alloc,energy=sum(alloc)+r.randint(1,7))
               for alloc in ([large,small],[small,large])]
    worlds=[]
    for site in range(2):
        demand=[r.randint(8,16),r.randint(8,16)]
        demand[site]=large+r.randint(-3,1)
        worlds.append(dict(working_set=demand,hit_ms=[r.randint(4,9),r.randint(12,19)],
                           miss_extra=r.randint(11,32),offered=r.randint(84,98)))
    def score(x,w):
        slow=sum(max(0,k-c) for k,c in zip(w["working_set"],x["slots"]))
        return max(w["hit_ms"])+(w["miss_extra"] if slow>=2 else 0)
    return finish(r,"worst-class p99 ms",options,worlds,
                  dict(requests=100,bandwidth=112,reserve=12,max_loss=0,max_jitter=32,
                       max_energy=92,max_slots=85),score)


def finish(r, unit, options, worlds, limits, score):
    r.shuffle(worlds)
    losses=[[score(o,w) for o in options] for w in worlds]
    if (losses[0][0]-losses[0][1])*(losses[1][0]-losses[1][1])>=0:
        raise ValueError("non-discriminating service draw")
    return losses,dict(unit=unit,options=options,worlds=worlds,limits=limits)


SERVICES=dict(zip(DOMAINS,(materials,supplies,transit,cache)))


def cluster_graph(r):
    # Two local rings sharing cross-cluster hubs, with independent rewiring.
    n = r.randint(7,14)
    order = r.sample(range(n),n)
    cut = r.randint(3,n-3)
    groups=[order[:cut], order[cut:]]
    values=[None]*n
    for group,indices in enumerate(groups):
        shift=r.randrange(3)
        for j,i in enumerate(indices):
            channel=(j+shift+r.choice([0,0,1]))%3
            low = min(r.randint(1,20),r.randint(1,20))
            high = max(r.randint(1,20),r.randint(1,20))
            values[i]=[channel,high if group else low,r.choice([low,high,r.randint(1,20)])]
    links=[]
    for _ in range(2):
        table=[None]*n
        for g,indices in enumerate(groups):
            step=r.choice([-2,-1,1,2])
            hub=r.choice(groups[1-g])
            for j,i in enumerate(indices):
                draw=r.randrange(10)
                table[i]=(indices[(j+step)%len(indices)] if draw<5 else
                          hub if draw<8 else r.randrange(n))
        links.append(table)
    return dict(values=values,links=links)


def graph(r):
    # When channel zero is much smaller than either other channel, a positive
    # gap can be hard to see. Give every procedure the same chance of an
    # overlapping-range, two-level challenge, mixed with broad readings.
    if r.randrange(3) == 0:
        n = r.randrange(7,15)
        levels = [1,2]+[r.randint(1,2) for _ in range(n-2)]
        r.shuffle(levels)
        classes = {j:[i for i,v in enumerate(levels) if v==j] for j in (1,2)}
        first = [r.choice(classes[1]) for _ in levels]
        second = [r.choice(classes[v]) for v in (levels if r.randrange(2) else [2]*n)]
        varied = r.choice([1,2])
        data = [[v, v, v] for v in levels]
        for row in data:
            row[varied] = r.randint(1,20)
        return dict(values=data,links=[first,second])
    # Mix the two-ring graph with maps anchored on latent route priorities.
    if r.randrange(2):
        return cluster_graph(r)
    n = r.randrange(7,15)
    values = [[r.randrange(3),r.randrange(1,21),r.randrange(1,21)] for _ in range(n)]
    links = []
    for direction in range(2):
        ranking = r.sample(range(n), n)
        w = [i for j,i in enumerate(ranking) for _ in range(n-j)]
        links.append([r.choice(w) for _ in range(n)])
    return dict(values=values,links=links)


def reverse(t):
    return dict(values=t["values"],links=t["links"][::-1])


def label(body,g):
    return pg.interpret(body,g)["label"]


def oriented(r,body,flip,bit):
    for _ in range(5000):
        t=graph(r)
        y=label(body,t)
        if y is not None:
            return t if y^flip==bit else reverse(t)
    raise ValueError("no strict comparison")


def version_space(library,rows):
    result = []
    for i,body in enumerate(library):
        flips=set()
        for row in rows:
            pred=label(body,row["graph"])
            if pred is None:
                break
            flips.add(pred^row["label"])
            if len(flips)>1:
                break
        else:
            if len(flips)==1:
                result.append((i,next(iter(flips))))
    return result


def balanced(r,body,flip,n):
    targets=[0,1]*(n//2)
    r.shuffle(targets)
    return [dict(graph=oriented(r,body,flip,k), label=k) for k in targets]


LANGUAGE = tuple(pg.programs())


def calibration(r,library,index,flip):
    for _ in range(128):
        body=library[index]
        sample=balanced(r,body,flip,12)+balanced(r,body,flip,4)
        if version_space(LANGUAGE,sample)==[(LANGUAGE.index(body),flip)]:
            return sample
    raise ValueError("nonidentifiable stage")


def tests(r,library,indices,flips):
    bodies = [library[i] for i in indices]
    # Each pair reverses just the selector, or just both bank readings.
    # The shuffled sequence balances both stages and the world labels.
    records=[]
    for pair in range(4):
        s = r.randrange(2) if pair<2 else pair-2
        b = pair if pair<2 else r.randrange(2)
        select=oriented(r,bodies[0],flips[0],s)
        banks=[oriented(r,bodies[1],flips[1],y) for y in (b,1-b)]
        initial=dict(selector=select,banks=banks)
        swapped=(dict(selector=reverse(select),banks=banks) if pair<2 else
                 dict(selector=select,banks=[reverse(g) for g in banks]))
        records.append((pair,initial,s^b))
        records.append((pair,swapped,1^(s^b)))
    r.shuffle(records)
    pairs=[[i for i,item in enumerate(records) if item[0]==j] for j in range(4)]
    return [x[1] for x in records],[x[2] for x in records],pairs


def make(library,seed,groups):
    inputs,answers,metadata=[],[],[]
    for domain in DOMAINS:
        for group in range(groups//4):
            def stream(label):
                value=hashlib.sha256(f"P6N|{seed}|{domain}|{group}|{label}".encode("ascii")).digest()
                return random.Random(int.from_bytes(value,"big"))
            r=stream("stages")
            source=r.sample(range(len(library)),2)
            flips=[r.randrange(2) for _ in range(2)]
            samples=[calibration(stream(f"calibration{i}"),library,source[i],flips[i]) for i in range(2)]
            items,truth,pairs=tests(stream("service-observations"),library,source,flips)
            losses,service=SERVICES[domain](stream("costs"))
            base=dict(domain=domain,group=group)
            inputs.append(dict(**base,losses=losses,calibration=samples,tests=items))
            answers.append(dict(**base,source=source,flip=flips,worlds=truth))
            metadata.append(dict(**base,service=service,pairs=pairs))
    return inputs,answers,metadata


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--entropy",required=True,type=Path)
    ap.add_argument("--groups",type=int,required=True)
    ap.add_argument("--out",required=True,type=Path)
    a=ap.parse_args()
    raw=(HERE/"eligible.json").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=LIBRARY:
        raise ValueError("source library differs")
    seed=a.entropy.read_bytes()
    if not re.fullmatch(b"[0-9a-fA-F]{64}\n",seed) or a.groups not in (24,128):
        raise ValueError("expected 64 hex digits plus LF and a registered group count")
    records=make(json.loads(raw),seed.decode("ascii").strip(),a.groups)
    a.out.mkdir(exist_ok=True,parents=True)
    for name,data in zip(("input.json","key.json","service.json"),records):
        path=a.out/name
        blob=encoded(data)
        if path.exists() and path.read_bytes()!=blob:
            raise ValueError("existing " + name + " differs")
        path.write_bytes(blob)
        print(name,len(data),hashlib.sha256(blob).hexdigest())


if __name__=="__main__":
    main()
