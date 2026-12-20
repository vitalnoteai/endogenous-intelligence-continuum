"""Verify 48 ordinary settlement runs and every registered scheduling comparison."""

import argparse
from collections import Counter
from copy import deepcopy
import gzip
import importlib.util
from itertools import product
import json
from pathlib import Path
from types import SimpleNamespace

import run


HERE=Path(__file__).resolve().parent
P=run.P
spec=importlib.util.spec_from_file_location("prior_ledger",HERE.parent/"check.py")
ledger=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)


def identity(x):
    return x["total_usd"],x["share"],x["delay"]


def measures(case):
    result=ledger.settlement_case(case)
    m=case["metrics"]
    ledger.require(case["settled_set_size"]==m["settled"],"Settled-set count differs")
    result.update(max_queue=m["max_queue"],critical_on_time=case["critical_on_time"],
                  settled_cents=round(m["settled_usd"]*100),settled_set_sha256=case["settled_set_sha256"],
                  principal_cent_intervals=sum(row["closing_queue"]["cents"] for row in case["ticks"]))
    return result


def compare(a,b):
    delta={k:b[k]-v for k,v in a.items() if k!="settled_set_sha256"}
    gates={
        "queue_dominance":delta["queue_instruction_intervals"]<=0 and delta["max_queue"]<=0 and
                           (delta["queue_instruction_intervals"]<0 or delta["max_queue"]<0),
        "same_final_set":a["settled_set_sha256"]==b["settled_set_sha256"] and delta["settled_cents"]==0,
        "same_terminal_queue":delta["outstanding_cents"]==delta["queued"]==0,
        "critical_on_time":delta["critical_on_time"]>=0,
        "p95_latency":delta["p95_latency_min"]<=0,
        "treasury_preserved":delta["terminal_treasury_cents"]>=0,
        "uncommitted_transfers":delta["terminal_pending_transfer_cents"]<=0,
        "fees":delta["operating_fees_usd"]<=0,
        "fixed_cost":delta["fixed_cost_usd"]<=0,
        "native_estimate":delta["estimated_total_usd"]<=0,
    }
    # Money, finality, throughput and queue arithmetic have already been required for every case.
    return dict(delta=delta,failed=[k for k,v in gates.items() if not v],eligible=all(gates.values()))


def assess():
    prior,captured=ledger.load("D30")
    ledger.require(captured==P["baseline_native_payload_sha256"],"Original D30 commitment differs")
    protocol_hash=ledger.sha((HERE/"protocol.json").read_bytes())
    arms={}
    overhead={}
    payloads={}
    axes=list(product(P["funding_per_bank_usd"],P["ready_share_numerator_over_17"],P["reserve_delay_intervals"]))
    for arm in P["arms"]:
        raw=gzip.decompress((HERE/(arm+".json.gz")).read_bytes())
        payloads[arm]=ledger.sha(raw)
        rec=json.loads(raw)
        cpu=json.loads((HERE/(arm+"_cpu.json")).read_bytes())
        ledger.require(rec["protocol_sha256"]==protocol_hash and rec["policy"]==arm,"Arm or protocol differs")
        ledger.require([identity(c) for c in rec["cases"]]==axes==[identity(c) for c in cpu["rows"]],"Missing or duplicate strata")
        ledger.require(cpu["clock"]=="process_time_ns" and all(c["process_cpu_ns"]>=0 for c in cpu["rows"]),"CPU receipt differs")
        ledger.settlement(rec["cases"])
        arms[arm]=rec["cases"]
        overhead[arm]=dict(measured_selector_cpu_seconds=sum(t["process_cpu_ns"] for t in cpu["rows"])/1e9,
                           altered_choices=sum(x["selector_counts"]["altered_choices"] for x in rec["cases"]),
                           search_bound_hits=sum(x["selector_counts"]["limit_hits"] for x in rec["cases"]),
                           inspected_states=sum(x["selector_counts"]["searched_states"] for x in rec["cases"]))
    results=[]
    for i,(total,share,delay) in enumerate(axes):
        native=arms["native"][i]
        ledger.require(all(native[k]==v for k,v in prior[i].items()),"Instrumented native receipt differs")
        readings={arm:measures(rows[i]) for arm,rows in arms.items()}
        tests={key:compare(readings["native"],readings[key]) for key in ("amount_only","receiver_aware")}
        tests["receiver_vs_amount"]=compare(readings["amount_only"],readings["receiver_aware"])
        results.append(dict(total_usd=total,share=share,delay=delay,
                            primary=(total,share,delay)==(17000000,12,1),measures=readings,tests=tests))
    return dict(protocol_sha256=protocol_hash,payload_sha256=payloads,observer_cost=overhead,
                passes={k:sum(r["tests"][k]["eligible"] for r in results) for k in results[0]["tests"]},results=results)


def controls():
    # One current batch in which deleting either extreme causes a second bank to fall short.
    items=[SimpleNamespace(src=u,dst=v,cents=c,tick=0,critical=False)
           for u,v,c in [(0,1,6),(0,2,7),(0,3,10),(1,2,6),(3,2,10)]]
    balances=[-5,0,28,0]
    ledger.require(len(run.greedy(balances,items,False))==2 and len(run.greedy(balances,items,True))==2,
                   "Greedy fixture changed")
    ledger.require(run.plan_batch(balances,items,0,Counter())==[1],"Receiver-aware fixture failed")
    ledger.require(run.plan_batch([1,1,1,1],items,0,Counter())==[],"Unnecessary deferral")
    items[1].critical=True
    ledger.require(1 not in run.plan_batch(balances,items,0,Counter()),"Critical-deferral guard failed")
    row=ledger.load("D30")[0][0]
    row.update(settled_set_size=row["metrics"]["settled"],settled_set_sha256="fixture",critical_on_time=1)
    base=measures(row)
    improved=dict(base,queue_instruction_intervals=base["queue_instruction_intervals"]-1)
    ledger.require(compare(base,improved)["eligible"],"Constructed improvement rejected")
    for field,value in [("terminal_treasury_cents",base["terminal_treasury_cents"]-1),
                        ("operating_fees_usd",base["operating_fees_usd"]+.01),
                        ("terminal_pending_transfer_cents",base["terminal_pending_transfer_cents"]+1),
                        ("settled_set_sha256","different"),("max_queue",base["max_queue"]+1)]:
        ledger.require(not compare(base,{**improved,field:value})["eligible"],"False gain accepted: "+field)
    bad=deepcopy(row)
    bad["ticks"][0]["opening"]["ready"]+=1
    try:
        measures(bad)
    except ValueError:
        return
    raise ValueError("Funding corruption accepted")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    controls()
    result=assess()
    out=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    path=HERE/"findings.json"
    if args.write_new:
        with path.open("xb") as f:
            f.write(out)
    else:
        ledger.require(out==path.read_bytes(),"Timing comparison differs")
    print("Verified 48 matched runs, 3,072 ledger ticks and 11 controls. Passing strata",result["passes"])
