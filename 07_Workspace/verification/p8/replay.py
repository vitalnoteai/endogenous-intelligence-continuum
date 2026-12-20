"""Reconstruct retired P8 worker inputs and answers, including interrupted batches."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import (BATCHES, FILES, IMAGE, RESUME_AT, check_decision, deploy, digest,
                   encode, filehash, initial, kernel, key, load_author, metadata, read,
                   require, same, sha, training, validated_inputs)
from promotion import transition
from bridge.continuum import campaigns


class Rebuild:
    def __init__(self,folder):
        self.head=digest(read(folder/"start.json"))
        self.code=kernel(FILES)
        self.log=read(folder/"meters.json")
        self.events=[]

    def __call__(self,stage,jobs):
        require(stage in ("universal","induce","examine","submit"),"Unexpected action.")
        i=len(self.events)
        m=self.log[i]
        wire=encode(dict(code=self.code,entry=stage,jobs=jobs))
        require(m["wire"]==sha(wire) and m["sent"]==len(wire)<=32_000_000
                and m["kernel"]==sha(self.code.encode()) and m["stage"]==stage
                and m["image"]==IMAGE and m["cores"]=="100000 100000" and m["uid"]==65534
                and m["memory"]==384*1024**2 and m["network"]==["lo"]
                and 0<m["cpu_us"]<=120000000 and 0<m["rss_kib"]<=384*1024,
                "Changed request, charge or containment.")
        response=list(map(getattr(campaigns,stage),jobs))
        meter={k:m[k] for k in ("cpu_us","rss_kib","uid","cores","memory","network")}
        require(m["received"]==1+len(encode(dict(data=response,meter=meter)))<=64_000_000
                and m["response"]==digest(response),"Worker replay differs.")
        claim=dict(sequence=i,stage=stage,jobs=digest(jobs),previous=self.head)
        entry=dict(claim,receipt=digest([digest(claim),response,m]))
        self.events.append(entry)
        self.head=digest(entry)
        return response

    def checkpoint(self):
        return dict(head=self.head,committed=len(self.events))


def replay(author,results,g):
    folder=results/str(g)
    prior=results/str(g-1) if g>1 else None
    old=initial(g,prior)
    seal=check_decision(folder,g)
    same(metadata(author,g,prior),read(folder/"start.json"))
    execute=Rebuild(folder)
    dev=sorted(author.development(g),key=key)
    same(dev,read(folder/"development.json.gz"))
    same(training(g,old,dev,author,execute),seal)
    transition(old,seal)
    tasks=validated_inputs(author.held(g),128)
    same(read(folder/"held.json"),dict(sha256=digest(tasks),count=len(tasks),seal=filehash(folder/"seal.json")))
    rows=read(folder/"records.json.gz")
    n=len(tasks)//BATCHES
    require(len(rows)==n*BATCHES,"Incomplete records.")
    for i in range(BATCHES):
        window=slice(n*i,n*(i+1))
        same(deploy(seal,tasks[window],author,execute),rows[window])
        if i+1==RESUME_AT:
            pause=dict(execute.checkpoint(),batch=i+1,records=digest(rows[:window.stop]),
                       held=filehash(folder/"held.json"),seal=filehash(folder/"seal.json"))
            same(pause,read(folder/"interruption.json"))
            same(dict(pause,reused=pause["committed"]),read(folder/"recovery.json"))
        print("Campaign",g,"verified batch",i+1,flush=True)
    same(dict(execute.checkpoint(),events=execute.events),read(folder/"queue.json"))
    require(len(execute.log)==len(execute.events)==21+int(g==1),"Worker count mismatch.")
    return dict(campaign=g,episodes=len(rows),calls=len(execute.events),
                cpu_seconds=sum(m["cpu_us"] for m in execute.log)/1e6,
                host_seconds=sum(m["host_us"] for m in execute.log)/1e6,
                max_kib=max(m["rss_kib"] for m in execute.log),
                sent=sum(m["sent"] for m in execute.log),received=sum(m["received"] for m in execute.log))


def verify_sources(root):
    require(filehash(root/"author.py")=="23eb96566cfb1f4056ac76b18c124a1804681f58e5dc64864ed507e44322dbe3",
            "Author drift.")
    expected="3787d257d9a9cebf12a5484be93c5edc91495a43136db43b7ef9537811475c07"
    require(filehash(root/"seed-lock.json")==filehash(HERE/"planning"/"seed-lock.json")==expected,
            "Seed commitment drift.")
    locks=read(root/"seed-lock.json")
    for p in (root/"seeds").glob("*.hex"):
        require(filehash(p)==locks[p.name],"Unregistered input.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign",type=int,choices=[1,2,3])
    parser.add_argument("--source",type=Path,default=HERE/"author")
    parser.add_argument("--results",type=Path,default=HERE/"results")
    args=parser.parse_args()
    verify_sources(args.source)
    source=load_author(args.source)
    for number in ([args.campaign] if args.campaign else [1,2,3]):
        print(replay(source,args.results,number),flush=True)
