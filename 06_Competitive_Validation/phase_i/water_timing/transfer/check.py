"""Validate every daily flux and every paired weather-year contrast without AquaCrop."""
import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
import statistics
from schedule import schedule

HERE = Path(__file__).resolve().parent
P = json.loads((HERE/"protocol.json").read_bytes())
EPS = 1e-7


def require(ok):
    if not ok:
        raise ValueError("Incomplete or inconsistent crop record")


def inspect(y, name, a, weather):
    if "initialization_failure" in a:
        require("not enough growing degree days" in a["initialization_failure"])
        return {"failure":a["initialization_failure"]}
    plan = schedule(P,y,name,weather)
    require(abs(sum(plan)-175)<EPS and min(plan)>=0 and max(plan)<=3.6+EPS)
    store = a["opening"]
    err = 0.
    for t,row in enumerate(a["days"]):
        day,i,r,d,td,cr,g,e,tr,surface,soil,*_ = row
        require(day==t+1 and abs(i-(plan[t] if t<len(plan) else 0))<EPS)
        residual = store+weather[t][0]+i+cr+g-r-d-td-e-tr-surface-soil
        err = max(err,abs(residual))
        store = soil+surface
    days = a["days"]
    require(err<EPS and len(days)==a["harvest_step"]+1 and abs(days[-1][-1]-a["dry"])<EPS
            and abs(sum(d[1] for d in days)-a["irrigation"])<EPS)
    return dict(days=len(days),dry=a["dry"],irrigation=a["irrigation"],terminal=store,
                runoff=sum(d[2] for d in days),deep=sum(d[3] for d in days),
                after_last_application=len(days)-max(j+1 for j,d in enumerate(days) if d[1]>EPS),
                max_balance_error_mm=err,short_window=len(days)<P["window"])


def build():
    payload = gzip.decompress((HERE/"seasons.json.gz").read_bytes())
    sha = hashlib.sha256(payload).hexdigest()
    require(sha=="f538954460379a852217dd50bf332006322bf4ba8ff816e26b7960e67a0005a8")
    data = json.loads(payload)
    require(all(hashlib.sha256((HERE/f).read_bytes()).hexdigest()==h for f,h in data["code"].items()))
    cases = {}
    for (y,crop),case in zip(itertools.product(P["years"],P["profiles"]),data["cases"],strict=True):
        require((case["year"],case["crop"])==(y,crop) and list(case["arms"])==P["arms"])
        cases.setdefault(crop,{})[str(y)] = {k:inspect(y,k,a,data["weather"][str(y)]) for k,a in case["arms"].items()}
    rng = random.Random(8126)
    draws = [rng.choices(list(map(str,P["years"])),k=16) for _ in range(50000)]
    summaries = {}
    for crop,panel in cases.items():
        stats = {}
        for x,arms in (("calendar",P["arms"][:2]+P["arms"][3:5]),("feedback",["uniform","calendar"])):
            for k in arms:
                diffs,unmatched,violations,missing,short = {},[],[],[],[]
                for y,c in panel.items():
                    a,b = c[x],c[k]
                    if "failure" in a or "failure" in b:
                        missing.append(y)
                        continue
                    diffs[y] = a["dry"]-b["dry"]
                    if abs(a["irrigation"]-b["irrigation"])>EPS:
                        unmatched.append(y)
                    if a["short_window"] or b["short_window"]:
                        short.append(y)
                    if a["terminal"]+EPS<b["terminal"] or any(a[q]>b[q]+EPS for q in ("deep","runoff","irrigation")):
                        violations.append(y)
                sample = sorted(sum(v)/len(v) for draw in draws if (v:=[diffs[y] for y in draw if y in diffs]))
                idx = int(len(sample)*.025/12)
                stats[x+"_"+k] = dict(mean_t_ha=statistics.mean(diffs.values()),
                    simultaneous_interval=[sample[idx],sample[-idx-1]],missing=missing,
                    unequal_irrigation=unmatched,short=short,adverse_resources=violations,
                    eligible=not (missing or short or unmatched or violations) and sample[idx]>.1)
        summaries[crop]=stats
    return dict(payload=sha,paired=summaries,cases=cases)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result = build()
    path = HERE/"results.json"
    if args.write:
        path.write_bytes((json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    require(result==json.loads(path.read_bytes()))
    for c,values in result["paired"].items():
        for k,v in values.items():
            print(c,k,round(v["mean_t_ha"],3),[round(u,3) for u in v["simultaneous_interval"]],
                  len(v["unequal_irrigation"]),len(v["adverse_resources"]),v["eligible"])
