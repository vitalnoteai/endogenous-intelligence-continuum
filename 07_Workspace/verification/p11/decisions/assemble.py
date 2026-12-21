"""Assemble the signed blinded evidence into per-project outcomes and every planned comparison."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from verification.p11.decisions.audit import KEYS,history,replay,same,verify_package,pin
from verification.p11.decisions.common import HERE,read,need,sha,seal,encode
from verification.p11.decisions.decision import grade_matrix,metrics,assess

COMMITMENTS="2d8c4c539cf150b339ab27c5b4eb387b93a670eb"


def case_binding(folder,commitment,record):
    manifest=next((p for p in folder.rglob("manifest.json") if sha(p)==commitment["case_manifest"]),None)
    need(manifest is not None,"Registered case manifest missing")
    files=read(manifest)["sha256"]
    for stage in ("initial","change"):
        visible=record/(stage+".json")
        matches=[manifest.parent/n for n,d in files.items() if Path(n).name==stage+".json"
                 and sha(manifest.parent/n)==d]
        need(len(matches)==1,"Missing committed stage "+stage)
        need(encode(read(matches[0]))==visible.read_bytes(),"Prompt content or order differs")
        if stage=="initial":
            need(sha(matches[0])==commitment["initial"],"Released task mismatch")


def assemble(endorsements):
    history()
    pin(COMMITMENTS,HERE/"commitments.json")
    evidence=read(HERE/"commitments.json")
    packages={owner:HERE/owner/"review" for owner in KEYS}
    for owner,folder in packages.items():
        verify_package(owner,folder,endorsements[owner])
    projects=[]
    clocks=[]
    work=[]
    for tag in "AB":
        folder=HERE/"runs"/tag
        ref=evidence[tag]
        case_binding(packages[ref["reviewer"]],ref,folder)
        records=replay(folder,tag)
        for package in packages.values():
            for filename in ("answers.json","seal.json"):
                need(sha(package/"submissions"/tag/filename)==sha(folder/filename),
                     "Reviewer and entrant submissions differ")
        grades=[read(p/"blind"/(tag+".json")) for p in packages.values()]
        projects+=grade_matrix(tag,read(folder/"labels.json"),records,*grades)
        times,operations=metrics(tag,records)
        clocks+=times
        work+=operations
        print("Reproduced",tag,"7 projects at two stages across seven arms")
    result=dict(signed=endorsements,projects=projects,decision=assess(projects),clocks=clocks,work=work)
    return result


def verify(endorsements,write=False):
    result=assemble(endorsements)
    path=HERE/"results.json"
    if write:
        seal(path,result)
    need(encode(result)==path.read_bytes(),"Published decision did not reproduce")
    return result
