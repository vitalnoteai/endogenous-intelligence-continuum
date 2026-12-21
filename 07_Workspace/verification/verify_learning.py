"""Reproduce P5–P11 evidence offline with local Git history. P11 rechecks recorded model outputs."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]


def run(script,*args):
    print("Checking",script,flush=True)
    subprocess.run([sys.executable,"-IB",str(HERE/script),*map(str,args)],cwd=REPO,check=True)


def archived(script,commit,*args):
    with TemporaryDirectory() as temp:
        archive=Path(temp)/"source.zip"
        subprocess.run(["git","-C",str(REPO),"archive","--format=zip","-o",str(archive),commit,
                        "07_Workspace/bridge","07_Workspace/verification","07_Workspace/pilot_contract.py"],check=True)
        with zipfile.ZipFile(archive) as z:
            z.extractall(temp)
        run(script,"--workspace",Path(temp)/"07_Workspace",*args)


def audit(suffix,commit):
    location="p6/"+suffix+"custody/"
    run(location+"reproduce.py")
    archived(location+"audit.py",commit)


def main(phases):
    if 5 in phases:
        run("p5/author/verify_custody.py","--git",REPO,"--regenerate")
        run("p5/replay.py")
        run("p5/review/verify.py",HERE/"p5")
    if 6 in phases:
        audit("","691da0b98341ff54bc0d0973b6ab82fcf8803575")
        audit("supplemental/","c383174a653b762129e979bf06012be0293fc89c")
        run("p6/replay.py")
        run("p6/review/verify.py",HERE/"p6")
    if 7 in phases:
        run("p7/replay.py")
        archived("p7/custody/replay.py","9e545aff820a5fb1c5e4d57e56b0a8a156f896de","--planning")
        run("p7/review/verify.py",HERE/"p7")
    if 8 in phases:
        run("frozen_study.py")
        run("p8/pilot.py")
        run("p8/replay.py")
        archived("p8/custody/replay.py","d61d7fab4bb8a182a7fa454cec0005d7be93545e")
        run("p8/review/verify.py",HERE/"p8")
        run("p8/promotion.py")
        run("p8/report.py")
    if 9 in phases:
        run("p9/replay.py")
        for generation in (1,2,3):
            run("p9/custody/replay.py","--generation",generation)
        run("p9/review/verify.py",HERE/"p9")
        run("p9/report.py")
    if 10 in phases:
        run("p10/replay.py")
    if 11 in phases:
        run("p11/replay.py")
    print("Reproduced the requested experiments",sorted(set(phases)))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phases",nargs="+",type=int,choices=range(5,12),default=list(range(5,12)))
    main(parser.parse_args().phases)
