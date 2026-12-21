"""Reproduce the self-supervised search policy. Needs no reviewer or model data."""
import argparse
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.recovery import check
from verification.p11.blind import load
from bridge.continuum.self_repair.curriculum import learn


def train(write=False):
    settings=load(HERE/"subgoals_seed.json")
    policy=learn(incumbent=load(HERE/"policy.json")["active"],**settings)
    check("subgoals.json",policy,write)
    print("Intermediate computations retained",policy["previous"],"->",policy["kept"],"/",policy["count"])
    print("Proposed",policy["proposed"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    train(parser.parse_args().write)
