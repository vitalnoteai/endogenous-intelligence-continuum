"""Rebuild decisions, challenge every repair with the retired laws and round-trip the dependency ledger."""
from pathlib import Path
import sys
from contextlib import closing
from tempfile import TemporaryDirectory
from collections import Counter
import subprocess
import zipfile

HERE=Path(__file__).resolve().parent
if __name__=="__main__" and len(sys.argv)==1:
    # Use the actual pre-correction worker for its wire receipts and the amended one
    # separately for the stricter prediction checks.
    with TemporaryDirectory() as tmp:
        target=Path(tmp)/"original.zip"
        subprocess.run(["git","-C",str(HERE.parents[2]),"archive","--format=zip","-o",str(target),
                        "691da0b98341ff54bc0d0973b6ab82fcf8803575","07_Workspace/bridge",
                        "07_Workspace/verification","07_Workspace/pilot_contract.py"],check=True)
        with zipfile.ZipFile(target) as z:
            z.extractall(tmp)
        subprocess.run([sys.executable,"-IB",__file__,str(Path(tmp)/"07_Workspace/verification/p6")],check=True)
    subprocess.run([sys.executable,"-IB",str(HERE/"pairs.py"),"--replay"],check=True)
    raise SystemExit
sys.path.insert(0,sys.argv[1] if __name__=="__main__" else str(HERE))
from trial import (read,digest,sha,require,ARMS,FILES,source_material,select,proposal_jobs,evaluation_jobs,
                   natural_fit,natural_apply,investigate_failure,check_repair,reassess,deploy)
from verification.controlled import kernel,encode
from bridge.continuum.repair_log import Repairs
from assess import assess


def exercise(db,s,p,check):
    obs=db.receive(db.version(),s["id"],p["evidence"])
    prior=db.commit(db.version(),"method",p["method"],[obs])[0]
    child=db.commit(db.version(),"decision",check["baseline"],[prior])[0]
    proof=dict(proposal=digest(p),before=prior,after=check["repaired"][0],siblings=2,
               reversed=check["reversed"]==check["baseline"],untouched=check["baseline"][3]==check["repaired"][3],
               independent=True)
    patch,invalid=db.install(db.version(),prior,p,proof)
    require(set(invalid)=={prior,child},"Lost dependency.")
    replayed=db.commit(db.version(),"replay",dict(valid=True,supersedes=child,result=check["repaired"]),[patch])[0]
    closure=db.close_obligations(db.version(),patch,{child:replayed})
    next_id,stale=db.rollback(db.version(),patch)
    require(set(stale)=={closure,replayed,patch} and db.get(next_id)["body"]==p["method"],"Incomplete rollback.")


def replay():
    d=HERE/"results"
    a=HERE/"author"
    for name,value in read(a/"manifest.json").items():
        require(sha((a/name).read_bytes())==value,"Changed "+name)
    ledger=read(d/"ledger.json")
    code=kernel(FILES)
    meters=iter(ledger["workers"])
    def run(func,packets):
        m=next(meters)
        require(m["wire"]==sha(encode(dict(code=code,entry=func.__name__,jobs=packets))) and
                m["network"]==["lo"] and m["uid"]==65534,"Unregistered measurement.")
        result=list(map(func,packets))
        require(digest(result)==m["response"],"Changed result.")
        return result

    sys.path.insert(0,str(a/"mechanical"))
    import interventions as judge
    initial,history=source_material()
    cases=read(a/"mechanical/mech.json")
    keys=read(a/"mechanical/mech-key.json")
    proposals=run(investigate_failure,proposal_jobs(cases,initial))
    actual=run(check_repair,evaluation_jobs(cases,initial,proposals))
    require(proposals==read(d/"proposals.json.gz") and
            [dict(id=s["id"],**t) for s,t in zip(cases,actual)]==read(d/"mechanical-decisions.json"),"Wrong receipt.")
    counts=Counter()
    with TemporaryDirectory() as tmp,closing(Repairs(Path(tmp)/"receipts.db")) as db:
        for case,key,p,decision in zip(cases,keys,proposals,actual,strict=True):
            counts[key["kind"]]+=1
            if key["kind"]=="ambiguous":
                require(p["status"]=="contain" and not p["edits"] and decision["repaired"]==[None]*4,"Failed hold.")
                continue
            edits=set(p["edits"])
            require(edits==set(key["faults"]) and p["findings"]==judge.findings(case["samples"][0],case["slot"]),
                    "Incorrect attribution.")
            for arm in ("baseline","sham","retry","reversed","repaired"):
                post=judge.replay(case,key,edits if arm=="repaired" else ())
                require([r["execution"] for r in post]==decision[arm],"Intervention mismatch.")
            require(decision["repaired"]==key["truth"],"Residual error.")
            for edit in edits:
                reduced=judge.replay(case,key,edits-{edit})
                require([v["execution"] for v in reduced]!=key["truth"],"Unnecessary change.")
            if edits:
                exercise(db,case,p,decision)
    require(counts==dict(single=100,clean=100,pair=20,ambiguous=20),"Incomplete assessment.")
    print(counts,flush=True)
    batch=read(a/"natural/input.json")
    submitted=read(d/"decisions.json")
    for arm in ARMS:
        proposals=run(reassess,natural_fit(batch,initial,select(arm,initial,history)))
        require(proposals==read(d/(arm+"-proposals.json.gz")),"Missing repair trace.")
        answers=run(deploy,natural_apply(batch,proposals))
        require(answers==[v["arms"][arm] for v in submitted],"Changed decisions.")
    require(next(meters,None) is None,"Unaccounted worker.")
    report=assess(batch,read(a/"natural/key.json"),submitted)
    require(report==read(HERE/"assessment.json") and report["passed"],"Failed natural assessment.")
    print(report["mistakes"])


if __name__=="__main__":
    replay()
