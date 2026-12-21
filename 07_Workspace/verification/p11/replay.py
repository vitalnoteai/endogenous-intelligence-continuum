"""Verify historical evidence without contacting a provider. An open decision can reproduce."""
import argparse
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.receipts import history,pin,replay_suite,need
from verification.p11.score import score,signed_tree
from verification.p11.recovery import check
from verification.p11.transfer import repeat
from verification.p11.reviews import summary

LOCAL="d1d5f88e24e0851eed4663575510f2501cd6f4de"
GUARD="dd516db08ce9aa8e18fdbeaaea37ad024b1f8ecb"
AGREEMENT="86ee4f0ce504191b858aeaac1859e73549592b24"
RETRY_AUDITS={
    "alpha":"9afa1ba9794b92d2ef0fa54a7a2fa52f58f3c5e575dac3200a6b423c921e9116",
    "beta":"843212e51d5bf85ab62daaebe8d4bf4b9c6ba18fdefe4152be5840201ca5145e",
}


def run(name,*args,isolated=True):
    script=HERE/name
    print("Checking",name,*args,flush=True)
    subprocess.run([sys.executable,"-IB" if isolated else "-B",script.name,*args],cwd=script.parent,check=True)


def freezes():
    history()
    folder=HERE.parents[1]/"bridge"/"continuum"/"self_repair"
    for name in ("curriculum.py","subgoals.py"):
        pin(LOCAL,folder/name)
    for name in ("subgoals.json","subgoals_seed.json","subgoals.py","transfer.py","FOLLOWUP.md"):
        pin(LOCAL,HERE/name)
    pin(GUARD,folder/"guard.py")
    for name in ("guard.py","guard_seed.json","guard_proposal.json","GUARD.md","validation.json"):
        pin(GUARD,HERE/name)
    pin(AGREEMENT,folder/"consensus.py")
    for name in ("consensus.py","agreement_seed.json","agreement_proposal.json","AGREEMENT.md","guard_result.json"):
        pin(AGREEMENT,HERE/name)


def primary():
    data=score()
    check("scores.json",data,False)
    need(not data["qualified"],"Inconsistent with the two signed vetoes")
    for tag in "AB":
        replay_suite(HERE/"runs"/tag)
    run("alpha/review/replay.py")
    # The signed audit imports the replay module from its own directory.
    run("alpha/review/audit.py",isolated=False)
    run("alpha/review/compare.py","../../beta/review/blind/A/grades.json","../../beta/review/blind/B/grades.json")
    run("alpha/review/blindB/check.py","../../../beta/review/private/key.json")
    run("beta/review/replay.py")
    print("Primary diagnostic",data["passed"],flush=True)


def main(quick):
    freezes()
    primary()
    check("transfer_scores.json",summary(),False)
    run("alpha/followup/replay.py","--beta","../../beta/followup")
    run("beta/followup/replay.py")
    for tag in "AB":
        repeat(HERE/"runs"/("extra"+tag))
    for reviewer,h in RETRY_AUDITS.items():
        signed_tree(reviewer,HERE/reviewer/"retry",h)
    run("alpha/retry/verify.py")
    run("alpha/retry/check.py")
    run("beta/retry/audit.py")
    if not quick:
        for script,args in (("train",()),("recovery",("propose",)),("recovery",("validate",)),
                            ("subgoals",()),("transfer",("synthetic",)),("guard",("design",)),("guard",("confirm",)),
                            ("consensus",("design",)),("consensus",("confirm",))):
            run(script+".py",*args)
    run("decisions/replay.py",*(["--quick"] if quick else []))
    print("P11 diagnostic reproduced. P11 remains open.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick",action="store_true",help="Skip regeneration of the synthetic practice campaigns.")
    main(parser.parse_args().quick)
