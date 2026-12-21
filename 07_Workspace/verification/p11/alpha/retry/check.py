"""Alpha independent checks on the registered streams only, no new samples."""
import argparse,json,sys
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(file):
    return json.loads(file.read_bytes())


def digest(v):
    return sha256(json.dumps(v,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def check(ok):
    if not ok: raise ValueError("Evidence mismatch")


def changes(old,new):
    differences=[(i,v-u) for i,(u,v) in enumerate(zip(old["cases"],new["cases"],strict=True))]
    return dict(gains=[i for i,d in differences if d>0],losses=[i for i,d in differences if d<0])


def verify(root):
    ws=root.parent.parent
    sys.path.insert(0,str(ws))
    from bridge.continuum.self_repair.practice import stream,episode
    from bridge.continuum.self_repair.subgoals import infer
    from bridge.continuum.self_repair.language import run
    docs={n:read(root/(n+".json")) for n in ("guard_proposal","guard_seed","guard_result","agreement_proposal",
                                          "agreement_seed","agreement_result","subgoals","validation")}
    gp,gr,ap,ar=[docs[k] for k in ("guard_proposal","guard_result","agreement_proposal","agreement_result")]
    holdouts=[]
    for seed,label,count,corpus in (
        (docs["subgoals"]["seed"],"post-freeze validation",96,gp["corpus"]),
        (docs["guard_seed"]["seed"],"guard confirmation",128,gr["corpus"]),
        (docs["agreement_seed"]["seed"],"independent agreement test",192,ar["corpus"])):
        gen=stream(seed,label)
        tasks=[episode(gen) for _ in range(count)]
        check(digest(tasks)==corpus)
        holdouts.append(tasks)
    check(len({digest(data) for group in holdouts for data,_ in group})==96+128+192)
    check(gp["corpus"]==docs["validation"]["data"] and gp["strategies"][0]["cases"]==docs["validation"]["arms"]["breadth"]["cases"])
    check(gr["corpus"]==ap["development"] and len(gr["strategies"][0]["cases"])==128)
    check(len(gp["strategies"])==4 and len(ap["candidates"])==10)
    first=min(gp["strategies"],key=lambda r:(-r["passed"],r["wrong_retries"],r["visits"]))
    check(gp["schedule"]==[gp["first"],first["extra"]] and digest(gp["schedule"])==gp["decision"]==gr["decision"])
    base,cheap,selected=gr["strategies"]
    check([i["extra"] for i in gr["strategies"]]==[None,["closeness"],first["extra"]])
    check(all(sum(r["cases"])==r["passed"] for r in gr["strategies"]))
    forward=changes(base,selected)
    challenge=changes(cheap,selected)
    check(not forward["losses"] and selected["passed"]>cheap["passed"]>base["passed"])
    check(selected["wrong_retries"]>cheap["wrong_retries"] and not gr["retained"] and gr["active"]==gr["rollback"])
    second=min(ap["candidates"],key=lambda r:(r["new_errors"]-r["gains"],r["new_errors"],r["visits"]))
    check(ap["policy"]==dict(first=gp["first"],retry=[ap["options"][i] for i in second["indices"]],
                             distinct=second["distinct"],quorum=second["quorum"]))
    check(digest(ap["policy"])==ap["decision"]==ar["decision"])
    base,vote,chosen=[ar[n] for n in ("initial","plurality","consensus")]
    check(all(sum(r["cases"])==r["solved"] and len(r["cases"])==192 for r in (base,vote,chosen)))
    check(vote["visits"]==chosen["visits"])
    check(chosen["gains"]>chosen["new_errors"] and chosen["new_errors"]<vote["new_errors"] and
          chosen["gains"]-chosen["new_errors"]>vote["gains"]-vote["new_errors"])
    check(ar["retained"] and ar["active"]==ap["policy"] and ar["rollback"]["retry"]==[])
    added=changes(base,chosen)
    check(not added["losses"])
    exemplars=[]
    for i in added["gains"]:
        data,y=holdouts[-1][i]
        first_ans,_=infer(data,ap["policy"]["first"])
        check(first_ans is None)
        programs=[]
        for ranking in ap["policy"]["retry"]:
            attempt,_=infer(data,ranking)
            check(attempt is not None and attempt["predictions"]==y)
            check([run(attempt["program"],v) for v in data["test"]]==y)
            programs.append(digest(attempt["program"]))
        exemplars.append(dict(index=i,programs=programs,distinct=len(set(programs))))
    return {"guard_vs_first":forward,"guard_vs_closeness":challenge,"consensus_vs_first":added,
            "consensus_vs_plurality":changes(vote,chosen),"accepted":exemplars,
            "initial_errors":192-base["solved"]-base["withheld"]}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--p11",type=Path,default=HERE.parent.parent)
    args=p.parse_args()
    root=args.p11.resolve()
    if (HERE/"evidence.json").exists():
        evidence=read(HERE/"evidence.json")
        for name,expected in evidence["sha256"].items():
            check(sha256((root.parent.parent/name).read_bytes()).hexdigest()==expected)
    result=verify(root)
    if (HERE/"evidence.json").exists(): check(result==evidence["recalculation"])
    print(json.dumps(result,indent=2,sort_keys=True))
