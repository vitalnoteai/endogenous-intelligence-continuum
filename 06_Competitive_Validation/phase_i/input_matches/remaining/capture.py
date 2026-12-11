"""Witness realized inputs in five existing paired fixtures; retain ordered sample hashes."""

import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile


HERE=Path(__file__).resolve().parent
PHASE=HERE.parents[1]
sys.path.insert(0,str(HERE.parent))
from observe import dump,encode,function_code
import bindings
import run_native
from central import sample


# Counts and expected mismatch indices follow the original fixture horizon and intervention.
SPEC={
    "D01":("Agent.ask",None,{"arithmetic_request":(1,"changed")}),
    "D15":("simulate",182,{"reserve_fraction":(1,"changed"),"scheduled_output_kw":(96,"equal"),
                           "planned_charge_window":(96,"equal")}),
    "D23":("run",152,{"requested_overload_multiplier":(1,"changed"),"offered_demand_matrix":(18,"equal")}),
    "D26":("simulate",293,{"normal_wind":(96,"equal")}),
    "D29":("simulate",None,{"ordinary_service_offer":(336,"changed"),"administrative_background":(336,"equal"),
                            "hardware_unavailability":(336,"equal")}),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def registry(domain):
    return next(r for r in read(PHASE.parent/"phase1/source/source_map.json")["rows"] if r["domain_id"]==domain)


def fixture(domain):
    row=next(r for r in read(PHASE/"checkpoint.json")["domains"] if r["domain"]==domain)
    path=row["native_case_receipt"]
    return path,read(PHASE/path)


def commit(bucket,name,index,value):
    values=bucket[name]
    if index!=len(values):
        raise ValueError("Input positions missing or reordered")
    values.append(digest(dump(encode([index,value]))))


def enter(domain,v,b):
    if domain=="D01":
        if v["user"] not in ("calculate 6*7","calculate 6*8"):
            raise ValueError("Outside registered arithmetic inputs")
        commit(b,"arithmetic_request",0,v["user"])
    elif domain=="D15":
        if (v["scenario"],v["duration_h"],v["dt_h"])!=("normal",24,.25):
            raise ValueError("Outside registered battery fixture")
        commit(b,"reserve_fraction",0,v["a"].reserve_frac)
    elif domain=="D23":
        if (v["scenario_name"],v["days"],v["warmup"])!=("routine",18,5):
            raise ValueError("Outside registered supply fixture")
        commit(b,"requested_overload_multiplier",0,v["overload"])
    elif domain=="D26":
        if (v["scenario"],v["days"])!=("normal",1):
            raise ValueError("Outside registered one-day ecosystem fixture")
    elif domain=="D29":
        env=v["env"]
        if env["scenario"]!="normal" or env["attack"].any() or env["outage"].any():
            raise ValueError("Requires the original no-incident, no-outage service fixture")
        for key,name in [("traffic","ordinary_service_offer"),("fpdraw","administrative_background"),
                         ("outage","hardware_unavailability")]:
            if len(env[key])!=336:
                raise ValueError("Wrong ordinary service horizon")
            for i,value in enumerate(env[key]):
                commit(b,name,i,value)


@contextmanager
def witness(domain,module,buckets):
    name,line,streams=SPEC[domain]
    target=function_code(module,name)
    if Path(target.co_filename).resolve()!=Path(module.__file__).resolve():
        raise ValueError("Observer outside authenticated primary source")
    monitor=sys.monitoring
    current=None
    def start(code,offset):
        nonlocal current
        frame=sys._getframe(1)
        if current is not None or code is not frame.f_code:
            raise ValueError("Unexpected nested invocation")
        current={key:[] for key in streams}
        enter(domain,frame.f_locals,current)

    def step(code,lineno):
        if lineno!=line:
            return
        v=sys._getframe(1).f_locals
        if domain=="D15":
            i=int(v["step"])
            commit(current,"scheduled_output_kw",i,v["demand"])
            commit(current,"planned_charge_window",i,v["charging"])
        elif domain=="D23":
            commit(current,"offered_demand_matrix",int(v["t"]),v["dd"])
        elif domain=="D26":
            commit(current,"normal_wind",int(v["t"]),v["wind"])

    def finish(code,offset,value):
        nonlocal current
        if current is None or any(len(current[k])!=n for k,(n,_) in streams.items()):
            raise ValueError("Incomplete native sample sequence")
        buckets.append(current)
        current=None

    events=[(monitor.events.PY_START,start),(monitor.events.PY_RETURN,finish)]
    if line is not None:
        events.append((monitor.events.LINE,step))
    monitor.use_tool_id(3,"normal input observations")
    try:
        for e,cb in events:
            monitor.register_callback(3,e,cb)
        monitor.set_local_events(3,target,sum(e for e,_ in events))
        yield
    finally:
        monitor.set_local_events(3,target,0)
        for e,_ in events:
            monitor.register_callback(3,e,None)
        monitor.free_tool_id(3)
    if current is not None:
        raise ValueError("Unfinished native observation")


def run_child(inner,domain,arm,out):
    original=bindings.evaluate
    buckets=[]
    def traced(d,m,seed,is_probe):
        with witness(d,m,buckets):
            return original(d,m,seed,is_probe)
    with tempfile.TemporaryDirectory() as tmp:
        metrics_path=Path(tmp)/"metrics.json"
        args=SimpleNamespace(inner=inner,output=metrics_path,domain=domain,arm=arm,meter=True)
        with patch.object(bindings,"evaluate",traced):
            run_native.child(args)
        metrics=read(metrics_path)["metrics"]
    if len(buckets)!=1:
        raise ValueError("Expected one native observation per arm")
    out.write_bytes(dump(dict(metrics=metrics,samples=buckets[0])))


def collect(bundle,domain):
    reg=registry(domain)
    path,historical=fixture(domain)
    buckets=[]
    if domain=="D15":
        def native(d,m):
            with witness(domain,m,buckets):
                return sample.sample(d,m)
        measured=sample.execute(bundle,domain,sample_function=native,seed=historical["seed"])
        metrics=[measured["reference"],measured["contrast"]]
        originals=[historical["reference"],historical["contrast"]]
        if measured["source_kernel_sha256"]!=reg["registered_kernel_sha256"]:
            raise ValueError("Kernel identity differs")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            temp=Path(tmp)
            inner=temp/"native.zip"
            with ZipFile(bundle) as z:
                match=[p for p in z.namelist() if Path(p).name==reg["registered_archive"]]
                if len(match)!=1:
                    raise ValueError("Original archive ambiguous")
                raw=z.read(match[0])
            if digest(raw)!=reg["registered_archive_sha256"]:
                raise ValueError("Inner archive SHA differs")
            inner.write_bytes(raw)
            native_reg=run_native.DOMAINS[domain]
            if native_reg["kernel_sha256"]!=reg["registered_kernel_sha256"]:
                raise ValueError("Kernel registries disagree")
            metrics=[]
            for arm in ("reference","probe"):
                temp_out=temp/(arm+".json")
                subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),"--child",str(inner),domain,
                                str(temp_out),"--arm",arm],check=True)
                actual=read(temp_out)
                buckets.append(actual["samples"])
                metrics.append(actual["metrics"])
        originals=[a["metrics"] for a in historical["arms"]]
    if len(buckets)!=2 or metrics!=originals:
        raise ValueError("Original paired numeric endpoints differ")
    streams={}
    for name,(count,expected) in SPEC[domain][2].items():
        a,b=(v[name] for v in buckets)
        changed=[i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
        if len(a)!=count or changed!=(list(range(count)) if expected=="changed" else []):
            raise ValueError(f"{domain}/{name}: unexpected change positions {changed}")
        streams[name]=dict(samples_per_arm=count,changed_positions=changed,
                           reference=dict(ordered_samples=a,sha256=digest(dump(a))),
                           probe=dict(ordered_samples=b,sha256=digest(dump(b))))
    return dict(domain=domain,seed=historical["seed"],source_fixture=path,fixture_sha256=digest((PHASE/path).read_bytes()),
                kernel_sha256=reg["registered_kernel_sha256"],archive_sha256=reg["registered_archive_sha256"],
                original_endpoint_counts=[len(a) for a in originals],original_endpoints_reproduced=True,streams=streams)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source",type=Path)
    ap.add_argument("domain",choices=[*SPEC,"all"])
    ap.add_argument("directory",type=Path)
    ap.add_argument("--verify",action="store_true")
    ap.add_argument("--child",action="store_true",help=argparse.SUPPRESS)
    ap.add_argument("--arm",choices=["reference","probe"],help=argparse.SUPPRESS)
    a=ap.parse_args()
    if a.child:
        run_child(a.source.resolve(),a.domain,a.arm,a.directory.resolve())
    elif a.domain=="all":
        for d in SPEC:
            subprocess.run([sys.executable,"-B",__file__,str(a.source),d,str(a.directory)]+(["--verify"] if a.verify else []),check=True)
    else:
        value=collect(a.source.resolve(),a.domain)
        report=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        path=a.directory/(a.domain+".json")
        if a.verify:
            if path.read_bytes()!=report:
                raise ValueError("Fresh replay differs")
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as f:
                f.write(report)
        print(a.domain,len(value["streams"]),"streams verified")
