"""Custody entry point. Freeze the child before requesting any held-out case."""
import argparse
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from verification.controlled import invoke, write, read, encode, require
from bridge.continuum.generations import ancestor, revise, validate, prior, readout, digest

FILES=["diagnosis","generations"]
COUNT=384
BUDGET=512
STEP=4


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def fingerprint(obj):
    return sha256(encode(obj)+b"\n").hexdigest()


def load_author(folder):
    spec=importlib.util.spec_from_file_location("p7_author",folder/"author.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def start(g,previous):
    require(type(g) is int and 1<=g<=6,"Sequence exhausted.")
    if g==1:
        require(previous is None,"Invalid initial state.")
        return dict(parent=ancestor(),parent_memory=[0,0],parent_fee=0,prior_units=0,streak=0,previous=None)
    require(previous is not None,"Missing previous decision.")
    seal=read(previous/"seal.json")
    decision=read(previous/"decision.json")
    require(type(decision) is dict and set(decision)=={"generation","seal","custody","review","streak"}
            and decision["seal"]==file_hash(previous/"seal.json")
            and type(decision["generation"]) is int and decision["generation"]==g-1==seal["generation"]
            and all(type(decision[k]) is bool for k in ("custody","review")),"Missing or stale verdict.")
    approved=decision["custody"] and decision["review"]
    n=seal["streak"]+1 if approved else 0
    require(type(decision["streak"]) is int and decision["streak"]==n and n<3,"Closed or inconsistent sequence.")
    name="child" if approved else "parent"
    if approved:
        require(seal["eligible"] and seal["child"]==revise(seal["parent"],seal["proposal"]["edit"]),
                "Unqualified change.")
    validate(seal[name])
    prior(seal[name+"_memory"])
    return dict(parent=seal[name],parent_memory=seal[name+"_memory"],parent_fee=seal[name+"_fee"],
                prior_units=seal["cumulative"],streak=n,previous=fingerprint(decision))


def stripped(task):
    return {k:task[k] for k in ("rows","winners","regret")}


def propose(g,initial,tasks,worker):
    require(len(tasks)==6 and [t["family"] for t in tasks]==["D21"]*2+["D28"]*2+["D06"]*2
            and len({digest(t["rows"]) for t in tasks})==6,"Invalid development split.")
    rows=[stripped(t) for t in tasks]
    parent=initial["parent"]
    result=worker("develop",dict(rule=parent,tasks=rows[:2]))
    edit=result["edit"]
    child=revise(parent,edit) if edit else parent
    results={}
    if edit:
        for i,stage in ((2,"validation"),(4,"audit")):
            check=worker("challenge",dict(rule=parent,edit=edit,phase=stage,tasks=rows[i:i+2]))
            result["trials"].extend(check["trials"])
            results[stage]=check["passed"]
            result["reversal"]=check["reversal"]
    result["checks"]=results
    result["units"]=6*256+sum(1+t["queries"] for t in result["trials"])+2*11+len(result["alternatives"])+1
    units=initial["prior_units"]+result["units"]
    memory=[v+sum(t["winners"].count(i) for t in rows) for i,v in enumerate(initial["parent_memory"])]
    prior(memory)
    return dict(initial,generation=g,ancestor=ancestor(),development=fingerprint(tasks),
                child=child,child_memory=memory,child_fee=(units+COUNT-1)//COUNT,cumulative=units,
                proposal=result,eligible=bool(edit and all(results.values())))


def alternatives(seal):
    proposal=seal["proposal"]
    parent,child=seal["parent"],seal["child"]
    removed=revise(child,proposal["reversal"])
    restored=revise(removed,proposal["edit"])
    require(removed==parent and restored==child,"Broken reversal.")
    return [[r,m] for r,m in ((ancestor(),"normal"),(parent,"normal"),(child,"normal"),
            (parent,"neutral"),(parent,"expanded"),(removed,"normal"),(restored,"normal"),
            (dict(child,priority=parent["priority"]),"normal"))]


def wire(task,learners):
    return dict(learners=learners,observations=b"".join(bytes(r) for r in task["rows"]).hex())


def trajectory(task,schedule,memory,fee,enabled):
    # A fixed interpreter charges a probe before exposing its value to the cache.
    order,owner=schedule["order"],schedule["owner"]
    y,w=task["winners"],task["regret"]
    n=len(order)
    require(1<=n<=len(y)==len(owner)==len(w)==3072 and len(set(order))==n
            and all(type(k) is int and 0<=k<n for k in owner) and
            all(type(i) is int and 0<=i<len(y) and owner[i]==k for k,i in enumerate(order)),
            "Unserviceable program.")
    indices=[[] for _ in order]
    for i,k in enumerate(owner):
        indices[k].append(i)
    default=prior(memory)
    loss=sum(weight for value,weight in zip(y,w) if value!=default)
    curve=[]
    queries=0
    # The frozen policy only emits references. The interpreter can access an
    # answer for a group precisely when its representative has been observed.
    for t in range(0,BUDGET+1,STEP):
        while queries<min(n,t-fee-1):
            chosen=y[order[queries]]
            if enabled and chosen!=default:
                for i in indices[queries]:
                    loss+=w[i] if chosen!=y[i] else -w[i]
            queries+=1
        curve.append(loss)
    seen=[y[i] for i in order[:queries]] if enabled else []
    require(curve[-1]==sum(cost for a,b,cost in zip(readout(schedule,seen,memory),y,w) if a!=b),
            "Terminal replay disagreement.")
    return dict(schedule=digest(schedule),curve=curve,queries=queries)


def score_case(task,seal,plans):
    require(len(plans)==8 and plans[1]==plans[3]==plans[5] and plans[2]==plans[6],
            "Neutral, removal or restoration failure.")
    p,c=seal["parent_memory"],seal["child_memory"]
    empty=[0,0]
    def arm(i,memory,fee=None,enabled=True):
        return trajectory(task,plans[i],memory,seal["child_fee"] if fee is None else fee,enabled)
    fee=seal["parent_fee"]
    arms=dict(ancestor=arm(0,empty,0),parent=arm(1,p,fee),parent_off=arm(1,p,fee,False),
              parent_reset=arm(1,empty,fee),child=arm(2,c),child_off=arm(2,c,enabled=False),
              child_reset=arm(2,empty),neutral=arm(3,p),expanded=arm(4,p),removed=arm(5,p),
              restored=arm(6,c),parent_plus=arm(1,c),child_minus=arm(2,p),partition=arm(7,c))
    return dict(family=task["family"],group=task["group"],arms=arms)


def run(author,g,previous,out):
    initial=start(g,previous)
    out.mkdir(exist_ok=False)
    ledger=[]
    write(out/"start.json",dict(generation=g,author=file_hash(Path(author.__file__)),initial=initial))
    def worker(entry,packet):
        return invoke(FILES,entry,[packet],ledger)[0]
    try:
        dev=author.development(g)
        write(out/"development.json.gz",dev)
        seal=propose(g,initial,dev,worker)
        key=write(out/"seal.json",seal)
        print("Sealed",key,"eligible",seal["eligible"],flush=True)
        if not seal["eligible"]:
            write(out/"hold.json",dict(reason="No independently validated change."))
            return
        learners=alternatives(seal)
        tasks=author.held(g)
        require(len(tasks)==COUNT and {(t["family"],t["group"]) for t in tasks}==
                {(f,i) for f in ("D22","D23","D14") for i in range(128)},"Missing lineage.")
        write(out/"held.json",dict(sha256=fingerprint(tasks),count=len(tasks),seal=key))
        records=[]
        for j in range(0,len(tasks),32):
            batch=tasks[j:j+32]
            outputs=invoke(FILES,"panel",[wire(t,learners) for t in batch],ledger)
            records.extend(score_case(t,seal,plans) for t,plans in zip(batch,outputs,strict=True))
        require(file_hash(out/"seal.json")==key,"Child changed during trial.")
        write(out/"records.json.gz",records)
        print("Recorded",len(records),"groups. Awaiting two reviews.",flush=True)
    except Exception as error:
        write(out/"hold.json",dict(reason=type(error).__name__))
        raise
    finally:
        write(out/"meters.json",ledger)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--generation",type=int,required=True)
    parser.add_argument("--prior",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    run(load_author(args.source.resolve()),args.generation,args.prior,args.out)
