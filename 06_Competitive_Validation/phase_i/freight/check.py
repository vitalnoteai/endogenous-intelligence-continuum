"""Trace each D21 train from creation to delivery and check registered gate comparisons."""

import argparse
from collections import Counter
from copy import deepcopy
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path


HERE=Path(__file__).resolve().parent
PROTOCOL=HERE/"protocol.json"
P=json.loads(PROTOCOL.read_bytes())
SHORT=P["admission_days"]+P["historical_flush_days"]
END=P["admission_days"]+P["long_flush_days"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition,message):
    if not condition:
        raise ValueError(message)


def same(a,b):
    return math.isclose(a,b,abs_tol=1e-7,rel_tol=1e-10)


def close(a,b):
    require(same(a,b),f"Mismatch: {a}, {b}")


def p90(elapsed):
    x=sorted(elapsed)
    position=.9*(len(x)-1)
    base=math.floor(position)
    return x[base]+(position-base)*(x[math.ceil(position)]-x[base])


def episode(case):
    day_rows=case["daily"]
    metrics=case["metrics"]
    capital=metrics["annualized_capital_cost_period_usd"]
    arrivals={}
    completions={}
    delays={}
    mileage=[]
    prior={}
    yard_area=transit_area=legs=0
    history=[]
    identities={}
    clear=None
    require(len(day_rows)==P["admission_days"]+case["flush"],"Freight horizon changed")
    for day,row in enumerate(day_rows):
        require(row["day"]==day,"Out-of-order day")
        require(day<P["admission_days"] or not row["created"],"Added work in flush")
        for i in row["created"]:
            require(i not in arrivals,"Duplicate incoming train")
            arrivals[i]=day
        expected={i for i,(due,final) in prior.items() if due==day and final}
        require(expected=={r[0] for r in row["deliveries"]},"Final leg did not resolve on its arrival day")
        for i,elapsed,miles in row["deliveries"]:
            require(i in arrivals and i not in completions and elapsed==day-arrivals[i] and miles>0,
                    "Delivery identity or duration differs")
            completions[i]=day
            delays[i]=elapsed
            mileage.append(miles)
        yard=set(row["yard"])
        moving={i:(due,final) for i,due,final in row["transit"]}
        require(len(yard)==len(row["yard"]) and len(moving)==len(row["transit"]),"Duplicate outstanding train")
        require(all(due>day for due,_ in moving.values()),"Past-due in-transit train")
        carry={i:v for i,v in prior.items() if v[0]>day}
        require(all(moving.get(i)==v for i,v in carry.items()),"Train disappeared during a leg")
        require(len(yard)+len(moving)+len(completions)==len(arrivals)
                and yard|set(moving)|set(completions)==set(arrivals),"Missing or multiply classified train")
        require(row["dispatched"]==len(moving)-len(carry),"Dispatch balance")
        require(row["dispatch_limit"]==min(case["crew_starts"],max(0,case["trainsets"]-len(carry)))
                and row["dispatched"]<=row["dispatch_limit"] and len(moving)<=case["trainsets"]
                and row["min_yard_slots_left"]>=0 and row["min_link_slots_left"]>=0,"Resource budget violation")
        prior=moving
        yard_area+=len(yard)
        transit_area+=len(moving)
        legs+=row["dispatched"]
        close(row["yard_usd"],85*yard_area)
        close(row["fuel_usd"],3.75*row["fuel_gal"])
        if day+1>=P["admission_days"] and not yard and not moving and clear is None:
            clear=day
        cost=sum(row[k] for k in ("fuel_usd","labor_usd","maintenance_usd","yard_usd"))+capital
        prorated=cost+capital*((day+1)/P["admission_days"]-1)
        c=len(completions)
        states=dict(day=day,created=len(arrivals),delivered=c,in_yard=len(yard),in_transit=len(moving),
                    final_leg=sum(e[1] for e in moving.values()),transfer_leg=sum(not e[1] for e in moving.values()),
                    outstanding=len(yard)+len(moving),on_time=sum(t<=6 for t in delays.values()),
                    mean_days=math.fsum(delays.values())/c if c else None,p90_days=p90(delays.values()) if c else None,
                    yard_train_days=yard_area,transit_train_days=transit_area,total_train_days=yard_area+transit_area,
                    allocated_capital_usd=capital,modeled_usd=cost,per_delivery_usd=cost/c if c else None,
                    time_prorated_usd=prorated,time_prorated_per_delivery_usd=prorated/c if c else None,
                    **{k:row[k] for k in ("fuel_gal","fuel_usd","labor_usd","maintenance_usd","yard_usd","mean_wear")})
        history.append(states)
        if day==SHORT-1:
            identities={i:("delivered" if i in completions else "yard" if i in yard else
                           "final_leg" if moving[i][1] else "transfer_leg") for i in arrivals}
    final=history[-1]
    for source,key in (("created","created"),("delivered","delivered"),("end_backlog","in_yard"),
                       ("pending_in_transit","in_transit"),("mean_delay_days","mean_days"),("p90_delay_days","p90_days"),
                       ("fuel_cost_usd","fuel_usd"),("labor_cost_usd","labor_usd"),("maintenance_cost_usd","maintenance_usd"),
                       ("backlog_cost_usd","yard_usd"),("total_cost_usd","modeled_usd"),("fuel_gal","fuel_gal"),
                       ("cost_per_delivered_train_usd","per_delivery_usd")):
        close(metrics[source],final[key])
    close(metrics["on_time_pct"],100*final["on_time"]/len(arrivals))
    close(metrics["late_or_unserved"],len(arrivals)-final["on_time"])
    close(metrics["completion_pct"],100*len(completions)/len(arrivals))
    close(metrics["moved_train_legs"],legs)
    close(metrics["freight_tons"],len(completions)*case["payload_tons"])
    close(metrics["ton_miles"],math.fsum(mileage)*case["payload_tons"])
    close(final["total_train_days"],sum(delays.values())+
          sum(len(day_rows)-birth for i,birth in arrivals.items() if i not in completions))
    require(metrics["safety_gate_violations"]==0,"Native safety violation")
    changes=Counter((identities[i],"delivered" if i in completions else "unresolved") for i in arrivals)
    summary=dict(seed=case["seed"],scale=case["scale"],policy=case["policy"],at_cutoff=history[SHORT-1],
                 clearance=history[clear] if clear is not None else None,terminal=final,
                 cutoff_to_terminal={k+"->"+v:n for (k,v),n in changes.items()},
                 reordered_yard_passes=sum(r["yards_reordered"] for r in day_rows))
    return summary,identities,completions


def compare(a,b):
    left,states_a,finish_a=a
    right,states_b,finish_b=b
    x,y=left["terminal"],right["terminal"]
    early=right["at_cutoff"]["delivered"]-left["at_cutoff"]["delivered"]
    timely=y["on_time"]-x["on_time"]
    gates={"service_gain":max(early,timely)>0,"cutoff_protected":early>=0,"on_time_protected":timely>=0,
           "final_service":y["delivered"]>=x["delivered"],
           "cutoff_outstanding":right["at_cutoff"]["outstanding"]<=left["at_cutoff"]["outstanding"],
           "clearance":left["clearance"] is not None and right["clearance"] is not None and
                       right["clearance"]["day"]<=left["clearance"]["day"]}
    for key in ("outstanding","total_train_days","mean_days","p90_days","fuel_gal","modeled_usd"):
        gates[key]=y[key]<=x[key] or same(x[key],y[key])
    pair=set(finish_a)&set(finish_b)
    transitions=Counter(states_a[i]+"->"+states_b[i] for i in states_a)
    return dict(eligible=all(gates.values()),failed=[k for k,v in gates.items() if not v],
                cutoff_delivered_delta=early,terminal_on_time_delta=timely,
                timing=dict(earlier=sum(finish_b[i]<finish_a[i] for i in pair),
                            later=sum(finish_b[i]>finish_a[i] for i in pair),
                            unchanged=sum(finish_b[i]==finish_a[i] for i in pair)),
                cutoff_transitions=dict(transitions),final_deltas={k:y[k]-x[k] for k in (
                    "delivered","mean_days","p90_days","total_train_days","yard_train_days","transit_train_days",
                    "fuel_gal","modeled_usd","per_delivery_usd","mean_wear")})


def verify(data):
    parent=HERE.parent
    anchor=parent/"models/observations/D21.json"
    original=json.loads(anchor.read_bytes())
    old_stream=json.loads((parent/"input_matches/records/D21.json").read_bytes())["streams"]["offered_train_manifest"]
    require(sha(PROTOCOL.read_bytes())==data["protocol_sha256"] and sha(anchor.read_bytes())==data["anchor_sha256"],
            "Protocol or historical fixture changed")
    require(data["kernel_sha256"]==P["kernel_sha256"]==original["kernel_sha256"] and
            data["archive_sha256"]==P["archive_sha256"]==original["inner_archive_sha256"],"Original source changed")
    panels={(r["seed"],r["scale"],r["policy"]):r for r in data["long"]}
    require(len(data["long"])==len(panels) and set(panels)==set(product(P["seeds"],P["demand_scale"],P["policies"])),
            "Freight cases differ")
    for arm,scale,ref,old in zip(("reference","probe"),P["demand_scale"],data["historical"],original["arms"],strict=True):
        long=panels[P["seeds"][0],scale,"native"]
        require(ref["metrics"]==old["metrics"] and ref["manifest_sha256"]==old_stream[arm+"_sha256"],
                "Manifest or historical endpoints differ")
        require(ref["flush"]==4 and ref["daily"]==long["daily"][:SHORT],"Matched prefix differs")
        episode(ref)
    results=[]
    for seed,scale in product(P["seeds"],P["demand_scale"]):
        cases={p:panels[seed,scale,p] for p in P["policies"]}
        for field in ("capacity_sha256","manifest_sha256","calendar_sha256","crew_starts","trainsets","payload_tons"):
            require(len({r[field] for r in cases.values()})==1,"Operating conditions differ")
        require({r["flush"] for r in cases.values()}=={P["long_flush_days"]},"Long flush horizon differs")
        records={p:episode(c) for p,c in cases.items()}
        score={"age_vs_native":compare(records["native"],records["age_only"]),
               "slack_vs_native":compare(records["native"],records["destination_slack"]),
               "slack_vs_age":compare(records["age_only"],records["destination_slack"])}
        results.append(dict(seed=seed,scale=scale,episodes={k:v[0] for k,v in records.items()},comparisons=score))
    return dict(protocol_sha256=sha(PROTOCOL.read_bytes()),panels=results,
                matched_manifest_orders=sum(r["episodes"]["native"]["terminal"]["created"] for r in results),
                eligible_counts={k:sum(r["comparisons"][k]["eligible"] for r in results) for k in results[0]["comparisons"]})


def controls(first):
    for field in ("missing","duplicate","false_arrival","overspend","cost","wrong_day"):
        altered=deepcopy(first)
        rows=altered["daily"]
        row=rows[SHORT-1]
        if field=="missing":
            row["transit"].pop()
        elif field=="duplicate":
            row["yard"].append(row["transit"][0][0])
        elif field=="false_arrival":
            row["transit"][0][1]=row["day"]
        elif field=="overspend":
            row["min_yard_slots_left"]=-1
        elif field=="cost":
            row["yard_usd"]+=85
        else:
            next(day for day in rows if day["deliveries"])["deliveries"][0][1]+=1
        try:
            episode(altered)
        except ValueError:
            continue
        raise ValueError("Failed freight fault control "+field)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    raw=gzip.decompress((HERE/"native.json.gz").read_bytes())
    data=json.loads(raw)
    findings=verify(data)
    controls(data["long"][0])
    findings["native_payload_sha256"]=sha(raw)
    report=(json.dumps(findings,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    path=HERE/"findings.json"
    if args.write_new:
        with path.open("xb") as f:
            f.write(report)
    else:
        require(report==path.read_bytes(),"Recorded freight analysis differs")
    print("Verified two anchors, 30 long episodes, six fault controls,",
          findings["matched_manifest_orders"],"orders",findings["eligible_counts"])
