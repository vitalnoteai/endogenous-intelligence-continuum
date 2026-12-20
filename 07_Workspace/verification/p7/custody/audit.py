"""P7 custody audit. Reconstruct worker frames from the frozen archive without importing candidate code."""
import argparse, ast, gzip, hashlib, json, math, sys
from collections import Counter
from pathlib import Path
from statistics import median

def require(ok,message):
    if not ok:
        raise ValueError(message)

def packed(record):
    return json.dumps(record,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def same(x,y):
    return packed(x)==packed(y)

def sha(value):
    return hashlib.sha256(value).hexdigest()

def digest(record):
    return sha(packed(record))

def key(record):
    return sha(packed(record)+b"\n")

def read(f):
    raw=f.read_bytes()
    if f.suffix==".gz":
        raw=gzip.decompress(raw)
    return json.loads(raw)

def frozen(work):
    k=work/"bridge"/"continuum"
    fragments=["import json,hashlib,sys,resource,os","from functools import lru_cache",
               "from math import isfinite","from pathlib import Path"]
    modules=[(work/"bridge"/"kit"/"engine.py",{"digest","need","js"}),
             (k/"language"/"induction.py",{"LABELS","encode"}),
             (k/"investigation.py",{"design","investigate"})]
    modules.extend((k/(name+".py"),None) for name in
                   ("representations","gaps","procedures","construction","diagnosis","generations"))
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
    message=packed(dict(code=code,entry=entry,jobs=jobs))
    require(len(message)==meter["sent"] and sha(message)==meter["wire"],"Worker input changed")
    if answers is not None:
        require(len(answers)==len(jobs) and digest(answers)==meter["response"],"Response mismatch")

def ordered_task(t):
    return {name:t[name] for name in ("rows","winners","regret")}

def decode_inputs(author,results,previous):
    require(sha((author/"author.py").read_bytes())=="1686180c8dfdbf950010c6da1db34155b96694e76612a368fb8bcbe75c595b05","Generator")
    require(sha((author/"seed-lock.json").read_bytes())=="9938450e69f9eb2a14412be0eb9df2cf40c321c356b2425b0657ba93e05a65e2","Seed manifest")
    require(sha((author/"validate.py").read_bytes())=="c2cb25d53c9a23796905f58bbb634e1ec6e80255712da13db2d12795f12a9ae8","Validator")
    sys.path.insert(0,str(author.resolve()))
    import validate
    import author as provider
    start=read(results/"start.json")
    seal=read(results/"seal.json")
    g=start["generation"]
    require(1<=g<=6 and type(g) is int and start["author"]==sha((author/"author.py").read_bytes())
            and g==seal["generation"] and type(seal["eligible"]) is bool,"Generation/start")
    require(all(same(seal[name],value) for name,value in start["initial"].items()),"Start changed")
    if g==1:
        require(previous is None and seal["parent"]==seal["ancestor"] and seal["parent_memory"]==[0,0]
                and seal["streak"]==seal["parent_fee"]==seal["prior_units"]==0 and seal["previous"] is None,"Initial parent")
    else:
        require(previous is not None,"No predecessor")
        old=read(previous/"seal.json")
        verdict=read(previous/"decision.json")
        require(set(verdict)=={"generation","streak","seal","custody","review"}
                and all(type(verdict[x]) is bool for x in ("custody","review"))
                and verdict["generation"]==old["generation"]==g-1 and verdict["seal"]==key(old)
                and verdict["streak"]==seal["streak"] and seal["previous"]==key(verdict)
                and seal["prior_units"]==old["cumulative"],"Previous decision")
        yes=verdict["custody"] and verdict["review"]
        require(verdict["streak"]==(old["streak"]+1 if yes else 0) and verdict["streak"]<3,"Stop rule")
        which="child" if yes else "parent"
        require(all(same(seal["parent"+suffix],old[which+suffix]) for suffix in ("","_memory","_fee")),
                "Lineage or accumulated charge")
    dev=provider.development(g)
    checked=validate.validate("development",g,dev)
    require(same(dev,read(results/"development.json.gz")) and checked["sha256"]==seal["development"],"Development mismatch")
    require([(d["family"],d["group"]) for d in dev]==[(f,i) for f in ("D21","D28","D06") for i in range(2)],"Phase order")
    prop=seal["proposal"]
    charge=1536+sum(1+r["queries"] for r in prop["trials"])+22+len(prop["alternatives"])+1
    require(prop["units"]==charge and seal["cumulative"]==seal["prior_units"]+charge
            and seal["child_fee"]==math.ceil(seal["cumulative"]/384),"Uncharged development")
    require(seal["child_memory"]==[v+768 for v in seal["parent_memory"]],"Memory accounting")
    if not seal["eligible"]:
        require((results/"hold.json").is_file() and not (results/"held.json").exists()
                and not (results/"records.json.gz").exists(),"Unqualified proposal materialized")
        return seal,dev,None
    tasks=provider.held(g)
    check=validate.validate("held",g,tasks)
    registration=read(results/"held.json")
    require(registration==dict(sha256=check["sha256"],count=384,seal=sha((results/"seal.json").read_bytes())),
            "Held registration")
    return seal,dev,tasks

def edit_rule(parent,edit):
    require(set(edit)=={"before","insert","remove","priority"} and edit["before"]==digest(parent)
            and edit["priority"] in ("mass","first"),"Protected parameters")
    for k in ("insert","remove"):
        require(type(edit[k]) is list and all(type(v) is int and 0<=v<12 for v in edit[k])
                and edit[k]==sorted(set(edit[k])),"Invalid coordinate")
    old=set(parent["features"])
    add,drop=set(edit["insert"]),set(edit["remove"])
    require((not add or not drop) and 1<=len(add|drop)<=4 and drop<=old and not (add&old),"Invalid change")
    new=(old-drop)|add
    require(bool(new),"Empty rule")
    return dict(parent,features=sorted(new),priority=edit["priority"])

def check_dev(source,seal,dev,meters):
    parent=seal["parent"]
    require(same(seal["ancestor"],dict(version=1,features=list(range(12)),priority="first",effects=["local-cache"])),"Ancestor")
    prop=seal["proposal"]
    t=[ordered_task(x) for x in dev]
    entries=prop["trials"]
    alternatives=prop["alternatives"]
    best=max(alternatives,key=lambda x:x["rank"],default=None)
    expected=best["edit"] if best and best["rank"][0]==1 else None
    require(same(expected,prop["edit"]) and len(alternatives)<=24 and prop["bound"]==24,"Selection")
    require(all(f["queries"]==len(f["answers"])==len(f["probes"])<=42 for f in entries),"Fork budget")
    require(all(a["child"]==digest(edit_rule(parent,a["edit"])) for a in alternatives),"Alternative")
    packet=dict(rule=parent,tasks=t[:2])
    require(digest(packet)==prop["origin"],"Proposal provenance")
    response={k:v for k,v in prop.items() if k not in ("checks","units","reversal")}
    response["trials"]=[r for r in entries if r["phase"]=="proposal"]
    verify_frame(next(meters),source,"develop",[packet],[response])
    if expected is not None:
        child=edit_rule(parent,expected)
        require(same(child,seal["child"]) and same(edit_rule(child,prop["reversal"]),parent),"Broken inverse")
        for i,phase in [(2,"validation"),(4,"audit")]:
            packet=dict(rule=parent,edit=expected,phase=phase,tasks=t[i:i+2])
            trials=[r for r in entries if r["phase"]==phase]
            require(len(trials)==10,"Missing validation forks")
            response=dict(passed=prop["checks"][phase],trials=trials,reversal=prop["reversal"])
            verify_frame(next(meters),source,"challenge",[packet],[response])
    require(seal["eligible"]==bool(expected and all(prop["checks"].values())),"Improper admission")

def plans_for(seal):
    p,c=seal["parent"],seal["child"]
    return [[g,m] for g,m in ((seal["ancestor"],"normal"),(p,"normal"),(c,"normal"),(p,"neutral"),
                              (p,"expanded"),(p,"normal"),(c,"normal"),(dict(c,priority=p["priority"]),"normal"))]

def scheduling(task,learners):
    # Neutral relabeling preserves equality. Reuse the same exact equivalence classes.
    raw=task["rows"]
    cache={}
    plans=[]
    for learner,mode in learners:
        key=tuple(learner["features"]),mode=="expanded" or learner["priority"]=="mass"
        if key not in cache:
            groups={}
            for i,row in enumerate(raw):
                code=bytes(row[j] for j in key[0])
                groups.setdefault(code,[]).append(i)
            bins=list(groups.values())
            if key[1]:
                bins.sort(key=len,reverse=True)
            owner=[0]*len(raw)
            for j,items in enumerate(bins):
                for i in items:
                    owner[i]=j
            cache[key]=dict(order=[g[0] for g in bins],owner=owner)
        plans.append(cache[key])
    return plans

def check_curves(t,plans,rec,seal):
    require((rec["family"],rec["group"])==(t["family"],t["group"]),"Lineage reordered")
    F,G=seal["parent_fee"],seal["child_fee"]
    require(seal["parent_memory"][0]==seal["parent_memory"][1] and
            seal["child_memory"][0]==seal["child_memory"][1],"Changed default action")
    # Every supplied prior here is balanced. Each arm therefore defaults to zero.
    spec=dict(ancestor=(0,0),parent=(1,F),parent_reset=(1,F),parent_off=(1,F),
              child=(2,G),child_reset=(2,G),child_off=(2,G),neutral=(3,G),expanded=(4,G),
              removed=(5,G),restored=(6,G),parent_plus=(1,G),child_minus=(2,G),partition=(7,G))
    require(set(spec)==set(rec["arms"]),"Incomplete arm set")
    initial=sum(x for i,x in zip(t["winners"],t["regret"],strict=True) if i)
    y=t["winners"]
    memo={}
    for name,(j,fee) in spec.items():
        enabled=not name.endswith("_off")
        plan=plans[j]
        token=id(plan),fee,enabled
        if token not in memo:
            n=len(plan["order"])
            changes=[0]*129
            if enabled:
                for i,k in enumerate(plan["owner"]):
                    # The first usable checkpoint includes setup and the cost of probe k+1.
                    checkpoint=(fee+k+5)//4
                    if checkpoint<=128 and y[plan["order"][k]]:
                        changes[checkpoint]+=t["regret"][i]*(1-2*y[i])
            curve=[initial]
            for step in changes[1:]:
                curve.append(curve[-1]+step)
            memo[token]=dict(schedule=digest(plan),curve=curve,queries=max(0,min(n,511-fee)))
        require(same(rec["arms"][name],memo[token]),"Curve, budget or schedule mismatch")

def check_panel(source,seal,tasks,meters,records):
    require(len(tasks)==len(records)==384,"Missing evaluation")
    learners=plans_for(seal)
    for start in range(0,384,32):
        group=tasks[start:start+32]
        packet=[dict(observations=b"".join(map(bytes,t["rows"])).hex(),learners=learners) for t in group]
        plans=[scheduling(t,learners) for t in group]
        verify_frame(next(meters),source,"panel",packet,plans)
        for t,seq,rec in zip(group,plans,records[start:start+32],strict=True):
            check_curves(t,seq,rec,seal)

def target(curve):
    return next((4*k for k in range(1,129) if 10*max(curve[k-1],curve[k])<=9*curve[0]),None)

def direction(values,margin):
    v=sorted(values)
    require(len(v)==128,"Wrong denominator")
    n=sum(d>margin for d in v)
    p=sum(math.comb(128,k) for k in range(n,129))/2**128
    return dict(n=128,wins=n,interval=[v[39],v[88]],tail=p,margin=margin,passed=p<=.05/2048 and v[39]>margin)

def statistics(records):
    by_family={}
    for f in ("D14","D22","D23"):
        group=[r["arms"] for r in records if r["family"]==f]
        end={name:[r[name]["curve"][-1] for r in group] for name in group[0]}
        times={name:[target(r[name]["curve"]) for r in group] for name in group[0]}
        wins={}
        def gap(ref,new):
            return [(x-y)/3072 for x,y in zip(end[ref],end[new],strict=True)]
        for old,new in [("parent","child"),("ancestor","child"),("neutral","child"),("expanded","child"),
                        ("removed","child"),("parent_reset","child_reset"),("parent","child_minus"),("parent_plus","child")]:
            label=old+"-"+new
            wins[label+"-loss"]=direction(gap(old,new),.25)
            pairs=list(zip(times[old],times[new],strict=True))
            require(all(a!=0 and b!=0 for a,b in pairs),"Invalid zero target credit")
            wins[label+"-cost"]=direction([1-b/(a or 512) if b else -513 for a,b in pairs],.1)
            wins[label+"-strict"]=direction([1-b/a if a and b else -513 for a,b in pairs],.1)
            wins[label+"-attained"]=direction([int(bool(b))-int(bool(a)) for a,b in pairs],-.05)
        wins["incremental"]=direction([a-b for a,b in zip(gap("child_off","child"),gap("parent_off","parent"))],.25)
        wins["removal"]=direction(gap("removed","parent"),-.25)
        for lhs,rhs in (("restored","child"),("parent_plus","neutral"),("child_minus","child")):
            for x,y in ((lhs,rhs),(rhs,lhs)):
                wins[x+"-"+y+"-equivalent"]=direction(gap(x,y),-.125)
        rates={name:sum(t is not None for t in many) for name,many in times.items()
               if name not in ("parent_off","child_off","partition")}
        by_family[f]=dict(directions=len(wins),min_wins=min(v["wins"] for v in wins.values()),
             attained=rates,terminal={a:sum(v)/(128*3072) for a,v in end.items()},
             failed={n:x for n,x in wins.items() if not x["passed"]},
             passed=min(rates.values())>=116 and all(v["passed"] for v in wins.values()))
    return by_family

def audit(author,results,workspace,prior):
    require(sha((workspace/"verification"/"p7"/"trial.py").read_bytes())=="3882437fe0308c89eb0048e664e99ce29ac89b5e59ab7f6a302c80b3cbbc9ed7","Runner version")
    code=frozen(workspace)
    seal,dev,tasks=decode_inputs(author,results,prior)
    ledger=read(results/"meters.json")
    meters=iter(ledger)
    check_dev(code,seal,dev,meters)
    report=dict(generation=seal["generation"],eligible=seal["eligible"],development=seal["development"],
                workers=len(ledger),cpu_us=sum(m["cpu_us"] for m in ledger),peak_kib=max(m["rss_kib"] for m in ledger),
                charge=seal["child_fee"],submission_sha256=sha((results/"seal.json").read_bytes()))
    if tasks is None:
        report["passed"]=False
    else:
        records=read(results/"records.json.gz")
        check_panel(code,seal,tasks,meters,records)
        report["native"]=statistics(records)
        report["passed"]=all(x["passed"] for x in report["native"].values())
        report["held"]=read(results/"held.json")["sha256"]
    require(next(meters,None) is None,"Extra worker invocation")
    return report

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("author","results","workspace","prior","save"):
        parser.add_argument("--"+name,type=Path,required=name not in ("prior","save"))
    a=parser.parse_args()
    report=audit(a.author,a.results,a.workspace,a.prior)
    if a.save:
        with a.save.open("xb") as handle:
            handle.write(packed(report)+b"\n")
    print("PASS" if report["passed"] else "HOLD","generation",report["generation"],"workers",report["workers"])
    for name,v in report.get("native",{}).items():
        print(name,v["passed"],v["min_wins"],min(v["attained"].values()),list(v["failed"]))
