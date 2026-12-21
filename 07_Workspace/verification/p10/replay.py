"""Reproduce P10 from the local Git history and the two intact examiner packages."""
import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0,str(HERE.parents[1]))
from verification.p10 import development,report

BASE = "43afe666d2b5cc710f87918a5fb6540b46102595"
FIRST = "e5cfb88858bd197f280622028ac35904037f73f5"
REPAIR = "feb4e24daa2a6db9e663bff82f801ca24cbc5f99"
INFILTRATION = "fbd6d90f38593ca961ea0a953599095f4ee6c7ed"
WAVES = "c19b6ace6bca5b93d8da8684848d067a1162c3c4"
FINAL = "6176c8c9dfec6ddf16a8bdadb1a3ca338a77c08b"


def git(*command):
    return subprocess.check_output(["git","-C",str(REPO),*command])


def locked(commit,relative):
    raw = git("show",commit+":"+(HERE/relative).relative_to(REPO).as_posix())
    report.require(raw==(HERE/relative).read_bytes(),"Changed frozen file "+relative)


def history():
    stages = [BASE,FIRST,REPAIR,INFILTRATION,WAVES,FINAL]
    for a,b in zip(stages,stages[1:]):
        git("merge-base","--is-ancestor",a,b)
    for commit,paths in ((BASE,["REGISTRATION.md","replication/P10-registration.json","replication/PROTOCOL.md"]),
                         (FIRST,["controls.json"]), (REPAIR,["supplemental.json"]),
                         (INFILTRATION,["ADDENDUM.md","replication/D-registration.json","replication/D-PROTOCOL.md"]),
                         (WAVES,["WAVES.md","replication/E-registration.json","replication/E-PROTOCOL.md",
                                 "replication/D-feasibility.json","extensions.json"]),
                         (FINAL,["nominations.json"])):
        for name in paths:
            locked(commit,name)
    commits = {"A1":FIRST,"B1":FIRST,"C1":FIRST,"A2":REPAIR,"E1":FINAL}
    for n in report.read(HERE/"nominations.json"):
        trial = n["field"]+str(n["attempt"])
        stem = ("wave-" if trial.startswith("E") else "")+trial
        commit = commits.pop(trial)
        lock = report.signed(HERE/"replication",stem,"freeze")
        stamp = git("show","-s","--format=%cI",commit).decode().strip()
        report.require(datetime.fromisoformat(stamp)<=datetime.fromisoformat(lock["utc"]),"Late proposal")
        locked(commit,n["proposal"])
        locked(commit,n["proposal"].replace("proposal.json","search.json.gz"))
    report.require(not commits,"Missing historical trial")
    for folder,commit in (("B-screen",INFILTRATION),("D-base",WAVES)):
        for file in ("proposal.json","search.json.gz"):
            locked(commit,"development/"+folder+"/"+file)


def run(quick=False):
    history()
    answer = report.compute()
    report.require(report.read(HERE/"report.json")==answer,"Dashboard disagrees with reviewers")
    steps = [("replication","reproduce.py",["--signatures-only"] if quick else [])]
    if not quick:
        steps.append(("prior","verify_review.py",[]))
    for directory,script,args in steps:
        subprocess.run([sys.executable,"-EsB",script,*args],cwd=HERE/directory,check=True)
    development.run(generate=not quick)
    report.require(answer["qualified"],"Fewer than three fields have two approvals")
    print("Verified the P10 record",answer["accepted_fields"],"among",answer["applications"],"applications.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick",action="store_true",help="Check signed results and development traces without refitting.")
    run(parser.parse_args().quick)
