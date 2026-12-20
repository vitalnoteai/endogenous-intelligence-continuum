"""Check the corrected incident forecast policy against the actual fault laws."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from mechanical import ENGINE, BODIES, ORDER, examine, local, same
from natural import digest, read, encode, remedies, ARMS
from worker_checks import kernel, worker, require

PARENTS = dict(evidence=(), memory=(), representation=("evidence","memory"),
               search=("evidence","memory","representation"), execution=("search",))


def verify_partial(c,k,proposal,engine):
    # Test the information boundary against a fresh actual branch. The first
    # unresolved changed input cannot be inferred from an old trace.
    original=c["samples"][0]["trace"]
    seen=Counter()
    report=[]
    findings=local(c["samples"][0],c["slot"])
    faults=[record["stage"] for record in findings]
    require(proposal["edits"]==faults and same(proposal["findings"],findings),"missing fault")
    candidates=[[],*[ [name] for name in faults ],faults]
    require([attempt["edit"] for attempt in proposal["attempts"]]==candidates,"missing branch")
    for branch in proposal["attempts"]:
        edits=branch["edit"]
        actual=engine.replay(c,k,bypass=edits)[0]
        held=None
        for stage in ORDER:
            if stage in faults and stage not in edits:
                if any(not same(original[parent],actual[parent]) for parent in PARENTS[stage]):
                    held=stage
                    break
        if held:
            require(branch.get("held")==held and branch["prediction"] is None,
                    "unsupported point estimate or incorrect held stage")
            require(all(f in findings and f["stage"] not in edits for f in branch["remaining"]),
                    "non-original residual in unknown branch")
            seen["held"]+=1
        else:
            require("held" not in branch and same(branch["prediction"],actual["execution"]),
                    "missing or wrong determinate point forecast")
            seen["partial_correct" if len(edits)==1 else "endpoint_correct"]+=1
        if len(edits)==1:
            report.append(dict(bypass=edits,observed=actual["execution"],held=held,
                               prediction=branch["prediction"]))
    return seen,report


def check_mechanical(workspace, laws, input_file,key_file,decisions,proposals,workers):
    require(sha256((laws/"interventions.py").read_bytes()).hexdigest()==ENGINE,"unknown law registry")
    sys.path.insert(0,str(laws.resolve()))
    sys.path.insert(0,str(workspace.resolve()))
    import interventions
    from bridge.continuum.diagnosis import investigate_failure,check_repair
    cases,keys,expected=map(read,(input_file,key_file,decisions))
    required=20 if proposals else 240
    require(len(cases)==len({c["id"] for c in cases})==required,"wrong incident count")
    jobs=[dict(incident=c["samples"][0],program=BODIES[c["slot"]]) for c in cases]
    precursors=list(map(investigate_failure,jobs))
    if proposals:
        require(same(precursors,read(proposals)), "proposal differs")
    trials=[dict(program=BODIES[c["slot"]],samples=c["samples"],proposal=p,seal=digest(p))
            for c,p in zip(cases,precursors,strict=True)]
    actions=list(map(check_repair,trials))
    if workers:
        before,after=read(workers)
        code=kernel(workspace)
        worker(before,code,"investigate_failure",jobs,precursors)
        worker(after,code,"check_repair",trials,actions)
    report=[]
    total=Counter()
    for c,k,p,a,d in zip(cases,keys,precursors,actions,expected,strict=True):
        require(same(dict(id=c["id"],**a),d),"corrected choice differs from saved action")
        result=examine(interventions,c,k,d)
        require(result.get("verified",result.get("contained",False)),"unverified correction")
        if k["kind"]=="pair":
            counts, branches=verify_partial(c,k,p,interventions)
            total.update(counts)
            report.append(dict(id=c["id"],partial=branches))
    require(len(report)==20 and total["held"]+total["partial_correct"]==40,"unaccounted pair")
    return dict(actions=len(actions),pairs=report,counts=total)


def check_natural(workspace,base):
    sys.path.insert(0,str(workspace.resolve()))
    from bridge.continuum.recovery import reassess,deploy
    active,retry,archive,_=remedies()
    pools=dict(baseline=active,reversed=active,sham=active[::-1],retry=retry,repair=sorted(archive,key=digest))
    cases=read(base/"author"/"natural"/"input.json")
    records=read(base/"results"/"decisions.json")
    checks=Counter()
    for name in ARMS:
        stored=read(base/"results"/(name+"-proposals.json.gz"))
        for case,receipt,prior in zip(cases,records,stored,strict=True):
            raw=dict(calibration=case["calibration"],original=active,proposals=pools[name])
            p=reassess(raw)
            require(same(p,prior),"natural proposal changed")
            applied=deploy(dict(tests=case["tests"],losses=case["losses"],mapping=p,seal=digest(p)))
            require(same(applied,receipt["arms"][name]),"natural decision changed")
            checks[name]+=1
    return checks


def run(workspace,base,output,extra=None):
    laws=base/"author"/"mechanical"
    if extra:
        x,y,d,p,w=extra
    else:
        x,y,d,p,w=laws/"mech.json",laws/"mech-key.json",base/"results"/"mechanical-decisions.json",None,None
    result=check_mechanical(workspace,laws,x,y,d,p,w)
    print("Mechanical",result["actions"],result["counts"],flush=True)
    if not extra:
        result["natural"]=check_natural(workspace,base)
        print("Natural",result["natural"])
    output.write_bytes(encode(result))


if __name__=="__main__":
    paths=list(map(Path,sys.argv[1:]))
    run(*paths[:3],extra=paths[3:] or None)
