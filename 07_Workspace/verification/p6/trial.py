"""P6 sealed interventions. Neither scoring keys nor sibling inputs enter the proposing process."""
from pathlib import Path
import sys
import time
import argparse
import zlib
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.controlled import invoke, read, write, sha, require
from bridge.continuum.diagnosis import investigate_failure,check_repair
from bridge.continuum.recovery import reassess,deploy
from bridge.continuum.methods import origin_library,P4
from bridge.continuum.procedures import primitives,digest

ARMS=("baseline","sham","reversed","retry","repair")
FILES=["mapping","diagnosis","recovery"]


def source_material():
    archive={}
    for name in "ABC":
        for r in json.loads(zlib.decompress((P4/"results"/name/"full-fit.zlib").read_bytes())):
            require(r["program"]==r["evidence"]["method"]["program"],"Source metadata mismatch.")
            archive[digest(r["program"])]=r["program"]
    original=[t["body"] for t in origin_library()]
    require(all(digest(p) in archive for p in original) and len(archive)==227,"Changed memory.")
    return original,[archive[k] for k in sorted(archive)]


def select(arm,original,archive):
    if arm=="repair":
        return archive
    if arm=="retry":
        return sorted(primitives(),key=digest)[:len(archive)]
    return list(reversed(original)) if arm=="sham" else original


def proposal_jobs(records,original):
    return [dict(incident=r["samples"][0],program=original[r["slot"]]) for r in records]


def evaluation_jobs(records,original,proposals):
    return [dict(program=original[r["slot"]],samples=r["samples"],proposal=p,seal=digest(p))
            for r,p in zip(records,proposals,strict=True)]


def natural_fit(groups,original,pool):
    return [dict(original=original,proposals=pool,calibration=g["calibration"]) for g in groups]


def natural_apply(groups,models):
    return [dict(tests=g["tests"],losses=g["losses"],mapping=m,seal=digest(m))
            for g,m in zip(groups,models,strict=True)]


def run(mech,nat,out,*,pilot=False):
    out.mkdir(exist_ok=False)
    start=time.monotonic_ns(),time.process_time_ns()
    initial,archive=source_material()
    measure=dict(source_us=(time.monotonic_ns()-start[0])//1000,source_cpu_us=(time.process_time_ns()-start[1])//1000,
                 source=digest([initial,archive]),mechanical=sha(mech.read_bytes()),natural=sha(nat.read_bytes()),
                 workers=[],seals={})
    if not pilot:
        locks=read(HERE/"commitments.json")
        require(all(measure[k]==v for k,v in locks.items()),"Changed draw.")
    def worker(f,jobs):
        return list(map(f,jobs)) if pilot else invoke(FILES,f.__name__,jobs,measure["workers"])
    def save(path,data):
        measure["seals"][path]=write(out/path,data)
    cases=read(mech)
    require(len(cases)==len({x["id"] for x in cases})==(60 if pilot else 240),"Wrong fault count.")
    proposals=worker(investigate_failure,proposal_jobs(cases,initial))
    save("proposals.json.gz",proposals)
    results=worker(check_repair,evaluation_jobs(cases,initial,proposals))
    save("mechanical-decisions.json",[dict(id=r["id"],**s) for r,s in zip(cases,results,strict=True)])
    batch=read(nat)
    require(len(batch)==len({(x["domain"],x["group"]) for x in batch})==(24 if pilot else 128),"Wrong natural count.")
    decisions=[dict(domain=g["domain"],group=g["group"],arms={}) for g in batch]
    for arm in ARMS:
        pool=select(arm,initial,archive)
        fits=worker(reassess,natural_fit(batch,initial,pool))
        save(arm+"-proposals.json.gz",fits)
        # Seal the entire lookup, including every refused alternative, before receiving new observations.
        trial=worker(deploy,natural_apply(batch,fits))
        for row,decision in zip(decisions,trial,strict=True):
            row["arms"][arm]=decision
    save("decisions.json",decisions)
    write(out/"ledger.json",measure)
    print(measure["seals"])


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ["mech","natural","out"]:
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--pilot",action="store_true")
    a=parser.parse_args()
    run(a.mech,a.natural,a.out,pilot=a.pilot)
