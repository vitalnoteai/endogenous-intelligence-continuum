"""Frozen local follow-up. Compare the repair to the unchanged dense baseline."""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import secrets
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from verification.p11.decisions.common import HERE,read,need,seal,sha
from verification.p11.decisions.audit import same
from bridge.continuum.finite.solver import Reasoner,CapacityError
from bridge.continuum.finite.sparse import Adaptive

ARMS=("dense","adaptive")


def compute(tag,initial,change):
    n=8 if tag in ("C","D") else 7
    need(len(initial)==len(change)==n and tag in ("A","B","C","D"),"Incomplete bundle")
    rules=read(HERE/"validate.json")["active"]
    outputs={}
    for method,engine in zip(ARMS,(Reasoner,Adaptive),strict=True):
        pool=[engine(rules) for _ in range(n)]
        results={}
        for stage in ("initial","change"):
            rows={}
            for i,solver in enumerate(pool):
                try:
                    answer,trace=solver.solve(initial[i],None if stage=="initial" else change[i])
                except (ValueError,MemoryError,ArithmeticError) as exc:
                    answer=None
                    trace=dict(reason=str(exc),strategy="capacity" if isinstance(exc,CapacityError) else "failed")
                rows[f"{tag}{i+1:02d}"]=dict(answer=answer,trace=trace)
            results[stage]=rows
        outputs[method]=results
    return outputs


def blind(raw,labels):
    need(sorted(labels.values())==sorted(ARMS),"Invalid labels")
    return {slot:{stage:{k:v["answer"] for k,v in rows.items()} for stage,rows in raw[arm].items()}
            for slot,arm in labels.items()}


def run(tag,folder,initial,change):
    folder.mkdir()
    seal(folder/"initial.json",initial)
    seal(folder/"change.json",change)
    start=time.monotonic()
    raw=compute(tag,initial,change)
    seconds=time.monotonic()-start
    seal(folder/"results.json",raw)
    names=list(ARMS)
    secrets.SystemRandom().shuffle(names)
    labels=dict(zip(sorted({secrets.token_hex(8) for _ in names}),names,strict=True))
    seal(folder/"labels.json",labels)
    seal(folder/"answers.json",blind(raw,labels))
    seal(folder/"seal.json",dict(utc=datetime.now(timezone.utc).isoformat(),seconds=seconds,
                               sha256={p.name:sha(p) for p in folder.glob("*.json")}))
    print(tag,"answers",sha(folder/"answers.json"),"seal",sha(folder/"seal.json"),flush=True)


def replay(tag,folder):
    files={p.name:sha(p) for p in folder.glob("*.json") if p.name!="seal.json"}
    need(files==read(folder/"seal.json")["sha256"],"Changed local retry outputs")
    raw=compute(tag,read(folder/"initial.json"),read(folder/"change.json"))
    need(same(raw,read(folder/"results.json")),"Local retry diverged")
    need(same(blind(raw,read(folder/"labels.json")),read(folder/"answers.json")),"Local label mismatch")
    return raw


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag",choices="ABCD")
    parser.add_argument("folder",type=Path)
    parser.add_argument("--initial",type=Path)
    parser.add_argument("--change",type=Path)
    args=parser.parse_args()
    if args.initial:
        run(args.tag,args.folder,read(args.initial),read(args.change))
    else:
        replay(args.tag,args.folder)
