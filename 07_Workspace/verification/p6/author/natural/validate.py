"""Validate hidden service metadata, all calibration labels, contrasts and key rows."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import p4_interpreter as pg

DOMAINS = ("D06","D18","D20","D28")
LIB_SHA = "c2d7f098c3eb384d00e766797ab83ac9ff43a7aa0e4a0dbae6cd1a03d7520e81"
check = pg.require


def unique(pairs):
    d=dict(pairs)
    check(len(d)==len(pairs),"repeated key")
    return d


def read(f):
    return json.loads(f.read_bytes(),object_pairs_hook=unique)


def binary(x):
    pg.number(x,0,1)


def quantitative(tree):
    if type(tree) is dict:
        for child in tree.values():
            quantitative(child)
    elif type(tree) is list:
        for child in tree:
            quantitative(child)
    else:
        check(type(tree) is int and 0<=tree<100000,"nonintegral service quantity")


def result(d,o,w,b):
    if d=="D06":
        pg.exact(o,["lot","binder","water","aggregate","strength","durability","price"])
        pg.exact(w,["binder_g","transport_g","stock"])
        check(b==dict(min_strength=35,min_durability=70,max_price=135),"changed materials limits")
        binary(o["lot"])
        j=o["lot"]
        check(o["binder"]+o["water"]+o["aggregate"]==2400 and 2*o["water"]<=o["binder"],"mix")
        check(o["binder"]<=w["stock"][j] and o["strength"]>=35 and o["durability"]>=70
              and o["price"]<=135,"material quality or stock")
        footprint=w["transport_g"][j]+o["water"]+sum((w["binder_g"][j]*o["binder"],5*o["aggregate"]))
        return -(-footprint//1000)
    if d=="D18":
        pg.exact(o,["quality","recovery","energy"])
        pg.exact(w,["demand","initial"])
        pg.exact(b,["reserve","max_energy","min_quality","max_mass","pack_units","pack_kg"])
        check((b["reserve"],b["max_energy"],b["min_quality"],b["max_mass"])==(3,21,95,40),"supply limits")
        check(o["energy"]<=21 and o["quality"]>=95,"energy or quality")
        mass=0
        for k in range(2):
            have=w["initial"][k]+o["recovery"][k]
            required=w["demand"][k]+3
            units,weight=b["pack_units"][k],b["pack_kg"][k]
            check(2<=units<=3 and 2<=weight<=4,"invalid supply unit")
            count=next((q for q in range(21) if have+q*units>=required),None)
            check(count is not None,"incomplete reserve")
            mass+=weight*count
        check(mass<=40,"resupply mass")
        return mass
    if d=="D20":
        pg.exact(o,["buses"])
        pg.exact(w,["passengers","baseline"])
        pg.exact(b,["cycle","capacity_per_bus","max_priority","max_spill","emissions_per_bus","max_emissions"])
        check((b["capacity_per_bus"],b["max_priority"],b["max_spill"],b["max_emissions"])==(72,31,0,45),"transit limits")
        check(sorted(o["buses"])==[3,6] and 9*b["emissions_per_bus"]<=45,"bus or emissions cap")
        trips=[]
        for pax,buses in zip(w["passengers"],o["buses"],strict=True):
            check(0<pax<=72*buses and b["cycle"]%buses==0,"coverage or spill")
            delay=w["baseline"]+b["cycle"]//buses
            check(delay<=31,"priority delay")
            trips.extend([delay]*pax)
        q,r=divmod(sum(trips),len(trips))
        check(not r,"nonintegral transport score")
        return q
    check(d=="D28","unregistered service")
    pg.exact(o,["slots","energy"])
    pg.exact(w,["working_set","hit_ms","miss_extra","offered"])
    check(b==dict(requests=100,bandwidth=112,reserve=12,max_loss=0,max_jitter=32,
                  max_energy=92,max_slots=85),"cache limits")
    check(w["offered"]<=100 and o["energy"]<=92 and sum(o["slots"])<=85,"network limits")
    late=sum(max(used-slots,0) for used,slots in zip(w["working_set"],o["slots"],strict=True))
    check(0<=late<=100 and len(w["hit_ms"])==2,"missing service class")
    p99=[]
    for base in w["hit_ms"]:
        times=sorted([base]*(100-late)+[base+w["miss_extra"]]*late)
        check(len(times)==100 and times[-1]-times[0]<=32,"jitter or lost service")
        p99.append(times[98])
    return max(p99)


def validate_costs(d,metadata,losses):
    pg.exact(metadata,["unit","worlds","options","limits"])
    units=dict(D06="kg CO2e/m3",D18="kg/crew-day",D20="passenger-weighted min/trip",
               D28="worst-class p99 ms")
    check(metadata["unit"]==units[d],"unit mismatch")
    for field in ("worlds","options","limits"):
        quantitative(metadata[field])
    for v in (losses,metadata["worlds"],metadata["options"]):
        pg.vector(v,2)
    for costs,w in zip(losses,metadata["worlds"]):
        pg.vector(costs,2)
        quantitative(costs)
        check(costs==[result(d,option,w,metadata["limits"]) for option in metadata["options"]],
              "cost mismatch")
    check((losses[0][0]-losses[0][1])*(losses[1][0]-losses[1][1])<0,"missing preference reversal")


def signature(graph):
    pg.validate_graph(graph)
    return hashlib.sha256(json.dumps([graph["values"],sorted(graph["links"])],
                                    separators=(",",":")).encode()).digest()


def bit(program,flip,graph):
    value=pg.interpret(program,graph)["label"]
    return None if value is None else value^flip


def possibilities(library,rows):
    return [(i,f) for i,program in enumerate(library) for f in (0,1)
            if all(bit(program,f,r["graph"])==r["label"] for r in rows)]


def same_or_reverse(a,b,reverse):
    return a["values"]==b["values"] and b["links"]==(a["links"][::-1] if reverse else a["links"])


def validate(path,groups):
    check(hashlib.sha256((HERE/"eligible.json").read_bytes()).hexdigest()==LIB_SHA,"source library")
    library=read(HERE/"eligible.json")
    frozen=read(HERE/"bodies.json")
    language=list(pg.programs())
    check(len(library)==215 and len(frozen)==12 and len(language)==540 and
          len({json.dumps(p, sort_keys=True) for p in library+frozen})==227 and
          all(p in language for p in library+frozen),"eligible source pool")
    inputs,keys,meta=(read(path/(k+".json")) for k in ("input","key","service"))
    expected=[(d,j) for d in DOMAINS for j in range(groups//4)]
    for rows in (inputs,keys,meta):
        check([(r["domain"],r["group"]) for r in rows]==expected,"roster")
    seen=set()
    gaps={d:[] for d in DOMAINS}
    for (d,j),case,answer,m in zip(expected,inputs,keys,meta,strict=True):
        pg.exact(case,["domain","group","losses","calibration","tests"])
        pg.exact(answer,["domain","group","source","flip","worlds"])
        pg.exact(m,["domain","group","service","pairs"])
        validate_costs(d,m["service"],case["losses"])
        gaps[d].extend(abs(c[0]-c[1]) for c in case["losses"])
        for v in (case["calibration"],answer["source"],answer["flip"]):
            pg.vector(v,2)
        check(answer["source"][0]!=answer["source"][1],"same procedure used twice")
        for idx,f,rows in zip(answer["source"],answer["flip"],case["calibration"],strict=True):
            pg.number(idx,0,214)
            binary(f)
            pg.vector(rows,16)
            for row in rows:
                pg.exact(row,["graph","label"])
                binary(row["label"])
                sig=signature(row["graph"])
                check(sig not in seen,"reused calibration graph")
                seen.add(sig)
            check(sum(r["label"] for r in rows[:12])==6 and sum(r["label"] for r in rows[12:])==2,
                  "calibration imbalance")
            check(possibilities(language,rows)==[(language.index(library[idx]),f)] and
                  all(bit(library[idx],f,r["graph"])==r["label"] for r in rows[12:]),
                  "ambiguous training or held-back validation failure")
        pg.vector(case["tests"],8)
        pg.vector(answer["worlds"],8)
        pg.vector(m["pairs"],4)
        check(sorted(x for pair in m["pairs"] for x in pair)==list(range(8)),"missing reversal")
        orientations=[]
        for item,truth in zip(case["tests"],answer["worlds"],strict=True):
            pg.exact(item,["selector","banks"])
            pg.vector(item["banks"],2)
            binary(truth)
            first,second=answer["source"]
            sel=bit(library[first],answer["flip"][0],item["selector"])
            results=[bit(library[second],answer["flip"][1],x) for x in item["banks"]]
            check(sel is not None and sorted(v for v in results if v is not None)==[0,1],"tie or same banks")
            check(truth==results[sel],"test label")
            orientations.append([sel,*results,truth])
        check(all(sum(seq)==4 for seq in zip(*orientations)),"unbalanced test presentation")
        types=Counter()
        for left,right in m["pairs"]:
            a,b=case["tests"][left],case["tests"][right]
            change=a["selector"]!=b["selector"]
            types[change]+=1
            check(same_or_reverse(a["selector"],b["selector"],change) and
                  all(same_or_reverse(x,y,not change)for x,y in zip(a["banks"],b["banks"])),
                  "incorrect reversal")
            check(answer["worlds"][left]!=answer["worlds"][right],"unchanged result")
            for graph in (a["selector"],*a["banks"]):
                sig=signature(graph)
                check(sig not in seen,"duplicated evidence outside paired reversal")
                seen.add(sig)
        check(types==Counter({True:2,False:2}),"insufficient contrast coverage")
    return dict(groups=len(inputs), calibration_stages=len(inputs)*2, tests=len(inputs)*8,
                graph_lineages=len(seen), minimum_penalties={d:min(v) for d,v in gaps.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--groups",type=int,required=True,choices=(24,128))
    args=parser.parse_args()
    print(json.dumps(validate(args.directory,args.groups),sort_keys=True))
