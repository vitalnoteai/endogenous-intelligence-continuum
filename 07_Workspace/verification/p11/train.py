"""Record a single frozen local policy and exact replay of its search."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from bridge.continuum.self_repair.practice import evolve


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    settings=json.loads((HERE/"practice.json").read_bytes())
    result=evolve(**settings)
    target=HERE/"policy.json"
    if args.write:
        with target.open("xb") as f:
            f.write((json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    if result!=json.loads(target.read_bytes()):
        raise ValueError("Search policy did not reproduce")
    print("Practice",result["ledger"][0]["passed"],max(r["passed"] for r in result["ledger"]))
    print("Transfer",result["before"]["passed"],result["after"]["passed"],result["active"])


if __name__=="__main__":
    main()
