"""Bind both blinded adjudications to the coordinator's published receipts."""
from pathlib import Path
from hashlib import sha256
from math import sqrt,log
import json,sys
from replay import check,HERE
sys.path[:0]=[str(HERE/"sealed"),str(HERE/"adjudication")]
from grade import load
from contracts import parse,apply
from delivery import same

FROZEN="5deba5343adf04d87201cfe639c4f4cbbc91b307"
POLICY="d48cb37ac8ad5736e5259d1a303350e7f03f5ead8565f0fd6b2046e85d6ad190"
ROLES=("first","second","panel","draft","eic","local_parent","local_learned")
MODELS=["gpt-6.3-astra","gpt-6.2-astra"]


def digest(v):
    return sha256(json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def training(root):
    p=load(root/"policy.json")
    check(digest(p)==POLICY,"frozen policy")
    check(p["retained"] and p["proposed"]==p["active"]==["max","matches","cost"],"selected policy")
    rows=p["ledger"]
    check(len(rows)==26 and all(r["passed"]==sum(r["cases"]) and len(r["cases"])==64 for r in rows),"development")
    winner=min(rows,key=lambda x:(-x["passed"],x["visits"],len(json.dumps(x["rule"]))))
    check(digest(winner)==p["selection"] and winner["rule"]==p["active"],"selection")
    held=p["before"],p["after"]
    check(all(r["passed"]==sum(r["cases"]) and len(r["cases"])==160 for r in held),"practice check")
    def counts(a,b):
        comparisons=list(zip(a["cases"],b["cases"],strict=True))
        return dict(from_count=sum(a["cases"]),to_count=sum(b["cases"]),
                    gains=comparisons.count((0,1)),losses=comparisons.count((1,0)),
                    from_visits=a["visits"],to_visits=b["visits"])
    return dict(development=counts(rows[0],winner),fresh_practice=counts(*held),alternatives=len(rows))


def inspect(root,s):
    runs=root/"runs"/s
    blind=HERE/("blind"+s)
    for f in ("seal.json","answers.json"):
        check((blind/f).read_bytes()==(runs/f).read_bytes(),"blinded input "+s+f)
    sealed=load(blind/"seal.json")["sha256"]
    for f,h in sealed.items():
        check(sha256((runs/f).read_bytes()).hexdigest()==h,"coordinator receipt "+s+f)
    tasks=load(HERE/("release" if s=="A" else "blindB")/"tasks.json")
    check(same(tasks,load(runs/"questions.json")),"task content")
    start=load(runs/"start.json")
    check(start["task_digest"]==digest(tasks) and start["revision"]==FROZEN and start["cap"]==360 and
          start["models"]==MODELS and start["policy"]==POLICY,"launch settings")
    slots=load(runs/"labels.json")
    check(len(slots)==7 and set(slots.values())==set(ROLES),"roster")
    answers=load(blind/"answers.json")
    rawgrades=load(blind/"scores.json")
    submitted={name:answers[slot] for slot,name in slots.items()}
    passed={name:{k:v["pass"] for k,v in rawgrades[slot].items()} for slot,name in slots.items()}
    audit={"tracks":{}}
    nulls={k:sum(x is None for x in v.values()) for k,v in submitted.items()}
    audit["missing_or_withheld"]=nulls
    for offset,kind in ((0,"structured"),(7,"open")):
        run=load(runs/(kind+".json"))
        bundle=tasks[offset:offset+7]
        keys=[t["id"] for t in bundle]
        check(run["keys"]==keys and run["bundle_sha256"]==digest(bundle),"bundle hash")
        outputs=run["outputs"]
        calls=run["attempts"]
        for label,entry in calls.items():
            if entry is None:
                check((label,s,kind)==("repair","A","structured"),"unexpected non-call")
                continue
            check(entry["status"]=="returned" and entry["calls"]==1,"incomplete call")
            check(same(parse(entry["raw"]),entry["response"]),"raw output")
            check(entry["model"]==MODELS[int(label=="second")],"requested model")
            check(set(entry["tools"]).issubset({"command_execution"}),"unexpected tool category")
            check(0<entry["seconds"]<=entry["end"]<=run["seconds"]<=360,"session deadline")
            elapsed_before=entry["end"]-entry["seconds"]
            previous={"panel":["first","second"],"repair":["draft"]}.get(label,[])
            check(all(elapsed_before+.005>=calls[p]["end"] for p in previous),"session dependency")
        report={}
        for role in ROLES:
            out=outputs[role]
            check(same(out["delivery"],{k:submitted[role][k] for k in keys}),"blind mapping")
            check(not out["timed_out"] and 0<=out["seconds"]<=run["seconds"]<=360,"delivery time")
            attempts={"panel":["first","second","panel"],"eic":["draft","repair"],
                      "local_parent":[],"local_learned":[]}.get(role,[role])
            chain=[calls[t] for t in attempts if calls[t] is not None]
            check(all(v["end"]<=out["seconds"] for v in chain),"premature result")
            if role in calls: check(same(calls[role]["response"],out["delivery"]),"unmodified direct output")
            if role.startswith("local"):
                check(out["seconds"]==run["local_pair_end"]>=run["local_pair_start"],"joint local deadline")
            report[role]=dict(passed=[k for k in keys if passed[role][k]],seconds=out["seconds"],
                calls=len(chain),command_count=sum(e["tools"].get("command_execution",0) for e in chain),
                model_seconds_sum=round(sum(e["seconds"] for e in chain),6),
                reported_input_tokens=sum(e["usage"]["input_tokens"] for e in chain),
                reported_output_tokens=sum(e["usage"]["output_tokens"] for e in chain))
        for t in bundle:
            key=t["id"]
            draft,final=submitted["draft"][key],submitted["eic"][key]
            if kind=="structured":
                note=run["notes"][key]["repair"]
                check(note["selected"]=="draft" and same(final["program"],draft["program"]),"source program")
                check(all(a["edits"]==0 for a in note["audit"]),"unexpected edit")
                predictions=[apply(draft["program"],x) for x in t["data"]["test"]]
                check(same(predictions,final["predictions"]),"local recomputation")
                if key=="B03":
                    check(draft["predictions"][5]==22 and predictions[5]==27 and
                          same(calls["repair"]["response"][key],draft),"B03 correction")
            else:
                check(same(calls["repair"]["response"][key],final) and same(final,draft),"open review")
                check(submitted["local_parent"][key] is None and submitted["local_learned"][key] is None,"local open")
        audit["tracks"][kind]=report
    audit["changed_draft_answers"]=[k for k,v in submitted["draft"].items() if not same(submitted["eic"][k],v)]
    audit["standalone_gains"]=[k for k,v in passed["local_learned"].items() if v and not passed["local_parent"][k]]
    audit["standalone_losses"]=[k for k,v in passed["local_parent"].items() if v and not passed["local_learned"][k]]
    for r in ("first","second","panel"):
        check(passed["eic"]==passed[r] and all(passed[r].values()),"tie")
    return audit


def summary(root):
    m=7*2*2*2*4
    check(sqrt(2*log(2*m/.05))>2,"vacuous interval")
    return {"revision":FROZEN,"policy":training(root),"A":inspect(root,"A"),"B":inspect(root,"B"),
            "confirmatory_cells":m, "simultaneous95":[-1,1],"qualified":False}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--p11",type=Path,default=HERE.parent.parent)
    parser.add_argument("--init",action="store_true")
    args=parser.parse_args()
    result=summary(args.p11)
    dest=HERE/"audit.json"
    if args.init:
        with dest.open("xb") as f: f.write((json.dumps(result,indent=2,sort_keys=True)+"\n").encode())
    check(same(load(dest),result),"summary")
    print("Two signed blind decisions bound to 196 recorded deliveries. Reproduced all timing, attribution and comparison checks.")
