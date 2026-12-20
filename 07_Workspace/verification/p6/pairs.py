"""Additional paired-fault quality check. The original assessment and saved errors stay fixed."""
from pathlib import Path
from collections import Counter
import argparse
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import (source_material,invoke,read,write,FILES,proposal_jobs,evaluation_jobs,
                   investigate_failure,check_repair,sha,require)


def run(path,out):
    initial,_=source_material()
    out.mkdir(exist_ok=False)
    require(sha(path.read_bytes())==read(HERE/"pair-lock.json")["input"],"Unregistered challenge.")
    batch=read(path)
    require(len(batch)==20,"Changed count.")
    meters=[]
    proposals=invoke(FILES,"investigate_failure",proposal_jobs(batch,initial),meters)
    write(out/"proposals.json",proposals)
    results=invoke(FILES,"check_repair",evaluation_jobs(batch,initial,proposals),meters)
    write(out/"mechanical-decisions.json",[dict(id=s["id"],**r) for s,r in zip(batch,results,strict=True)])
    write(out/"meters.json",meters)


def equivalence():
    initial,_=source_material()
    batch=read(HERE/"author/mechanical/mech.json")
    results=read(HERE/"results/mechanical-decisions.json")
    keys=read(HERE/"author/mechanical/mech-key.json")
    props=list(map(investigate_failure,proposal_jobs(batch,initial)))
    staged=evaluation_jobs(batch,initial,props)
    sys.path.insert(0,str(HERE/"author/mechanical"))
    import interventions
    counter=Counter()
    for case,key,packet,previous in zip(batch,keys,staged,results,strict=True):
        require(dict(id=case["id"],**check_repair(packet))==previous,"Changed original action.")
        if key["kind"]!="pair":
            continue
        for rec in packet["proposal"]["attempts"]:
            if len(rec["edit"])!=1:
                continue
            value=interventions.replay(case,key,rec["edit"])[0]["execution"]
            if "held" in rec:
                require(rec["prediction"] is None,"Unidentified guess.")
                counter["held"]+=1
            else:
                require(rec["prediction"]==value,"Incorrect partial forecast.")
                counter["verified"]+=1
    print("All original interventions unchanged.",counter)
    extra=HERE/"supplemental"
    test=extra/"author"
    hashes=read(HERE/"pair-lock.json")
    require(hashes["input"]==sha((test/"mech.json").read_bytes()) and
            hashes["key"]==sha((test/"mech-key.json").read_bytes()),"New challenge changed.")
    cases,keys=read(test/"mech.json"),read(test/"mech-key.json")
    new=list(map(investigate_failure,proposal_jobs(cases,initial)))
    require(new==read(extra/"results/proposals.json"),"Amended forecasts changed.")
    counts=Counter()
    jobs=evaluation_jobs(cases,initial,new)
    for s,key,p,job in zip(cases,keys,new,jobs,strict=True):
        require(check_repair(job)["repaired"]==key["truth"],"Failed complete intervention.")
        for attempt in p["attempts"]:
            if len(attempt["edit"])!=1:
                continue
            result=interventions.replay(s,key,attempt["edit"])[0]
            if "held" in attempt:
                require(attempt["prediction"] is None,"Unsupported forecast.")
                counts["held"]+=1
            else:
                require(attempt["prediction"]==result["execution"],"Incorrect prediction.")
                counts["verified"]+=1
    print("Supplemental interventions",counts)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path)
    ap.add_argument("--out",type=Path)
    ap.add_argument("--replay",action="store_true")
    args=ap.parse_args()
    if args.replay:
        equivalence()
    else:
        run(args.input,args.out)
