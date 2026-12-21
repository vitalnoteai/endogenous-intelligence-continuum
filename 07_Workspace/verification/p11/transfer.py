"""Blinded local-only comparison after the original verdict. No provider or scorer calls."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import secrets
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from bridge.continuum.self_repair.language import validate
from bridge.continuum.self_repair.practice import stream,episode,digest
from bridge.continuum.self_repair.revision import standalone
from bridge.continuum.self_repair.subgoals import infer
from verification.p11.blind import files,load
from verification.p11.contest import seal
from verification.p11.recovery import check

METHODS=("incumbent","breadth","portfolio")


def evaluate(table,method,policy):
    validate(table)
    if method=="incumbent":
        answer,notes=standalone(table,policy["incumbent"])
        return answer,dict(visits=sum(r["expanded"] for r in notes),
                           branches=sum(r["branch_tests"] for r in notes),fit=answer is not None)
    if method not in METHODS:
        raise ValueError("Unknown method")
    rules=policy["active"] if method=="portfolio" else [policy["incumbent"]]
    return infer(table,rules)


def attempt(tasks,policy):
    if type(tasks) is not list or len(tasks)!=7:
        raise ValueError("Expected seven structured cases")
    tag=tasks[0]["id"][0]
    for i,t in enumerate(tasks,1):
        if (set(t)!={"id","kind","area","goal","data"} or t["kind"]!="structured" or
            t["area"]!=i or t["id"]!=tag+f"{i:02d}" or not t["goal"]):
            raise ValueError("Invalid task list")
        validate(t["data"])
    return {m:{t["id"]:evaluate(t["data"],m,policy) for t in tasks} for m in METHODS}


def anonymize(result,labels):
    if sorted(labels.values())!=sorted(METHODS):
        raise ValueError("Missing or duplicate arm")
    return {k:{key:v[0] for key,v in result[m].items()} for k,m in labels.items()}


def trial(source,folder):
    folder.mkdir()
    tasks=load(source)
    policy=load(HERE/"subgoals.json")
    seal(folder/"questions.json",tasks)
    begin=time.monotonic()
    result=attempt(tasks,policy)
    seconds=time.monotonic()-begin
    slots=sorted({secrets.token_hex(8) for _ in METHODS})
    entrants=list(METHODS)
    secrets.SystemRandom().shuffle(entrants)
    labels=dict(zip(slots,entrants,strict=True))
    seal(folder/"answers.json",anonymize(result,labels))
    seal(folder/"labels.json",labels)
    seal(folder/"results.json",result)
    seal(folder/"seal.json",dict(utc=datetime.now(timezone.utc).isoformat(),seconds=seconds,
                                 policy=digest(policy),sha256=files(folder)))
    print("Elapsed",round(seconds,3),"Submission",files(folder)["answers.json"])


def repeat(folder):
    policy=load(HERE/"subgoals.json")
    record=load(folder/"seal.json")
    if record["sha256"]!=files(folder) or record["policy"]!=digest(policy):
        raise ValueError("Submission seal mismatch")
    result=attempt(load(folder/"questions.json"),policy)
    if (digest(result)!=digest(load(folder/"results.json")) or
        digest(anonymize(result,load(folder/"labels.json")))!=digest(load(folder/"answers.json"))):
        raise ValueError("Local replay diverged")
    print("Replayed",folder.name,"all three local methods")


def synthetic(write=False):
    policy=load(HERE/"subgoals.json")
    rng=stream(policy["seed"],"post-freeze validation")
    tasks=[episode(rng) for _ in range(96)]
    measures={}
    for method in METHODS:
        raw=[evaluate(t,method,policy) for t,_ in tasks]
        cases=[int(a is not None and a["predictions"]==y) for (a,_),(_,y) in zip(raw,tasks,strict=True)]
        measures[method]=dict(cases=cases,passed=sum(cases),visits=sum(b["visits"] for _,b in raw),
                              branches=sum(b["branches"] for _,b in raw))
        print(method,sum(cases),flush=True)
    check("validation.json",dict(data=digest(tasks),arms=measures),write)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("synthetic","trial","repeat"))
    parser.add_argument("--source",type=Path)
    parser.add_argument("--folder",type=Path)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    if args.stage=="synthetic":
        synthetic(args.write)
    elif args.stage=="trial":
        trial(args.source,args.folder)
    else:
        repeat(args.folder)
