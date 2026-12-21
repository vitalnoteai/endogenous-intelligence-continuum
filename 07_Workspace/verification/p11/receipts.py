"""Verify local deliveries and all prompts, timing constraints and final outputs without new model calls."""
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.blind import load,combine,files
from verification.p11.contest import ARMS,CAP,MODELS,FLAGS
from verification.p11.sessions import hash_value,parse,prompt,dump
from bridge.continuum.self_repair.revision import revise,diagnose

FROZEN="5deba5343adf04d87201cfe639c4f4cbbc91b307"
PRACTICE="d0088a1df8f188b5f68547430e4b105ffe4149f8"
SCHEDULE="ba1d8d58e9c9af4755967e2a7081f2359246bd53"


def need(test,reason):
    if not test:
        raise ValueError(reason)


def pin(commit,path):
    name=path.resolve().relative_to(ROOT).as_posix()
    data=subprocess.check_output(["git","-C",str(ROOT),"show",commit+":"+name])
    need(data==path.read_bytes(),"Frozen file changed "+name)


def history():
    for name in ("REGISTRATION.md","practice.json","train.py"):
        pin(PRACTICE,HERE/name)
    for name in ("policy.json","RUN_CARD.md","contest.py","sessions.py"):
        pin(FROZEN,HERE/name)
    folder=HERE.parents[1]/"bridge"/"continuum"/"self_repair"
    for name in ("language.py","search.py","practice.py","revision.py","__init__.py"):
        pin(FROZEN,folder/name)
    for name in ("proposal.json","confirmation.json","recovery.py","blind.py"):
        pin(SCHEDULE,HERE/name)
    pin(SCHEDULE,folder/"fallback.py")
    for name in ("alpha","beta"):
        for f in (HERE/name/"registration0").rglob("*"):
            if f.is_file() and "__pycache__" not in f.parts:
                pin(PRACTICE,f)


def verify_turn(record,tasks,model,role,notes,seconds):
    need(record["model"]==model and record["role"]==role,"Model or purpose changed")
    need(record["prompt"]==hash_value(prompt(tasks,role,notes)),"Prompt changed")
    need(0<=record["seconds"]<=record["end"]+.0001<=seconds+.001,"Invalid session interval")
    obj=parse(record["raw"],[q["id"] for q in tasks])
    if record["status"]=="returned":
        need(obj and obj==record["response"] and record["calls"]==1,"Wrong successful output")
    else:
        need(record["status"] in ("timeout","not_started","client_error","incomplete","malformed")
             and not record["response"],"Invalid failure receipt")
        if record["status"]=="malformed":
            need(not obj,"Parseable answer discarded")
    if record["usage"]:
        need(all(type(v) is int and v>=0 for v in record["usage"].values()),"Invalid usage")


def replay_bundle(tasks,run,policy):
    calls=run["attempts"]
    for k,m in (("first",0),("second",1),("draft",0)):
        verify_turn(calls[k],tasks,MODELS[m],"direct",{},run["seconds"])
    joint=[calls[k]["response"] for k in ("first","second")]
    verify_turn(calls["panel"],tasks,MODELS[0],"panel",joint,run["seconds"])
    public={t["id"]:t for t in tasks}
    base=calls["draft"]["response"]
    checks=diagnose(public,base)
    review=calls["repair"]
    if tasks[0]["kind"]=="open" or checks:
        verify_turn(review,tasks,MODELS[0],"repair",dict(initial=base,checks=checks),run["seconds"])
    else:
        need(review is None,"Redundant review")
    answers,notes=revise(public,base,review["response"] if review else {},policy)
    need(dump(run["notes"])==dump(notes),"Different recovery trace")
    for name in ARMS:
        out=run["outputs"][name]
        end=out["seconds"]
        if name in calls:
            need(end==calls[name]["end"],"Missing component time")
        if name=="panel":
            need(end>=max(calls[k]["end"] for k in ("first","second")),"Panel used future inputs")
        if name=="eic":
            need(end>=calls["draft"]["end"] and (not review or end>=review["end"]),"Missing repair time")
        if name.startswith("local"):
            need(end==run["local_pair_end"]>=run["local_pair_start"]>=0,"Invalid local timing")
        need(0<=end<=run["seconds"] and (end>CAP)==out["timed_out"],"Clock mismatch")
        src=answers[name] if name in answers else calls[name]["response"]
        expected={k:src.get(k) if end<=CAP else None for k in public}
        need(dump(expected)==dump(out["delivery"]),"Delivered output mismatch")


def replay_suite(folder):
    seal=load(folder/"seal.json")
    need(seal["sha256"]==files(folder),"Changed sealed outputs")
    roster=load(folder/"labels.json")
    need(dump(combine(folder,roster))==dump(load(folder/"answers.json")),"Incorrect blind labels")
    record=load(folder/"start.json")
    policy=load(HERE/"policy.json")
    need(record["revision"]==FROZEN and record["policy"]==hash_value(policy) and record["cap"]==CAP and
         record["models"]==list(MODELS) and record["flags"]==FLAGS,"Session settings changed")
    tasks=load(folder/"questions.json")
    for i,kind in enumerate(("structured","open")):
        replay_bundle(tasks[i*7:i*7+7],load(folder/(kind+".json")),policy["active"])
    print("Reconstructed",record["suite"],len(roster)*len(tasks),"deliveries including abstentions.")


if __name__=="__main__":
    history()
    for directory in sys.argv[1:]:
        replay_suite(Path(directory))
