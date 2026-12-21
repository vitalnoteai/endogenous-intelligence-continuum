"""Replay signed Alpha records from a trusted copy. Python 3.14.3 with cryptography."""
import json, sys, argparse
from hashlib import sha256
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE=Path(__file__).resolve().parent
ALPHA="7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701"


def check(value, why):
    if not value:
        raise ValueError(why)


def signature(d,key):
    m=(d/"manifest.json").read_bytes()
    Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex((d/"signature.hex").read_text("ascii")),m)
    copies={
        p.relative_to(d).as_posix():sha256(p.read_bytes()).hexdigest()
        for p in d.rglob("*") if p.is_file() and p not in (d/"manifest.json",d/"signature.hex")
        and "__pycache__" not in p.parts
    }
    check(copies==json.loads(m)["sha256"],"File integrity "+str(d))
    return sha256(m).hexdigest()


def replay():
    reg=HERE/"registration0"/"registration"
    sealed=HERE/"sealed"
    bg=HERE/"blindB"
    key=bytes.fromhex((reg/"public.hex").read_text("ascii"))
    check(sha256(key).hexdigest()==ALPHA,"Unexpected public key")
    signature(HERE,key)
    for path in (reg,reg.parent/"limits",sealed,HERE/"release",HERE/"adjudication",HERE/"blindA",bg):
        signature(path,key)
    seed=bytes.fromhex((sealed/"seed.hex").read_text("ascii"))
    check(sha256(seed).hexdigest()==(reg/"seed.sha256").read_text("ascii").strip(),"Seed commitment")
    for name in ("manifest.json","signature.hex","tasks.json"):
        released=("sealed-" if name!="tasks.json" else "")+name
        check((sealed/name).read_bytes()==(HERE/"release"/released).read_bytes(),"Release mismatch "+name)
    print("All signatures, file hashes, key fingerprint, seed commitment and release copies verified.")
    sys.path[:0]=[str(sealed),str(HERE/"adjudication")]
    from preflight import controls
    from grade import load, grade
    from alpha_review import review
    from beta_review import assemble, cross_grade
    controls()
    review()
    for label in "AB":
        folder=HERE/("blind"+label)
        check(sha256((folder/"answers.json").read_bytes()).hexdigest()==load(folder/"seal.json")["sha256"]["answers.json"],
              "Coordinator commitment "+label)
        answers=load(folder/"answers.json")
        check(len(answers)==7 and all(len(a)==14 for a in answers.values()),"Missing cells "+label)
        if label=="A":
            computed=grade(load(sealed/"tasks.json"),load(sealed/"oracle.json"),answers)
        else:
            tasks,refs=assemble(folder/"tasks.json")
            computed=cross_grade(tasks,refs,load(folder/"probes.json"),answers)
        check(computed==load(folder/"scores.json"),"Blind decision mismatch "+label)
        print(label, "all 98 blinded outcomes reproduced.")


if __name__=="__main__":
    replay()
