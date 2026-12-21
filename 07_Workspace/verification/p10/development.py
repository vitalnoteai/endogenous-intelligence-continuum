"""Recreate anonymous observations, all attempted fits, selection and pre-test predictions."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import os
import sys
HERE=Path(__file__).resolve().parent
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
sys.path.insert(0,str(HERE.parents[1]))

from verification.p10.nominate import nominate
from verification.p10.instruments import observations
from bridge.continuum.discovery.graph import content, cost, eligible, identity
from bridge.continuum.discovery.mutations import expand
from bridge.continuum.discovery.balances import balances
from bridge.continuum.discovery.proposals import challenge


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_run(name,extra=None,generate=False):
    folder = HERE/"development"/name
    key = name[0]
    raw = (folder/"proposal.json").read_bytes()
    hypothesis = json.loads(raw)
    blob = gzip.decompress((folder/"search.json.gz").read_bytes())
    ledger = json.loads(blob)
    packets = [observations(key,n,shift) for n,shift in [(241,0.),(1109,.2),(16381,.37)]]
    require(list(map(identity,packets))==ledger["inputs"],"Development data changed")
    require(ledger["limits"]==packets[0]["limits"],"Budget changed")
    require({identity(v):v for v in ledger["models"].values()}==ledger["models"],"Structure changed")
    require({v["model"] for v in ledger["search"]}==set(ledger["models"]),"Trial missing")
    finalists = ledger["finalists"]
    for trial in finalists:
        require(trial["model"] in ledger["models"],"Unsearched trial")
        require(eligible(trial["nodes"],ledger["limits"]),"Budget violation")
        require(challenge(trial["nodes"],packets[2])==trial["evidence"],"Development witness changed")
    winner = min(finalists,key=lambda f:(f["evidence"]["error"],f["evidence"]["single"],cost(f["nodes"])["ops"]))
    require(hypothesis["nodes"]==winner["nodes"] and hypothesis["model"]==winner["model"] and
            hypothesis["development"]==winner["evidence"],"Winner changed")
    require(hypothesis["predicted_upper"]==winner["evidence"]["error"]*1.02+1e-12,"Prediction changed")
    if generate:
        fresh,repeated = nominate(key,extra=extra)
        require(content(fresh)+b"\n"==raw,"Failed to regenerate "+name)
        require(content(repeated)==blob,"Failed to regenerate ledger "+name)
    print(name,len(ledger["search"]),"structures",len(finalists),"finalists",flush=True)
    return hashlib.sha256(raw).hexdigest()


def run(generate=False):
    tried = {}
    for name,extra in (("A",None),("B",None),("C",None),("A2",expand),
                       ("B-screen",expand),("D-base",None),("E",balances)):
        tried[name] = verify_run(name,extra,generate)
    require(tried["B-screen"]==tried["B"],"Unsubmitted duplicate changed")
    return tried


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate",action="store_true",help="Re-run the full search and compare raw ledgers.")
    run(parser.parse_args().generate)
