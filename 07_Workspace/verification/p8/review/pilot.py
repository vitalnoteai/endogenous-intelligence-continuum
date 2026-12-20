"""Planning-only qualification. Run previously frozen code on separate public pilot streams."""
import argparse
import hashlib
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from score import grade, write, brief, M, N, lower_rank
from laws import check, sha
from history import preparation

BASE_KERNEL = "0855e10ff1b8fb3a3f328df44ee44665f5677bda4fc1aba4f6b80d5e0064915e"


def power(q=.81):
    threshold = 1+N-lower_rank(N)
    p = sum(comb(N,j)*q**j*(1-q)**(N-j) for j in range(threshold))
    return dict(per_direction_alternative=q, strict_wins=threshold, power=1-p,
                union_bound_all_270=max(0,1-270*p), M=M)


def investigate(workspace, author_path, out):
    check(hashlib.sha256((workspace/"bridge/continuum/campaigns.py").read_bytes()).hexdigest()
          == BASE_KERNEL, "pilot kernel")
    sys.path.insert(0,str(workspace))
    from verification.p8 import trial
    from bridge.continuum import campaigns
    author = trial.load_author(author_path)
    tasks = sorted(author.pilot(),key=trial.key)
    print("Planning set",len(tasks),sha(tasks),flush=True)
    out.mkdir(parents=True, exist_ok=True)
    prices = []
    prior = None
    for g in (1,2,3):
        dev = sorted(author.pilot_development(g), key=trial.key)
        def local(name, jobs):
            return list(map(getattr(campaigns,name),jobs))
        seal = trial.training(g,prior,dev,author,local)
        write(out/f"{g}.seal.json",seal)
        check(seal["eligible"],"planning refusal")
        preparation(dev,seal,prior)
        records = trial.deploy(seal,tasks,author,local)
        write(out/f"{g}.records.json.gz",records)
        result = grade(tasks,seal,records,pilot=True,prior=prior)
        write(out/f"{g}.review.json.gz",result)
        brief(result)
        prices.append({name:dict(tests=v["tests"],ticks=v["raw"][0]["ticks"])
                       for name,v in result["families"].items()})
        prior = seal
        print("Planning complete",g,flush=True)
    write(out/"pilot.json",dict(design_power=power(), episodes_per_pass=len(tasks),
                                pilot=sha(tasks), planning=prices))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace",type=Path)
    parser.add_argument("source",type=Path)
    parser.add_argument("dest",type=Path)
    args = parser.parse_args()
    investigate(args.workspace.resolve(),args.source.resolve(),args.dest.resolve())

