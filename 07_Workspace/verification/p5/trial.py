"""Learn once from P4, switch the library policy, seal target mappings, then deliver new readings."""
import argparse
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.controlled import invoke, sha, write, read, require, encode
from bridge.continuum.methods import origin_library
from bridge.continuum.mapping import profile, primitives, digest, transfer_fit, transfer_apply

ARMS = ("full","restored","reset","no_retrieval","no_promotion","fresh","substitute",
        "no_selector","no_reader","direct","prior")
LOCK = "511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b"


def policy(arm,library):
    require(arm in ARMS,"Unknown policy.")
    promoted = [] if arm=="no_promotion" else [r["body"] for r in library]
    if arm=="reset":
        promoted = []
    retrieved = [] if arm in ("no_retrieval","fresh") else promoted
    raw = sorted(primitives(),key=digest)[:12]
    if arm=="substitute":
        retrieved = [dict(p,hop=1+p["hop"]%4) for p in promoted]
    available = retrieved or raw
    return dict(pools=[[] if arm in ("no_selector","prior") else available,
                       [] if arm in ("no_reader","prior") else available],
                adapt=arm!="direct",tentative=arm=="fresh")


def fitting(batch,spec):
    return [dict(spec=spec,profile=profile(),calibration=g["calibration"]) for g in batch]


def application(batch,spec,fits):
    return [dict(tests=g["tests"],mapping={k:r[k] for k in ("trusted","programs","flip")},
                 losses=g["losses"],tentative=spec["tentative"]) for g,r in zip(batch,fits,strict=True)]


def library():
    records = origin_library(True)
    raw = (HERE/"bodies.json").read_bytes()
    require(sha(raw)==LOCK and [r["body"] for r in records]==json.loads(raw),"Source drift.")
    return records


def run(path,out,pilot):
    start = time.monotonic()
    records = library()
    source_time=round(1e6*(time.monotonic()-start))
    out.mkdir(exist_ok=False)
    write(out/"library.json",records)
    raw=path.read_bytes()
    if not pilot:
        require(sha(raw) in read(HERE/"commitments.json").values(),"Unregistered set.")
    batch=json.loads(raw)
    n = 16 if pilot else 96
    require(len(batch)==4*n==len({(g["domain"],g["group"]) for g in batch}) and
            all(len(g["tests"])==8 for g in batch),"Invalid group accounting.")
    ledger = dict(source_us=source_time,source=digest(records),input=sha(raw),arms={})
    decisions = [dict(domain=g["domain"],group=g["group"],arms={}) for g in batch]
    for arm in ARMS:
        spec = policy(arm,records)
        jobs = fitting(batch,spec)
        meter=[]
        if pilot:
            fits = list(map(transfer_fit,jobs))
        else:
            fits = invoke(["mapping"],"transfer_fit",jobs,meter)
        seal = write(out/(arm+".json.gz"),fits)
        app = application(batch,spec,fits)
        results = list(map(transfer_apply,app)) if pilot else invoke(["mapping"],"transfer_apply",app,meter)
        for row,result in zip(decisions,results,strict=True):
            row["arms"][arm] = result
        ledger["arms"][arm] = dict(workers=meter,fit=seal,configuration=digest(spec),
                                   tests=sum(s["tests"] for r in fits for s in r["stages"]))
        print(arm,seal,flush=True)
    ledger["decisions"]=write(out/"decisions.json",decisions)
    write(out/"ledger.json",ledger)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--pilot",action="store_true")
    a = ap.parse_args()
    run(a.input,a.out,a.pilot)
