"""Run the locked independent checker on one already retired P9 campaign."""
from pathlib import Path
import importlib.util
import argparse
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import challenges
import judge
import receipts


def controller(workspace):
    p = Path(workspace).resolve()/"verification/p9"
    sys.path.insert(0,str(p))
    sys.path.insert(0,str(Path(workspace).resolve()))
    spec = importlib.util.spec_from_file_location("p9_controller",p/"trial.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(cases,results,workspace):
    trial=controller(workspace)
    report=receipts.audit(cases,results,trial.source(),trial.IMAGE)
    report["controls"]=challenges.controls(cases)
    report["shortcuts"]=challenges.shortcuts(cases)
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("projects","results","workspace","output"):
        parser.add_argument(field,type=Path)
    a=parser.parse_args()
    result=run(judge.read(a.projects),a.results,a.workspace)
    judge.write(a.output,result)
    print("Candidate pass",result["passed"])
    print("Report SHA-256",judge.sha(a.output.read_bytes()))
    for f,d in result["families"].items():
        print(f,d["successes"],"both stages",d["critical"],"critical",d["first"],d["later"])

