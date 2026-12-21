"""Seal one answer file for both independent examiners. Keep arm labels separate until both grade."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets
import sys
from datetime import datetime,timezone

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.contest import ARMS,check,seal
from verification.p11.sessions import hash_value,unique


def load(path):
    return json.loads(path.read_bytes(),object_pairs_hook=unique)


def files(folder):
    return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in folder.glob("*.json")
            if f.name!="seal.json"}


def combine(folder,labels):
    tasks=load(folder/"questions.json")
    check(tasks)
    keys=[t["id"] for t in tasks]
    initial=load(folder/"start.json")
    if initial["task_digest"]!=hash_value(tasks) or sorted(labels.values())!=sorted(ARMS):
        raise ValueError("Input or arm roster changed")
    result={slot:{} for slot in labels}
    for i,kind in enumerate(("structured","open")):
        run=load(folder/(kind+".json"))
        if (run["bundle_sha256"]!=hash_value(tasks[i*7:i*7+7]) or set(run["outputs"])!=set(ARMS)
            or run["keys"]!=keys[i*7:i*7+7]):
            raise ValueError("Trial mismatch")
        for name,arm in labels.items():
            answers=run["outputs"][arm]["delivery"]
            if set(answers)!=set(run["keys"]):
                raise ValueError("Missing raw answer or explicit abstention")
            result[name].update(answers)
    return result


def blind(folder):
    slots=sorted({secrets.token_hex(8) for _ in ARMS})
    entrants=list(ARMS)
    secrets.SystemRandom().shuffle(entrants)
    labels=dict(zip(slots,entrants,strict=True))
    result=combine(folder,labels)
    seal(folder/"answers.json",result)
    seal(folder/"labels.json",labels)
    manifest=dict(utc=datetime.now(timezone.utc).isoformat(),sha256=files(folder))
    seal(folder/"seal.json",manifest)
    print("Submission",manifest["sha256"]["answers.json"])
    print("Envelope",hashlib.sha256((folder/"seal.json").read_bytes()).hexdigest())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    blind(parser.parse_args().folder)
