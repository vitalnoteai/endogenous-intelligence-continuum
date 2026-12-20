"""Frozen P8 custody entry point. One authority and one checkpoint chain per campaign."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.controlled import invoke, sha, encode, kernel, IMAGE, require
from bridge.continuum.campaign_store import ResearchQueue, durable, load_record as read
from bridge.continuum.campaigns import digest, check_program

FILES=["diagnosis","generations","campaigns"]
DOMAINS=[f"D{i:02}" for i in range(1,31)]
ARMS=["original","parent","child"]
BATCHES=6
RESUME_AT=2


def filehash(path):
    return sha(path.read_bytes())


def load_author(source):
    spec=importlib.util.spec_from_file_location("p8_author",source/"author.py")
    author=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(author)
    return author


def key(t):
    return t["family"],t["group"],t["site"]


def same(a,b):
    require(digest(a)==digest(b),"Receipt mismatch.")


def validated_inputs(tasks,n):
    require(type(tasks) is list and len(tasks)==30*n*3 and
            all(type(t["group"]) is int and type(t["site"]) is int for t in tasks) and
            {key(t) for t in tasks}=={(f,i,s) for f in DOMAINS for i in range(n) for s in range(3)},
            "Incomplete, duplicate or misrouted domain workload.")
    return sorted(tasks,key=key)


def check_decision(folder,g):
    seal=read(folder/"seal.json")
    decision=read(folder/"decision.json")
    require(type(g) is int and g==seal["generation"] and seal["eligible"],"Invalid predecessor.")
    same(decision,dict(generation=g,seal=filehash(folder/"seal.json"),custody=True,review=True,streak=g))
    verify_complete(folder)
    return seal


def verify_complete(folder):
    closed=read(folder/"complete.json")
    expected={"start.json","development.json.gz","seal.json","held.json","interruption.json",
              "recovery.json","queue.json","meters.json","records.json.gz"}
    require(set(closed)==expected and all(filehash(folder/f)==h for f,h in closed.items()),
            "Missing or changed campaign evidence.")


def initial(g,prior):
    require(type(g) is int and 1<=g<=3,"Campaign outside registered sequence.")
    if g==1:
        require(prior is None,"Unexpected predecessor.")
        return None
    require(prior is not None,"Previous campaign required.")
    return check_decision(prior,g-1)


def training(g,previous,dev,author,call):
    require(len(dev)==len(DOMAINS)*6,"Incorrect development population.")
    universal=previous["universal"] if previous else call("universal",[{}])[0]
    check_program(universal["program"])
    splits={}
    tables={}
    for f in DOMAINS:
        local=[t for t in dev if t["family"]==f]
        require([x["group"] for x in local]==list(range(6)) and
                len({x["site"] for x in local})==1 and type(local[0]["site"]) is int and
                0<=local[0]["site"]<3,"Contract does not define six histories for one installation.")
        site=local[0]["site"]
        old=previous["domains"][f] if previous else None
        parent=old["child"] if old else {}
        prior=old["cumulative"] if old else universal["units"]
        require(str(site) not in parent and len(parent)==g-1,"Calibration leakage.")
        splits[f]=dict(parent=parent,site=site,prior=prior)
        tables[f]=[author.table(t) for t in local]
    proposals=call("induce",[dict(tables=tables[f][:2]) for f in DOMAINS])
    for f,proposal in zip(DOMAINS,proposals,strict=True):
        check_program(proposal["program"])
        splits[f]["proposal"]=proposal
    for i,phase in ((2,"validation"),(4,"audit")):
        reports=call("examine",[dict(tables=tables[f][i:i+2],program=splits[f]["proposal"]["program"])
                                for f in DOMAINS])
        for f,r in zip(DOMAINS,reports,strict=True):
            splits[f][phase]=r
    eligible=True
    for d in splits.values():
        p=d["proposal"]
        d["units"]=6*64+6+36+len(p["trials"])+4+3
        d["cumulative"]=d["prior"]+d["units"]
        d["eligible"]=(d["validation"]["passed"] and d["audit"]["passed"]
                       and len(p["program"]["probes"])<len(universal["program"]["probes"]))
        d["child"]=dict(d["parent"])
        if d["eligible"]:
            d["child"][str(d["site"])]=p["program"]
        eligible &= d["eligible"]
    return dict(generation=g,development=digest(dev),previous=digest(previous),eligible=eligible,
                universal=universal,domains=splits)


def policy(seal,task,arm):
    require(arm in ARMS,"Unauthorised policy.")
    cold=seal["universal"]["program"]
    d=seal["domains"][task["family"]]
    return cold if arm=="original" else d[arm].get(str(task["site"]),cold)


def wire(seal,task,table,arm):
    program=policy(seal,task,arm)
    return dict(program=program,answers=[table[i] for i in program["probes"]])


def deploy(seal,tasks,author,call):
    tables=[author.table(t) for t in tasks]
    responses={}
    for arm in ARMS:
        jobs=[wire(seal,t,table,arm) for t,table in zip(tasks,tables,strict=True)]
        responses[arm]=call("submit",jobs)
    records=[]
    for j,t in enumerate(tasks):
        arms={}
        for arm in ARMS:
            raw=responses[arm][j]
            setting=raw["setting"]
            require(type(setting) is int and 0<=setting<64,"Missed service or invalid candidate.")
            require(raw["queries"]==len(policy(seal,t,arm)["probes"]),"Query count drift.")
            arms[arm]=dict(raw,artifact=digest(author.artifact(t,setting)),native=author.native(t,setting))
        records.append(dict(family=t["family"],group=t["group"],site=t["site"],arms=arms))
    return records


def metadata(author,g,prior):
    return dict(generation=g,prior=filehash(prior/"decision.json") if prior else None,
                author=filehash(Path(author.__file__)),kernel=sha(kernel(FILES).encode()),image=IMAGE,
                trial=filehash(HERE/"trial.py"),store=filehash(HERE.parents[1]/"bridge"/"continuum"/"campaign_store.py"))


def run(author,g,prior,out,pause_after=None,resume=False,worker=invoke):
    require((pause_after==RESUME_AT and not resume) or (pause_after is None and resume),
            "One interruption and one restart required.")
    previous=initial(g,prior)
    origin=metadata(author,g,prior)
    out.mkdir(exist_ok=resume)
    def ensure(name,value):
        path=out/name
        if resume:
            same(value,read(path))
        else:
            durable(path,value)
    ensure("start.json",origin)
    if resume:
        require((out/"interruption.json").exists() and not (out/"recovery.json").exists()
                and not (out/"hold.json").exists(),
                "Missing interruption or replay of closed attempt.")
    queue=ResearchQueue(out/"_queue",origin,resume=resume)
    if resume:
        checkpoint=read(out/"interruption.json")
        require(queue.saved==checkpoint["committed"]==3+int(g==1)+RESUME_AT*len(ARMS) and
                checkpoint["seal"]==filehash(out/"seal.json") and checkpoint["held"]==filehash(out/"held.json"),
                "Missing committed work. Hold before dispatch.")
    def call(stage,jobs):
        return queue.call(stage,jobs,lambda name,data,log:worker(FILES,name,data,log))
    dev=sorted(author.development(g),key=key)
    ensure("development.json.gz",dev)
    seal=training(g,previous,dev,author,call)
    ensure("seal.json",seal)
    require(seal["eligible"],"Development veto. No held access.")
    print("Sealed",g,filehash(out/"seal.json"),flush=True)
    # No assessment workload exists in the development workers. On recovery
    # this deterministic regeneration is matched against the original receipt.
    tasks=validated_inputs(author.held(g),128)
    ensure("held.json",dict(sha256=digest(tasks),count=len(tasks),seal=filehash(out/"seal.json")))
    width=len(tasks)//BATCHES
    records=[]
    for i in range(BATCHES):
        records.extend(deploy(seal,tasks[i*width:(i+1)*width],author,call))
        print("Batch",i+1,"checkpoint",queue.head,flush=True)
        if i+1==RESUME_AT:
            checkpoint=dict(queue.checkpoint(),batch=i+1,records=digest(records),
                            held=filehash(out/"held.json"),seal=filehash(out/"seal.json"))
            ensure("interruption.json",checkpoint)
            if not resume:
                return 75
            require(queue.saved==len(queue.entries),"Unexpected in-flight work.")
            durable(out/"recovery.json",dict(checkpoint,reused=queue.saved))
    require(len(records)==11520 and len(queue.entries)==21+int(g==1),"Incomplete campaign.")
    require(filehash(out/"seal.json")==read(out/"held.json")["seal"],"Program changed.")
    if prior:
        same(check_decision(prior,g-1),previous)
    durable(out/"records.json.gz",records)
    durable(out/"meters.json",queue.receipts)
    durable(out/"queue.json",dict(events=queue.entries,**queue.checkpoint()))
    files=["start.json","development.json.gz","seal.json","held.json","interruption.json",
           "recovery.json","queue.json","meters.json","records.json.gz"]
    durable(out/"complete.json",{name:filehash(out/name) for name in files})
    verify_complete(out)
    print("Closed",g,"awaiting both AI decisions.",flush=True)
    return 0


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--generation",type=int,required=True)
    parser.add_argument("--prior",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pause-after",type=int,choices=[RESUME_AT])
    group.add_argument("--resume",action="store_true")
    a=parser.parse_args()
    try:
        code=run(load_author(a.source.resolve()),a.generation,a.prior,a.out,a.pause_after,a.resume)
    except Exception as exc:
        if a.out.exists() and not any((a.out/n).exists() for n in ("complete.json","hold.json")):
            durable(a.out/"hold.json",dict(reason=type(exc).__name__))
        raise
    raise SystemExit(code)
