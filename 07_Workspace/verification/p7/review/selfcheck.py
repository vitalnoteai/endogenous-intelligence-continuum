"""Public positive, null, censored and faulty P7 regrade controls."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import score
from reference import digest,rewrite,trace,partition,require,test,interval_rank,encode
from conventional import read

def denied(fn):
    try:
        fn()
    except ValueError:
        return True
    return False

def run():
    a=score.ANCESTOR
    change=dict(before=digest(a),priority="first",remove=[11],insert=[])
    child=rewrite(a,change)
    undo=dict(before=digest(child),priority="first",remove=[],insert=[11])
    tasks=[dict(classes=256,queries=42,rule=digest(a)) for _ in range(26)]
    effort=1536+26*43+22+2+1
    seal=dict(generation=1,parent=a,child=child,ancestor=a,child_memory=[768,768],
              parent_memory=[0,0],parent_fee=0,child_fee=(effort+383)//384,cumulative=effort,prior_units=0,
              eligible=True,proposal=dict(edit=change,units=effort,checks=dict(validation=True,audit=True),
                                         alternatives=[{},{}],trials=tasks,reversal=undo))
    plan=score.configuration(seal)
    # The two rows in each class have equal utility and winner.
    rows=[[i//512,i//2%256]+[0]*9+[i%2] for i in range(score.SIZE)]
    case=dict(family=score.FAMILIES[0],group=0,rows=rows,
              winners=[(i//2)%2 for i in range(score.SIZE)],regret=[16]*score.SIZE)
    record,times=score.replay(case,plan)
    healthy=score.summarize([(record,times)]*score.N)
    require(healthy["passed"] and len(healthy["tests"])==40,"positive score control failed")
    tied=deepcopy(record)
    for key in tied["arms"]:
        tied["arms"][key]=record["arms"]["parent_off" if "off" in key else "parent"]
    same={k:times["parent"] for k in times}
    require(not score.summarize([(tied,same)]*score.N)["passed"],"null claim advanced")
    n,m=score.N,score.M
    require(interval_rank(n,m)==40 and not test([1]*88+[0]*40,0,m)["passed"]
            and test([1]*89+[0]*39,0,m)["passed"],"confidence boundary")
    require(score.savings(None,None,False)==score.WORST and
            score.savings(128,None,False)==Fraction(3,4) and
            score.savings(128,None,True)==score.WORST and
            score.savings(None,128,True)==score.WORST,"imputed savings")
    require(denied(lambda:score.savings(100,0,False)),"zero denominator")
    require(score.reached([100,89,91,90,90],100)==16,"nonadjacent credit")
    require(denied(lambda:score.grade([case],seal,[record])),"omitted cases accepted")
    for malformed in ("absent","extra","reduced_fee","forged_trial","unqualified"):
        changed=deepcopy(seal)
        if malformed=="absent":
            changed["proposal"]["trials"].pop()
        elif malformed=="extra":
            changed["proposal"]["trials"][0]["queries"]=43
        elif malformed=="reduced_fee":
            changed["child_fee"]-=1
        elif malformed=="forged_trial":
            changed["proposal"]["trials"][0]["classes"]=20
        else:
            changed["eligible"]=False
        require(denied(lambda:score.configuration(changed)),"accepted "+malformed)
    for bad in ("missing_action","unpaid_probe","altered_schedule","bad_rival"):
        broken=deepcopy(record)
        ref=broken["arms"]["expanded"]
        if bad=="missing_action": ref["curve"].pop()
        if bad=="unpaid_probe": ref["queries"]+=1
        if bad=="altered_schedule": ref["schedule"]="0"*64
        if bad=="bad_rival": ref["curve"][1]=False
        require(denied(lambda:score.grade([case]*384,seal,[broken]*384)),"accepted "+bad)
    schedule=partition(rows,[0],False)
    require(trace(case,schedule,0,False)==[24576]*(len(schedule["order"])+1),"off condition retained knowledge")
    print("Positive, null, both censoring rules, adjacency, confidence and negative controls passed.")


if __name__=="__main__":
    run()
