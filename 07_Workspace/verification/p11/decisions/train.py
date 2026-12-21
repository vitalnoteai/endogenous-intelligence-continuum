"""Synthesize a projection ranking, then test its frozen version on another graph stream."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from verification.p11.decisions.common import HERE,read,need,seal,encode
from bridge.continuum.finite.planning import learn,validate


def stage(mode,write=False):
    settings=read(HERE/"seeds.json")[mode]
    if mode=="learn":
        result=learn(**settings)
        print("Alternatives",len(result["ledger"]),"selected",result["proposal"],flush=True)
    else:
        result=validate(read(HERE/"learn.json"),**settings)
        print("Transfer",result["summary"],"retained",result["retained"],flush=True)
    path=HERE/(mode+".json")
    if write:
        seal(path,result)
    need(encode(result)==path.read_bytes(),"Different state for "+mode)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode",choices=["learn","validate"])
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    stage(args.mode,args.write)
