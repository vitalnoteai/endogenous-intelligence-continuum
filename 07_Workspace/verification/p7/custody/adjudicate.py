"""Record a paired AI decision only after both independent reviewers have answered."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from custodian import HOME, sha, files, write, require, stamp

def adjudicate(g,custody,review):
    require(type(custody) is bool and type(review) is bool and 1<=g<=6,"Verdict")
    look=HOME/f"look-{g}"
    result=look/"results"
    require(not (result/"decision.json").exists() and not (look/"ADJUDICATED.json").exists(),"Already decided")
    prior=0 if g==1 else json.loads((HOME/f"look-{g-1}"/"ADJUDICATED.json").read_bytes())["decision"]["streak"]
    require(type(prior) is int and 0<=prior<3,"Stopped")
    retired=json.loads((look/"RETIRED.json").read_bytes())
    require(retired["exit"]==0 and retired["generation"]==g and retired["results"]==files(result),"Unsealed result")
    decision=dict(generation=g,seal=sha(result/"seal.json"),custody=custody,review=review,
                  streak=prior+1 if custody and review else 0)
    write(result/"decision.json",decision)
    write(look/"ADJUDICATED.json",dict(utc=stamp(),decision=decision,sha256=sha(result/"decision.json")))
    return decision

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--generation",type=int,required=True)
    parser.add_argument("--custody",choices=("pass","hold"),required=True)
    parser.add_argument("--review",choices=("pass","hold"),required=True)
    args=parser.parse_args()
    print(json.dumps(adjudicate(args.generation,args.custody=="pass",args.review=="pass"),sort_keys=True))
