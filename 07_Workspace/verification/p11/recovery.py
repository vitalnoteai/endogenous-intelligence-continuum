"""Post-freeze experiment separate from both reviewer suites. No external inference."""
import argparse
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from bridge.continuum.self_repair.fallback import propose,validate


def check(name,result,write):
    path=HERE/name
    if write:
        with path.open("xb") as f:
            f.write((json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    if json.loads(path.read_bytes())!=result:
        raise ValueError("Did not reproduce "+name)


def run(stage,write=False):
    record=json.loads((HERE/"policy.json").read_bytes())
    if stage=="propose":
        chosen=propose(record)
        check("proposal.json",chosen,write)
        print("Schedules",len(chosen["plans"]),"Selected",chosen["selected"])
        print("Retired recoveries",len(chosen["observed"]["gains"]),"losses",len(chosen["observed"]["losses"]))
    else:
        chosen=json.loads((HERE/"proposal.json").read_bytes())
        settings=json.loads((HERE/"confirmation.json").read_bytes())
        scores=validate(record,chosen,**settings)
        check("recovery.json",scores,write)
        print("Narrow",scores["single"]["passed"],"wide",scores["wider"]["passed"],
              "chosen",scores["composed"]["passed"],"retained",scores["retained_for_recovery"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("propose","validate"))
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    run(args.mode,args.write)
