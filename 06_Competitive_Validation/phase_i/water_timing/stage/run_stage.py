"""Record realized daily growth and rerun the full kernel after removing stage valuation."""
import argparse
import gzip
import hashlib
import inspect
import json
from pathlib import Path
import random
import sys

HERE=Path(__file__).resolve().parent
P=json.loads((HERE/"protocol.json").read_bytes())


def weights(seed):
    w=[1.6 if 55<=i<=117 else .52 for i in range(150)]
    other=w.copy()
    random.Random(seed+3500).shuffle(other)
    return dict(native=w,uniform=[1.]*150,reversed=w[::-1],permuted=other)


def measure(bundle):
    sys.path.insert(0,str(HERE.parents[1]/"causal_experiments"))
    from run import native
    from common import fingerprint
    data=[]
    with native(bundle,"D25") as (m,reg):
        arch=m.ARCH[-1]
        text=inspect.getsource(m.run)
        for a,b in [("supply_well=min(arch.pump_m3_d,well_remaining)",
                     "supply_well=limit(d,arch.pump_m3_d,well_remaining)"),
                    ("yield_index+=growth*weight","save(d,float(growth.mean()))\n  yield_index+=growth*value[d]"),
                    ("totalweight=sum(1.6 if 55<=d<=117 else .52 for d in range(DAYS))","totalweight=sum(value)")]:
            if text.count(a)!=1:
                raise ValueError(a)
            text=text.replace(a,b)
        code=compile(text,"<stage intervention>","exec")
        for split in ("prior","fresh"):
            for seed in range(P[split][0],P[split][1]+1):
                weather=m.weather(seed,"normal")
                climates=fingerprint(weather)
                w=weights(seed)
                for arm in P["arms"]:
                    release=w["native" if arm=="calendar" else arm]
                    def limit(d,cap,stock):
                        return min(stock,cap) if arm=="native" else min(stock,cap,stock*release[d]/sum(release[d:]))
                    def run(profile):
                        growth=[]
                        scope=dict(vars(m),limit=limit,value=w[profile],save=lambda day,x:growth.append(x))
                        exec(code,scope)
                        return scope["run"](arch,weather,log=True),growth
                    result,growth=run("native")
                    alt,other=run("uniform")
                    if (result["trajectory"]!=alt["trajectory"] or growth!=other or fingerprint(weather)!=climates
                        or (arm=="native" and fingerprint(result)!=fingerprint(m.run(arch,weather,log=True)))):
                        raise ValueError("Physical path changed")
                    daily=[[r[k] for k in ["source_withdrawal_m3","water_request_m3","water_delivered_m3",
                            "well_remaining_m3"]] for r in result["trajectory"]]
                    data.append(dict(seed=seed,arm=arm,weather=climates,growth=growth,daily=daily,
                                     trajectory=fingerprint(result["trajectory"]),uniform=alt["yield_t_ha"],
                                     **{k:result[k] for k in ["yield_t_ha","energy_kwh","water_m3","final_soil_m3",
                                        "irrigation_request_m3","irrigation_fulfillment_frac","water_balance_residual_m3"]}))
        return dict(kernel=reg["registered_kernel_sha256"],area=arch.crop_area,records=data,
                    protocol=hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest())


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("archive",type=Path)
    ap.add_argument("--capture",type=Path)
    args=ap.parse_args()
    raw=json.dumps(measure(args.archive.resolve()),allow_nan=False,separators=(",",":")).encode()
    if args.capture:
        with args.capture.open("xb") as out:
            out.write(gzip.compress(raw,mtime=0))
    elif gzip.decompress((HERE/"daily.json.gz").read_bytes())!=raw:
        raise ValueError("Different stage result")
    print(hashlib.sha256(raw).hexdigest())
