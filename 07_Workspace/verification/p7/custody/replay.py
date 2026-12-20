"""Offline review of retired P7 evidence against frozen code. The trial is never called."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from audit import audit, read, sha, same, require
FROZEN="9e545aff820a5fb1c5e4d57e56b0a8a156f896de"

def filehash(p):
    return sha(p.read_bytes())

def inspect_planning():
    for source,roles in ((ROOT/"author",[("pilot",0)]),
                         (ROOT/"planning"/"first",[("development",g) for g in (1,2,3)]),
                         (ROOT/"planning"/"second",[("pilot",0)]+[("development",g) for g in (1,2,3)])):
        for role,g in roles:
            result=subprocess.check_output([sys.executable,"-IB",str(source/"validate.py"),role,str(g)])
            print("Planning",source.name,role,g,json.loads(result)["sha256"])

def check(workspace):
    manifest=read(HERE/"manifest.json")
    for f,h in manifest.items():
        require(filehash(ROOT/f)==h,"Changed packet file "+f)
    lock=read(ROOT/"author"/"seed-lock.json")
    require(filehash(ROOT/"planning"/"seed-lock.json")==filehash(ROOT/"author"/"seed-lock.json"),
            "Registered seed manifest changed")
    for p in (ROOT/"author"/"seeds").glob("*.hex"):
        require(filehash(p)==lock[p.name],"Uncommitted seed")
    n=len([d for d in HERE.iterdir() if d.is_dir() and d.name.isdigit()])
    require(1<=n<=6,"Wrong length")
    prior=None
    streak=0
    for g in range(1,n+1):
        require(streak<3,"Unnecessary look")
        where=HERE/str(g)
        output=ROOT/"results"/str(g)
        first,last=[read(where/name) for name in ("STARTED.json","RETIRED.json")]
        require(first["commit"]==FROZEN and first["generation"]==last["generation"]==g,"Wrong frozen submission")
        require(last["exit"]==0 and last["prior_unchanged"] and first["utc"]<last["utc"],"Custody boundary")
        if prior:
            for name,h in first["prior_digest"].items():
                require(filehash(prior/name)==h,"Changed predecessor")
        for name,h in last["results"].items():
            require(filehash(output/name)==h,"Altered submission")
        if g==2:
            erratum=read(where/"RECONCILIATION.json")
            require(not last["source_unchanged"] and first["source"]==first["prior_digest"]
                    and erratum["original_wrapper"]==filehash(HERE/"custodian.py")
                    and erratum["started"]==filehash(where/"STARTED.json")
                    and erratum["retired"]==filehash(where/"RETIRED.json")
                    and erratum["author_matches_commitment"],"Unreconciled receipt")
            source=erratum["committed_source"]
        else:
            require(last["source_unchanged"],"Author changed")
            source=first["source"]
        for name,h in source.items():
            if name.startswith("seeds/"):
                require(h==lock[Path(name).name],"Source seed changed")
            else:
                require(filehash(ROOT/"author"/name)==h,"Source file changed")
        report=audit(ROOT/"author",output,workspace,prior)
        require(same(report,read(where/"AUDIT.json")),"Different independent audit")
        votes=read(where/"VOTES.json")
        final=read(where/"ADJUDICATED.json")
        decision=read(output/"decision.json")
        require(votes["custody"]==report["passed"]==decision["custody"] and votes["review"]==decision["review"]
                and votes["seal"]==decision["seal"]==filehash(output/"seal.json")
                and votes["custody_report"]==filehash(where/"AUDIT.json")
                and same(decision,final["decision"]) and filehash(output/"decision.json")==final["sha256"],
                "Unsigned continuation")
        if (ROOT/"review").is_dir():
            require(any(filehash(p)==votes["review_report"] for p in (ROOT/"review").rglob("*.json")),
                    "Grading report unavailable")
        streak=streak+1 if decision["custody"] and decision["review"] else 0
        require(decision["streak"]==streak,"Sequence error")
        print("Submission",g,"custody",decision["custody"],"review",decision["review"],"streak",streak)
        prior=output
    require(n==6 or streak==3,"Incomplete confirmation")
    print("Closed",n,"attempts,",streak,"consecutive approvals")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--workspace",type=Path,required=True,help="07_Workspace from Git archive at 9e545aff")
    ap.add_argument("--planning",action="store_true")
    args=ap.parse_args()
    if args.planning:
        inspect_planning()
    check(args.workspace)
