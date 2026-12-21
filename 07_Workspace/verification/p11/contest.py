"""One-shot P11 comparison runner. Inputs are newly authored public exercises only."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import json
from pathlib import Path
import platform
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import numpy
from bridge.continuum.self_repair.language import validate
from bridge.continuum.self_repair.revision import diagnose,revise
from verification.p11.sessions import MODELS,FLAGS,call,check_login,dump,hash_value,unique

CAP=360
ARMS=("first","second","panel","draft","eic","local_parent","local_learned")


def seal(path,obj):
    with path.open("xb") as file:
        file.write((dump(obj)+"\n").encode("utf8"))


def check(tasks):
    if type(tasks) is not list or len(tasks)!=14:
        raise ValueError("Expected a complete suite.")
    tag=tasks[0]["id"][0]
    for i,t in enumerate(tasks):
        if (set(t)!={"id","area","kind","goal","data"} or t["id"]!=tag+f"{i+1:02d}"
                or t["area"]!=1+i%7 or t["kind"]!=("structured" if i<7 else "open")
                or not isinstance(t["goal"],str) or not t["goal"].strip()):
            raise ValueError("Problem envelope mismatch.")
        if i<7:
            validate(t["data"])
    return tag


def authorized(tasks,rules):
    keys=[t["id"] for t in tasks]
    by_id={t["id"]:t for t in tasks}
    start=time.monotonic()
    def elapsed():
        return round(time.monotonic()-start,6)
    def timed(model,role,notes,reserve):
        result=call(tasks,model,role,notes,start+CAP-reserve)
        result["end"]=elapsed()
        return result
    calls={}
    with ThreadPoolExecutor(max_workers=5) as pool:
        first=pool.submit(timed,MODELS[0],"direct",{},3)
        second=pool.submit(timed,MODELS[1],"direct",{},3)
        draft=pool.submit(timed,MODELS[0],"direct",{},10)
        def panel():
            notes=[first.result()["response"],second.result()["response"]]
            return timed(MODELS[0],"panel",notes,2)
        def check_draft():
            raw=draft.result()["response"]
            checks=diagnose(by_id,raw)
            if tasks[0]["kind"]=="structured" and not checks:
                return None
            return timed(MODELS[0],"repair",dict(initial=raw,checks=checks),8)
        board=pool.submit(panel)
        correction=pool.submit(check_draft)
        # Run standalone arms independently of the model outputs.
        local_begin=elapsed()
        local,base_notes=revise(by_id,{}, {},rules)
        local_end=elapsed()
        def finish():
            first_pass=draft.result()["response"]
            second_pass=correction.result()
            final,logs=revise(by_id,first_pass,second_pass["response"] if second_pass else {},rules)
            if any(local[k]!=final[k] for k in ("local_parent","local_learned")):
                raise ValueError("External response changed a local result")
            return final["eic"],logs,elapsed()
        eic=pool.submit(finish)
        for name,job in [("first",first),("second",second),("draft",draft),
                         ("panel",board),("repair",correction)]:
            calls[name]=job.result()
        submitted,notes,finish_time=eic.result()
    outputs={}
    for name in ARMS:
        if name in calls:
            at=calls[name]["end"]
            raw=calls[name]["response"]
        elif name=="eic":
            at=finish_time
            raw=submitted
        else:
            at=local_end
            raw=local[name]
        answers={k:raw.get(k) if at<=CAP else None for k in keys}
        outputs[name]=dict(seconds=at,delivery=answers,timed_out=at>CAP)
    return dict(keys=keys,outputs=outputs,attempts=calls,notes=notes,
                local_pair_start=local_begin,local_pair_end=local_end,
                bundle_sha256=hash_value(tasks),seconds=elapsed())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subscription-trial",action="store_true",required=True)
    parser.add_argument("--tasks",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--revision",required=True)
    a=parser.parse_args()
    client=check_login()
    policy=json.loads((HERE/"policy.json").read_bytes())
    tasks=json.loads(a.tasks.read_bytes(),object_pairs_hook=unique)
    tag=check(tasks)
    a.out.mkdir(parents=True,exist_ok=False)
    seal(a.out/"start.json",dict(suite=tag,revision=a.revision,cap=CAP,models=MODELS,flags=FLAGS,
        utc=datetime.now(timezone.utc).isoformat(),client=client,policy=hash_value(policy),
        python=platform.python_version(),numpy=numpy.__version__,task_digest=hash_value(tasks)))
    seal(a.out/"questions.json",tasks)
    for offset in (0,7):
        part=tasks[offset:offset+7]
        track=part[0]["kind"]
        print(tag,track,"running",flush=True)
        outcome=authorized(part,policy["active"])
        seal(a.out/(track+".json"),outcome)
        print(tag,track,round(outcome["seconds"],2),
              {k:r["status"] if r else "unused" for k,r in outcome["attempts"].items()},flush=True)


if __name__=="__main__":
    main()
