"""A separate abstention experiment after the failed retry qualification."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.blind import load
from verification.p11.recovery import check
from bridge.continuum.self_repair.consensus import train,confirm


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("design","confirm"))
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    with ProcessPoolExecutor(max_workers=3) as pool:
        if args.stage=="design":
            result=train(load(HERE/"guard_proposal.json"),load(HERE/"subgoals.json"),
                         load(HERE/"guard_result.json"),pool.map)
            check("agreement_proposal.json",result,args.write)
            print("Designs",len(result["candidates"]),"quorum",result["policy"]["quorum"])
        else:
            result=confirm(load(HERE/"agreement_proposal.json"),mapper=pool.map,**load(HERE/"agreement_seed.json"))
            check("agreement_result.json",result,args.write)
            for k in ("initial","plurality","consensus"):
                print(k,result[k]["solved"],"solved",result[k]["new_errors"],"new errors",result[k]["visits"],"visits")
            print("Retained",result["retained"])


if __name__=="__main__":
    main()
