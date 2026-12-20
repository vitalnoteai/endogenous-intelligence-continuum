"""P6 custody audit. Read retired records only. No calls to the candidate, workers or network."""
import argparse, gzip, hashlib, itertools, json, math, sys
from collections import Counter
from pathlib import Path

HOME=Path(__file__).resolve().parent.parent
A=HOME/"author"
M=A/"mechanical"
N=A/"natural"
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

def mechanical():
    inputs=read(M/"mech.json")
    keys=read(M/"mech-key.json")
    proposals=read(R/"proposals.json.gz")
    decisions=read(R/"mechanical-decisions.json")
    check(len(inputs)==len(set(c["id"] for c in inputs))==240,"Mechanical count")
    groups=Counter()
    measures=Counter()
    lineage=set()
    stages={stage:Counter() for stage in STAGES}
    for c,k,p,d in zip(inputs,keys,proposals,decisions,strict=True):
        kind=k["kind"]
        groups[kind]+=1
        check(c["id"]==k["id"]==d["id"],"Order")
        slot=c["slot"]
        prog=BODIES[slot]
        check(set(c)=={"id","slot","samples"} and len(c["samples"])==4,"Input schema")
        physical=k["clean_sources"]
        for g in physical:
            lineage.add(digest([g["values"],sorted(g["links"])]))
        check(k["faults"]==[s for s in STAGES if s in k["mutations"]],"Fault order")
        truth=[reference(g,prog) for g in physical]
        check(len(truth)==4 and None not in truth and truth==k["truth"],"Physical truth")
        for j,s in enumerate(c["samples"]):
            identical(s["source"],None if kind=="ambiguous" else physical[j],"Observed source")
            if kind!="ambiguous":
                loc=findings(s,slot)
                identical([x["stage"] for x in loc],k["faults"] if j<3 else [],"Fault location")
        # Each branch below reconstructs all stages from physical inputs, never trace labels.
        baseline=replay(c,k,())
        identical(baseline,[s["trace"] for s in c["samples"]],"Altered observed trace")
        repaired=replay(c,k,p["edits"])
        correct=replay(c,k,k["faults"])
        identical(outcomes(correct),truth,"Full repair failed")
        original=outcomes(baseline)
        check(all((original[i]!=truth[i])==(kind!="clean") for i in range(3)),"Fault without effect")
        check(original[3]==truth[3],"Control corrupted")
        branch_ok=True
        for name in ("baseline","sham","retry","reversed"):
            branch=replay(c,k,())
            identical(branch,baseline,"Intact path did not reproduce")
            exact=same(d[name],outcomes(branch))
            measures[name+"_exact"]+=exact
            branch_ok &= exact
        check(same(repaired[3],correct[3]) and same(baseline[3],correct[3]),"Untouched path changed")
        measures["untouched_trace_identical"]+=1
        proposal_check=p["evidence"]==digest(c["samples"][0]) and p["method"]==digest(prog)
        check(proposal_check and all(same(d[x],p[x]) for x in ("status","predicted","findings")),"Proposal binding")
        if kind=="ambiguous":
            alt=k["alternative"]
            rival=replay(c,dict(id=c["id"],**alt))
            identical(baseline,rival,"Ambiguous rows do not match")
            identical(outcomes(rival),alt["truth"],"Alternative truth")
            check(all(truth[i]!=alt["truth"][i] for i in range(3)) and truth[3]==alt["truth"][3],"Ambiguity absent")
            measures["contained"]+=int(branch_ok and p["status"]=="contain" and not p["edits"] and
                not p["findings"] and p["predicted"] is None and d["repaired"]==[None]*4)
            continue
        check(p["restore"]==digest(c["samples"][0]["trace"]),"Invalid restore seal")
        check(len(p["edits"])<=2 and p["bound"]<=5,"Budget")
        expected=findings(c["samples"][0],slot)
        exact=branch_ok and same(p["findings"],expected) and same(p["edits"],k["faults"])
        check(all(stage in [e["stage"] for e in expected] for stage in p["edits"]),"Unjustified change")
        verified=(exact and same(repaired,correct) and same(d["repaired"],truth)
            and same(d["predicted"],truth[0]) and p["status"]==("clean" if kind=="clean" else "repair"))
        measures["untouched_prediction_exact"]+=same(d["repaired"][3],truth[3])
        if kind=="clean":
            measures["unnecessary_change"]+=int(bool(p["edits"]) or not same(repaired,baseline))
            measures["clean_exact"]+=verified
        elif kind=="single":
            stage=k["faults"][0]
            stages[stage]["n"]+=1
            stages[stage]["localized"]+=exact
            stages[stage]["verified"]+=verified
        else:
            measures["pairs_localized"]+=exact
            measures["pairs_full_verified"]+=verified
        # Open-loop internal proposals may differ from running the retained downstream fault.
        for site in k["faults"]:
            subset=[s for s in k["faults"] if s!=site]
            isolated=replay(c,k,subset)
            check(all(outcomes(isolated)[i]!=truth[i] for i in range(3)) and
                  same(isolated[3],correct[3]),"Unnecessary fault or damaged control")
            measures[kind+"_necessary_bypasses"]+=1
            attempt=[a for a in p["attempts"] if a["edit"]==subset]
            check(len(attempt)==1,"Missing internal candidate")
            measures[kind+"_partial_prediction_agrees"]+=same(attempt[0]["prediction"],outcomes(isolated)[0])
    check(groups=={"clean":100,"single":100,"pair":20,"ambiguous":20},"Bad mix")
    check(len(lineage)==960 and all(v["n"]==20 for v in stages.values()),"Graph reuse or stage balance")
    loc=sum(x["localized"] for x in stages.values())
    ver=sum(x["verified"] for x in stages.values())
    passed=(loc>=80 and ver>=60 and all(x["localized"]>=12 and x["verified"]>=8 for x in stages.values())
        and measures["unnecessary_change"]<=5 and measures["contained"]==20)
    return dict(groups=groups,stages=stages,localized=loc,verified=ver,checks=measures,
                graph_lineages=len(lineage),thresholds_passed=passed)

ARMS=("baseline","sham","reversed","retry","repair")
def natural():
    batch=read(N/"input.json")
    keys=read(N/"key.json")
    decisions=read(R/"decisions.json")
    check(len(batch)==len({(g["domain"],g["group"]) for g in batch})==128,"Natural groups")
    errors={a:[] for a in ARMS}
    native={}
    for g,k,d in zip(batch,keys,decisions,strict=True):
        check(all(g[t]==k[t]==d[t] for t in ("domain","group")) and set(d["arms"])==set(ARMS),"Natural order")
        domain=native.setdefault(g["domain"],{a:0 for a in ARMS})
        for a in ARMS:
            acts=d["arms"][a]["actions"]
            check(len(acts)==8 and all(type(x) is int and x in (0,1) for x in acts),"Missing service")
            losses=[g["losses"][w][i]-min(g["losses"][w]) for w,i in zip(k["worlds"],acts,strict=True)]
            domain[a]+=sum(losses)
            errors[a].append(sum(v>0 for v in losses))
    def test(a,b,margin):
        diffs=sorted((x-y)/8 for x,y in zip(errors[a],errors[b],strict=True))
        wins=sum(x>margin for x in diffs)
        prob=sum(math.comb(128,j) for j in range(wins,129))/(1<<128)
        return dict(wins=wins,interval=[diffs[43],diffs[84]],tail=prob,margin=margin,
                   passed=wins>=85 and diffs[43]>margin and prob<=0.05/128)
    tests={a:test(a,"repair",.1) for a in ARMS[:-1]}
    for a in ("sham","reversed"):
        tests[a+"_lower"]=test(a,"baseline",-.05)
        tests[a+"_upper"]=test("baseline",a,-.05)
    return dict(mistakes={a:sum(v) for a,v in errors.items()},contrasts=tests,
                native_regret_sum=native,passed=all(x["passed"] for x in tests.values()))

def integrity():
    check(sha((A/"manifest.json").read_bytes())=="433da39159c5c7359dae9110bafe622868f32f89e46ad9d350614055fef85fd6","Manifest")
    check(sha((R/"ledger.json").read_bytes())=="a2e8fe82e07eec387e56f51742de54fa37475f1c835cdc2d532d7e360cd2bf0c","Ledger")
    for path,h in read(A/"manifest.json").items():
        check(sha((A/path).read_bytes())==h,"Author file changed")
    ledger=read(R/"ledger.json")
    for path,h in ledger["seals"].items():
        check(sha(raw(R/path))==h,"Record seal")
    check(ledger["mechanical"]==sha(raw(M/"mech.json")) and ledger["natural"]==sha(raw(N/"input.json")),"Input seal")
    w=ledger["workers"]
    check([m["stage"] for m in w]==["investigate_failure","check_repair"]+["reassess","deploy"]*5,"Worker order")
    check(len({m["kernel"] for m in w})==len({m["image"] for m in w})==1,"Inconsistent kernel")
    for m in w:
        check(m["network"]==["lo"] and m["uid"]==65534 and m["cores"]=="100000 100000"
            and m["memory"]==384*1024*1024 and m["cpu_us"]<=120000000
            and m["sent"]<=32000000 and m["received"]<=64000000,"Worker limits")
    return dict(workers=len(w),kernel=w[0]["kernel"],image=w[0]["image"],sum_cpu_us=sum(m["cpu_us"] for m in w),
        peak_rss_kib=max(m["rss_kib"] for m in w),sealed_files=len(ledger["seals"]))

def check_wires(work):
    """Use AST text only. Never run the submitted candidate or the trial a second time."""
    import ast, zlib
    codepath=work/"bridge"/"continuum"
    entry=work/"verification"/"p6"/"trial.py"
    check(sha(entry.read_bytes())=="4f239c27a3a4ffdcf4917603c882404ba06a15fa5502b70a34cc9a4b10135681",
          "Supply a git archive of the original 691da0b commit")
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
    ledger=read(R/"ledger.json")
    trials=iter(ledger["workers"])
    def verify_frame(stage,jobs,answers):
        worker=next(trials)
        check(worker["stage"]==stage and worker["kernel"]==sha(code.encode()),"Kernel or stage changed")
        frame=packed(dict(code=code,entry=stage,jobs=jobs))
        check(len(frame)==worker["sent"] and sha(frame)==worker["wire"],"Input frame mismatch")
        check(digest(answers)==worker["response"] and len(answers)==len(jobs),"Worker response mismatch")
    archive={}
    registry=[]
    for partition in "ABC":
        path=work/"verification"/"p4"/"results"/partition/"full-fit.zlib"
        for i,row in enumerate(json.loads(zlib.decompress(path.read_bytes()))):
            program=row["program"]
            identical(program,row["evidence"]["method"]["program"],"Source evidence")
            archive[digest(program)]=program
            registry.append((digest([partition,i]),program))
    families=set()
    original=[]
    for _,program in sorted(registry):
        family=tuple(program[k] for k in ("hop","op","reduce"))
        if family not in families:
            families.add(family)
            original.append(program)
            if len(original)==12:
                break
    identical(original,BODIES,"Source library differs")
    learned=[archive[t] for t in sorted(archive)]
    check(len(learned)==227 and ledger["source"]==digest([original,learned]),"Archive changed")
    eligible=sorted([p for p in learned if p not in original],key=packed)
    identical(eligible,read(N/"eligible.json"),"Ineligible author pool")
    mech=read(M/"mech.json")
    proposals=read(R/"proposals.json.gz")
    decs=read(R/"mechanical-decisions.json")
    jobs=[dict(incident=c["samples"][0],program=original[c["slot"]]) for c in mech]
    verify_frame("investigate_failure",jobs,proposals)
    jobs=[dict(program=original[c["slot"]],samples=c["samples"],proposal=p,seal=digest(p))
          for c,p in zip(mech,proposals,strict=True)]
    verify_frame("check_repair",jobs,[{k:v for k,v in d.items() if k!="id"} for d in decs])
    primitive=[dict(hop=h,reduce=r,op=o,a=a,b=b) for h,r,o,a,b in itertools.product(
         range(1,5),("sum","min","max"),("abs","mul","sub","lt","eq"),range(3),range(3))]
    retry=sorted(primitive,key=digest)[:227]
    batch=read(N/"input.json")
    keys=read(N/"key.json")
    decisions=read(R/"decisions.json")
    counts={}
    for arm in ARMS:
        pool={"retry":retry,"repair":learned,"sham":original[::-1]}.get(arm,original)
        fits=read(R/(arm+"-proposals.json.gz"))
        jobs=[dict(original=original,proposals=pool,calibration=row["calibration"]) for row in batch]
        verify_frame("reassess",jobs,fits)
        jobs=[dict(tests=row["tests"],losses=row["losses"],mapping=f,seal=digest(f))
              for row,f in zip(batch,fits,strict=True)]
        decisions_a=[d["arms"][arm] for d in decisions]
        verify_frame("deploy",jobs,decisions_a)
        counts[arm]=[0,0,0]
        for row,k,fit,d in zip(batch,keys,fits,decisions_a,strict=True):
            mapped=[eligible[idx] if eligible[idx] in pool else None for idx in k["source"]]
            available=sum(body is not None for body in mapped)
            counts[arm][available]+=1
            identical(fit["programs"],mapped,"Unexpected program recovery")
            identical(fit["flip"],[k["flip"][i] if p else None for i,p in enumerate(mapped)],"Wrong orientation")
            check(fit["change"]==fit["trusted"]==(available==2) and fit["tests"]==32*len(pool)
                  and fit["previous"]==[0,0] and fit["restores"]==digest(original)
                  and fit["scope"]=="this calibration only" and fit["policy"]==digest(pool)
                  and fit["evidence"]==digest(row["calibration"]),"Scope, provenance or budget")
            losses=row["losses"]
            fallback=min(range(2),key=lambda j:losses[0][j]+losses[1][j])
            worlds=k["worlds"] if available==2 else [None]*8
            acts=[fallback if w is None else min(range(2),key=losses[w].__getitem__) for w in worlds]
            identical(d["worlds"],worlds,"World projection")
            identical(d["actions"],acts,"Service action not explained by validated mapping")
    check(next(trials,None) is None,"Unexpected worker")
    return dict(verified_requests=12,verified_responses=12,source_programs=len(learned),
                matching_stage_counts_0_1_2=counts,constrained_fresh_pool_overlap=len([p for p in retry if p in eligible]))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--workspace",type=Path,help="Archived 07_Workspace at commit 691da0b")
    args=parser.parse_args()
    summary=dict(integrity=integrity(),mechanical=mechanical(),natural=natural())
    if args.workspace:
        summary["binding"]=check_wires(args.workspace)
    print(json.dumps(summary,sort_keys=True,indent=2))
