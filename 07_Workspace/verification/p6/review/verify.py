"""Reproduce the grading packet locally from the retired P6 tasks and frozen Git revisions."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
P5="362aabb0eda6a0c43d9cc77b6d6f6450f3071a12"
P6="691da0b98341ff54bc0d0973b6ab82fcf8803575"
FIX="c383174a653b762129e979bf06012be0293fc89c"


def command(script,*args):
    subprocess.run([sys.executable,"-I","-B",str(HERE/script),*map(str,args)],check=True)


def snapshot(repo,revision,scratch,with_records=False):
    paths=["07_Workspace/bridge","07_Workspace/pilot_contract.py"]
    if with_records:
        paths.extend(f"07_Workspace/verification/p4/results/{letter}/full-fit.zlib" for letter in "ABC")
    file=scratch/(revision+".tar")
    with file.open("wb") as result:
        subprocess.run(["git","-C",str(repo),"archive","--format=tar",revision,*paths],stdout=result,check=True)
    with tarfile.open(file) as archive:
        archive.extractall(scratch/revision,filter="data")
    return scratch/revision/"07_Workspace"


def run(packet,repo,scratch):
    prior=snapshot(repo,P5,scratch)
    before=snapshot(repo,P6,scratch,True)
    after=snapshot(repo,FIX,scratch)
    mechanical=packet/"author"/"mechanical"
    natural=packet/"author"/"natural"
    out=packet/"results"
    for location in ("input.json","key.json","service.json"):
        if not (natural/location).is_file():
            raise ValueError("Missing natural observation packet")
    command(natural/"validate.py",natural,"--groups",128)
    command(natural/"author.py","--entropy",packet/"pilot-natural.hex","--groups",24,"--out",scratch/"pilot")
    command("baseline.py",prior,scratch/"pilot"/"input.json",scratch/"pilot-baseline.json")
    command("natural.py",scratch/"pilot",scratch/"pilot-baseline.json",scratch/"pilot-assessment.json")
    command("mechanical.py",mechanical,mechanical/"mech.json",mechanical/"mech-key.json",
            out/"mechanical-decisions.json",scratch/"mechanical.json")
    command("baseline.py",prior,natural/"input.json",scratch/"p5-replay.json")
    command("natural.py",natural,scratch/"p5-replay.json",scratch/"natural.json","--decisions",out/"decisions.json")
    command("receipts.py",before,packet,scratch/"receipts.json")
    for prefix,workspace in (("",before),("amended-",after)):
        command("persistence.py",workspace,scratch/(prefix+"persistence.json"))
        command("receipt_types.py",workspace,scratch/(prefix+"receipt-types.json"))
    command("guard.py",after,packet,scratch/"equivalence.json")
    extra=packet/"supplemental"
    command("guard.py",after,packet,scratch/"supplement.json",extra/"author"/"mech.json",
            extra/"author"/"mech-key.json",extra/"results"/"mechanical-decisions.json",
            extra/"results"/"proposals.json",extra/"results"/"meters.json")
    files=list((HERE/"evidence").glob("*.json"))
    if len(files)!=12:
        raise RuntimeError("Missing evidence")
    for f in files:
        if f.read_bytes()!=(scratch/f.name).read_bytes():
            raise RuntimeError(f"{f.name} replay mismatch")
    print("Reproduced 12/12 evidence files including original warnings.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet",type=Path,help="07_Workspace/verification/p6")
    parser.add_argument("--repo",type=Path,help="Optional separate checkout with original Git history")
    args=parser.parse_args()
    folder=args.packet.resolve()
    for name,sha in json.loads((HERE/"sha256.json").read_bytes()).items():
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=sha:
            raise RuntimeError(f"Reviewer file changed {name}")
    with TemporaryDirectory() as temp:
        run(folder,args.repo.resolve() if args.repo else folder.parents[2],Path(temp))
