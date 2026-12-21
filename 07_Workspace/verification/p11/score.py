"""Reconcile both complete blinded grade files. Do not pool tasks across areas or tracks."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.blind import load
from verification.p11.contest import ARMS,check
from verification.p11.evaluation import AREAS,decisions
from verification.p11.receipts import need
from verification.p11.recovery import check as record

KEYS={
    "alpha":("registration/public.hex","7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701"),
    "beta":("beta.pub","3884d375e430eb10abf0b7c4d0fef8231cd206fdd4e1e82bc4c27f41e64914ee"),
}
SIGNED={
    "alpha":"1adfa8317facc536ea69d8d658781db6d075059f6eeb9e4dce3b7287c011e22b",
    "beta":"0907b15ca8e2109a657cd6b093013456f4c655598e3a5484ae955e7ef1f23ee5",
}


def signed_tree(owner,folder,digest):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    source,fingerprint=KEYS[owner]
    key=bytes.fromhex((HERE/owner/"registration0"/source).read_text("ascii"))
    need(sha256(key).hexdigest()==fingerprint,"Wrong reviewer key")
    signature=folder/("signature.hex" if owner=="alpha" else "manifest.sig")
    manifest=folder/"manifest.json"
    need(sha256(manifest.read_bytes()).hexdigest()==digest,"Changed signed decision")
    Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex(signature.read_text("ascii")),manifest.read_bytes())
    actual={p.relative_to(folder).as_posix():sha256(p.read_bytes()).hexdigest() for p in folder.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p not in (manifest,signature)}
    need(actual==load(manifest)["sha256"],"Review package changed")


def reconcile(labels,keys,left,right,arms):
    need(sorted(labels.values())==sorted(arms),"Unknown or repeated competitor")
    need(set(left)==set(right)==set(labels),"Partial or substituted grade file")
    result={}
    for slot,arm in labels.items():
        need(set(left[slot])==set(right[slot])==set(keys),"Missing or extra decision")
        for key in keys:
            a,b=left[slot][key]["pass"],right[slot][key]["pass"]
            need(type(a) is bool and a is b,"Unresolved independent grades for "+key)
            result.setdefault(key,{})[arm]=a
    return result


def score():
    rows=[]
    inputs=[]
    timing=[]
    calls=0
    for name,h in SIGNED.items():
        signed_tree(name,HERE/name/"review",h)
    for tag,owner in zip("AB",SIGNED,strict=True):
        root=HERE/"runs"/tag
        alpha=HERE/"alpha"/"review"/("blind"+tag)
        beta=HERE/"beta"/"review"/"blind"/tag
        tasks=load(root/"questions.json")
        need(check(tasks)==tag and tasks==load(HERE/owner/"review"/"release"/"tasks.json"),"Changed test")
        for src in (alpha,beta):
            for file in ("answers.json","seal.json"):
                need((src/file).read_bytes()==(root/file).read_bytes(),"Different blinded delivery")
        decisions_by_id=reconcile(load(root/"labels.json"),[t["id"] for t in tasks],
                                  load(alpha/"scores.json"),load(beta/"grades.json"),ARMS)
        for kind in ("structured","open"):
            receipt=load(root/(kind+".json"))
            calls+=sum(c is not None for c in receipt["attempts"].values())
            timing.append(dict(suite=tag,track=kind,seconds={a:r["seconds"] for a,r in receipt["outputs"].items()}))
            for t in tasks:
                if t["kind"]!=kind:
                    continue
                key=t["id"]
                cell=dict(suite=tag,area=AREAS[t["area"]-1],track=kind)
                passes=decisions_by_id[key]
                out=receipt["outputs"]
                missing=[a for a in ARMS if out[a]["delivery"][key] is None]
                need(not any(passes[a] for a in missing),"Credited missing delivery")
                before,after=[out[a]["delivery"][key] for a in ("draft","eic")]
                rows.append(dict(**cell,id=key,passes=passes,missing=missing,changed=before!=after,
                                 program_changed=(before["program"]!=after["program"])
                                 if kind=="structured" and before and after else None))
                for rival in ("first","second","panel"):
                    pair=dict(lineage=key,candidate=passes["eic"],rival=passes[rival])
                    inputs.append(dict(**cell,regime="time",competitor=rival,pairs=[pair]))
    result=decisions(inputs)
    return dict(**result,projects=rows,timing=timing,sessions=calls,review_manifests=SIGNED,
                passed={a:sum(r["passes"][a] for r in rows) for a in ARMS})


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    data=score()
    record("scores.json",data,cli.parse_args().write)
    print("Reconciled",len(data["projects"])*len(ARMS),"two-reviewer decisions",data["passed"])
    print(sum(bool(x["lineages"]) for x in data["comparisons"]),"observed comparisons of",
          len(data["comparisons"]),"\nQualified",data["qualified"])
