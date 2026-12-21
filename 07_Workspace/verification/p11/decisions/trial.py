"""Two-stage direct subscription trial. Only the explicit live command starts model calls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import platform
import secrets
import sys
import time

import numpy

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from verification.p11.decisions.common import HERE,read,need,seal,sha
from verification.p11.sessions import call,MODELS,FLAGS,check_login
from bridge.continuum.finite.solver import Reasoner,CapacityError
from bridge.continuum.finite.planning import BASE

DIRECT = ("first","second")
LOCAL = ("listed","minfill","learned","reuse")
ARMS = (*DIRECT,"panel",*LOCAL)
CAP = 360
PHASES = ("initial","change")


def utc():
    return datetime.now(timezone.utc).isoformat()


def prepare(tag,projects,changes):
    need(tag in ("A","B") and type(projects) is list and len(projects)==7,"Expected seven projects.")
    if changes is not None:
        need(type(changes) is list and len(changes)==7,"Expected all seven changes.")
    items = []
    for i,p in enumerate(projects):
        t = dict(kind="open",id=f"{tag}{i+1:02d}",initial=p,
                 goal="Find the feasible count, optimal total, optimal count and a complete optimal witness. "
                      "Use the exact fields and semantics of the common contract in Supporting data. "
                      "If change is present, solve the updated project using every initial and additional clause.")
        if changes is not None:
            t["change"] = changes[i]
        items.append(t)
    return items


def support(arm,previous,analysts=None):
    common=(HERE/"CONTRACT.md").read_text(encoding="utf8").split("## Examiner guidance")[0]
    note=dict(contract=common,tools="Local Python with NumPy and SciPy is available. You can write your own "
              "calculator in a shell command. The data are supplied in tasks.json. Use the requested output "
              "format and check counts exactly. The wall limit per seven-task bundle is 360 seconds including "
              "the analyst runs for the panel.")
    if previous is not None:
        note["prior_submission"] = previous[arm]
    if arm=="panel":
        note["analysts"] = analysts
    return note


def local(arm,tasks,policy,cache):
    rules={"listed":[None],"minfill":[BASE],"learned":policy["active"],"reuse":policy["active"]}[arm]
    answers,logs={},{}
    for i,task in enumerate(tasks):
        key=task["id"]
        engine=cache.setdefault(i,Reasoner(rules)) if arm=="reuse" else Reasoner(rules)
        try:
            answers[key],logs[key]=engine.solve(task["initial"],task.get("change"))
        except (ValueError,MemoryError,ArithmeticError) as exc:
            answers[key]=None
            logs[key]=dict(status="capacity" if isinstance(exc,CapacityError) else "failed",reason=str(exc))
    return answers,logs


def delivery(tasks,source,elapsed):
    return {t["id"]:source.get(t["id"]) if elapsed<=CAP else None for t in tasks}


def compete(tasks,previous,policy,cache):
    starts=utc()
    begin=time.monotonic()
    def elapsed():
        return round(time.monotonic()-begin,6)
    def session(arm,model,analysts=None):
        role="panel" if arm=="panel" else "direct"
        start=elapsed()
        response=call(tasks,model,role,support(arm,previous,analysts),begin+CAP)
        end=elapsed()
        return dict(start=start,end=end,session=response,delivery=delivery(tasks,response["response"],end))
    outputs={}
    with ThreadPoolExecutor(max_workers=3) as workers:
        analysts=[workers.submit(session,a,m) for a,m in zip(DIRECT,MODELS,strict=True)]
        def panel():
            inputs=[r.result()["delivery"] for r in analysts]
            return session("panel",MODELS[0],inputs)
        chair=workers.submit(panel)
        for arm in LOCAL:
            start=elapsed()
            raw,details=local(arm,tasks,policy,cache)
            end=elapsed()
            outputs[arm]=dict(start=start,end=end,details=details,delivery=delivery(tasks,raw,end))
        for a,future in zip((*DIRECT,"panel"),[*analysts,chair],strict=True):
            outputs[a]=future.result()
    return dict(utc=starts,seconds=elapsed(),outputs=outputs)


def blinded(labels,records):
    need(sorted(labels.values())==sorted(ARMS),"Entrant mismatch.")
    return {slot:{stage:r["outputs"][arm]["delivery"] for stage,r in records.items()}
            for slot,arm in labels.items()}


def run(tag,source,folder,revision):
    client=check_login()
    folder.mkdir()
    policy=read(HERE/"validate.json")
    seal(folder/"settings.json",dict(revision=revision,started=utc(),tag=tag,cap=CAP,python=platform.python_version(),
           numpy=numpy.__version__,client=client,models=list(MODELS),flags=FLAGS,policy=sha(HERE/"validate.json")))
    previous=None
    cache={}
    records={}
    initial=read(source)
    for stage in PHASES:
        if stage=="change":
            # The coordinator supplies only the public change list after first-stage sealing.
            marker=folder.parent/(tag+".update")
            while not marker.is_file():
                time.sleep(1)
            update=read(marker)
        else:
            update=None
        tasks=prepare(tag,initial,update)
        seal(folder/(stage+".json"),initial if update is None else update)
        print(tag,stage,"started",utc(),flush=True)
        record=compete(tasks,previous,policy,cache)
        records[stage]=record
        path=folder/(stage+"_outputs.json")
        seal(path,record)
        receipt=dict(utc=utc(),sha256={f.name:sha(f) for f in folder.glob("*.json")})
        seal(folder/(stage+"_seal.json"),receipt)
        print(tag,stage,"record",sha(path),"seal",sha(folder/(stage+"_seal.json")),flush=True)
        previous={a:o["delivery"] for a,o in record["outputs"].items()}
    entrants=list(ARMS)
    secrets.SystemRandom().shuffle(entrants)
    slots=sorted({secrets.token_hex(8) for _ in entrants})
    labels=dict(zip(slots,entrants,strict=True))
    seal(folder/"labels.json",labels)
    seal(folder/"answers.json",blinded(labels,records))
    seal(folder/"seal.json",dict(utc=utc(),sha256={f.name:sha(f) for f in folder.glob("*.json")}))
    print(tag,"anonymous answers",sha(folder/"answers.json"),"seal",sha(folder/"seal.json"),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-subscription",action="store_true",required=True)
    parser.add_argument("--tag",choices=("A","B"),required=True)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--folder",type=Path,required=True)
    parser.add_argument("--revision",required=True)
    args=parser.parse_args()
    run(args.tag,args.source,args.folder,args.revision)
