"""Select recovery on retired self-practice and confirm on a separate stream."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from verification.p11.blind import load
from verification.p11.recovery import check
from bridge.continuum.self_repair.guard import design,confirm


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("design","confirm"))
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    with ProcessPoolExecutor(max_workers=3) as pool:
        if args.stage=="design":
            result=design(load(HERE/"subgoals.json"),load(HERE/"validation.json"),pool.map)
            check("guard_proposal.json",result,args.write)
        else:
            result=confirm(load(HERE/"guard_proposal.json"),mapper=pool.map,**load(HERE/"guard_seed.json"))
            check("guard_result.json",result,args.write)
        print("Abstentions",len(result["unresolved"]),"misleading fits",len(result["misleading"]))
        for row in result["strategies"]:
            print(row["passed"],"solved,",row["wrong_retries"],"wrong retries,",row["visits"],"visits")
        print("Selection",result["decision"],"retained",result.get("retained","pending"))


if __name__=="__main__":
    main()
