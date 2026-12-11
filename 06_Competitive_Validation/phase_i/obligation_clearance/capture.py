"""Replay the two preregistered obligation panels using authenticated native kernels."""

import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile


HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
PROTOCOL=HERE/"protocol.json"
P=json.loads(PROTOCOL.read_bytes())
sys.path.insert(0,str(PHASE/"models"))
import bindings
import run_native


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False,default=lambda v:v.item()).encode()


def drain(m,arm):
    spec=P["D23"]
    design=m.build_config("repair",spec["seed"])
    target=m.run.__code__
    if Path(target.co_filename).resolve()!=Path(m.__file__).resolve():
        raise ValueError("Observer outside the original kernel")
    days=[]
    supplemental=[]
    opening={}
    stages={131,142,144,152,162,249,273}
    def line(code,number):
        if number not in stages:
            return
        frame=sys._getframe(1)
        if frame.f_code is not target:
            raise ValueError("Unexpected supply observer")
        v=frame.f_locals
        t=int(v["t"])
        if number==131:
            if t!=len(days):
                raise ValueError("Unexpected drain chronology")
            if t==0:
                opening.update(raw=v["raw"].tolist(),finished=v["finished"].tolist(),
                               backlog=float(v["back"].sum()),pipeline=0.0)
            days.append(dict(day=t,omitted_remainders=0.0,omitted_packets=0))
            supplemental.append(dict(day=t,deducted_below_minimum=0.0,attempts_below_minimum=0))
        today=days[-1]
        if number==142:
            today["raw_before_extraction"]=float(v["raw"].sum())
        elif number==144:
            today["raw_after_extraction"]=float(v["raw"].sum())
        elif number==152:
            # Change new orders only, after the original random draw and before admission.
            if t>=spec["first_zero_arrival_day"]:
                v["dd"].fill(0)
            today.update(demand_matrix=v["dd"].tolist(),demand=float(v["dd"].sum()))
        elif number==162:
            today["damage"]=float(v["waste"])
        elif number==249:
            q=float(v["remaining"])
            if 0<q<=.2:
                today["omitted_remainders"]+=q
                today["omitted_packets"]+=1
            # Follow-up after the registered remainder-only balance left a residual.
            attempted=float(v["move"])
            if 0<attempted<.2:
                supplemental[-1]["deducted_below_minimum"]+=attempted
                supplemental[-1]["attempts_below_minimum"]+=1
        elif number==273:
            if t==0:
                for key in ("raw","finished"):
                    cap=v["rawcap" if key=="raw" else "fincap"]
                    supplemental[0][key+"_cap"]=m.np.broadcast_to(cap,v[key].shape).tolist()
            today.update(raw=v["raw"].tolist(),finished=v["finished"].tolist(),
                         served=float(v["served"].sum()),backlog=float(v["back"].sum()),
                         raw_spill=float(v["spillraw"]),finished_spill=float(v["spillfin"]),
                         waste=float(v["waste"]),inbound=float(v["inbound"].sum()),
                         waiting=math.fsum(float(pk[4]) for pk in v["waiting"]),
                         moving=math.fsum(float(pk[4]) for group in v["transit"].values() for pk in group),
                         repairs_due=sum(due>t+1 for due in v["repair_until"].values()))
    trace=sys.monitoring
    trace.use_tool_id(3,"D23 obligation accounting")
    try:
        trace.register_callback(3,trace.events.LINE,line)
        trace.set_local_events(3,target,trace.events.LINE)
        summary,daily=m.run(design,"routine",spec["seed"],days=spec["horizon_days"],
                            warmup=spec["warmup_days"],overload=spec["cases"][arm],record=True)
    finally:
        trace.set_local_events(3,target,0)
        trace.register_callback(3,trace.events.LINE,None)
        trace.free_tool_id(3)
    if len(days)!=spec["horizon_days"] or len(daily)!=len(days)-spec["warmup_days"]:
        raise ValueError("Unexpected drain horizon")
    for row in daily:
        days[row["day"]]["native"]={k:row[k] for k in (
            "day","demand","served","ontime","backlog","cash_cost","shortage_cost","generalized_cost",
            "energy_kwh","waste","transit_teu","inbound","raw_stock","finished_stock","production")}
    return dict(opening=opening,days=days,supplemental=supplemental),summary


def supply_child(inner,arm,output):
    observed={}
    def fixture(domain,module,seed,is_probe):
        if domain!="D23" or seed!=P[domain]["seed"] or is_probe!=(arm=="probe"):
            raise ValueError("Fixture differs from protocol")
        result,native=drain(module,arm)
        observed.update(result)
        return {k:v for k,v in native.items() if k not in ("scenario","family")},None,[]
    with tempfile.TemporaryDirectory() as tmp:
        args=SimpleNamespace(domain="D23",inner=inner,arm=arm,output=Path(tmp)/"original.json",meter=True)
        with patch.object(bindings,"evaluate",fixture):
            run_native.child(args)
    output.write_bytes(encode(observed))


def supply(bundle):
    cfg=P["D23"]
    reg=run_native.DOMAINS["D23"]
    if reg["archive_sha256"]!=cfg["archive_sha256"] or reg["kernel_sha256"]!=cfg["kernel_sha256"]:
        raise ValueError("Registered D23 source changed")
    with ZipFile(bundle) as z:
        matches=[p for p in z.namelist() if Path(p).name==reg["archive"]]
        if len(matches)!=1:
            raise ValueError("Ambiguous supply archive")
        raw=z.read(matches[0])
    if sha(raw)!=cfg["archive_sha256"]:
        raise ValueError("Supply package identity differs")
    arms={}
    with tempfile.TemporaryDirectory() as tmp:
        original=Path(tmp)/"supply.zip"
        original.write_bytes(raw)
        for arm in cfg["cases"]:
            dest=Path(tmp)/(arm+".json")
            subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),str(original),"D23",
                            "--arm",arm,"--output",str(dest)],check=True)
            arms[arm]=json.loads(dest.read_bytes())
    return dict(arms=arms)


def manufacturing(bundle):
    folder=PHASE/"diagnostics/manufacturing"
    desc=importlib.util.spec_from_file_location("manufacturing_clearance",folder/"observe.py")
    original=importlib.util.module_from_spec(desc)
    desc.loader.exec_module(original)
    original_arm=original.run_arm
    cases=[]
    def instrument(m,architecture,seed,fleet):
        plants=[]
        factory=m.Plant
        def remember(*args,**kwargs):
            plant=factory(*args,**kwargs)
            plants.append(plant)
            return plant
        with patch.object(m,"Plant",remember):
            orders,case,raw=original_arm(m,architecture,seed,fleet)
        (plant,)=plants
        stages=[]
        for stage in m.STAGES:
            busy=math.fsum(plant.times[r["job_id"]][stage] for r in plant.record if r["station"][:-1]==stage)
            before=math.fsum(plant.station_busy[stage+str(i)] for i in range(2))
            stages.append(dict(stations=2,machine_kw=m.PROCESS[stage]["kw"],
                               robot_kw=m.UR_ACTIVE_KW if stage in ("B","C") else 0,
                               busy_minutes=busy,shift_busy_minutes=before))
        distances=[]
        for carrier in plant.amr:
            distance,_=m.path_distance(plant.g,carrier["loc"],"IN",case["clearance_min"],plant.blocked)
            distances.append(float(distance))
        cases.append(dict(seed=seed,carriers=fleet,stages=stages,
                          event_queue_remaining=len(plant.events),
                          latest_station_free_min=max(plant.station_ready.values()),
                          latest_carrier_free_min=max(a["at"] for a in plant.amr),
                          carriers_at_ingress=sum(a["loc"]=="IN" for a in plant.amr),
                          return_distance_m=distances,carrier_speed_m_min=m.AMR_CONTROL_SPEED_M_PER_MIN,
                          carrier_active_kw=m.AMR_ACTIVE_KW,electricity_usd_kwh=m.ELECTRIC_USD_PER_KWH))
        return orders,case,raw
    with patch.object(original,"run_arm",instrument):
        orders,report=original.run(bundle)
    if sha(report)!=P["D17"]["prior_report_sha256"] or gzip.decompress((folder/"results/orders.csv.gz").read_bytes())!=orders:
        raise ValueError("Prior native manufacturing cases or terminal orders differ")
    prior=json.loads(report)
    if (prior["source_archive_sha256"]!=P["D17"]["archive_sha256"] or
            prior["source_kernel_sha256"]!=P["D17"]["kernel_sha256"]):
        raise ValueError("Manufacturing source identity differs")
    return dict(cases=cases,matched_order_payload_sha256=sha(orders),matched_report_sha256=sha(report))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundle",type=Path)
    ap.add_argument("domain",choices=["D17","D23"])
    ap.add_argument("--write-new",action="store_true")
    ap.add_argument("--record-supplement",action="store_true")
    ap.add_argument("--arm",choices=("reference","probe"),help=argparse.SUPPRESS)
    ap.add_argument("--output",type=Path,help=argparse.SUPPRESS)
    args=ap.parse_args()
    if args.arm:
        supply_child(args.bundle.resolve(),args.arm,args.output.resolve())
    else:
        collect=manufacturing if args.domain=="D17" else supply
        data=collect(args.bundle.resolve())
        if args.domain=="D23":
            supplemental=encode({arm:panel.pop("supplemental") for arm,panel in data["arms"].items()})
        receipt=encode(dict(domain=args.domain,protocol_sha256=sha(PROTOCOL.read_bytes()),
                            kernel_sha256=P[args.domain]["kernel_sha256"],archive_sha256=P[args.domain]["archive_sha256"],
                            **data))
        dest=HERE/(args.domain+".json.gz")
        if args.write_new:
            with dest.open("xb") as f:
                f.write(gzip.compress(receipt,mtime=0))
        elif gzip.decompress(dest.read_bytes())!=receipt:
            raise ValueError("Native replay differs")
        if args.domain=="D23":
            supplement=HERE/"D23_fractional.json.gz"
            if args.record_supplement:
                with supplement.open("xb") as f:
                    f.write(gzip.compress(supplemental,mtime=0))
            elif gzip.decompress(supplement.read_bytes())!=supplemental:
                raise ValueError("Supplemental quantity replay differs")
        print(args.domain,len(receipt),"bytes, decompressed SHA-256",sha(receipt))
