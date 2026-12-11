"""Run finite normal historical D28/D30 reference cases and single-input controls."""

import argparse
import csv
import json
from pathlib import Path

from central.sample import digest, execute


HERE = Path(__file__).resolve().parent
HIST = HERE.parents[1] / "phase1"
PROTOCOL = HERE / "normal_protocol.json"


def sample(domain, model):
    if domain=="D28":
        import final_redesign
        design=final_redesign.build_candidate("bcso",41)
        assert design["id"]=="bcso_G4_41"
        return [model.evaluate(design,"normal",7801,t=0,force_nolocal=x)
                for x in (False,True)], {"force_nolocal":[False,True]}
    name="G3_recovery_mesh"
    cfg=model.DESIGNS[name]
    if cfg["reserve_delay"]!=0 or not cfg["contagion_gate"]:
        raise ValueError("D30 native settings differ")
    rows=[]
    for delay in (0,1):
        cfg["reserve_delay"]=delay
        raw=model.simulate(name,"normal",240031,retain_events=True)
        audit=raw.pop("balance_audit")
        if len(audit)!=64 or not raw["total_money_conserved"] or raw["duplicate_finality"] or raw["negative_balances"]:
            raise ValueError("D30 normal ledger checks failed")
        raw["terminal_reserve_usd"]=audit[-1]["total_reserve_usd"]
        raw["legitimate_finalized"]=raw["settled"]-raw["fraud_settled"]
        rows.append(raw)
    return rows,{"reserve_delay_intervals":[0,1]}


def original(domain):
    if domain=="D28":
        p=HIST/"telecom/results/snapshots.csv"
        with p.open(newline="") as f:
            case=next(r for r in csv.DictReader(f) if (r["design"],r["event"],r["seed"],r["time_h"])==
                      ("bcso_G4_41","normal","7801","0"))
    else:
        p=HIST/"settlement/results/seed_240031.json"
        case=next(r for r in json.loads(p.read_bytes()) if (r["architecture"],r["scenario"],r["signal"])==
                  ("G3_recovery_mesh","normal","consortium"))
    return case,digest(p.read_bytes())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("domain",choices=["D28","D30"])
    p.add_argument("output",type=Path)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    r=execute(a.bundle,a.domain,sample_function=sample,protocol=PROTOCOL,
              seed=json.loads(PROTOCOL.read_bytes())[a.domain]["seed"])
    archive,identity=original(a.domain)
    errors={k:abs(float(v)-float(archive[k])) for k,v in r["reference"].items() if k in archive}
    if len(errors)!=len(r["reference"]) or any(v>1e-8 for v in errors.values()):
        raise ValueError(f"Historical numeric reference mismatch: {errors}")
    r["archived_reference"]=dict(source_sha256=identity,compared_numeric_fields=len(errors),
                                 maximum_absolute_difference=max(errors.values()))
    if a.verify:
        if json.loads(a.output.read_bytes())!=r:
            raise ValueError("Normal replay differs")
    else:
        a.output.parent.mkdir(exist_ok=True,parents=True)
        a.output.write_bytes((json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
    print(a.domain,len(errors),"archived reference fields matched")
