"""P7 independent paired curve reconstruction, censoring, control checks and decision."""
import argparse
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from conventional import read, encode
from p4_interpreter import exact, number, vector, require
from reference import digest, valid_rule, rewrite, partition, trace, test, interval_rank

M,N,SIZE,CAP,DELTA=2048,128,3072,512,4
FAMILIES=("D14","D22","D23")
POINTS=tuple(range(0,CAP+1,DELTA))
QUALITY=Fraction(1,4)
SAVING=Fraction(1,10)
BAND=Fraction(1,20)
WORST=Fraction(-513)
ANCESTOR=dict(version=1,features=list(range(12)),effects=["local-cache"],priority="first")
ARMS=("ancestor","parent","parent_off","parent_reset","child","child_off","child_reset",
      "neutral","expanded","removed","restored","parent_plus","child_minus","partition")
COMPARISONS=(("child","parent"),("child","ancestor"),("child","neutral"),("child","expanded"),
             ("child","removed"),("child_reset","parent_reset"),("child","parent_plus"),
             ("child_minus","parent"))
FEE_DIVISOR=384


def integer(x,lo=0):
    require(type(x) is int and x>=lo,"invalid counter")


def configuration(seal):
    number(seal["generation"],1,6)
    for key in ("ancestor","parent","child"):
        require(valid_rule(seal[key]), "not a canonical graph")
    require(seal["ancestor"]==ANCESTOR,"changed ancestor")
    for key in ("parent_memory","child_memory"):
        vector(seal[key],2)
        for v in seal[key]:
            integer(v)
    require(seal["parent_memory"][0]==seal["parent_memory"][1] and
            seal["child_memory"]==[v+768 for v in seal["parent_memory"]],
            "unregistered transfer of task knowledge")
    for key in ("prior_units","cumulative","parent_fee","child_fee"):
        integer(seal[key])
    p=seal["proposal"]
    require(seal["eligible"] is True and encode(p["checks"])==encode(dict(validation=True,audit=True)),
            "failed proposal entered assessment")
    expected=rewrite(seal["parent"],p["edit"])
    require(expected==seal["child"],"proposal differs from child")
    reverse=dict(before=digest(expected),remove=p["edit"]["insert"],insert=p["edit"]["remove"],
                 priority=seal["parent"]["priority"])
    require(rewrite(expected,reverse)==seal["parent"] and encode(p["reversal"])==encode(reverse),"non-reversible")
    require(type(p["trials"]) is list and p["trials"] and type(p["alternatives"]) is list,
            "missing development effort")
    require(0<len(p["alternatives"])<=24 and len(p["trials"])==22+2*len(p["alternatives"]),
            "omitted development trial or unexpected proposal count")
    for trial in p["trials"]:
        number(trial["queries"],1,42)
        require(type(trial["rule"]) is str and len(trial["rule"])==64,"invalid training rule seal")
        require(trial["queries"]==min(42,trial["classes"]),"unpaid development observation")
    cost=1536+sum(1+t["queries"] for t in p["trials"])+2*((256*255//2+SIZE-1)//SIZE)+len(p["alternatives"])+1
    integer(p["units"])
    require(p["units"]==cost and seal["cumulative"]==seal["prior_units"]+cost,"omitted training or fork")
    require(seal["child_fee"]==(seal["cumulative"]+FEE_DIVISOR-1)//FEE_DIVISOR and
            seal["parent_fee"]<=(seal["prior_units"]+FEE_DIVISOR-1)//FEE_DIVISOR and
            seal["child_fee"]+1<CAP,"training fee or total allowance exceeded")
    if seal["generation"]==1:
        require(seal["parent"]==ANCESTOR and seal["prior_units"]==seal["parent_fee"]==0 and
                seal["parent_memory"]==[0,0],
                "generation-one origin mismatch")
    def pole(k):
        v=seal[k+"_memory"]
        return int(v[1]>v[0])
    plan={}
    for arm in ARMS:
        inherited=arm in ("parent","parent_off","parent_reset")
        source=("ancestor" if arm=="ancestor" else "child" if arm in
                ("child","child_off","child_reset","restored","child_minus","partition") else "parent")
        fee=0 if arm=="ancestor" else seal["parent_fee" if inherited else "child_fee"]
        default=(0 if arm in ("ancestor","child_reset","parent_reset") else
                 pole("child") if arm in ("child","child_off","restored","parent_plus","partition") else pole("parent"))
        priority=seal["parent" if arm=="partition" else source]["priority"]
        plan[arm]=(tuple(seal[source]["features"]),arm=="expanded" or priority=="mass",
                   default,not arm.endswith("_off"),fee)
    return plan


def reached(curve,initial):
    for i in range(1,len(POINTS)):
        if max(curve[i-1],curve[i])*10<=9*initial:
            return POINTS[i]
    return None


def replay(case,plan):
    exact(case,("family","group","rows","winners","regret"))
    require(case["family"] in FAMILIES,"undeclared family")
    number(case["group"],0,N-1)
    for field in ("rows","winners","regret"):
        vector(case[field],SIZE)
    for row,winner,loss in zip(case["rows"],case["winners"],case["regret"],strict=True):
        vector(row,12)
        require(all(type(x) is int and 0<=x<=255 for x in row),"invalid categorical byte")
        number(winner,0,1)
        integer(loss,1)
    require(len({tuple(row) for row in case["rows"]})==SIZE and sum(case["winners"])==SIZE//2,
            "duplicate feature vector or unbalanced labels")
    cache,series,arms,times={},{},{},{}
    initial=sum(t*w for t,w in zip(case["winners"],case["regret"],strict=True))
    for arm,(features,expand,default,active,fee) in plan.items():
        # Neutral's per-column byte increment is a bijection, so it preserves identical classes.
        spec=features,expand
        if spec not in cache:
            schedule=partition(case["rows"],list(features),expand)
            cache[spec]=(schedule,digest(schedule))
        schedule,proof=cache[spec]
        key=spec,default,active
        if key not in series:
            series[key]=trace(case,schedule,default,active)
        source=series[key]
        def queries(t):
            return min(max(0,t-fee-1),len(schedule["order"]))
        curve=[source[queries(t)] for t in POINTS]
        arms[arm]=dict(curve=curve,schedule=proof,queries=queries(CAP))
        times[arm]=reached(curve,initial)
    return dict(family=case["family"],group=case["group"],arms=arms),times


def savings(child,parent,strict):
    if child is None or (strict and parent is None):
        return WORST
    base=CAP if parent is None else parent
    require(0<base<=CAP and 0<child<=CAP,"invalid resource denominator")
    return Fraction(base-child,base)


def summarize(batch):
    require(len(batch)==N,"wrong lineage count")
    stats={}
    curve=lambda arm,i:[Fraction(rec["arms"][arm]["curve"][i],SIZE) for rec,t in batch]
    times={arm:[t[arm] for rec,t in batch] for arm in ARMS}
    end={a:curve(a,-1) for a in ARMS}
    initial={a:curve(a,0) for a in ARMS}
    def mean(xs):
        return float(sum(xs)/len(xs))
    measurements={a:dict(initial=mean(initial[a]),final=mean(end[a]),
                         attained=N-times[a].count(None),
                         charged_queries=sum(rec["arms"][a]["queries"] for rec,t in batch),
                         hits=times[a]) for a in ARMS}
    def check(name,values,margin):
        stats[name]=test(values,margin,M)
    for child,parent in COMPARISONS:
        label=child+"_vs_"+parent
        check(label+"_quality",[x-y for x,y in zip(end[parent],end[child])],QUALITY)
        pairs=list(zip(times[child],times[parent]))
        linked=[savings(x,y,False) for x,y in pairs if x is not None and y is not None]
        check(label+"_savings",[savings(x,y,False) for x,y in pairs],SAVING)
        stats[label+"_savings"].update(
            joint_successes=len(linked), child_misses=sum(x is None for x,y in pairs),
            reference_misses=sum(y is None for x,y in pairs),
            paired_success_mean=mean(linked) if linked else None)
        check(label+"_sensitivity",[savings(x,y,True) for x,y in pairs],SAVING)
        check(label+"_attainment",[int(x is not None)-int(y is not None) for x,y in pairs],-BAND)
    check("incremental_update_gain",[(a-b)-(c-d) for a,b,c,d in zip(
        end["child_off"],end["child"],end["parent_off"],end["parent"])],QUALITY)
    check("removal_erases_gain",[x-y for x,y in zip(end["removed"],end["parent"])],-QUALITY)
    for a,b in (("child","restored"),("restored","child")):
        check(a+"_minus_"+b,[x-y for x,y in zip(end[a],end[b])],-QUALITY/2)
    # Hold the cumulative charge fixed for memory-only swaps.
    for a,b in (("parent_plus","removed"),("removed","parent_plus"),
                ("child_minus","child"),("child","child_minus")):
        check(a+"_minus_"+b+"_memory_only",[x-y for x,y in zip(end[a],end[b])],-QUALITY/2)
    for on,off in (("parent","parent_off"),("child","child_off")):
        for r,_ in batch:
            x,y=r["arms"][on],r["arms"][off]
            require(x["schedule"]==y["schedule"] and x["queries"]==y["queries"] and
                    len(set(y["curve"]))==1 and x["curve"][0]==y["curve"][0],
                    "off-policy access, charge, or inference changed")
    for r,_ in batch:
        a=r["arms"]
        require(a["child"]==a["restored"] and a["parent"]["schedule"]==a["removed"]["schedule"],
                "restoration or removal differed")
    needed={arm for pair in COMPARISONS for arm in pair}|{"restored"}
    failed=[k for k,v in stats.items() if not v["passed"]]
    inadequate=sorted(k for k in needed if measurements[k]["attained"]*10<9*N)
    return dict(passed=not failed and not inadequate,tests=stats,arms=measurements,
                failed=failed,inadequate=inadequate)


def grade(tasks,seal,records):
    plan=configuration(seal)
    vector(tasks,len(FAMILIES)*N)
    vector(records,len(tasks))
    by_family=defaultdict(dict)
    for i,(case,row) in enumerate(zip(tasks,records,strict=True)):
        expected,when=replay(case,plan)
        require(encode(expected)==encode(row),f"row {i} differs from independent curve, charge or schedule")
        d,j=case["family"],case["group"]
        require(j not in by_family[d],"repeated task")
        by_family[d][j]=(row,when)
    results={}
    for d in FAMILIES:
        require(set(by_family[d])==set(range(N)),"incomplete domain")
        results[d]=summarize([by_family[d][i] for i in range(N)])
    count=sum(len(r["tests"]) for r in results.values())
    require(6*count<=M,"comparison budget")
    return dict(passed=all(r["passed"] for r in results.values()),generation=seal["generation"],
                families=results,n=N,M=M,directions=count,ranks=[interval_rank(N,M),N+1-interval_rank(N,M)],
                clocks=POINTS,fee=seal["child_fee"],parent_fee=seal["parent_fee"],
                schedule_sha=digest(records),seal_sha=digest(seal))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tasks",type=Path)
    p.add_argument("seal",type=Path)
    p.add_argument("records",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    result=grade(read(args.tasks),read(args.seal),read(args.records))
    args.out.write_bytes(encode(result))
    print("PASS" if result["passed"] else "HOLD",result["generation"],result["directions"])
    if not result["passed"]:
        raise SystemExit(1)
