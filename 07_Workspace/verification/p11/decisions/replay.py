"""Verify P11 written decisions and both capacity judgments. Never issue new subscription requests."""
import argparse
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from verification.p11.decisions.common import HERE,read
from verification.p11.decisions.audit import KEYS
from verification.p11.decisions.assemble import verify,check_reports
from verification.p11.decisions.recovery_audit import check as check_capacity
from verification.p11.decisions.train import stage

REVIEWS=dict(alpha="4dc4752c4c167dc728140ac936654b2916721b764427024d30f78fafadd1c9b4",beta="3765d8eb66870c2b0a81956a1990487fdac53d85908ecae140446c306cd33bd6")


def review(owner,study,*args):
    folder=HERE/owner/study
    print("Replaying signed review",owner,study,flush=True)
    # Signed reviewer programs import sibling modules from their own directories.
    subprocess.run([sys.executable,"-B","replay.py",*args],cwd=folder,check=True)


def main(quick=False):
    check_reports(REVIEWS)
    data=verify()
    if not quick:
        stage("learn")
        stage("validate")
    review("alpha","review",KEYS["alpha"])
    review("beta","review")
    transfer=read(HERE/"endorsements.json")
    recovery=check_capacity(transfer)
    review("alpha","transfer",KEYS["alpha"])
    review("beta","transfer")
    verdict=data["decision"]
    print("Head-to-head completions",verdict["counts"])
    print("Separate capacity study",recovery["regression"],recovery["variants"],recovery["stress"])
    print("Retained capacity repair",recovery["retained"])
    print("P11 qualification",verdict["qualified"],"approved comparisons",verdict["earned"],
          "of",len(verdict["comparisons"]))
    return verdict["qualified"]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick",action="store_true",help="Skip retraining on synthetic graphs.")
    parser.add_argument("--require-pass",action="store_true",help="Return 2 for reproduced but unqualified evidence.")
    args=parser.parse_args()
    passed=main(args.quick)
    if args.require_pass and not passed:
        raise SystemExit(2)
