"""Capture the two predeclared normal-service panels from authenticated original source."""

import argparse
from contextlib import contextmanager
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
from unittest.mock import patch


HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
sys.path.insert(0,str(PHASE/"input_matches"))
from observe import dump,encode
from central import sample


PROTOCOL=HERE/"protocol.json"
P=json.loads(PROTOCOL.read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(x):
    return sha(dump(encode(x)))


@contextmanager
def monitoring(module,functions,callbacks):
    if any(Path(c.co_filename).resolve()!=Path(module.__file__).resolve() for c in functions):
        raise ValueError("Observation outside registered kernel")
    monitor=sys.monitoring
    monitor.use_tool_id(3,"ordinary civilian service")
    try:
        for event,fun in callbacks.items():
            monitor.register_callback(3,event,fun)
        for code,flags in functions.items():
            monitor.set_local_events(3,code,flags)
        yield
    finally:
        for code in functions:
            monitor.set_local_events(3,code,0)
        for event in callbacks:
            monitor.register_callback(3,event,None)
        monitor.free_tool_id(3)


class LocalAccess:
    """Independently answer the four pinned local-eligibility tests in the original evaluator."""

    def __init__(self,direct,routed,code):
        self.code=code
        self.off={231:not direct,235:not direct,239:not routed,244:not routed}
        self.calls=set()

    def __bool__(self):
        f=sys._getframe(1)
        if f.f_code is not self.code or f.f_lineno not in self.off:
            raise ValueError("Unexpected use of joint eligibility flag")
        self.calls.add(f.f_lineno)
        return self.off[f.f_lineno]


def telecom_case(m,design,seed,scale,direct,routed):
    f=m.evaluate.__code__
    flow=m.max_minflow.__code__
    state={}
    phases=[]
    def returned(code,offset,value):
        v=sys._getframe(1).f_locals
        if code is flow:
            result=v.get("result",{})
            sinks={n:edges["SNK"]/10000 for n,edges in result.items() if "SNK" in edges}
            phases.append((value[0],sinks,value[3],dict(value[1])))
            return
        if len(phases)!=(4 if routed else 3):
            raise ValueError("Unexpected flow stages")
        weights=sorted([(i,j,x["capacity"],x["weight"]) for i,j,x in v["graph"].edges(data=True)])
        state.update(offered_sha256=fingerprint(v["offered"]),admitted_sha256=fingerprint(v["admitted"]),
                     radio_sha256=fingerprint(v["radio_caps"]),topology_sha256=fingerprint(weights),
                     radio_delay_ms=v["radio_delay"],weighted_flow=v["hops_cost"],direct_credit=v["locally"],
                     classes=v["served_class"],cache_site_capacity=m.EDGE_PER_UNIT,
                     cacheable_share=m.COMM_CLASSES["cacheable"],critical_share=m.COMM_CLASSES["critical"],
                     links=[[cap,v["used_total"].get((i,j),0)] for i,j,cap,_ in weights],
                     stages=[dict(volume=x[0],sink_receipts=sum(x[1].values()),source_receipts=sum(x[2].values()))
                             for x in phases],sites=[])
        _,sinks,src,used=phases[1]
        for site in sorted(design["edge_sites"]):
            quota=v["admitted"].get(site,0)*m.COMM_CLASSES["cacheable"]
            immediate=min(m.EDGE_PER_UNIT,quota) if direct and site not in v["down_nodes"] else 0
            state["sites"].append(dict(direct=immediate,admitted_cacheable=quota,
                                       sink=sinks.get(site,0) if routed else 0,
                                       sourced=src.get(site,0) if routed else 0,
                                       inbound=sum(x for (_,j),x in used.items() if j==site) if routed else 0))
    flag=LocalAccess(direct,routed,f)
    event=sys.monitoring.events.PY_RETURN
    with monitoring(m,{f:event,flow:event},{event:returned}):
        raw=m.evaluate(design,"normal",seed,t=0,force_nolocal=flag)
    if flag.calls!=set(flag.off):
        raise ValueError("An eligibility site was not observed")
    return dict(seed=seed,scale=scale,direct=direct,routed=routed,metrics=sample.measures(raw),**state)


def telecom(m):
    import final_redesign
    design=final_redesign.build_candidate("bcso",41)
    if design["id"]!="bcso_G4_41":
        raise ValueError("Original telecom design changed")
    p=P["D28"]
    cases=[]
    for seed,scale in product(p["seeds"],p["base_offer_factor"]):
        with patch.object(m,"BASE_OFFER",m.BASE_OFFER*scale):
            for direct,routed in product(p["direct_local_eligible"],p["routed_cache_eligible"]):
                row=telecom_case(m,design,seed,scale,direct,routed)
                if direct==routed:
                    plain=m.evaluate(design,"normal",seed,t=0,force_nolocal=not direct)
                    if row["metrics"]!=sample.measures(plain):
                        raise ValueError("Split eligibility disagrees with native switch")
                    row["joint_switch_reproduced"]=True
                cases.append(row)
    return cases,[cases[0]["metrics"],cases[3]["metrics"]]


def money(v,m):
    balances=v["ledger"].balance
    ready=[int(balances[f"S:{b}"]) for b in range(m.N)]
    treasury=[int(balances[f"R:{b}"]) for b in range(m.N)]
    locked=[int(balances[f"L:{b}"]) for b in range(m.N)]
    pending=v["pending_reserves"]
    return dict(ready=sum(ready),reserve=sum(treasury),locked=sum(locked),minimum_ready=min(ready),
                lowest_account=min([*ready,*treasury,*locked]),pending_count=len(pending),
                pending_cents=sum(int(x[2]) for x in pending))


def queue(v):
    items=v["Q"]
    return dict(count=len(items),cents=sum(int(tx.cents) for tx in items),
                oldest_age_intervals=max((v["t"]-tx.tick for tx in items),default=None))


def settlement_case(m,name,seed,total,share,delay):
    tape=[]
    rows=[]
    def returned(code,offset,value):
        tape.append(fingerprint(value))
    def line(code,lineno):
        if lineno not in (149,188,255):
            return
        v=sys._getframe(1).f_locals
        if lineno==149:
            rows.append(dict(tick=v["t"],opening=money(v,m)))
        elif lineno==188:
            rows[-1].update(before=money(v,m),eligible_queue=queue(v))
        else:
            rows[-1].update(closing=money(v,m),closing_queue=queue(v))
    ready=total*share//17
    if ready*17!=total*share:
        raise ValueError("Nonintegral opening liquidity")
    events=sys.monitoring.events
    with patch.object(m,"SETTLEMENT_START",ready*m.CENT),patch.object(m,"TREASURY_START",(total-ready)*m.CENT), \
            patch.dict(m.DESIGNS[name],reserve_delay=delay), \
            monitoring(m,{m.simulate.__code__:events.LINE,m.make_workload.__code__:events.PY_RETURN},
                       {events.LINE:line,events.PY_RETURN:returned}):
        raw=m.simulate(name,"normal",seed,retain_events=True)
    if len(tape)!=1 or len(rows)!=64:
        raise ValueError("Unexpected ordinary payment workload")
    audit=raw.pop("balance_audit")
    raw["terminal_reserve_usd"]=audit[-1]["total_reserve_usd"]
    raw["legitimate_finalized"]=raw["settled"]-raw["fraud_settled"]
    for x,y in zip(rows,audit,strict=True):
        if x["tick"]!=y["tick"] or x["closing_queue"]["count"]!=y["queue"]:
            raise ValueError("Native tick audit differs")
    metrics=sample.measures(raw)
    fields=("created gross_usd settled settled_usd queue_integral max_queue terminal_backlog unsettled "
            "unsettled_value_usd throughput_tps latency_mean_min latency_p95_min settlement_cost_usd "
            "model_fixed_cost_usd estimated_total_cost_usd total_money_conserved duplicate_finality "
            "negative_balances minimum_liquidity_usd terminal_reserve_usd").split()
    case=dict(total_usd=total,share=share,delay=delay,workload_sha256=tape[0],ticks=rows,
              metrics={f:metrics[f] for f in fields})
    return case,metrics


def settlement(m):
    p=P["D30"]
    name="G3_recovery_mesh"
    if m.N!=16 or m.TICKS!=64 or m.MINUTES!=15 or m.CENT!=100:
        raise ValueError("Original banking fixture differs")
    cases=[]
    anchors=[]
    for total,share,delay in product(p["funding_per_bank_usd"],p["ready_share_numerator_over_17"],p["reserve_delay_intervals"]):
        case,metrics=settlement_case(m,name,p["seed"],total,share,delay)
        if total==17000000 and share==12 and delay in (0,1):
            anchors.append(metrics)
        cases.append(case)
    return cases,anchors


def generate(bundle,domain):
    baseline=PHASE/"native_models/normal"/(domain+".json")
    old=json.loads(baseline.read_bytes())
    data={}
    def collect(d,m):
        cases,anchors=(telecom if d=="D28" else settlement)(m)
        if anchors!=[old["reference"],old["contrast"]]:
            raise ValueError("Historical numerical reference or probe changed")
        data.update(cases=cases,anchor_fields_per_arm=len(anchors[0]),anchor_receipt_sha256=sha(baseline.read_bytes()))
        return anchors,{}
    report=sample.execute(bundle,domain,sample_function=collect,seed=old["seed"])
    for k in ("kernel_sha256","archive_sha256"):
        if report["source_"+k]!=P[domain][k]:
            raise ValueError("Unregistered source")
    return json.dumps(dict(domain=domain,kernel_sha256=P[domain]["kernel_sha256"],
                           archive_sha256=P[domain]["archive_sha256"],protocol_sha256=sha(PROTOCOL.read_bytes()),**data),
                      separators=(",",":"),sort_keys=True,allow_nan=False,default=lambda x:x.item()).encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("domain",choices=("D28","D30"))
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    raw=generate(args.bundle.resolve(),args.domain)
    path=HERE/(args.domain+".json.gz")
    if args.write_new:
        with path.open("xb") as f:
            f.write(gzip.compress(raw,mtime=0))
    elif gzip.decompress(path.read_bytes())!=raw:
        raise ValueError("Native replay differs")
    print(args.domain,len(json.loads(raw)["cases"]),"cases",sha(raw))
