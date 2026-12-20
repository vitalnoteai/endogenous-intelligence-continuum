"""Replay civilian D21 cohorts, observing the entire yard-to-destination episode."""

import argparse
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import sys


HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
sys.path.insert(0,str(PHASE/"input_matches"))
from observe import dump,encode
from central import sample

PROTOCOL=HERE/"protocol.json"
P=json.loads(PROTOCOL.read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return sha(dump(encode(value)))


def prioritize(module,v,policy):
    if policy=="native":
        return 0
    def duration(a,b,attrs):
        miles=v["g"][a][b]["miles"]
        return max(1,math.ceil((miles/37.5+8)/24))
    changed=0
    for origin in module.NODE_LIST:
        q=v["queue"][origin]
        if len(q)<2:
            continue
        original=list(q)
        if policy=="age_only":
            ordered=sorted(q,key=lambda x:x[2])
        else:
            days=module.nx.single_source_dijkstra_path_length(v["day_g"],origin,weight=duration)
            def priority(train):
                destination,birth=train[1],train[2]
                slack=birth+6-v["day"]-days[destination] if destination in days else math.inf
                return slack,birth
            ordered=sorted(q,key=priority)
        if ordered!=original:
            q.clear()
            q.extend(ordered)
            changed+=1
    return changed


def episode(module,seed,scale,flush,policy):
    design=module.generate_design(*module.design_candidates()[-1])
    code=module.simulate.__code__
    if Path(module.__file__).resolve()!=Path(code.co_filename).resolve():
        raise ValueError("Observation outside authenticated freight kernel")
    rows=[]
    cohort={}
    delivered=0
    def observe(active,lineno):
        nonlocal delivered
        if lineno not in (280,330):
            return
        v=sys._getframe(1).f_locals
        day=v["day"]
        if lineno==280:
            if day!=len(rows):
                raise ValueError("Day index mismatch")
            if day==0:
                inventory=sorted((sorted((a,b)),x["miles"],x["cap"]) for a,b,x in v["g"].edges(data=True))
                cohort.update(manifest_sha256=sha(dump([fingerprint(v["demands"])])),
                              calendar_sha256=fingerprint(v["corridor_days"]),
                              capacity_sha256=fingerprint([inventory,design["yards"],module.TRAINSETS,module.CREW_STARTS]),
                              trainsets=module.TRAINSETS,crew_starts=module.CREW_STARTS,payload_tons=module.PAYLOAD_T)
            new=[x[0] for x in v["demands"].get(day,[])]
            rows.append(dict(day=day,created=new,dispatch_limit=v["dispatch_limit"],
                             yards_reordered=prioritize(module,v,policy)))
        else:
            pending=sorted((s[0],due,loc==s[1]) for due,trips in v["transit"].items() for loc,s in trips)
            waiting=sorted(s[0] for q in v["queue"].values() for s in q)
            completed=v["delivered"][delivered:]
            delivered=len(v["delivered"])
            rows[-1].update(deliveries=completed,yard=waiting,transit=pending,
                            dispatched=v["total_dispatch"],min_yard_slots_left=min(v["yard_left"].values()),
                            min_link_slots_left=min(r-v["moves_on"][k] for k,r in v["edgeres"].items()),
                            fuel_gal=v["fuel"],fuel_usd=v["cost_fuel"],labor_usd=v["cost_labor"],
                            maintenance_usd=v["cost_maintenance"],yard_usd=v["cost_backlog"],mean_wear=v["avg_wear"])
    trace=sys.monitoring
    trace.use_tool_id(3,"Freight cohort observation")
    try:
        trace.register_callback(3,trace.events.LINE,observe)
        trace.set_local_events(3,code,trace.events.LINE)
        raw=module.simulate(design,seed,"normal",days=P["admission_days"],flush=flush,save_trace=True,demand_scale=scale)
    finally:
        trace.set_local_events(3,code,0)
        trace.register_callback(3,trace.events.LINE,None)
        trace.free_tool_id(3)
    delivered=0
    for x,y in zip(rows,raw["trace"],strict=True):
        delivered+=len(x["deliveries"])
        if (x["day"],len(x["created"]),delivered,len(x["yard"]),len(x["transit"]),x["dispatched"])!=(
                y["day"],y["new_demand"],y["delivered_to_date"],y["backlog"],y["in_transit"],y["dispatched"]):
            raise ValueError("Daily native aggregate differs")
    return dict(seed=seed,scale=scale,policy=policy,flush=flush,metrics=sample.measures(raw),daily=rows,**cohort)


def execute(bundle):
    anchor=PHASE/"models/observations/D21.json"
    prior=json.loads(anchor.read_bytes())
    inputs=json.loads((PHASE/"input_matches/records/D21.json").read_bytes())["streams"]["offered_train_manifest"]
    data={}
    def collect(domain,m):
        historical=[]
        for name,scale,original in zip(("reference","probe"),P["demand_scale"],prior["arms"],strict=True):
            result=episode(m,P["seeds"][0],scale,P["historical_flush_days"],"native")
            if result["metrics"]!=original["metrics"] or result["manifest_sha256"]!=inputs[name+"_sha256"]:
                raise ValueError("Wrong historical numeric endpoints or manifest")
            historical.append(result)
        long=[episode(m,s,f,P["long_flush_days"],q) for s,f,q in product(P["seeds"],P["demand_scale"],P["policies"])]
        data.update(historical=historical,long=long)
        return [x["metrics"] for x in historical],{}
    result=sample.execute(bundle,"D21",sample_function=collect,seed=P["seeds"][0])
    for key in ("kernel_sha256","archive_sha256"):
        if result["source_"+key]!=P[key]:
            raise ValueError("Registered source changed")
        data[key]=P[key]
    data.update(protocol_sha256=sha(PROTOCOL.read_bytes()),anchor_sha256=sha(anchor.read_bytes()))
    return json.dumps(data,sort_keys=True,allow_nan=False,separators=(",",":"),default=lambda x:x.item()).encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    payload=execute(args.bundle.resolve())
    receipt=HERE/"native.json.gz"
    if args.write_new:
        with receipt.open("xb") as stream:
            stream.write(gzip.compress(payload,mtime=0))
    elif gzip.decompress(receipt.read_bytes())!=payload:
        raise ValueError("Fresh freight replay differs")
    print("D21 replayed 2 prior and 30 extended episodes",sha(payload))
