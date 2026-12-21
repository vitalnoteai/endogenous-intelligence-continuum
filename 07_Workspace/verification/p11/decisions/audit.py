"""Verify released evidence offline. No prompt is sent to a model."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))

from verification.p11.decisions.common import HERE,WORK,read,need,sha
from verification.p11.decisions.trial import (ARMS,DIRECT,LOCAL,CAP,PHASES,prepare,blinded,
                                              local,delivery,support)
from verification.p11.sessions import MODELS,FLAGS,hash_value,prompt,parse
from verification.p11.receipts import pin

REGISTERED = "caebbf36adfa085c93ce16300717f34955f545d3"
TRAINED = "22128f25c1b42b6b990e14c57572ac87f4e69fe4"
FROZEN = "0d3e50df74904a4a9baaf1e9c13414ba6ee86901"
KEYS = dict(alpha="f70c47d7ce38aa00e50ebe76d903ade17a5f408e155d1fbb4feb0977441e9927",
            beta="a724560f899b1d90af472c722633b157030dfb23c97bf3f1bf2855cbf9d66e1b")
REGISTRATIONS = dict(alpha="cbec4867e959e1b3cb71420a5c661f57423baa2e8454b02bed1aae2ec9c36a36",
                     beta="17b53282d2f1480bfa46acf1a34fda14d6874c16a47bd7eb2d3f288b3f7bc4cd")


def verify_package(owner,folder,digest):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    key=bytes.fromhex((HERE/owner/"registration"/"public.hex").read_text("ascii"))
    need(sha256(key).hexdigest()==KEYS[owner],"Unrecognized reviewer")
    manifest=folder/"manifest.json"
    sig=folder/"signature.hex"
    need(sha(manifest)==digest,"Different manifest")
    Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex(sig.read_text("ascii")),manifest.read_bytes())
    actual={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob("*") if p.is_file()
            and "__pycache__" not in p.parts and p not in (manifest,sig)}
    need(actual==read(manifest)["sha256"],"Broken signed file inventory")


def history():
    for name in ("REGISTRATION.md","CONTRACT.md","seeds.json","train.py","common.py"):
        pin(REGISTERED,HERE/name)
    src=WORK/"bridge"/"continuum"/"finite"
    for name in ("__init__.py","planning.py","language.py"):
        pin(REGISTERED,src/name)
    pin(TRAINED,HERE/"learn.json")
    for p in [src/"solver.py",HERE/"validate.json",HERE/"trial.py",HERE/"RUN.md",HERE.parent/"sessions.py"]:
        pin(FROZEN,p)
    for owner,digest in REGISTRATIONS.items():
        folder=HERE/owner/"registration"
        verify_package(owner,folder,digest)
        for p in folder.rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                pin(REGISTERED,p)


def same(a,b):
    # JSON numbers and booleans must not compare equal.
    return hash_value(a)==hash_value(b)


def session(arm,entry,outputs,tasks,previous):
    record=entry["session"]
    is_panel=arm=="panel"
    role="panel" if is_panel else "direct"
    inputs=[outputs[a]["delivery"] for a in DIRECT] if is_panel else None
    if is_panel:
        need(entry["start"]>=max(outputs[a]["end"] for a in DIRECT),"Uncharged analyst time")
    expected=prompt(tasks,role,support(arm,previous,inputs))
    need(record["role"]==role and record["model"]==MODELS[int(arm=="second")],"Different model or role")
    need(record["prompt"]==hash_value(expected),"Different prompt")
    need(0<=record["seconds"]<=entry["end"]-entry["start"]+.001,"Invalid duration")
    status=record["status"]
    if status=="returned":
        answer=parse(record["raw"],[t["id"] for t in tasks])
        need(record["calls"]==1 and answer and same(answer,record["response"]),"Different response")
    else:
        need(status in ("malformed","timeout","not_started","client_error","incomplete") and
             not record["response"],"Unknown delivery failure")
        if status=="malformed":
            need(not parse(record["raw"],[t["id"] for t in tasks]),"Usable response dropped")
    if record["usage"]:
        need(all(type(n) is int and n>=0 for n in record["usage"].values()),"Invalid usage")
    return record["response"]


def verify_seals(folder):
    names={"settings.json"}
    for stage in PHASES:
        names.update((stage+".json",stage+"_outputs.json"))
        envelope=stage+"_seal.json"
        need({k:sha(folder/k) for k in names}==read(folder/envelope)["sha256"],"Broken "+stage+" seal")
        names.add(envelope)
    names.update(("answers.json","labels.json"))
    need({p.name for p in folder.glob("*.json")}==names|{"seal.json"},"Missing or extra run file")
    need({k:sha(folder/k) for k in names}==read(folder/"seal.json")["sha256"],"Broken release seal")


def replay(folder,tag):
    verify_seals(folder)
    settings=read(folder/"settings.json")
    for key,expected in dict(tag=tag,revision=FROZEN,cap=CAP,flags=FLAGS,models=list(MODELS),
                             policy=sha(HERE/"validate.json")).items():
        need(same(settings[key],expected),"Setting changed "+key)
    previous=None
    cache={}
    records={}
    clock=datetime.fromisoformat(settings["started"])
    for stage in PHASES:
        tasks=prepare(tag,read(folder/"initial.json"),None if stage=="initial" else read(folder/"change.json"))
        bundle=read(folder/(stage+"_outputs.json"))
        start=datetime.fromisoformat(bundle["utc"])
        end=datetime.fromisoformat(read(folder/(stage+"_seal.json"))["utc"])
        need(clock<=start<=end and 0<=bundle["seconds"]<=(end-start).total_seconds()+.1,"Inconsistent timestamps")
        clock=end
        outputs=bundle["outputs"]
        need(set(outputs)==set(ARMS),"Changed competitor set")
        prior_end=0
        for a in ARMS:
            entry=outputs[a]
            need(0<=entry["start"]<=entry["end"]<=bundle["seconds"],"Invalid measured time")
            if a in LOCAL:
                need(prior_end<=entry["start"],"Local clock overlap")
                prior_end=entry["end"]
                answers,details=local(a,tasks,read(HERE/"validate.json"),cache)
                need(same(details,entry["details"]),"Search trace mismatch")
            else:
                answers=session(a,entry,outputs,tasks,previous)
            need(same(delivery(tasks,answers,entry["end"]),entry["delivery"]),"Output mismatch")
        previous={arm:o["delivery"] for arm,o in outputs.items()}
        records[stage]=bundle
    labels=read(folder/"labels.json")
    need(same(blinded(labels,records),read(folder/"answers.json")),"Blinded mapping mismatch")
    return records
