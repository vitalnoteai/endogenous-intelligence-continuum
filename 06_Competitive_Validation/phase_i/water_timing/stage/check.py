"""Cross resource timing with productive conversion, keeping all observations."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
import statistics
from run_stage import HERE, P, weights


def need(ok):
    if not ok:
        raise ValueError("D25 stage audit failed")


def summary(values):
    avg = statistics.mean(values)
    half = 2.093024054408263*statistics.stdev(values)/math.sqrt(len(values))
    return dict(mean=avg,paired_95_interval=[avg-half,avg+half])


def check():
    raw = gzip.decompress((HERE/"daily.json.gz").read_bytes())
    sha = hashlib.sha256(raw).hexdigest()
    need(sha=="030a8704c63c27173a5bc4f0e20f3fb6ec84e29de76d9a81c701dfeee35c6f54")
    src = json.loads(raw)
    need(src["protocol"]==hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest())
    prior = json.loads(gzip.decompress((HERE.parent/"observations.json.gz").read_bytes()))
    need(src["kernel"]==prior["kernel_sha256"])
    anchors = {x["seed"]:x for x in prior["cases"]}
    by_seed = {}
    seeds = [i for part in ("prior","fresh") for i in range(P[part][0],P[part][1]+1)]
    for (seed,arm),x in zip(itertools.product(seeds,P["arms"]),src["records"],strict=True):
        need((seed,arm)==(x["seed"],x["arm"]) and len(x["growth"])==len(x["daily"])==150)
        if seed in anchors and arm!="permuted":
            need(anchors[seed]["weather_sha256"]==x["weather"] and
                 abs(x["yield_t_ha"]-anchors[seed]["arms"][arm]["summary"]["yield_t_ha"])<1e-9)
        w = weights(seed)
        yields = {k:10.9*src["area"]*math.sumprod(x["growth"],v)/sum(v) for k,v in w.items()}
        need(abs(yields["native"]-x["yield_t_ha"])<1e-9 and abs(yields["uniform"]-x["uniform"])<1e-9)
        opening = 175000.
        target = w["native" if arm=="calendar" else arm]
        for i,(used,request,delivery,closing) in enumerate(x["daily"]):
            rate = 3600 if arm=="native" else opening*target[i]/sum(target[i:])
            need(-.001<=used<=min(rate,opening,3600)+.002 and abs(opening-used-closing)<.002
                 and -.001<=delivery<=request+.001)
            opening=closing
        need(abs(175000-opening-x["water_m3"])<.002 and abs(x["water_balance_residual_m3"])<1e-6)
        by_seed.setdefault(seed,{})[arm] = dict(weather=x["weather"],yields=yields,water=x["water_m3"],
            energy=x["energy_kwh"],soil=x["final_soil_m3"],unmet_days=sum(q-v>1 for _,q,v,_ in x["daily"]),
            deficit=x["irrigation_request_m3"]*(1-x["irrigation_fulfillment_frac"]))
    results = {}
    for split in ("prior","fresh"):
        panel = [by_seed[i] for i in range(P[split][0],P[split][1]+1)]
        need(all(len({v["weather"] for v in c.values()})==1 for c in panel))
        def difference(c,k):
            return c["calendar"]["yields"][k]-c["reversed"]["yields"][k]
        effects = {k:summary([difference(c,k) for c in panel]) for k in P["profiles"]}
        interaction = summary([difference(c,"native")-difference(c,"reversed") for c in panel])
        protected = [all(s*(c["calendar"][q]-c["native"][q])<=1e-6
                         for q,s in [("water",1),("energy",1),("soil",-1),("unmet_days",1),("deficit",1)]) for c in panel]
        results[split] = dict(calendar_minus_reverse=effects,interaction=interaction,
                              stage_margin_pass=interaction["paired_95_interval"][0]>.1,
                              protected=sum(protected),calendar_minus_permuted=summary([
                                  c["calendar"]["yields"]["native"]-c["permuted"]["yields"]["native"] for c in panel]))
    return dict(payload=sha,summary=results,cases={str(k):v for k,v in by_seed.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    dest=HERE/"results.json"
    data=check()
    if parser.parse_args().write:
        dest.write_bytes((json.dumps(data,indent=2,allow_nan=False)+"\n").encode())
    need(json.loads(dest.read_bytes())==data)
    print(data["summary"]["fresh"])
