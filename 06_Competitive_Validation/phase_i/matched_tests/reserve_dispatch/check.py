"""Reconstruct both searches, the service flow, physical ceilings and paired intervals."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics
from types import SimpleNamespace

from reference import beam, exact, options

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol.json"
P = json.loads(PROTOCOL.read_bytes())
EPS = P["abs_tol"]


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def close(a, b):
    need(math.isclose(a, b, rel_tol=0, abs_tol=EPS), f"Flow mismatch {a}, {b}")


def validate_arm(row, arm, solutions):
    p = SimpleNamespace(**row["profile"])
    host = row[arm]["host"]
    need(0 < host["peak_bytes"] <= 2**31 and 0 < host["wall_s"] <= 120
         and 0 <= host["cpu_s"] <= 120 and host["affinity_mask"].bit_count() == 1, "Host budget")
    s = (0., 0., p.reserve_cap, 0.)
    totals = dict.fromkeys(("critical_exposure", "routine_exposure", "second_surge_exposure",
                            "critical_served", "routine_served", "mobilized", "recharged",
                            "burden_area", "score", "idle", "charge_loss"), 0.)
    trace = row[arm]["trace"]
    need(len(trace) == P["time_steps"], "Short horizon")
    gaps = []
    for t, (d, obs) in enumerate(zip(row["demands"], trace, strict=True)):
        forecast = [d] + row["nominal"][t+1:t+P["lookahead"]]
        key = (t, s)
        if key not in solutions:
            solutions[key] = exact(p, s, forecast, P["discount"])
        best, bound, visits, cuts = solutions[key]
        if arm == "exact":
            move = best
            need(obs["reference_search"] == [bound, visits, cuts], "Unverified exact search")
        else:
            move, cost = beam(p, s, forecast, P["discount"], P["native_beam_width"])
            need(cost >= bound - EPS and obs["reference_search"] is None, "Contradictory search bound")
            if cost > bound + EPS or move != best:
                gaps.append({"step": t, "beam_minus_minimum": cost-bound, "different_first_action": move != best})
        need(tuple(obs["action"]) == move, "Action differs from the declared solver")
        _, end, score, flow = next(a for a in options(p, s, d) if a[0] == move)
        for a, b in zip((*end, *flow, score), (*obs["closing"], *obs["service"], obs["score"]), strict=True):
            close(a, b)
        yc, yr, dc, dr, capacity = flow
        give, take = move
        idle = capacity + give - yc - yr - take
        need(idle >= -EPS and min(*end, *move, *flow) >= -EPS, "Negative work, resource or idle")
        close(obs["residual"], 0.)
        close(s[0]+d[0], yc+dc)
        close(s[1]+d[1], yr+dr)
        close(s[2]-give+p.charge_eff*take, end[2])
        close(s[2]+capacity-end[2], yc+yr+idle+(1-p.charge_eff)*take)
        close(s[3]*p.decay+p.burden_per_m*give, end[3])
        for k, v in (("critical_exposure", dc), ("routine_exposure", dr), ("critical_served", yc),
                     ("routine_served", yr), ("mobilized", give), ("recharged", p.charge_eff*take),
                     ("burden_area", end[3]), ("score", score), ("idle", idle), ("charge_loss", (1-p.charge_eff)*take)):
            totals[k] += v
        if 26 <= t < 30:
            totals["second_surge_exposure"] += dc
        s = end
    totals.update(final_queue=s[0]+s[1], final_reserve=s[2], final_burden=s[3])
    totals["fully_served_and_stock_restored"] = (
        (p.mode == "queued" or totals["critical_exposure"] + totals["routine_exposure"] <= EPS)
        and totals["final_queue"] <= EPS and s[2] >= p.reserve_cap - EPS)
    if arm == "native":
        totals["forecast_disagreements"] = gaps
    return totals


def bounds(row):
    p = SimpleNamespace(**row["profile"])
    demand = row["demands"]
    total = sum(c + r for c, r, _ in demand)
    source = sum(p.capacity * f for _, _, f in demand)
    # Even with zero wear and loss, closing stock cannot be consumed twice.
    result = {"offered": total, "source_at_zero_burden": source,
              "unavoidable_gap_full_restoration": max(0., total - source),
              "unavoidable_gap_if_stock_exhausted": max(0., total - source - p.reserve_cap)}
    if p.mode == "instantaneous":
        ceiling = [p.capacity * f + p.mobilize_cap for c, r, f in demand]
        result["critical_rate_gap"] = sum(max(0., d[0]-cap) for d, cap in zip(demand, ceiling))
        result["total_rate_gap"] = sum(max(0., d[0]+d[1]-cap) for d, cap in zip(demand, ceiling))
    return result


def paired(row):
    need(row["native"]["host"]["affinity_mask"] == row["exact"]["host"]["affinity_mask"], "Unequal CPUs")
    need(len(row["nominal"]) == P["time_steps"]+P["lookahead"]-1, "Incomplete scheduled information")
    p = SimpleNamespace(**row["profile"])
    for t, forecast in enumerate(row["nominal"]):
        surge = p.overload if (8 <= t < 11 or 26 <= t < 30) else 1.
        need(forecast == [p.base_critical*surge, p.base_routine, p.source_loss if 18 <= t < 21 else 1.],
             "Nominal forecast mismatch")
    solutions = {}
    a, b = [validate_arm(row, arm, solutions) for arm in ("native", "exact")]
    envelope = bounds(row)
    for result in (a, b):
        loss = result["final_queue"] if p.mode == "queued" else result["critical_exposure"]+result["routine_exposure"]
        need(loss >= envelope["unavoidable_gap_if_stock_exhausted"] - EPS, "Source lower bound violated")
        need(loss + p.reserve_cap-result["final_reserve"] >= envelope["unavoidable_gap_full_restoration"]-EPS,
             "Restoration lower bound violated")
        if p.mode == "instantaneous":
            need(loss >= envelope["total_rate_gap"] - EPS and
                 result["critical_exposure"] >= envelope["critical_rate_gap"] - EPS, "Rate lower bound violated")
    worse = [k for k in ("routine_exposure", "burden_area", "final_burden", "final_queue", "second_surge_exposure")
             if a[k] > b[k] + EPS]
    if a["final_reserve"] < b["final_reserve"]-EPS:
        worse.append("final_reserve")
    return {"seed": row["seed"], "native": a, "exact": b, "lower_bounds": envelope,
            "paired_advantage": b["critical_exposure"]-a["critical_exposure"],
            "native_protected_regressions": worse}


def analyze():
    raw = gzip.decompress((HERE / "measurements.json.gz").read_bytes())
    data = json.loads(raw)
    need(data["protocol_sha256"] == hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
         and data["solver_sha256"] == hashlib.sha256((HERE / "reference.py").read_bytes()).hexdigest(), "Freeze differs")
    need([(r["domain"], r["seed"]) for r in data["cases"]] == list(itertools.product(P["domains"], P["seeds"])),
         "Incomplete measurement panel")
    results = {}
    for d in P["domains"]:
        rows = [r for r in data["cases"] if r["domain"] == d]
        p = SimpleNamespace(**rows[0]["profile"])
        need(all(r["profile"] == vars(p) for r in rows) and p.base_critical == P["practical_margin"][d],
             "Profile differs")
        # Full enumeration on an observed five-step problem checks the branch-and-bound shortcut.
        forecast = [rows[0]["demands"][0], *rows[0]["nominal"][1:5]]
        start = (0., 0., p.reserve_cap, 0.)
        need(exact(p, start, forecast, .94)[:2] == exact(p, start, forecast, .94, prune=False)[:2],
             "Pruning changes minimizer")
        cases = [paired(r) for r in rows]
        values = [r["paired_advantage"] for r in cases]
        mean = statistics.mean(values)
        half = 2.200985160082949 * statistics.stdev(values) / math.sqrt(len(values))
        both = sum(all(r[k]["fully_served_and_stock_restored"] for k in ("native","exact")) for r in cases)
        blocked = sum(max(r["lower_bounds"]["unavoidable_gap_full_restoration"],
                          r["lower_bounds"].get("total_rate_gap",0.)) > EPS for r in cases)
        results[d] = {"unit": "request-hours" if d=="D02" else p.unit, "mean_advantage": mean,
                      "paired_95_interval": [mean-half, mean+half], "margin": P["practical_margin"][d],
                      "critical_margin_pass": mean-half > P["practical_margin"][d],
                      "all_protections_pass": all(not r["native_protected_regressions"] for r in cases),
                      "fully_served_stock_restored_pairs": both, "physical_impossibility_witnesses": blocked,
                      "strict_forecast_score_gaps": sum(g["beam_minus_minimum"]>EPS for r in cases
                                                       for g in r["native"]["forecast_disagreements"]),
                      "cases": cases}
    return {"measurement_payload_sha256": hashlib.sha256(raw).hexdigest(), "domains": results}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    result = analyze()
    path = HERE / "findings.json"
    if args.write:
        path.write_bytes((json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
    need(json.loads(path.read_bytes()) == result, "Stored dispatch results differ")
    for d, report in result["domains"].items():
        print(d, {k:v for k,v in report.items() if k != "cases"})
