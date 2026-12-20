"""Build the domain-by-campaign evidence index from raw matched workloads."""
import argparse
import csv
from fractions import Fraction
import io
import json
from pathlib import Path
from statistics import median
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import DOMAINS, ARMS, check_decision, digest, filehash, policy, read, require, same
from promotion import transition
from bridge.continuum.service_campaign import NAMES
from verification.paired import contrast

REFERENCES=("original","parent","external")
PRICES=(*ARMS,"external")
ORIGIN="d61d7fab4bb8a182a7fa454cec0005d7be93545e"


def evidence(g,f,d,review,submitted,seal,prior,units):
    require(d["unit"]==units[f] and len(d["raw"])==128,"Missing physical unit or workload.")
    group_credits=[]
    values=[]
    charges=d["design"]["fees"]
    fees=seal["domains"][f]
    same(charges,dict(original=33,parent=fees["prior"],child=fees["cumulative"],external=0))
    adaptive=[]
    for i,item in enumerate(d["raw"]):
        require(i==item["group"] and len(item["sites"])==3,"Missing or repeated site.")
        ticks=dict(charges)
        multiple=0
        for s,episode in enumerate(item["sites"]):
            r=submitted[i*3+s]
            same([r["family"],r["group"],r["site"]],[f,i,s])
            native=episode["native"]
            require(native["unit"]==units[f] and native["violations"]==0 and native["denominator"]>0,
                    "Invalid native measurement.")
            values.append(Fraction(native["numerator"],native["denominator"]))
            multiple+=1+len(episode["adaptive"])
            for arm in ARMS:
                a=r["arms"][arm]
                same([a["native"],a["artifact"],a["setting"],a["forecast"]],
                     [native,episode["artifact"],episode["external"]["setting"],episode["external"]["forecast"]])
                require(a["queries"]==len(policy(seal,r,arm)["probes"]),"Wrong number of paid measurements.")
                ticks[arm]+=128*(a["queries"]+1)
            ticks["external"]+=128*(episode["external"]["queries"]+1)
        adaptive.append(multiple)
        same(ticks,item["ticks"])
        group_credits.append(ticks)
    site=fees["site"]
    row=dict(domain=f,service=NAMES[DOMAINS.index(f)].split(" · ")[1],campaign=g,
             mechanism="D02-D04" if f in ("D02","D03","D04") else f,
             calibrated_site=site+1,attempted_groups=128,valid_groups=len(group_credits),
             attempted_services=384,complete_optimal_services=len(values),violations=0,omissions=0,
             unit=units[f],mean_native_per_episode=float(sum(values)/len(values)),
             native_difference=0,preparation=fees["cumulative"],new_site_probes=len(fees["proposal"]["program"]["probes"]),
             adaptive_median=median(adaptive),adaptive_min=min(adaptive),adaptive_max=max(adaptive))
    for arm in PRICES:
        total=sum(x[arm] for x in group_credits)
        require(total==d["prices_in_128ths"][arm],"Changed cost ledger.")
        row[arm+"_credits"]=total/(128*128)
    for ref in REFERENCES:
        diffs=[(w[ref]-w["child"])/w[ref] for w in group_credits]
        test=contrast(diffs,-.05 if ref=="external" else .10,512)
        witness=d["tests"][ref]
        same([test["wins"],test["median"],test["interval"],test["pass_test"]],
             [witness["wins"],witness["median"],witness["interval"],witness["passed"]])
        require(test["pass_test"] and abs(test["tail"]-witness["p"])<1e-16,"Direction failed.")
        row.update({ref+"_saving":test["median"],ref+"_lower":test["interval"][0],
                    ref+"_upper":test["interval"][1],ref+"_strict":test["wins"],ref+"_p":witness["p"]})
    require(d["passed"] is True and d["complete_at_exact_optimum"]==384,"Service not approved.")
    row.update(decision="demonstrated",repair_owner="EIC service engineering",contract="planning/contracts-"+
               ("01-10" if f<="D10" else "11-20" if f<="D20" else "21-30")+".md",
               amendment="planning/separation.md" if f in ("D01","D26") else "",
               baseline=ORIGIN,original_program=digest(seal["universal"]["program"]),
               parent_version=digest(fees["parent"]),version=digest(fees["child"]),
               predecessor=digest(prior),solver=read(HERE/"planning"/"grade-lock.json")["independent.py"],
               seal=review["seal"],lineages="results/"+str(g)+"/held.json",
               receipts="results/"+str(g)+"/records.json.gz",
               independent="review/evidence/"+str(g)+".review.json.gz")
    return row


def build(root):
    units=read(root/"planning"/"units.json")
    previous=None
    rows=[]
    for g in range(1,4):
        folder=root/"results"/str(g)
        seal=check_decision(folder,g)
        transition(previous,seal)
        review=read(root/"review"/"evidence"/f"{g}.review.json.gz")
        require(review["seal"]==filehash(folder/"seal.json") and review["generation"]==g
                and review["passed"] is True and review["n"]==128 and review["M"]==512
                and review["planning"] is False and set(review["families"])==set(DOMAINS),
                "Grader disagrees or wrong campaign.")
        submissions=read(folder/"records.json.gz")
        require(len(submissions)==11520,"Wrong submission count.")
        for j,f in enumerate(DOMAINS):
            rows.append(evidence(g,f,review["families"][f],review,submissions[j*384:(j+1)*384],seal,previous,units))
        previous=seal
    return sorted(rows,key=lambda r:(r["domain"],r["campaign"]))


def files(rows):
    buffer=io.StringIO()
    writer=csv.DictWriter(buffer,fieldnames=rows[0].keys(),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    matrix=["# P8 · All 90 decisions","",
            "[Full results](RESULTS.md) · [Raw references, costs, effects and intervals](decisions.csv)","",
            "Each cell shows the percentage saved over the preceding EIC planner, including preparation. "
            "Each row covers three fresh sets of 128 paired workloads with three installations each. "
            "The qualifying lower bound had to exceed 10% in every cell. Charges are fixed at each layout, "
            "so the conditional interval has the same endpoints. The last column uses the original EIC planner as reference.","",
            "| Service | Campaign 1 | Campaign 2 | Campaign 3 | Final vs original |",
            "| --- | ---: | ---: | ---: | ---: |"]
    compact={}
    for f,name in zip(DOMAINS,NAMES,strict=True):
        group=[r for r in rows if r["domain"]==f]
        same([r["campaign"] for r in group],[1,2,3])
        cells=[r["parent_saving"] for r in group]+[group[-1]["original_saving"]]
        matrix.append("| "+name+" | "+" | ".join(f"{v:.2%}" for v in cells)+" |")
        compact[f]=[{k:r[k] for k in ("campaign","service","calibrated_site","child_credits","parent_credits",
                     "original_credits","external_credits","parent_saving","original_saving","external_saving",
                     "decision","complete_optimal_services","seal")} for r in group]
    return {"decisions.csv":buffer.getvalue(),"MATRIX.md":"\n".join(matrix)+"\n",
            "summary.json":json.dumps(compact,sort_keys=True,separators=(",",":"))+"\n"}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    rows=build(HERE)
    for filename,report in files(rows).items():
        path=HERE/filename
        if args.write:
            path.write_bytes(report.encode())
        require(path.read_bytes()==report.encode(),"Report differs from independent record.")
    for g in range(1,4):
        stage=[r for r in rows if r["campaign"]==g]
        print(g,len(stage),"decisions",sum(r["complete_optimal_services"] for r in stage),"episodes")
        for key in ("parent_saving","original_saving","external_saving","child_credits","adaptive_median"):
            print(key,min(r[key] for r in stage),max(r[key] for r in stage))
