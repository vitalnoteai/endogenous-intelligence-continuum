"""Read the original finite manufacturing cohort through native event exhaustion."""

import argparse
import csv
import gzip
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol.json"
REGISTRY = HERE.parents[2] / "phase1/source/source_map.json"
ANCHOR = HERE.parents[1] / "native_models/central/records/D17.json"
SHIFT = 480.0


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",",":"), allow_nan=False)+"\n").encode()


def close(a, b):
    if not math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8):
        raise ValueError(f"Resource or cost mismatch {a} versus {b}")


def run_arm(m, architecture, seed, fleet):
    m.AMR_COUNT = fleet
    plant = m.Plant(architecture,seed,"normal")
    if m.HORIZON_MIN != SHIFT or plant.windows or plant.blocked:
        raise ValueError("Expected the 480-minute normal reference")
    workload = {j:(float(t), digest(encoded([j,float(t),plant.times[j],plant.quality[j]])))
                for t,j in plant.arrivals}
    if len(workload) != len(plant.arrivals):
        raise ValueError("Duplicate incoming order")
    reserve = plant.reserve_amr
    waits, busy_before, busy_after = [], [], []

    def observe_move(now, src, dst, robot_index, commit=False):
        ready = max(now,plant.amr[robot_index]["at"])
        move = reserve(now,src,dst,robot_index,commit)
        if commit and move is not None:
            end = move[0]
            waits.append(ready-now)
            busy_before.append(max(0,min(end,SHIFT)-min(ready,SHIFT)))
            busy_after.append(max(0,end-max(ready,SHIFT)))
        return move

    plant.reserve_amr = observe_move
    native = plant.run()
    if len(waits) != plant.transport_n or plant.events:
        raise ValueError("Native event queue or committed transport count differs")
    close(sum(busy_before),sum(a["busy"] for a in plant.amr))
    final = {j:("shipped",float(t)) for j,t in plant.completed.items()}
    for item in plant.scrap:
        j = item["job_id"]
        if j in final:
            raise ValueError("Order reached multiple terminal states")
        final[j] = ("scrap",float(item["at"]))
    if final.keys() != workload.keys():
        raise ValueError("An original order remained uncleared or an extra order appeared")
    retained = {}
    for j,(arrival, fingerprint) in workload.items():
        state, end = final[j]
        if end < arrival:
            raise ValueError("Order cleared before arrival")
        at_close = "not_arrived" if arrival>SHIFT else (state if end<=SHIFT else "wip")
        retained[j] = dict(arrival_min=arrival, input_sha256=fingerprint, at_close=at_close,
                           terminal=state, terminal_min=end)
    tokens = list(retained.values())
    summary = {key:sum(r["at_close"]==key for r in tokens) for key in ("wip","shipped","scrap","not_arrived")}
    if ((summary["wip"],summary["shipped"],summary["scrap"]) !=
            (native["unshipped_wip"],native["good_shipped"],native["final_process_defect_scrapped"])):
        raise ValueError("Order statuses disagree with original shift summary")
    full_process = 0.0
    for visit in plant.record:
        stage = visit["station"][:-1]
        power = m.PROCESS[stage]["kw"] + (m.UR_ACTIVE_KW if stage in ("B","C") else 0)
        full_process += plant.times[visit["job_id"]][stage]*power/60
    after_process = full_process - plant.energy["machines_kwh"] - plant.energy["robots_kwh"]
    if after_process < -1e-8:
        raise ValueError("Negative post-close active processing")
    energy_cost = native["kwh"]*m.ELECTRIC_USD_PER_KWH
    allocation = native["installed_capex_usd"]*m.DAY_COST_CAPEX_FRACTION
    shift_cost = native["material_cost_usd"]+m.LABOR_USD_PER_SHIFT+energy_cost+allocation
    close(shift_cost,native["daily_operating_cost_usd"])
    close(shift_cost/summary["shipped"],native["cost_per_good_usd"])
    finish = max(r["terminal_min"] for r in tokens)
    last_arrival = max(r["arrival_min"] for r in tokens)
    before_close = [r for r in tokens if r["arrival_min"]<=SHIFT]
    return retained, dict(
        seed=seed, carriers=fleet, orders=len(tokens), cutoff=summary,
        workload_sha256=digest(encoded(sorted(workload.items()))), clearance_min=finish,
        last_arrival_min=last_arrival, minutes_from_close_to_clearance=max(0,finish-SHIFT),
        minutes_from_last_arrival_to_clearance=finish-last_arrival,
        post_close_wip_minutes=sum(max(0,r["terminal_min"]-SHIFT) for r in before_close),
        total_good=sum(r["terminal"]=="shipped" for r in tokens),
        total_scrap=sum(r["terminal"]=="scrap" for r in tokens),
        committed_transports=len(waits), total_committed_carrier_wait_min=sum(waits),
        carrier_busy_within_shift_min=sum(busy_before), carrier_busy_after_shift_min=sum(busy_after),
        active_process_and_robot_after_shift_kwh=after_process,
        active_carrier_after_shift_kwh=sum(busy_after)*m.AMR_ACTIVE_KW/60,
        shift_material_usd=native["material_cost_usd"], shift_labor_usd=m.LABOR_USD_PER_SHIFT,
        shift_electricity_usd=energy_cost, shift_allocated_capital_usd=allocation,
        shift_total_modeled_cost_usd=shift_cost, shift_cost_per_good_usd=native["cost_per_good_usd"],
        shift_kwh=native["kwh"], shift_carrier_distance_m=native["transport_distance_m"],
        clearance_total_cost_usd=None, overtime_labor_usd=None, postclose_idle_kwh=None
    ), native


def experiment(m):
    anchor = json.loads(ANCHOR.read_bytes())
    seeds = json.loads(PROTOCOL.read_bytes())["frozen_seeds"]
    architecture = m.designs()[0]
    orders, cases, contrasts = [], [], []
    for seed in seeds:
        a, u, raw_a = run_arm(m,architecture,seed,3)
        b, v, raw_b = run_arm(m,architecture,seed,2)
        if u["workload_sha256"] != v["workload_sha256"] or a.keys()!=b.keys():
            raise ValueError("Different order cohort")
        if seed == anchor["seed"]:
            for raw,key in [(raw_a,"reference"),(raw_b,"contrast")]:
                if any(raw[k] != val for k,val in anchor[key].items()):
                    raise ValueError("Read-only hooks changed existing anchor results")
        for j in sorted(a):
            x,y = a[j],b[j]
            orders.append(dict(seed=seed,order_id=j,arrival_min=x["arrival_min"],input_sha256=x["input_sha256"],
                               three_at_close=x["at_close"],two_at_close=y["at_close"],
                               three_terminal=x["terminal"],two_terminal=y["terminal"],
                               three_terminal_min=x["terminal_min"],two_terminal_min=y["terminal_min"]))
        cases.extend([u,v])
        transitions = [(a[j]["at_close"],b[j]["at_close"]) for j in a]
        changed = [j for j in a if a[j]["terminal"]!=b[j]["terminal"]]
        metrics = ["clearance_min","post_close_wip_minutes","total_committed_carrier_wait_min","shift_total_modeled_cost_usd",
                   "shift_cost_per_good_usd","carrier_busy_after_shift_min","active_process_and_robot_after_shift_kwh",
                   "active_carrier_after_shift_kwh"]
        contrasts.append(dict(seed=seed, two_minus_three={k:v[k]-u[k] for k in metrics},
                              shift_shipped_delta=v["cutoff"]["shipped"]-u["cutoff"]["shipped"],
                              full_shipped_delta=v["total_good"]-u["total_good"],changed_terminal_ids=sorted(changed),
                              shipped_to_wip=sum(x==("shipped","wip") for x in transitions),
                              wip_to_shipped=sum(x==("wip","shipped") for x in transitions)))
    return orders, cases, contrasts


def run(bundle):
    row=next(r for r in json.loads(REGISTRY.read_bytes())["rows"] if r["domain_id"]=="D17")
    with ZipFile(bundle) as outer:
        members=[n for n in outer.namelist() if Path(n).name==row["registered_archive"]]
        if len(members)!=1:
            raise ValueError("Cannot identify the original D17 archive")
        data=outer.read(members[0])
    if digest(data)!=row["registered_archive_sha256"]:
        raise ValueError("Unexpected source archive")
    with ZipFile(io.BytesIO(data)) as z, tempfile.TemporaryDirectory(prefix="manufacturing-queue-") as tmp:
        name=row["registered_kernel"]
        if digest(z.read(name))!=row["registered_kernel_sha256"]:
            raise ValueError("Unexpected native kernel")
        z.extractall(tmp)
        p=Path(tmp)/name
        spec=importlib.util.spec_from_file_location(p.stem,p)
        m=importlib.util.module_from_spec(spec)
        sys.modules[spec.name]=m
        spec.loader.exec_module(m)
        orders,cases,contrasts=experiment(m)
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=orders[0],lineterminator="\n")
    writer.writeheader()
    writer.writerows(orders)
    csv_bytes=stream.getvalue().encode()
    report=dict(protocol_sha256=digest(PROTOCOL.read_bytes()),source_archive_sha256=row["registered_archive_sha256"],
                source_kernel_sha256=row["registered_kernel_sha256"],anchor_sha256=digest(ANCHOR.read_bytes()),
                order_csv_sha256=digest(csv_bytes), matched_orders=len(orders),cases=cases,contrasts=contrasts)
    return csv_bytes,(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("directory",type=Path)
    p.add_argument("--verify",action="store_true")
    args=p.parse_args()
    raw,report=run(args.bundle)
    if args.verify:
        if (gzip.decompress((args.directory/"orders.csv.gz").read_bytes())!=raw
                or (args.directory/"report.json").read_bytes()!=report):
            raise ValueError("Fresh native replay differs from published measurement")
    else:
        args.directory.mkdir(parents=True,exist_ok=False)
        (args.directory/"orders.csv.gz").write_bytes(gzip.compress(raw,mtime=0))
        (args.directory/"report.json").write_bytes(report)
    print("Completed eight matched native finite-cohort clearances")
