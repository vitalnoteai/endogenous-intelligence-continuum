"""Rebuild retired development choices, paid observations, curves and the succession chain.

This is a deterministic replay of the released evidence. No assessment access
or external services are required. The separate reviewers also check their own
receipts and protocols.
"""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import (FILES, file_hash, read, load_author, start, propose, alternatives, wire, score_case,
                   fingerprint, digest, encode, require)
from verification.controlled import sha, kernel, IMAGE
from bridge.continuum import generations


def same(left,right,why):
    require(encode(left)==encode(right),why)


def reexecute(ledger):
    code=kernel(FILES)
    def worker(stage,jobs):
        require(stage in {"develop","challenge","panel"} and ledger,"Unexpected call.")
        m=ledger.pop(0)
        frame=encode(dict(code=code,entry=stage,jobs=jobs))
        require(m["image"]==IMAGE and m["stage"]==stage and m["kernel"]==sha(code.encode())
                and m["wire"]==sha(frame) and m["sent"]==len(frame)<=32_000_000
                and 0<m["received"]<=64_000_000 and 0<m["cpu_us"]<=120_000_000
                and 0<m["rss_kib"]<=384*1024 and m["uid"]==65534 and m["network"]==["lo"]
                and m["memory"]==384*1024**2 and m["cores"]=="100000 100000","Worker or input drift.")
        results=list(map(getattr(generations,stage),jobs))
        require(digest(results)==m["response"],"Unexpected worker output.")
        return results
    return worker


def decision(out,seal):
    record=read(out/"decision.json")
    require(type(record) is dict and set(record)=={"generation","seal","custody","review","streak"}
            and record["seal"]==fingerprint(seal)==file_hash(out/"seal.json")
            and type(record["generation"]) is int and record["generation"]==seal["generation"]
            and all(type(record[k]) is bool for k in ("custody","review")),"Invalid approval.")
    yes=record["custody"] and record["review"]
    require(not yes or seal["eligible"],"Ineligible promotion.")
    n=seal["streak"]+1 if yes else 0
    require(type(record["streak"]) is int and record["streak"]==n,"Wrong streak.")
    return n


def attempt(author,g,previous,here):
    initial=start(g,previous)
    out=here/"results"/str(g)
    same(read(out/"start.json"),dict(generation=g,initial=initial,author=file_hash(here/"author"/"author.py")),
         "Changed origin.")
    ledger=read(out/"meters.json")
    meter=dict(workers=len(ledger),cpu_seconds=sum(m["cpu_us"] for m in ledger)/1e6,
               peak_kib=max(m["rss_kib"] for m in ledger),bytes_sent=sum(m["sent"] for m in ledger),
               bytes_received=sum(m["received"] for m in ledger))
    execute=reexecute(ledger)
    dev=author.development(g)
    same(dev,read(out/"development.json.gz"),"Development data changed.")
    seal=propose(g,initial,dev,lambda stage,packet:execute(stage,[packet])[0])
    same(seal,read(out/"seal.json"),"Graph, memory, failed branches, provenance or development fee changed.")
    n=decision(out,seal)
    if not seal["eligible"]:
        require((out/"hold.json").exists() and not ledger and not (out/"held.json").exists(),
                "Unexpected access after veto.")
        return out,n,meter
    tasks=author.held(g)
    same(read(out/"held.json"),dict(count=384,seal=fingerprint(seal),sha256=fingerprint(tasks)),
         "Held data changed.")
    learners=alternatives(seal)
    records=read(out/"records.json.gz")
    require(len(records)==len(tasks)==384 and {(t["family"],t["group"]) for t in tasks}==
            {(f,i) for f in ("D14","D22","D23") for i in range(128)},"Missing group.")
    changes=0
    for j in range(0,len(tasks),32):
        batch=tasks[j:j+32]
        results=execute("panel",[wire(t,learners) for t in batch])
        for i,(t,plans) in enumerate(zip(batch,results,strict=True),j):
            same(score_case(t,seal,plans),records[i],"Changed query, memory, cost or outcome.")
            changes+=plans[1]!=plans[2]
    require(not ledger,"Unused receipt.")
    meter.update(groups=len(tasks),changed_plans=changes)
    return out,n,meter


def replay(here=HERE):
    root=here/"author"
    locks=read(here/"planning"/"seed-lock.json")
    require(file_hash(here/"planning"/"seed-lock.json")==
            "9938450e69f9eb2a14412be0eb9df2cf40c321c356b2425b0657ba93e05a65e2","Seed lock changed.")
    require(file_hash(root/"author.py")==
            "1686180c8dfdbf950010c6da1db34155b96694e76612a368fb8bcbe75c595b05","Task author changed.")
    for path in (root/"seeds").glob("*.hex"):
        require(file_hash(path)==locks[path.name],"Seed drift.")
    author=load_author(root)
    previous=None
    total=[]
    for g in range(1,7):
        previous,streak,meter=attempt(author,g,previous,here)
        total.append(meter)
        print("Replayed",g,"consecutive approvals",streak,meter,flush=True)
        if streak==3:
            break
    require(streak==3 and {p.name for p in (here/"results").iterdir() if p.is_dir()}==
            {str(i) for i in range(1,g+1)},"Unclosed or extended sequence.")
    print("Reconstructed",sum(m["workers"] for m in total),"workers from the frozen inputs.")


if __name__=="__main__":
    replay()
