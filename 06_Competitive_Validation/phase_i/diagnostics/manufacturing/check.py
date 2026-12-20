"""Verify the public order cohort and resource/cost identities without native code."""

import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent


def check(report, csv_bytes, protocol):
    if hashlib.sha256(csv_bytes).hexdigest()!=report["order_csv_sha256"]:
        raise ValueError("Order artifact digest mismatch")
    rows=list(csv.DictReader(io.StringIO(csv_bytes.decode())))
    seeds=protocol["frozen_seeds"]
    by_arm={(r["seed"],r["carriers"]):r for r in report["cases"]}
    if (len(rows)!=report["matched_orders"] or len({(r["seed"],r["order_id"]) for r in rows})!=len(rows)
            or len(by_arm)!=len(report["cases"]) or set(by_arm)!={(s,f) for s in seeds for f in (2,3)}
            or [r["seed"] for r in report["contrasts"]]!=seeds):
        raise ValueError("Cohort coverage failed")
    for seed,contrast in zip(seeds,report["contrasts"],strict=True):
        group=[r for r in rows if int(r["seed"])==seed]
        for fleet,label in ((3,"three"),(2,"two")):
            a=by_arm[seed,fleet]
            statuses,ends=[],[]
            waiting=0.0
            for r in group:
                arrival=float(r["arrival_min"])
                t=float(r[label+"_terminal_min"])
                disposition=r[label+"_terminal"]
                state="not_arrived" if arrival>480 else (disposition if t<=480 else "wip")
                if disposition not in ("shipped","scrap") or t<arrival or state!=r[label+"_at_close"]:
                    raise ValueError("Order time or disposition is inconsistent")
                if arrival<=480:
                    waiting+=max(0,t-480)
                statuses.append(state)
                ends.append(t)
            if (len(group)!=a["orders"] or any(statuses.count(k)!=v for k,v in a["cutoff"].items())
                    or a["clearance_min"]!=max(ends)
                    or not math.isclose(waiting,a["post_close_wip_minutes"],abs_tol=1e-7)):
                raise ValueError("Event-derived closure statistics differ")
            for state, field in (("shipped","total_good"),("scrap","total_scrap")):
                if sum(r[label+"_terminal"]==state for r in group)!=a[field]:
                    raise ValueError("Event-derived end states differ")
            cost=sum(a[k] for k in ("shift_material_usd","shift_labor_usd","shift_electricity_usd",
                                    "shift_allocated_capital_usd"))
            if not math.isclose(cost/a["cutoff"]["shipped"],a["shift_cost_per_good_usd"],abs_tol=1e-8):
                raise ValueError("Shift cost per good differs from the native cost components")
        three,two=by_arm[seed,3],by_arm[seed,2]
        changed=sorted(int(r["order_id"]) for r in group if r["three_terminal"]!=r["two_terminal"])
        crossed=sum(r["three_at_close"]=="shipped" and r["two_at_close"]=="wip" for r in group)
        reverse=sum(r["three_at_close"]=="wip" and r["two_at_close"]=="shipped" for r in group)
        if (changed!=contrast["changed_terminal_ids"] or crossed!=contrast["shipped_to_wip"]
                or reverse!=contrast["wip_to_shipped"] or three["workload_sha256"]!=two["workload_sha256"]
                or any(two[k]-three[k]!=v for k,v in contrast["two_minus_three"].items())):
            raise ValueError("Paired accounting differs")
    return len(rows)


if __name__=="__main__":
    report=json.loads((HERE/"results/report.json").read_bytes())
    policy=(HERE/"protocol.json").read_bytes()
    if hashlib.sha256(policy).hexdigest()!=report["protocol_sha256"]:
        raise ValueError("Protocol changed")
    count=check(report,gzip.decompress((HERE/"results/orders.csv.gz").read_bytes()),json.loads(policy))
    print(count,"matched order identities and both terminal event streams independently verified")
