"""Reproduce two matched pricing experiments on the authenticated original kernels."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from capture import METERS, observe, run_native
from bindings import shared_digest
from central.sample import execute

P = json.loads((HERE / "protocol.json").read_bytes())


def need(value, label):
    if not value:
        raise ValueError(label)


def measured(domain, model, invoke):
    snapshots = []
    result = observe(domain, model, invoke, snapshots)
    need(len(snapshots) == 1, "Expected one native terminal frame")
    return result[0], snapshots[0]


def transplant(model):
    data = []
    design = list(model.generated_designs())[-1]
    fields = {"stats.accepted_cost_usd": "USD", "infrastructure": "USD/year", "out.period_infrastructure_overhead_usd": "USD"}
    with patch.dict(METERS, {"D12": ("simulate", fields)}):
        for days in P["D12"]["nominal_cohort_days"]:
            work = model.generate_organs(P["seed"], n=P["D12"]["offer_count"], days=days)
            for multiplier in P["D12"]["variable_cost_multipliers"]:
                res, r = measured("D12", model, lambda: model.simulate(design, work, scenario="normal", cost_mult=multiplier))
                data.append(dict(days=days, multiplier=multiplier, workload_sha256=shared_digest(work),
                                 offer_span_days=(max(o.t for o in work)-min(o.t for o in work))/24,
                                 accepted_expense=r["stats.accepted_cost_usd"], annual=r["infrastructure"],
                                 overhead=r["out.period_infrastructure_overhead_usd"], total=res["total_cost_usd"],
                                 nominal_days_sensitivity=r["infrastructure"] * days / 365,
                                 physical={k: res[k] for k in ("authorized_accepted", "transplanted", "courier_km",
                                                "staff_hours", "machine_perfusion_hours", "mean_transit_h")}))
    return data


def port(model):
    data = []
    design = model.generate(*model.CONFIGS[-1])
    work = model.manifests(P["seed"])[0]
    prices = model.KWH_RATE, model.LABOR_RATE
    for power, labor in itertools.product(P["D22"]["electricity_rate_factors"], P["D22"]["labor_rate_factors"]):
        with patch.object(model, "KWH_RATE", prices[0] * power), patch.object(model, "LABOR_RATE", prices[1] * labor):
            res, r = measured("D22", model, lambda: model.simulate(design, work, disturbance=False, detail=True))
            data.append(dict(power_factor=power, labor_factor=labor, workload_sha256=shared_digest(work),
                             power_price=r["global.KWH_RATE"], labor_price=r["global.LABOR_RATE"], opex=r["opex"],
                             hours=r["terminal_labor_h"], kWh=r["elec_kwh"], discharged=r["discharged"],
                             departed=res["landside_departed_boxes"], tail_hours=model.TAIL, arrival_hours=model.T_END))
    return data


def equal(a, b):
    return math.isclose(a, b, rel_tol=P["numerical_tolerances"]["relative"],
                        abs_tol=P["numerical_tolerances"]["money_usd"])


def verify(result):
    rows = result["D12"]
    expected = itertools.product(P["D12"]["nominal_cohort_days"], P["D12"]["variable_cost_multipliers"])
    need([(r["days"], r["multiplier"]) for r in rows] == list(expected), "D12 incomplete")
    for r in rows:
        need(equal(r["total"], r["overhead"] + r["accepted_expense"]) and equal(r["overhead"], r["annual"] * 120 / 365)
             and equal(r["overhead"], rows[0]["overhead"]) and equal(r["nominal_days_sensitivity"], r["annual"] * r["days"] / 365), "D12 boundary")
    for a, b in (rows[:2], rows[2:]):
        need(a["workload_sha256"] == b["workload_sha256"] and a["physical"] == b["physical"] and
             equal(a["accepted_expense"] * b["multiplier"], b["accepted_expense"]), "D12 price pathway")
    rows = result["D22"]
    expected = itertools.product(P["D22"]["electricity_rate_factors"], P["D22"]["labor_rate_factors"])
    need([(r["power_factor"], r["labor_factor"]) for r in rows] == list(expected), "D22 incomplete")
    for r in rows:
        need(all(r[k] == rows[0][k] for k in ("workload_sha256", "kWh", "hours", "departed", "discharged")) and
             equal(r["opex"], r["hours"] * r["labor_price"] + r["kWh"] * r["power_price"] + 4.25 * r["discharged"]),
             "D22 matched resources or charges")
    need(equal(rows[0]["opex"] - rows[1]["opex"] - rows[2]["opex"] + rows[3]["opex"], 0), "D22 price interaction")


def run(bundle):
    with bundle.open("rb") as source:
        need(hashlib.file_digest(source, "sha256").hexdigest() == P["bundle_sha256"], "Unexpected owner bundle")
    result = {}
    for domain, observer in (("D12", transplant), ("D22", port)):
        def fixture(d, module):
            result[d] = observer(module)
            return [{"cell_count": len(result[d])}] * 2, {"pricing": True}
        identity = execute(bundle, domain, sample_function=fixture, protocol=HERE / "protocol.json", seed=P["seed"])
        need(identity["source_kernel_sha256"] == run_native.DOMAINS[domain]["kernel_sha256"], "Wrong kernel")
        result["protocol_sha256"] = identity["protocol_sha256"]
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bundle", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    destination = HERE / "results.json"
    if args.bundle:
        observations = run(args.bundle.resolve())
        if args.write:
            destination.write_bytes((json.dumps(observations, indent=2, allow_nan=False) + "\n").encode())
        else:
            need(observations == json.loads(destination.read_bytes()), "Re-execution differs")
    elif args.write:
        ap.error("--write requires --bundle")
    stored = json.loads(destination.read_bytes())
    need(stored["protocol_sha256"] == hashlib.sha256((HERE / "protocol.json").read_bytes()).hexdigest(), "Changed protocol")
    verify(stored)
    print("Eight matched pricing cells reconciled.")
