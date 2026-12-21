"""Produce a deterministic, versionable nomination, without access to examiner code or answers."""
import argparse
import gzip
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
sys.path.insert(0,str(HERE.parents[1]))
from bridge.continuum.discovery.graph import content, identity
from bridge.continuum.discovery.proposals import propose
from verification.p10.instruments import observations


def nominate(key,extra=None):
    packets = [observations(key,n,shift) for n,shift in [(241,0.),(1109,.2),(16381,.37)]]
    hypothesis,ledger = propose(*packets,extra=extra)
    return hypothesis,ledger


def persist(folder,hypothesis,ledger):
    folder.mkdir(parents=True,exist_ok=False)
    (folder/"search.json.gz").write_bytes(gzip.compress(content(ledger),mtime=0))
    (folder/"proposal.json").write_bytes(content(hypothesis)+b"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("field",choices=tuple("ABCDE"))
    parser.add_argument("--out",required=True,type=Path)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument("--expand",action="store_true",help="Search mutations around the strongest structures.")
    modes.add_argument("--balance",action="store_true",help="Infer leading powers at each end.")
    args=parser.parse_args()
    from bridge.continuum.discovery.mutations import expand
    from bridge.continuum.discovery.balances import balances
    proposal,ledger = nominate(args.field,extra=expand if args.expand else balances if args.balance else None)
    persist(args.out,proposal,ledger)
    print(args.field,len(ledger["search"]),identity(proposal),proposal["development"])
