"""Public checks of civilian-service pathways, ledger identities and within-block contrasts."""

import argparse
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
TOL=1e-7


def require(value,message):
    if not value:
        raise ValueError(message)


def close(a,b):
    require(math.isclose(a,b,rel_tol=0,abs_tol=TOL),f"Identity differs: {a} and {b}")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def stream_id(digest):
    return sha(json.dumps([digest],separators=(",",":")).encode())


def difference(before,after):
    return {k:after[k]-v for k,v in before.items()}


def load(domain):
    data=gzip.decompress((HERE/(domain+".json.gz")).read_bytes())
    record=json.loads(data)
    old_path=HERE.parent/"native_models/normal"/(domain+".json")
    old=json.loads(old_path.read_bytes())
    require(record["domain"]==domain and record["protocol_sha256"]==sha(PROTOCOL.read_bytes()),"Protocol identity")
    require(record["anchor_receipt_sha256"]==sha(old_path.read_bytes()),"Anchor changed")
    for key in ("kernel_sha256","archive_sha256"):
        require(record[key]==P[domain][key]==old["source_"+key],"Registered archive/kernel differs")
    require(record["anchor_fields_per_arm"]==len(old["reference"])==len(old["contrast"]),"Numeric anchor size")
    for index,key in zip((0,3 if domain=="D28" else 1),("reference","contrast")):
        require(all(old[key][f]==v for f,v in record["cases"][index]["metrics"].items()),"Anchor metric differs")
    return record["cases"],sha(data)


def telecom_case(row):
    m=row["metrics"]
    stages=row["stages"]
    require(len(stages)==3+int(row["routed"]),"Flow phases differ")
    for stage in stages:
        close(stage["volume"],stage["sink_receipts"])
        close(stage["volume"],stage["source_receipts"])
    routed_volume=stages[1]["volume"] if row["routed"] else 0
    close(sum(s["sink"] for s in row["sites"]),routed_volume)
    close(sum(s["direct"] for s in row["sites"]),row["direct_credit"])
    for site in row["sites"]:
        close(site["direct"],min(row["cache_site_capacity"],site["admitted_cacheable"]) if row["direct"] else 0)
    usage=[s["direct"]+s["sink"] for s in row["sites"]]
    excess=[v-row["cache_site_capacity"] for v in usage]
    lower=sum(max(0,s["sink"]-s["inbound"]) for s in row["sites"])
    upper=sum(min(s["sink"],s["sourced"]) for s in row["sites"])
    require(lower<=upper+TOL,"Inconsistent colocated volume bounds")
    close(row["classes"]["critical"],stages[0]["volume"])
    close(row["classes"]["other"],stages[-1]["volume"])
    close(row["classes"]["cacheable"],row["direct_credit"]+sum(x["volume"] for x in stages[1:-1]))
    total=sum(row["classes"].values())
    close(min(total,m["radio_admitted_gbps"]),m["delivered_gbps"])
    shares={"critical":row["critical_share"],"cacheable":row["cacheable_share"],
            "other":1-row["critical_share"]-row["cacheable_share"]}
    errors={k:v-m["radio_admitted_gbps"]*shares[k] for k,v in row["classes"].items()}
    close(100*row["classes"]["critical"]/(m["radio_admitted_gbps"]*shares["critical"]),m["critical_pct"])
    util=[used/max(.000001,cap) for cap,used in row["links"]]
    peak=max(util)
    close(sum(util)/len(util),m["transport_mean_utilization"])
    close(peak,m["transport_peak_utilization"])
    routing=.5*row["weighted_flow"]/max(.0001,m["delivered_gbps"])
    queue=.02*peak/max(.15,1-peak)
    close(row["radio_delay_ms"]+2+routing+queue,m["latency_ms"])
    return dict(seed=row["seed"],scale=row["scale"],direct=row["direct"],routed=row["routed"],
                local_credit_gbps=row["direct_credit"],cache_solver_sink_gbps=routed_volume,
                colocated_solver_lower_gbps=lower,colocated_solver_upper_gbps=upper,
                max_combined_site_gbps=max(usage),over_budget_sites=sum(v>.00005 for v in excess),
                excess_gbps=sum(max(0,v) for v in excess),class_signed_errors_gbps=errors,
                critical_above_100=m["critical_pct"]>100+TOL,clipped_gbps=max(0,total-m["radio_admitted_gbps"]),
                radio_delay_ms=row["radio_delay_ms"],weighted_term_ms=routing,peak_term_ms=queue)


def telecom(cases):
    p=P["D28"]
    expected=set(product(p["seeds"],p["base_offer_factor"],p["direct_local_eligible"],p["routed_cache_eligible"]))
    table={(x["seed"],x["scale"],x["direct"],x["routed"]):x for x in cases}
    require(len(cases)==len(table) and set(table)==expected,"Incomplete telecom factorial")
    prior=json.loads((HERE.parent/"input_matches/records/D28.json").read_bytes())["streams"]
    results=[]
    for seed,scale in product(p["seeds"],p["base_offer_factor"]):
        block={(u,v):table[seed,scale,u,v] for u,v in product((True,False),repeat=2)}
        for field in ("offered_sha256","admitted_sha256","radio_sha256","topology_sha256"):
            require(len({x[field] for x in block.values()})==1,"Unmatched operating block")
        if seed==7801 and scale==1:
            for field,stream in [("offered_sha256","offered_tower_rates"),("radio_sha256","radio_capacities")]:
                require(stream_id(block[True,True][field])==prior[stream]["reference_sha256"],"Original radio tape differs")
        require(all(block[b,b]["joint_switch_reproduced"] for b in (True,False)),"Joint switch parity")
        metrics=("delivered_gbps","latency_ms","cash_usd","economic_usd","transport_peak_utilization",
                 "transport_mean_utilization","energy_kwh","packet_loss_proxy_pct")
        projections={f:{k:x["metrics"][k] for k in metrics} for f,x in block.items()}
        d_on=difference(projections[True,True],projections[False,True])
        d_off=difference(projections[True,False],projections[False,False])
        r_on=difference(projections[True,True],projections[True,False])
        r_off=difference(projections[False,True],projections[False,False])
        results.append(dict(seed=seed,scale=scale,disable_direct_with_routing=d_on,disable_direct_without_routing=d_off,
                            disable_routing_with_direct=r_on,disable_routing_without_direct=r_off,
                            interaction=difference(d_on,d_off)))
    return dict(cases=[telecom_case(c) for c in cases],effects=results)


def settlement_case(x):
    m=x["metrics"]
    ticks=x["ticks"]
    require([t["tick"] for t in ticks]==list(range(64)),"Settlement time coverage")
    total=x["total_usd"]*16*100
    require(ticks[0]["opening"]["ready"]*17==total*x["share"],"Opening money split")
    posted=settled=count=0
    closes=[]
    previous=ticks[0]["opening"]
    for t in ticks:
        opening,before,closing=(t[k] for k in ("opening","before","closing"))
        require(previous==opening,"Ledger boundary discontinuity")
        for y in (opening,before,closing):
            require(y["ready"]+y["reserve"]+y["locked"]==total and y["lowest_account"]>=0,"Ledger cents differ")
            require(0<=y["pending_cents"]<=y["reserve"],"Pending reserves exceed treasury")
        released=before["ready"]-opening["ready"]
        require(released==opening["reserve"]-before["reserve"] and released>=0,"Reserve movement differs")
        posted+=released
        require(all(before[k]==closing[k] for k in ("ready","reserve","locked","pending_cents")),"Intratick funds differ")
        eligible,waiting=t["eligible_queue"],t["closing_queue"]
        require(0<=waiting["count"]<=eligible["count"] and 0<=waiting["cents"]<=eligible["cents"],"Queue balance")
        require((waiting["count"]==0)==(waiting["oldest_age_intervals"] is None),"Queue age")
        count+=eligible["count"]-waiting["count"]
        settled+=eligible["cents"]-waiting["cents"]
        closes.append(waiting["count"])
        previous=closing
    require(count==m["settled"] and settled==round(100*m["settled_usd"]),"Settlement volume")
    require(max(closes)==m["max_queue"] and sum(closes)==m["queue_integral"],"Queue exposure")
    require(closes[-1]==m["terminal_backlog"]==m["unsettled"],"Terminal queue")
    require(waiting["cents"]==round(100*m["unsettled_value_usd"]),"Terminal outstanding value")
    require(closing["minimum_ready"]==round(100*m["minimum_liquidity_usd"]),"Terminal minimum")
    require(closing["reserve"]==round(100*m["terminal_reserve_usd"]),"Terminal reserve")
    require(m["total_money_conserved"] and not m["duplicate_finality"] and not m["negative_balances"],"Native ledger checks")
    close(count/(64*15*60),m["throughput_tps"])
    return dict(queued=closes[-1],queue_instruction_intervals=sum(closes),outstanding_cents=waiting["cents"],
                oldest_age_intervals_or_zero=waiting["oldest_age_intervals"] or 0,
                terminal_pending_transfer_cents=closing["pending_cents"],released_cents=posted,
                terminal_ready_cents=closing["ready"],terminal_treasury_cents=closing["reserve"],
                terminal_min_ready_cents=closing["minimum_ready"],
                minimum_tick_close_ready_cents=min(t["closing"]["minimum_ready"] for t in ticks),
                mean_latency_min=m["latency_mean_min"],p95_latency_min=m["latency_p95_min"],
                operating_fees_usd=m["settlement_cost_usd"],fixed_cost_usd=m["model_fixed_cost_usd"],
                estimated_total_usd=m["estimated_total_cost_usd"])


def settlement(cases):
    p=P["D30"]
    money=p["funding_per_bank_usd"]
    shares=p["ready_share_numerator_over_17"]
    delays=p["reserve_delay_intervals"]
    entries={(x["total_usd"],x["share"],x["delay"]):settlement_case(x) for x in cases}
    require(len(cases)==len(entries) and set(entries)==set(product(money,shares,delays)),"Settlement factorial")
    tape=json.loads((HERE.parent/"input_matches/records/D30.json").read_bytes())["streams"]["offered_payment_instructions"]
    require(all(stream_id(x["workload_sha256"])==tape["reference_sha256"] for x in cases),"Original payment tape changed")
    out=[]
    for total,share,delay in entries:
        r=entries[total,share,delay]
        contrasts={}
        if delay:
            contrasts["delay_minus_instant"]=difference(entries[total,share,0],r)
        if share==shares[1]:
            contrasts["lower_minus_original_ready_share"]=difference(entries[total,shares[0],delay],r)
        if total==money[1]:
            contrasts["half_minus_full_funding"]=difference(entries[money[0],share,delay],r)
        out.append(dict(total_usd=total,share=share,delay=delay,observed=r,contrasts=contrasts))
    return out


def negatives(telecom_rows,payments):
    for mode in ("queue","funding","pending","peak","flow","site"):
        row=deepcopy((payments if mode in ("queue","funding","pending") else telecom_rows)[0])
        if mode=="queue":
            row["metrics"]["queue_integral"]+=1
        elif mode=="funding":
            row["ticks"][2]["before"]["ready"]+=1
        elif mode=="pending":
            row["ticks"][-1]["closing"]["pending_cents"]+=1
        elif mode=="peak":
            row["metrics"]["transport_peak_utilization"]+=.01
        elif mode=="flow":
            row["stages"][0]["volume"]+=.001
        else:
            row["sites"][0]["direct"]+=.01
        try:
            (settlement_case if "ticks" in row else telecom_case)(row)
        except ValueError:
            continue
        raise ValueError("Corruption accepted: "+mode)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write-new",action="store_true")
    args=ap.parse_args()
    towers,radio_digest=load("D28")
    payments,money_digest=load("D30")
    info=dict(protocol_sha256=sha(PROTOCOL.read_bytes()),payload_sha256=dict(D28=radio_digest,D30=money_digest),
              D28=telecom(towers),D30=settlement(payments))
    negatives(towers,payments)
    report=(json.dumps(info,sort_keys=True,allow_nan=False,indent=2)+"\n").encode()
    path=HERE/"findings.json"
    if args.write_new:
        with path.open("xb") as f:
            f.write(report)
    else:
        require(report==path.read_bytes(),"Reconstructed effects differ")
    print("Verified 24 D28 cells, 12 joint-switch checks, 16 matched D30 cells, 1,024 ticks and six negative controls")
