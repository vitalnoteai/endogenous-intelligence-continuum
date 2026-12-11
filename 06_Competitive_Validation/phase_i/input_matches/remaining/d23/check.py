"""Rebuild D23 paired contrasts from public matrices and native daily accounting."""

import argparse
from copy import deepcopy
import gzip
import hashlib
import json
import math
from pathlib import Path


HERE=Path(__file__).resolve().parent
PROTOCOL=HERE/"protocol.json"
SHORT=HERE.parent/"records/D23.json"
P=json.loads(PROTOCOL.read_bytes())
GATE=P["expected_first_different_day_zero_based"]
TOLERANCE=dict(abs_tol=1e-7,rel_tol=1e-10)
MATRIX_TOLERANCE=dict(abs_tol=1e-9,rel_tol=1e-10)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition,msg):
    if not condition:
        raise ValueError(msg)


def close(a,b):
    require(math.isclose(a,b,**TOLERANCE),f"Native identity differs: {a} vs {b}")


def elements(row):
    matrix=row["matrix"]
    require(row["dtype"]=="float64" and row["shape"]==[12,2],"Matrix representation differs")
    require(len(matrix)==12 and all(len(r)==2 for r in matrix),"Native matrix dimensions differ")
    flat=[x for r in matrix for x in r]
    require(all(type(x) is float and x>=0 and math.isfinite(x) for x in flat),"Invalid daily demand")
    return flat


def indexed_hash(row):
    # Match the pre-existing 18-day witness's public array and positional encoding.
    data=["list",[["list",r] for r in row["matrix"]]]
    item=["list",[row["day"],["array",row["dtype"],row["shape"],data]]]
    return sha(json.dumps(item,separators=(",",":"),allow_nan=False).encode())


def check_arm(arm):
    obs,daily,m=arm["observed"],arm["daily"],arm["summary"]
    require([x["day"] for x in obs]==list(range(P["days"])),"Witness positions differ")
    require([x["day"] for x in daily]==list(range(P["warmup"],P["days"])),"Native report horizon differs")
    previous=0
    errors=[]
    for x in obs:
        total=math.fsum(elements(x))
        close(previous,x["opening_backlog"])
        expected=previous+total-x["served"]
        close(expected,x["closing_backlog"])
        errors.append(abs(expected-x["closing_backlog"]))
        previous=x["closing_backlog"]
        if x["day"]>=P["warmup"]:
            y=daily[x["day"]-P["warmup"]]
            close(total,y["demand"])
            close(y["served"],x["served"])
            close(y["backlog"],previous)
            close(y["generalized_cost"],y["cash_cost"]+y["shortage_cost"]+520*y["waste"])
            close(y["shortage_cost"],58*previous)
    for f in ("demand","served","ontime","backlog","cash_cost","shortage_cost","waste","generalized_cost","energy_kwh"):
        close(math.fsum(y[f] for y in daily)/len(daily),m[f])
    close(min(1,m["served"]/m["demand"]),m["fill_rate"])
    close(min(1,m["ontime"]/m["demand"]),m["on_time_rate"])
    for raw,per in (("cash_cost","cash_per_served"),("generalized_cost","cost_per_served"),("energy_kwh","energy_per_served")):
        close(m[raw]/max(1,m["served"]),m[per])
    return max(errors)


def window(arm,start,end):
    rows=arm["observed"][start:end]
    report=dict(offered=math.fsum(v for x in rows for v in elements(x)),served=math.fsum(x["served"] for x in rows),
                opening_backlog=rows[0]["opening_backlog"],closing_backlog=rows[-1]["closing_backlog"])
    close(report["opening_backlog"]+report["offered"]-report["served"],report["closing_backlog"])
    if start>=P["warmup"]:
        for f in ("cash_cost","generalized_cost","shortage_cost","energy_kwh","ontime","waste"):
            report[f]=math.fsum(r[f] for r in arm["daily"] if start<=r["day"]<end)
        report.update(fill_fraction=report["served"]/report["offered"],
                      on_time_fraction=report["ontime"]/report["offered"],
                      cash_per_served=report["cash_cost"]/report["served"],
                      generalized_cost_per_served=report["generalized_cost"]/report["served"])
    return report


def analyze(record):
    short=json.loads(SHORT.read_bytes())
    require(record["protocol_sha256"]==sha(PROTOCOL.read_bytes()),"Protocol identity differs")
    for f in ("archive_sha256","kernel_sha256"):
        require(record[f]==P[f]==short[f],"Original source identity differs")
    a,b=(record["arms"][which] for which in ("reference","probe"))
    residual={arm:check_arm(record["arms"][arm]) for arm in P["overload"]}
    evidence=short["streams"]["offered_demand_matrix"]
    prefix={}
    for arm in P["overload"]:
        samples=evidence[arm]["ordered_samples"]
        require(len(samples)==18 and sha(json.dumps(samples,separators=(",",":")).encode())==evidence[arm]["sha256"],
                "Short-horizon sample hash differs")
        prefix[arm]=[indexed_hash(x) for x in record["arms"][arm]["observed"][:18]]==samples
    pairs=[]
    for i,(x,y) in enumerate(zip(a["observed"],b["observed"],strict=True)):
        expected=1.0 if i<GATE else P["overload"]["probe"]
        cells=list(zip(elements(x),elements(y),strict=True))
        pairs.append(dict(day=i,different=x["matrix"]!=y["matrix"],changed_cells=sum(u!=v for u,v in cells),
                          signed_difference=math.fsum(v-u for u,v in cells),
                          absolute_difference=math.fsum(abs(v-u) for u,v in cells),
                          service_difference=y["served"]-x["served"],
                          closing_backlog_difference=y["closing_backlog"]-x["closing_backlog"],
                          proportional=all(math.isclose(expected*u,v,**MATRIX_TOLERANCE) for u,v in cells),
                          max_absolute_proportionality_error=max(abs(v-expected*u) for u,v in cells),
                          effective_multipliers_agree=(x["effective_multiplier"]==1 and y["effective_multiplier"]==expected)))
    changed=[row["day"] for row in pairs if row["different"]]
    contrasts={}
    for name,(start,end) in P["windows_zero_based_half_open"].items():
        first=window(a,start,end)
        second=window(b,start,end)
        contrasts[name]=dict(reference=first,probe=second,probe_minus_reference={k:second[k]-v for k,v in first.items()})
    return dict(protocol_sha256=record["protocol_sha256"],short_witness_sha256=sha(SHORT.read_bytes()),
                short_prefix_matched=prefix,changed_days=changed,first_different_day=changed[0] if changed else None,
                multipliers_follow_gate=all(x["effective_multipliers_agree"] for x in pairs),
                all_matrices_proportional=all(x["proportional"] for x in pairs),
                timing_supported=bool(changed) and changed[0]==GATE and all(x["effective_multipliers_agree"] for x in pairs),
                max_absolute_daily_backlog_error=residual,windows=contrasts,daily_contrasts=pairs)


def controls(record):
    for key in ("closing_backlog","cash_cost","matrix"):
        arm=deepcopy(record["arms"]["reference"])
        if key=="cash_cost":
            arm["daily"][0]["cash_cost"]+=1
        elif key=="matrix":
            arm["observed"][0]["matrix"][0][0]+=1
        else:
            arm["observed"][0][key]+=1
        try:
            check_arm(arm)
        except ValueError:
            continue
        raise ValueError("Corruption accepted: "+key)
    altered=deepcopy(record)
    row=altered["arms"]["probe"]["observed"][0]
    row["matrix"][0],row["matrix"][1]=row["matrix"][1],row["matrix"][0]
    outcome=analyze(altered)
    require(not outcome["timing_supported"] and not outcome["all_matrices_proportional"]
            and not outcome["short_prefix_matched"]["probe"],"Silent cell shuffle escaped detection")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new",action="store_true")
    args=parser.parse_args()
    raw=gzip.decompress((HERE/"native.json.gz").read_bytes())
    data=json.loads(raw)
    info=analyze(data)
    controls(data)
    info["native_payload_sha256"]=sha(raw)
    report=(json.dumps(info,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    path=HERE/"findings.json"
    if args.write_new:
        with path.open("xb") as f:
            f.write(report)
    else:
        require(path.read_bytes()==report,"Derived contrasts differ")
    print("120 matrices, 110 reported daily rows, 4 corruption controls, first differing zero-based day",
          info["first_different_day"],"proportional",info["all_matrices_proportional"],"prefix",info["short_prefix_matched"])
