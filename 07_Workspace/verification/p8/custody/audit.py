"""P8 custody replay. Read retired artifacts and frozen source as data. No learner invocation."""
import argparse, ast, gzip, hashlib, json, math, sys, importlib.util
from collections import Counter
from pathlib import Path
from copy import deepcopy

HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME))
from custodian import digest,pack,read,save,require,filehash,AUTH

ARMS=("original","parent","child")
DOMAINS=tuple(f"D{i:02d}" for i in range(1,31))
def sha(data):
    return hashlib.sha256(data).hexdigest()
def load_author(folder):
    spec=importlib.util.spec_from_file_location("service_author",folder/"author.py")
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def same(a,b):
    return pack(a)==pack(b)

def key(t):
    return t["family"],t["group"],t["site"]

def frozen(work):
    k=work/"bridge"/"continuum"
    fragments=["import json,hashlib,sys,resource,os","from functools import lru_cache",
               "from math import isfinite","from pathlib import Path"]
    modules=[(work/"bridge"/"kit"/"engine.py",{"digest","need","js"}),
             (k/"language"/"induction.py",{"LABELS","encode"}),
             (k/"investigation.py",{"design","investigate"})]
    modules.extend((k/(name+".py"),None) for name in
                   ("representations","gaps","procedures","construction","diagnosis","generations","campaigns"))
    for filename,names in modules:
        for node in ast.parse(filename.read_text(encoding="utf8")).body:
            if isinstance(node,ast.ImportFrom) and node.level:
                continue
            name=node.targets[0].id if isinstance(node,ast.Assign) else getattr(node,"name",None)
            if names is None or name in names:
                fragments.append(ast.unparse(node))
    return "\n".join(fragments)

def verify_frame(meter,code,entry,jobs,answers):
    require(meter["uid"]==65534 and meter["network"]==["lo"] and meter["cores"]=="100000 100000"
            and meter["memory"]==384*1024*1024 and meter["cpu_us"]<=120000000
            and meter["sent"]<=32000000 and meter["received"]<=64000000,"Isolation or worker budget")
    require(meter["kernel"]==sha(code.encode()) and meter["stage"]==entry,"Unregistered source")
    message=pack(dict(code=code,entry=entry,jobs=jobs))
    require(len(message)==meter["sent"] and sha(message)==meter["wire"],"Worker input changed")
    if answers is not None:
        require(len(answers)==len(jobs) and digest(answers)==meter["response"],"Response mismatch")


class Frames:
    def __init__(self,res,work,opened):
        self.queue=read(res/"queue.json")
        self.meters=read(res/"meters.json")
        self.code=frozen(work)
        self.index=0
        self.head=digest(opened)
        self.interrupt=read(res/"interruption.json")
        require(self.queue["committed"]==len(self.meters)==len(self.queue["events"]),"Queue length")
        require(sha(self.code.encode())==opened["kernel"] and
                all(m["image"]==opened["image"] for m in self.meters),"Source and image binding")
    def check(self,stage,jobs,answers):
        meter=self.meters[self.index]
        verify_frame(meter,self.code,stage,jobs,answers)
        claim=dict(sequence=self.index,stage=stage,jobs=digest(jobs),previous=self.head)
        receipt=digest([digest(claim),answers,meter])
        expected=dict(claim,receipt=receipt)
        require(same(self.queue["events"][self.index],expected),"Unexpected queue frame")
        self.head=digest(expected)
        self.index+=1
        if self.index==self.interrupt["committed"]:
            require(self.head==self.interrupt["head"],"Checkpoint prefix")
    def finish(self,g):
        require(self.index==len(self.meters)==21+int(g==1) and self.head==self.queue["head"],"Unaccounted invocation")
        return dict(workers=self.index,worker_cpu_us=sum(m["cpu_us"] for m in self.meters),
               peak_kib=max(m["rss_kib"] for m in self.meters),
               sent=sum(m["sent"] for m in self.meters),received=sum(m["received"] for m in self.meters),
               kernel=self.meters[0]["kernel"],queue_head=self.head)

def lineage(t):
    # Ignore names, indices, option ordering and the hidden coordinate wiring.
    return digest([t["family"],[[b["request"],sorted(b["options"],key=pack)] for b in t["blocks"]]])

def support(table):
    # Independent finite differences, computed without the supplied learner program.
    found=[]
    for j in range(6):
        values=[row[j] for row in table]
        found.append(sum(bit for bit in (1,2,4,8,16,32)
            if any(values[k]!=values[k|bit] for k in range(64) if not k&bit)))
    return found

def assess(t,author,layouts,novel,seen,training):
    family,g,site=key(t)
    demand=author.table(t)
    semantic=lineage(t)
    require(semantic not in novel and semantic not in seen,"Replayed service lineage")
    novel.add(semantic)
    pins=[b["pins"] for b in t["blocks"]]
    require(len(pins)==6 and set().union(*map(set,pins))==set(range(6)),"Uncovered control")
    require(len({tuple(sorted(p)) for p in pins})==6 and all(1<=len(set(p))==len(p)<=3 for p in pins),"Degenerate local masks")
    layout=layouts.setdefault((family,site),pins)
    require(layout==pins,"Changed wiring within campaign")
    require(support(demand)==[sum(1<<j for j in p) for p in pins],"Hidden dependence was never observed")
    require(len(demand)==64 and all(len(r)==6 for r in demand),"Incomplete legal response table")
    # Invariant private constraints and relative price on withheld fixtures.
    if family in ("D01","D26"):
        verify=author.private_table(t)
        offsets=[x[0]-y[0] for x,y in zip(verify[0],demand[0])]
        for x,y in zip(verify,demand,strict=True):
            require(all(u[1]==v[1] and u[0]-v[0]==d for u,v,d in zip(x,y,offsets,strict=True)),
                    "Private optimality assumption failed")
        for b in t["blocks"]:
            x,y=b["request"],b["exam"]
            if family=="D01":
                require(x[:2]==y[:2] and x[2]+2<y[2] and x[3]!=y[3],"Test collision")
            else:
                require(x[0]!=y[0] and x[1]!=y[1] and x[2]!=y[2] and x[3]==y[3],"Landscape collision")
    else:
        verify=demand
    valid=[(sum(a for a,b in r),i) for i,r in enumerate(verify) if not any(b for a,b in r)]
    require(2<=len(valid)<64 and len(set(c for c,i in valid))>=2,"No service decision")
    best,chosen=min(valid)
    if family in ("D01","D26"):
        tamper=deepcopy(t)
        for b in tamper["blocks"]:
            raw=b["exam"]
            if family=="D01":
                raw[1]=(raw[1]+1)%11
            else:
                raw[2]=[v+8 for v in raw[2]]
        require(author.table(tamper)==demand
                and author.artifact(tamper,chosen)==author.artifact(t,chosen)
                and author.private_table(tamper)!=verify,"Leakage or ignored hidden values")
        if family=="D01":
            require(best==0 and author.starter(t)!=author.patched_project(t,chosen),"Unsatisfied engineering requirement")
    if training:
        return demand
    artifact=author.artifact(t,chosen)
    native=author.native(t,chosen)
    require(native["violations"]==0 and native["loss"]==best and native["denominator"]>0,"Incomplete native plan")
    return demand,chosen,digest(artifact),native

def train(g,source,seal,old,dev,frames,layouts,novel,seen):
    require(len(dev)==180 and digest(dev)==seal["development"],"Development binding")
    require(seal["generation"]==g and seal["eligible"] is True and seal["previous"]==digest(old),"Bad predecessor")
    uni=seal["universal"]
    if g==1:
        frames.check("universal",[{}],[uni])
    else:
        require(same(uni,old["universal"]),"Regenerated comparator")
    require(uni["units"]==len(uni["trials"])+1 and uni["program"]["features"] is None,"Baseline cost")
    tables={}
    for f in DOMAINS:
        row=seal["domains"][f]
        parent=old["domains"][f]["child"] if old else {}
        prior=old["domains"][f]["cumulative"] if old else uni["units"]
        site=row["site"]
        histories=[t for t in dev if t["family"]==f]
        require([(t["group"],t["site"]) for t in histories]==[(i,site) for i in range(6)],"Wrong split")
        require(same(row["parent"],parent) and len(parent)==g-1 and str(site) not in parent,"Nonfresh installation")
        tables[f]=[assess(t,source,layouts,novel,seen,True) for t in histories]
        proposal=row["proposal"]
        require(row["prior"]==prior and row["units"]==433+len(proposal["trials"])
                and row["cumulative"]==prior+row["units"],"Unpaid training")
        require(proposal["origin"]==digest(tables[f][:2]),"Proposal source")
        masks=proposal["program"]["features"]
        require(all(support(t)==masks for t in tables[f]),"Incorrect learned structure")
        require(row["eligible"] is True and row["audit"]["passed"] is True and row["validation"]["passed"] is True
                and same(row["child"],dict(parent,**{str(site):proposal["program"]})),"Unsupported deployment")
    frames.check("induce",[dict(tables=tables[f][:2]) for f in DOMAINS],
                 [seal["domains"][f]["proposal"] for f in DOMAINS])
    for j,phase in ((2,"validation"),(4,"audit")):
        frames.check("examine",[dict(tables=tables[f][j:j+2],program=seal["domains"][f]["proposal"]["program"]) for f in DOMAINS],
                     [seal["domains"][f][phase] for f in DOMAINS])

def program(seal,f,site,arm):
    cold=seal["universal"]["program"]
    return cold if arm=="original" else seal["domains"][f][arm].get(str(site),cold)

def batch(tasks,records,source,seal,frames,layouts,novel,seen,costs,summary):
    infos=[]
    for t,row in zip(tasks,records,strict=True):
        f,i,site=key(t)
        require(key(row)==key(t) and set(row["arms"])==set(ARMS),"Missing or reordered work")
        public,k,artifact,native=assess(t,source,layouts,novel,seen,False)
        infos.append((public,k,digest(public),artifact,native))
        summary[f]["total"]+=1
    for arm in ARMS:
        requests=[]
        responses=[]
        for t,info,row in zip(tasks,infos,records,strict=True):
            f,i,site=key(t)
            table,chosen,prediction,artifact,native=info
            p=program(seal,f,site,arm)
            shots=p["probes"]
            require(shots==sorted(set(shots)) and shots and all(type(s) is int and s in range(64) for s in shots),
                    "Invalid paid disclosure")
            nominals=[table[j] for j in shots]
            requests.append(dict(program=p,answers=nominals))
            expected=dict(setting=chosen,forecast=prediction,observed=digest(nominals),queries=len(shots))
            responses.append(expected)
            exact=dict(expected,artifact=artifact,native=native)
            require(same(row["arms"][arm],exact),"Service, forecasts, native outcome, artifact or cost mismatch")
            costs[f][i][arm]+=128*(1+len(shots))
            summary[f][arm]+=len(shots)
        frames.check("submit",requests,responses)

def ratios(measurements):
    scores={}
    for old in ("original","parent","external"):
        differences=sorted(1-v["child"]/v[old] for v in measurements)
        cutoff=-.05 if old=="external" else .1
        wins=sum(x>cutoff for x in differences)
        tail=sum(math.comb(128,k) for k in range(wins,129))/(1<<128)
        scores[old]=dict(wins=wins,tail=tail,interval=[differences[41],differences[86]],margin=cutoff,
                         passed=(wins>=87 and tail<=.05/512 and differences[41]>cutoff))
    return scores

def run(source_path,res,prior,workspace,seen,receipt):
    start=read(res/"start.json")
    seal=read(res/"seal.json")
    gen=seal["generation"]
    require(filehash(receipt/"authority.json")==AUTH,"Manifest commitment")
    source_locked=read(receipt/"authority.json")
    require(all(filehash(source_path/p)==h for p,h in source_locked.items()),"Author mismatch")
    require(start["author"]==source_locked["author.py"] and start["generation"]==gen,"Wrong source")
    require(start["trial"]==filehash(workspace/"verification"/"p8"/"trial.py")
            and start["store"]==filehash(workspace/"bridge"/"continuum"/"campaign_store.py"),"Wrong frozen files")
    active=read(receipt/"STARTED.json")
    ended=read(receipt/"RETIRED.json")
    lock=read(source_path/"seed-lock.json")
    for k in ["layout.hex"]+[f"{role}-{gen}.hex" for role in ("proposal","selection","audit","held")]:
        source_locked["seeds/"+k]=lock[k]
    require(active["source"]==source_locked and ended["exit"]==0 and ended["source_confirmed"] is True
            and ended["prior_confirmed"] is True,"Unverified launch")
    prior_seal=None
    if prior is not None:
        prior_seal=read(prior/"seal.json")
        expected=dict(generation=gen-1,custody=True,review=True,streak=gen-1,seal=filehash(prior/"seal.json"))
        require(same(read(prior/"decision.json"),expected) and start["prior"]==filehash(prior/"decision.json"),
                "Previous decision")
    else:
        require(gen==1 and start["prior"] is None,"Predecessor missing")
    for name,h in ended["records"].items():
        if not name.startswith("_queue/"):
            require(filehash(res/name)==h,"Raw result changed")
    closed=read(res/"complete.json")
    require(len(closed)==9 and all(filehash(res/p)==h for p,h in closed.items()),"Damaged completed results")
    pause=read(receipt/"PAUSE.json")
    resume=read(receipt/"RESUME.json")
    interruption=read(res/"interruption.json")
    require(active["utc"]<=pause["utc"]<=resume["utc"]<=ended["utc"] and pause["exit"]==75
            and resume["pause"]==filehash(receipt/"PAUSE.json") and pause["head"]==resume["head"]==interruption["head"]
            and len(pause["prefix"])==5+2*(9+int(gen==1))
            and all(ended["records"].get(k)==h for k,h in pause["prefix"].items()),"Changed recovery prefix")
    require(same(read(res/"recovery.json"),dict(interruption,reused=9+int(gen==1))),"Unexpected work on recovery")
    frames=Frames(res,workspace,start)
    src=load_author(source_path)
    novel=set()
    layouts={}
    dev=sorted(src.development(gen),key=key)
    require(same(dev,read(res/"development.json.gz")),"Development raw mismatch")
    train(gen,src,seal,prior_seal,dev,frames,layouts,novel,seen)
    print("Verified development and prior",gen,flush=True)
    tasks=sorted(src.held(gen),key=key)
    require([key(t) for t in tasks]==[(f,i,s) for f in DOMAINS for i in range(128) for s in range(3)],
            "Unexpected, missing or repeated task")
    require(same(read(res/"held.json"),dict(sha256=digest(tasks),count=11520,seal=filehash(res/"seal.json"))),
            "Unbound held inputs")
    records=read(res/"records.json.gz")
    require(len(records)==len(tasks) and interruption["records"]==digest(records[:3840]),"Dropped submission")
    summary={f:Counter() for f in DOMAINS}
    costs={}
    for f in DOMAINS:
        d=seal["domains"][f]
        base=dict(original=seal["universal"]["units"],parent=d["prior"],child=d["cumulative"],external=3*128*22)
        costs[f]=[base.copy() for _ in range(128)]
    for i in range(0,len(tasks),1920):
        batch(tasks[i:i+1920],records[i:i+1920],src,seal,frames,layouts,novel,seen,costs,summary)
    resources=frames.finish(gen)
    require(len(novel)==11700 and len(layouts)==90 and len({digest(v) for v in layouts.values()})==90,
            "Task or installation collision")
    outcomes={}
    for f in DOMAINS:
        metrics=ratios(costs[f])
        require(summary[f]["total"]==384 and all(row==costs[f][0] for row in costs[f]),"Incomplete fixed price")
        require(max(costs[f][0].values())<=80*128*3,"Budget violation")
        outcomes[f]=dict(service=summary[f],credits_128ths=costs[f][0],contrasts=metrics,
                         passed=all(x["passed"] for x in metrics.values()))
    report=dict(generation=gen,seal=filehash(res/"seal.json"),source=start["author"],workers=resources,
        profiles=outcomes,layout_commitment=digest(sorted(layouts.items())),lineages=digest(sorted(novel)),
        new_episodes=len(novel),held=11520,d01_d26_perturbations=780,
        passed=all(x["passed"] for x in outcomes.values()))
    return report,novel

def pilot_index(source):
    a=load_author(source)
    tasks=a.pilot()+[t for g in (1,2,3) for t in a.pilot_development(g)]
    keys={lineage(t) for t in tasks}
    require(len(keys)==len(tasks)==1980,"Repeated planning input")
    return keys

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--generation",type=int,required=True)
    cli.add_argument("--pilot",type=Path,required=True)
    args=cli.parse_args()
    g=args.generation
    where=HOME/f"campaign-{g}"
    observed=pilot_index(args.pilot)
    for j in range(1,g):
        older=HOME/f"campaign-{j}"
        previous=read(older/"NOVELTY.json.gz")
        require(digest(previous)==read(older/"AUDIT.json")["lineages"],"Damaged prior index")
        observed.update(previous)
    prev=None if g==1 else HOME/f"campaign-{g-1}"/"results"
    report,novel=run(where/"author",where/"results",prev,where/"archive"/"07_Workspace",observed,where)
    if g>1:
        require(report["layout_commitment"]==read(HOME/"campaign-1"/"AUDIT.json")["layout_commitment"],"Layout shift")
    save(where/"AUDIT.json",report)
    with (where/"NOVELTY.json.gz").open("xb") as f:
        f.write(gzip.compress(pack(sorted(novel))+b"\n",mtime=0))
    print("PASS" if report["passed"] else "HOLD",g,"sealed workers",report["workers"]["workers"],
          "minimum savings",min(p["contrasts"]["parent"]["interval"][0] for p in report["profiles"].values()))
