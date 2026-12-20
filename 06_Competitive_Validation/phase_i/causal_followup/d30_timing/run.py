"""Test eligible deferral choices on the single preregistered ordinary payment tape."""

import argparse
from collections import Counter
from contextlib import contextmanager
import gzip
from itertools import product
import json
from pathlib import Path
import sys
import time


HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import capture

P=json.loads((HERE/"protocol.json").read_bytes())


def select_amount(options,items,shortfall):
    covers=[i for i in options if items[i].cents>=shortfall]
    if covers:
        return min(covers,key=lambda i:items[i].cents)
    return max(options,key=lambda i:items[i].cents)


def deferred_score(plan,items,tick):
    return (len(plan),sum(int(items[i].critical) for i in plan),
            sum(tick-items[i].tick for i in plan),sum(items[i].cents for i in plan))


def next_deficit(balances,items,removed):
    bank=min(range(len(balances)),key=balances.__getitem__)
    if balances[bank]>=0:
        return None,[]
    return bank,[i for i,tx in enumerate(items) if tx.src==bank and i not in removed]


def without(balances,tx):
    cash=balances.copy()
    cash[tx.src]+=tx.cents
    cash[tx.dst]-=tx.cents
    return cash


def greedy(balances,items,amount_only):
    path=[]
    while True:
        bank,options=next_deficit(balances,items,path)
        if bank is None:
            return path
        if not options:
            raise ValueError("No outgoing obligation can resolve a deficit")
        i=(select_amount(options,items,-balances[bank]) if amount_only else
           max(options,key=lambda j:items[j].cents))
        balances=without(balances,items[i])
        path.append(i)


def plan_batch(balances,items,tick,stats):
    best=greedy(balances,items,False)
    score=deferred_score(best,items,tick)
    critical_cap=score[1]
    auxiliary=greedy(balances,items,True)
    alternate=deferred_score(auxiliary,items,tick)
    if alternate<score and alternate[1]<=critical_cap:
        best,score=auxiliary,alternate
    search=[(balances,())]
    inspected=set()
    states=0
    while search and states<P["search_state_limit_per_batch"]:
        cash,path=search.pop()
        removed=frozenset(path)
        if removed in inspected:
            continue
        inspected.add(removed)
        states+=1
        bank,options=next_deficit(cash,items,removed)
        if bank is None:
            candidate=deferred_score(path,items,tick)
            if candidate<score and candidate[1]<=critical_cap:
                best,score=list(path),candidate
            continue
        if len(path)>=score[0] or not options:
            continue
        shortfall=-cash[bank]
        def order(i):
            tx=items[i]
            incremental=max(0,tx.cents-cash[tx.dst])-max(0,-cash[tx.dst])
            partial=tx.cents<shortfall
            return partial,incremental,bool(tx.critical),-tx.cents if partial else tx.cents,i
        for i in sorted(options,key=order,reverse=True):
            search.append((without(cash,items[i]),path+(i,)))
    stats["searched_states"]+=states
    stats["limit_hits"]+=int(bool(search))
    return best


@contextmanager
def scheduling(m,policy,receipt):
    code=m.simulate.__code__
    if Path(code.co_filename).resolve()!=Path(m.__file__).resolve():
        raise ValueError("Unexpected payment kernel")
    monitor=sys.monitoring
    stats=Counter(decisions=0,altered_choices=0,searched_states=0,limit_hits=0)
    upcoming=[]
    planned_for=None
    cpu=0
    def choose(active,lineno):
        nonlocal planned_for,upcoming,cpu
        if lineno not in (218,258):
            return
        v=sys._getframe(1).f_locals
        if lineno==258:
            if upcoming:
                raise ValueError("Deferral plan incomplete")
            ids=sorted(i for i,status in v["statuses"].items() if status=="settled_final")
            receipt.update(settled_set_sha256=capture.fingerprint(ids),settled_set_size=len(ids))
            return
        start=time.process_time_ns()
        options=v["options"]
        batch=v["batchable"]
        incumbent=max(options,key=lambda i:batch[i][0].cents)
        choice=incumbent
        if policy=="amount_only":
            bank=v["b"]
            shortfall=-int(v["ledger"].balance[f"S:{bank}"])-int(v["net"][bank])
            choice=select_amount(options,[x[0] for x in batch],shortfall)
        elif policy=="receiver_aware":
            if v["t"]!=planned_for:
                if upcoming:
                    raise ValueError("Previous deferrals remain")
                planned_for=v["t"]
                balances=[int(v["ledger"].balance[f"S:{i}"])+int(v["net"][i]) for i in range(m.N)]
                upcoming=plan_batch(balances,[tx for tx,_ in batch],planned_for,stats)
            if not upcoming:
                raise ValueError("Native deficit differs from projected balance")
            choice=upcoming.pop(0)
        if choice not in options:
            raise ValueError("Selected payment outside native eligibility")
        stats["decisions"]+=1
        stats["altered_choices"]+=int(choice!=incumbent)
        if policy!="native":
            # The native engine still selects the bank and checks and posts the batch.
            options[:]=[choice]
        cpu+=time.process_time_ns()-start
    monitor.use_tool_id(4,"ordinary timing diagnostic")
    try:
        monitor.register_callback(4,monitor.events.LINE,choose)
        monitor.set_local_events(4,code,monitor.events.LINE)
        yield
    finally:
        monitor.set_local_events(4,code,0)
        monitor.register_callback(4,monitor.events.LINE,None)
        monitor.free_tool_id(4)
    receipt.update(selector_counts=dict(stats),selector_cpu_ns=cpu)


def execute(bundle,policy):
    prior=gzip.decompress((HERE.parent/"D30.json.gz").read_bytes())
    if capture.sha(prior)!=P["baseline_native_payload_sha256"]:
        raise ValueError("Historical panel identity differs")
    baseline=json.loads(prior)
    cases=[]
    cpu_rows=[]
    def panel(domain,m):
        axes=product(P["funding_per_bank_usd"],P["ready_share_numerator_over_17"],P["reserve_delay_intervals"])
        for (total,share,delay),old in zip(axes,baseline["cases"],strict=True):
            observed={}
            with scheduling(m,policy,observed):
                result,metrics=capture.settlement_case(m,"G3_recovery_mesh",240031,total,share,delay)
            if policy=="native" and result!=old:
                raise ValueError("Instrumented baseline diverges")
            if result["workload_sha256"]!=old["workload_sha256"] or observed["settled_set_size"]!=metrics["settled"]:
                raise ValueError("Instruction tape or terminal set mismatch")
            cpu_rows.append(dict(total_usd=total,share=share,delay=delay,process_cpu_ns=observed.pop("selector_cpu_ns")))
            result.update(observed,critical_on_time=metrics["critical_on_time"])
            cases.append(result)
        return [x["metrics"] for x in cases[:2]],{}
    src=capture.sample.execute(bundle,"D30",sample_function=panel,seed=240031)
    if src["source_kernel_sha256"]!=baseline["kernel_sha256"] or src["source_archive_sha256"]!=baseline["archive_sha256"]:
        raise ValueError("Native source mismatch")
    data=dict(protocol_sha256=capture.sha((HERE/"protocol.json").read_bytes()),policy=policy,cases=cases)
    return json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False,default=lambda x:x.item()).encode(),cpu_rows


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("policy",choices=P["arms"])
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    payload,cpu=execute(args.bundle.resolve(),args.policy)
    dest=HERE/(args.policy+".json.gz")
    timing=HERE/(args.policy+"_cpu.json")
    if args.write_new:
        with dest.open("xb") as stream:
            stream.write(gzip.compress(payload,mtime=0))
        with timing.open("x",encoding="utf-8",newline="\n") as stream:
            json.dump(dict(clock="process_time_ns",resolution_seconds=time.get_clock_info("process_time").resolution,
                           rows=cpu),stream,indent=2)
            stream.write("\n")
    elif gzip.decompress(dest.read_bytes())!=payload:
        raise ValueError("Native timing replay differs")
    print(args.policy,len(cpu),"cases",capture.sha(payload))
