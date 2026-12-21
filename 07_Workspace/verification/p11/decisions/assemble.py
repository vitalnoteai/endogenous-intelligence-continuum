"""Assemble the signed blinded evidence into per-project outcomes and every planned comparison."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from verification.p11.decisions.audit import KEYS,history,replay,same,verify_package,pin
from verification.p11.decisions.common import HERE,read,need,sha,seal,encode
from verification.p11.decisions.decision import grade_matrix,metrics,assess

COMMITMENTS="2d8c4c539cf150b339ab27c5b4eb387b93a670eb"
BLIND={"alpha":"805daa02c3619b0f4d45deff84d2135689638fe09b2ab84821b3bc4c23cf0917",
       "beta":"5fdd12d4125acb5ebe77d54b1f5b6a28ae7acb5ddbe6f5b923197a7819e9d220"}


def case_binding(folder,commitment,record):
    manifest=next((p for p in folder.rglob("manifest.json") if sha(p)==commitment["case_manifest"]),None)
    need(manifest is not None,"Registered case manifest missing")
    files=read(manifest)["sha256"]
    for stage in ("initial","change"):
        visible=record/(stage+".json")
        matches=[manifest.parent/n for n,d in files.items() if Path(n).name==stage+".json"
                 and (manifest.parent/n).resolve().is_relative_to(manifest.parent.resolve())
                 and sha(manifest.parent/n)==d]
        need(len(matches)==1,"Missing committed stage "+stage)
        need(encode(read(matches[0]))==visible.read_bytes(),"Prompt content or order differs")
        if stage in commitment:
            need(sha(matches[0])==commitment[stage],"Released task mismatch")


def check_reports(endorsements):
    evidence=read(HERE/"commitments.json")
    for owner in KEYS:
        package=HERE/owner/"review"
        verify_package(owner,package,endorsements[owner])
        for tag in "AB":
            folder=HERE/"runs"/tag
            ref=evidence[tag]
            if ref["reviewer"]==owner:
                case_binding(package,ref,folder)
            for filename in ("answers.json","seal.json"):
                need(sha(package/"submissions"/tag/filename)==sha(folder/filename),
                     "Reviewer and entrant submissions differ")
            need(same(read(package/"blind"/(tag+".json")),blind_grades(owner,tag)),
                 "Reviewer changed blind grades after opening labels")


def blind_grades(owner,tag):
    folder=HERE/owner/"blind"
    return read((folder/"blind" if owner=="alpha" else folder)/(tag+".json"))


def assemble():
    history()
    pin(COMMITMENTS,HERE/"commitments.json")
    for owner in KEYS:
        verify_package(owner,HERE/owner/"blind",BLIND[owner])
    projects=[]
    clocks=[]
    work=[]
    for tag in "AB":
        folder=HERE/"runs"/tag
        records=replay(folder,tag)
        grades=[blind_grades(owner,tag) for owner in KEYS]
        projects+=grade_matrix(tag,read(folder/"labels.json"),records,*grades)
        times,operations=metrics(tag,records)
        clocks+=times
        work+=operations
        print("Reproduced",tag,"7 projects at two stages across seven arms")
    result=dict(signed=BLIND,projects=projects,decision=assess(projects),clocks=clocks,work=work)
    return result


def verify(write=False):
    result=assemble()
    path=HERE/"results.json"
    if write:
        seal(path,result)
    need(encode(result)==path.read_bytes(),"Published decision did not reproduce")
    return result
