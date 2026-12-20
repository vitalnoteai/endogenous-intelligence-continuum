"""P6 custody audit. Read retired records only. No calls to the candidate, workers or network."""
import argparse, gzip, hashlib, itertools, json, math, sys
from collections import Counter
from pathlib import Path

HOME=Path(__file__).resolve().parent.parent
A=HOME/"author"
M=A
R=HOME/"results"
sys.path.insert(0,str(M))
from interventions import replay, findings, STAGES, check
from graphs import reference, BODIES

def raw(p):
    b=p.read_bytes()
    return gzip.decompress(b) if p.suffix==".gz" else b

def read(p):
    return json.loads(raw(p))

def packed(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def digest(v):
    return sha(packed(v))

def same(a,b):
    return packed(a)==packed(b)

def identical(a,b,message):
    check(same(a,b),message)

def outcomes(t):
    return [s["execution"] for s in t]


def check_wires(work):
    """Use AST text only. Never run the submitted candidate or the trial a second time."""
    import ast, zlib
    codepath=work/"bridge"/"continuum"
    entry=work/"verification"/"p6"/"pairs.py"
    check(sha(entry.read_bytes())=="7232b6ed45f11ca37e8eea7c575d14202a13f04bb866c6c857ed062e930f84cb",
          "Supply a git archive of the original c383174 commit")
    fragments=["import json,hashlib,sys,resource,os","from functools import lru_cache",
               "from math import isfinite","from pathlib import Path"]
    modules=[(work/"bridge"/"kit"/"engine.py",{"digest","need","js"}),
             (codepath/"language"/"induction.py",{"LABELS","encode"}),
             (codepath/"investigation.py",{"design","investigate"})]
    modules.extend((codepath/(name+".py"),None) for name in
          ("representations","gaps","procedures","construction","mapping","diagnosis","recovery"))
    for filename,names in modules:
        for node in ast.parse(filename.read_text(encoding="utf8")).body:
            if isinstance(node,ast.ImportFrom) and node.level:
                continue
            k=node.targets[0].id if isinstance(node,ast.Assign) else getattr(node,"name",None)
            if names is None or k in names:
                fragments.append(ast.unparse(node))
    code="\n".join(fragments)
    trials=iter(read(R/"meters.json"))
    def verify_frame(stage,jobs,answers):
        worker=next(trials)
        check(worker["stage"]==stage and worker["kernel"]==sha(code.encode()),"Kernel or stage changed")
        frame=packed(dict(code=code,entry=stage,jobs=jobs))
        check(len(frame)==worker["sent"] and sha(frame)==worker["wire"],"Input frame mismatch")
        check(digest(answers)==worker["response"] and len(answers)==len(jobs),"Worker response mismatch")
    original=BODIES
    mech=read(M/"mech.json")
    proposals=read(R/"proposals.json")
    decs=read(R/"mechanical-decisions.json")
    jobs=[dict(incident=c["samples"][0],program=original[c["slot"]]) for c in mech]
    verify_frame("investigate_failure",jobs,proposals)
    jobs=[dict(program=original[c["slot"]],samples=c["samples"],proposal=p,seal=digest(p))
          for c,p in zip(mech,proposals,strict=True)]
    verify_frame("check_repair",jobs,[{k:v for k,v in d.items() if k!="id"} for d in decs])

    check(next(trials,None) is None,"Excess workers")
    return 2

def audit():
    check(sha(raw(A/"manifest.json"))=="3c324d5277cdccb98abb87ee50c321264aca681958004cf8b0c72d12402fea12","Author manifest")
    for p,h in read(A/"manifest.json").items():
        check(sha(raw(A/p))==h,"Changed supplemental input")
    for p,h in {
        "proposals.json":"940137594640211aaec1de3ed805755e9a0147bff49d8870b5552843d82e9d7e",
        "mechanical-decisions.json":"de9b5ae1702e22504ad3ada6c292dca457b930b027eea32ce5bfb00406125feb",
        "meters.json":"43b9d541da8a6a86d07afd172a0c7f844dd96020169d32e2214145610a14ba34"}.items():
        check(sha(raw(R/p))==h,"Changed retired record")
    meters=read(R/"meters.json")
    check([m["stage"] for m in meters]==["investigate_failure","check_repair"],"Worker count")
    for m in meters:
        check(m["network"]==["lo"] and m["uid"]==65534 and m["cores"]=="100000 100000"
              and m["memory"]==384*1024*1024 and m["cpu_us"]<=120000000 and
              m["sent"]<=32000000 and m["received"]<=64000000,"Worker limits")
    parents=dict(evidence=(),memory=(),representation=("evidence","memory"),
                 search=("evidence","memory","representation"),execution=("search",))
    inputs=read(A/"mech.json")
    keys=read(A/"mech-key.json")
    decisions=read(R/"mechanical-decisions.json")
    proposals=read(R/"proposals.json")
    check(len({c["id"] for c in inputs})==len(inputs)==20,"Lineage count")
    summary=Counter()
    held_stages=Counter()
    for c,k,p,d in zip(inputs,keys,proposals,decisions,strict=True):
        check(c["id"]==k["id"]==d["id"] and k["kind"]=="pair" and len(k["faults"])==2,"Case binding")
        s=c["samples"][0]
        truth=[reference(g,BODIES[c["slot"]]) for g in k["clean_sources"]]
        identical(truth,k["truth"],"Ground truth mismatch")
        check(None not in truth and len(truth)==4,"Missing truth")
        check(p["evidence"]==digest(s) and p["method"]==digest(BODIES[c["slot"]]) and
              p["restore"]==digest(s["trace"]) and p["bound"]==5,"Proposal binding")
        check(p["status"]=="repair" and p["edits"]==k["faults"] and p["predicted"]==truth[0],"Proposal")
        identical(findings(s,c["slot"]),p["findings"],"Local diagnosis")
        for field in ("status","findings","predicted"):
            identical(d[field],p[field],"Submission changed")
        original=replay(c,k)
        identical(original,[sample["trace"] for sample in c["samples"]],"Observed trace")
        for name in ("baseline","retry","sham","reversed"):
            branch=replay(c,k,())
            identical(branch,original,"Intact branch mismatch")
            identical(outcomes(branch),d[name],"Incorrect control label")
        corrected=replay(c,k,p["edits"])
        identical(outcomes(corrected),truth,"Recovery")
        identical(truth,d["repaired"],"Recovery prediction")
        identical(corrected[3],original[3],"Changed independent control")
        summary["full_repairs"]+=1
        summary["untouched_controls"]+=1
        expected=[[],[k["faults"][0]],[k["faults"][1]],k["faults"]]
        identical([trial["edit"] for trial in p["attempts"]],expected,"Incomplete ablations")
        for row in p["attempts"]:
            edit=row["edit"]
            actual=replay(c,k,edit)
            identical(actual[3],original[3],"Control changed")
            if len(edit)<2:
                check(all(actual[i]["execution"]!=truth[i] for i in range(3)),"Defect not material")
            unresolved=[stage for stage in k["faults"] if stage not in edit]
            unknown=[stage for stage in unresolved if any(
                 not same(actual[0][j],original[0][j]) for j in parents[stage])]
            if unknown:
                check(row["prediction"] is None and row["held"]==unknown[0],"Invented point prediction")
                held_stages[unknown[0]]+=1
                summary["partial_held"]+=1
            else:
                check("held" not in row and same(row["prediction"],actual[0]["execution"]),"Wrong determinate forecast")
                if len(edit)==1:
                    summary["partial_determinate_exact"]+=1
            if len(edit)==1:
                summary["single_bypasses_failed"]+=1
    return dict(measures=summary,held_stages=held_stages,workers=len(meters))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--workspace",type=Path,help="Archived 07_Workspace at c383174")
    args=parser.parse_args()
    report=audit()
    if args.workspace:
        report["request_and_response_frames"]=check_wires(args.workspace)
    print(json.dumps(report,sort_keys=True,indent=2))
