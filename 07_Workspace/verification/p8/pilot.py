"""Separate planning exercise, never an assessment. Test the declared ceiling and prices."""
import argparse
from collections import Counter
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import (DOMAINS, ARMS, digest, durable, read, same, require, load_author,
                   key, validated_inputs, training, deploy)
from bridge.continuum import campaigns
from verification.paired import boundary, tail


def plan(author):
    tasks=validated_inputs(author.pilot(),16)
    result=dict(development=[],workloads=digest(tasks),groups=16,
                message="Planning only. Prices use the intended deployment population of 128.")
    def local(stage,jobs):
        return [getattr(campaigns,stage)(j) for j in jobs]
    previous=None
    for g in (1,2,3):
        dev=sorted(author.pilot_development(g),key=key)
        seal=training(g,previous,dev,author,local)
        require(seal["eligible"],"Planning veto.")
        rows=deploy(seal,tasks,author,local)
        metrics={}
        for f in DOMAINS:
            record=seal["domains"][f]
            totals={a:[] for a in ARMS}
            counts=Counter()
            for t,r in zip(tasks,rows,strict=True):
                if t["family"]!=f:
                    continue
                optimum=campaigns.best_setting(author.private_table(t))
                actual=digest(author.table(t))
                for name,v in r["arms"].items():
                    require(v["native"]["violations"]==0 and v["setting"]==optimum
                            and v["forecast"]==actual,"Planning service mismatch.")
                    totals[name].append(1+v["queries"])
                    counts[name]+=1
            credits={a:sum(totals[a])/16+units/128 for a,units in
                     zip(ARMS,(seal["universal"]["units"],record["prior"],record["cumulative"]),strict=True)}
            metrics[f]=dict(complete=dict(counts),credits=credits,
                            savings={a:1-credits["child"]/credits[a] for a in ARMS[:2]},
                            calibrated_site=record["site"],queries=len(record["proposal"]["program"]["probes"]))
        result["development"].append(dict(generation=g,seal=digest(seal),outcomes=metrics))
        previous=seal
    k=boundary(128,512)
    result["power"]=dict(M=512,n=128,required=k,interval=[129-k,k],
                         alternative=.81,directional=tail(128,k,.81))
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--source",type=Path,default=HERE/"author")
    parser.add_argument("--write",type=Path)
    args=parser.parse_args()
    result=plan(load_author(args.source))
    if args.write:
        durable(args.write,result)
    else:
        same(result,read(HERE/"planning"/"pilot.json"))
    for stage in result["development"]:
        values=stage["outcomes"].values()
        print("Pilot",stage["generation"],"minimum savings",min(v["savings"]["parent"] for v in values),
              "calibrated shots",Counter(v["queries"] for v in values))
    print(result["power"])
