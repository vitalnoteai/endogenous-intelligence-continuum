"""Offline paired audit of the preregistered D14 dispatch experiment. Standard library only."""
import argparse
from collections import Counter
from copy import deepcopy
import gzip
import hashlib
from itertools import product
import json
from math import ceil, fsum, isfinite
from pathlib import Path
from statistics import median, pstdev

from dispatch import project, slot_bound, slots

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())
EPS = 1e-7
ARMS = ("equal", "packed", "projected")
ELIGIBLE = {"changed", "already_minimal", "integer_or_ambiguous", "ambiguous_count",
            "roundoff", "ambiguous_bound", "fallback"}


def require(test, why):
    if not test:
        raise ValueError(why)


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def file_sha(name):
    return hashlib.sha256((HERE / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def close(a, b, why):
    require(abs(a - b) <= EPS, why)


def episodes(rows):
    result = []
    t = 0
    while t < len(rows):
        if not rows[t][12]:
            t += 1
            continue
        start = t
        while t < len(rows) and rows[t][12]:
            t += 1
        clear = None if t == len(rows) else t
        status, duration, observed = "fault_ongoing", None, 0.
        if clear is not None:
            end = next((i for i in range(t, len(rows)) if rows[i][12]), len(rows))
            found = next((i for i in range(t-1, end) if rows[i][3] < 2), None)
            if found is not None:
                status, duration = "recovered", (found - t + 1) * 15.
                observed = duration
            else:
                status = "censored_horizon" if end == len(rows) else "censored_next_fault"
                observed = (end - t) * 15.
        result.append(dict(fault_start_step=start, clear_step=clear, status=status,
                           duration_minutes=duration, observed_minutes=observed))
    return result


def evaluate_arm(a, inputs, columns):
    rows, summary = a["rows"], a["summary"]
    require(len(rows) == P["steps"] and a["input_sha256"] == sha(inputs), "Incomplete or unmatched")
    require(sha([dict(zip(columns[:25], r[:25], strict=True)) for r in rows]) == a["trace_sha256"],
            "Native trace digest")
    peak, backlog, lost, battery, bad = 0., 0., 0., 520., 0
    for t, r in enumerate(rows):
        q = r[29]
        require(len(r) == len(columns) == 30 and len(q) == 8 and
                all(isfinite(x) for x in r[:27] + [r[28]] + q), "Malformed interval")
        require(r[0] == t * .25 and r[1] == inputs["demand"][t], "Clock or demand changed")
        active = any(e["start"] <= t < e["end"] for e in inputs["events"])
        require(bool(r[12]) == active, "Event window")
        require(min(q) >= -EPS and max(q) <= 8 + EPS, "Rack limits")
        close(fsum(q), r[2], "Unaccounted production")
        close(slots(q) + 7.3 * fsum(q) + 2.4 * r[22], r[4], "IT power")
        close(r[23], 690 * max(0., min(1., (28 - inputs["wet"][t]) / 12)), "Free capacity")
        close(.88 * r[4], r[6] + r[7] + r[13] - r[14] + r[15], "Heat accounting")
        close(battery, r[21], "Battery opening")
        battery += .25 * (.91 * r[19] - r[18])
        close(r[10], battery, "Battery stock change")
        require(-EPS <= battery <= 520 + EPS and r[18] <= min(325, r[21]*4)+EPS,
                "Battery discharge bound")
        require(r[9] == r[20] == r[13] == r[14] == 0, "Undeclared thermal storage")
        peak = max(peak, r[28])
        close(peak, r[11], "False running maximum")
        backlog += (r[1] - r[2])*.25
        lost += max(0., backlog - 20)
        backlog = min(20., backlog)
        close(backlog, r[3], "Service balance")
        bad += int(r[3] / max(.1, r[1]) * 60 > 15 or (r[1] - r[2]) * .25 > 1.)
    it, facility, completed, requested = [fsum(r[j] for r in rows) * .25 for j in (4, 5, 2, 1)]
    metrics = dict(it_kWh=it, facility_kWh=facility, completed_node_h=completed,
                   work_requested_node_h=requested, cooling_aux_kWh=facility - 1.026*it,
                   energy_per_completed_node_h=facility/completed, pue=facility/it,
                   bad_interval_pct=bad*100/len(rows), unmet_node_h=lost+backlog, peak_return_c=peak,
                   delivered_pct=100*(1-(lost+backlog)/requested),
                   peak_facility_kw=max(r[5] for r in rows), peak_queue_node_h=max(r[3] for r in rows),
                   thermal_shortfall_kWh=.25*fsum(r[15] for r in rows),
                   electrical_shortfall_kWh=.25*fsum(r[16] for r in rows))
    for key, val in metrics.items():
        close(summary[key], val, key)
    require(episodes(rows) == summary["recovery_episodes"], "Recovery mismatch")
    return dict(thermal_over_tolerance=sum(r[15] > EPS for r in rows),
                electrical_over_tolerance=sum(r[16] > EPS for r in rows),
                grid_plus_ups_excess=sum(r[5] > r[17]+r[18]+EPS for r in rows),
                max_thermal_residual_kW=max(r[15] for r in rows),
                max_electrical_residual_kW=max(r[16] for r in rows),
                max_instant_return_C=max(r[28] for r in rows),
                over_42_35_C=sum(r[28] > 42.35+EPS for r in rows),
                mean_cross_rack_load_sd=sum(pstdev(r[29]) for r in rows)/len(rows),
                minimum_battery_kWh=min(r[10] for r in rows), slots=sum(slots(r[29]) for r in rows),
                nonzero_unmet=summary["unmet_node_h"] > EPS, bad_intervals=bad)


def certificate(arms):
    peak, tested, saved = 0., 0, 0
    failed = []
    counts = Counter()
    src, action = arms["equal"]["rows"], arms["projected"]["rows"]
    for t, (a, b) in enumerate(zip(src, action, strict=True)):
        reason = b[27]
        counts[reason] += 1
        close(a[25], b[25], "Changed reference work")
        if reason in ELIGIBLE:
            tested += 1
            q = a[29]
            peak = max(peak, max(q))
            require(not a[12] and (t == 0 or action[t-1][3] <= EPS) and abs(520-b[21]) <= EPS
                    and a[22] == 8 and max(q)-min(q) < 1e-9 and a[5] <= a[17]+EPS
                    and a[13] <= EPS and a[15] <= EPS, "Eligibility")
            close(fsum(b[29]), a[25], "Proposed work lost")
            expected, label = project(q, peak, t)
            if reason != "fallback":
                require(reason == label and max(abs(x-y) for x, y in zip(expected, b[29])) < EPS,
                        "Dispatch not causal")
            n = slots(b[29])
            if n != slot_bound(a[25], peak) or max(b[29]) > peak+1e-9:
                failed.append(t)
            saved += slots(q) - n
            close(b[28], 32 + .88*(2.4 + ceil(max(0., max(b[29])-1e-10)) + 7.3*max(b[29]))/(1.5*4.186),
                  "Eligible rack heat")
        else:
            require(reason in {"event", "backlog", "not_full", "heterogeneous", "support_needed"},
                    "Unknown fallback")
            require(max(abs(x-y) for x, y in zip(a[29], b[29])) < EPS, "Changed fallback")
        close(b[26], peak, "Future load leakage")
    close(saved*.25, arms["equal"]["summary"]["it_kWh"]-arms["projected"]["summary"]["it_kWh"],
          "IT savings not explained by slots")
    return {"decisions": dict(counts), "eligible": tested, "failed_steps": failed,
            "certified": tested-len(failed), "avoided_slot_intervals": saved}


def contrast(ref, candidate):
    x, y = ref["summary"], candidate["summary"]
    pairs = list(zip(ref["rows"], candidate["rows"], strict=True))
    extrema = {key: max(abs(a[j]-b[j]) for a, b in pairs) for j, key in
               ((2, "service"), (3, "queue"), (9, "buffer"), (10, "battery"))}
    for j, key in ((5, "power_increase"), (11, "running_peak_increase")):
        extrema[key] = max(b[j]-a[j] for a, b in pairs)
    breaches = {key: value for key, value in extrema.items() if value > EPS}
    for key in ("completed_node_h", "unmet_node_h", "bad_interval_pct"):
        if abs(x[key]-y[key]) > EPS:
            breaches[key] = y[key]-x[key]
    if x["recovery_episodes"] != y["recovery_episodes"]:
        breaches["recovery"] = True
    for j, key in ((15, "thermal"), (16, "electrical")):
        count = sum(b[j] > max(0., a[j])+EPS for a, b in pairs)
        if count:
            breaches[key] = count
    grid = sum(b[5] > b[17] + b[18] + EPS for a, b in pairs)
    hot = sum(b[27] in ELIGIBLE and b[28] > 42.35 + EPS for a, b in pairs)
    if grid or hot:
        breaches.update(grid=grid, hot=hot)
    delta = {k: x[k]-y[k] for k in ("facility_kWh", "energy_per_completed_node_h", "it_kWh",
             "cooling_aux_kWh", "pue", "peak_facility_kw", "peak_return_c", "completed_node_h", "unmet_node_h")}
    gain = delta["facility_kWh"] > EPS and delta["energy_per_completed_node_h"] > 1e-9
    return {"reference_minus_projection": delta, "max_deviations": extrema,
            "hotter_intervals": sum(b[28] > a[28]+EPS for a, b in pairs),
            "largest_instant_increase_C": max(b[28]-a[28] for a, b in pairs),
            "breaches": breaches, "joint_gain": gain and not breaches}


def controls(raw):
    c = raw["controls"]
    r = c["inputs"]
    require(c["compiled_max_abs_error"] <= EPS and
            c["no_op_trace_sha256"] == r["original"]["trace_sha256"] == r["dry_only"]["trace_sha256"],
            "Historical null")
    old = json.loads((HERE.parent/"native_models/central/replay/D14.json").read_bytes())
    require(c["no_op_trace_sha256"] == old["reference_and_contrast"][0]["trace_sha256"], "Published receipt")
    require(r["fixed_wet_24"]["summary"]["facility_kWh"] > r["fixed_wet_22"]["summary"]["facility_kWh"] + EPS,
            "Wet positive control")
    q, label = project([4.25]*8, 4.5, 1)
    require(label == "changed" and slots(q) == slot_bound(34, 4.5) == 36 and max(q) == 4.5
            and fsum(q) == 34 and slots([4.25]*8) == 40, "Synthetic slot bound")
    # Fabricated energy improvement with one power excursion must be rejected.
    syn = deepcopy(raw["cases"][0]["arms"]["equal"])
    bad = deepcopy(syn)
    bad["summary"]["facility_kWh"] -= 1.
    bad["summary"]["energy_per_completed_node_h"] -= .001
    bad["rows"][0][5] += .01
    trial = contrast(syn, bad)
    require(not trial["joint_gain"] and "power_increase" in trial["breaches"], "Power guard failed")
    return {"synthetic_min_slots": 36, "synthetic_power_violation_rejected": True,
            "compiled_max_abs_error": c["compiled_max_abs_error"], "historical_trace": c["no_op_trace_sha256"],
            "historical_kWh": {k: v["summary"]["facility_kWh"] for k, v in r.items()},
            "historical_free_capacity_kW": {k: v["free_capacity_kW_range"] for k, v in r.items()}}


def sensors(index):
    out = {}
    for arm, weather in product(ARMS, ("dry_only", "wet_only", "linked_warming")):
        states = {}
        changed = 0
        for faults, seed in product((False, True), P["fresh_seeds"]):
            a, b = (index[faults, seed, w]["arms"][arm] for w in ("original", weather))
            if weather == "dry_only":
                require(a["summary"] == b["summary"] and a["rows"] == b["rows"], "Dry null rejected")
            changed += int(abs(a["summary"]["facility_kWh"]-b["summary"]["facility_kWh"]) > EPS)
            for x, y in zip(a["rows"], b["rows"], strict=True):
                def state(row):
                    return "max" if row[23] == 690 else "zero" if row[23] == 0 else "interior"
                name = state(x) + "_to_" + state(y)
                z = states.setdefault(name, dict(intervals=0, capacity_changed=0, power_changed=0,
                                                 delta_kWh=0., chiller_active_either=0))
                z["intervals"] += 1
                z["capacity_changed"] += int(abs(y[23]-x[23]) > EPS)
                z["power_changed"] += int(abs(y[5]-x[5]) > EPS)
                z["delta_kWh"] += (y[5]-x[5])*.25
                z["chiller_active_either"] += int(max(y[7], x[7]) > EPS)
        out[arm + "_" + weather] = {"changed_pairs": changed, "states": states,
                                     "total_kWh_change": sum(z["delta_kWh"] for z in states.values())}
    return out



def grouped(pairs):
    out = {}
    for faults, arm in product((False, True), ("equal", "packed")):
        items = [r for r in pairs if r["faults"] == faults and r["weather"] == "original"]
        data = [r[arm] for r in items]
        d = [x["reference_minus_projection"] for x in data]
        require(len(items) == 8, "Repeated units")
        interval = {}
        for key in d[0]:
            series = [u[key] for u in d]
            interval[key] = dict(median=median(series), min=min(series), max=max(series), total=sum(series))
        out[arm + ("_faults" if faults else "_normal")] = {
            "reference_minus_projection": interval, "joint_gains": sum(v["joint_gain"] for v in data),
            "consistent_panel_gain": all(v["joint_gain"] for v in data),
            "protected_matches": sum(not v["breaches"] for v in data),
            "pue_worse": sum(v["pue"] < -EPS for v in d),
            "hotter_intervals": sum(v["hotter_intervals"] for v in data),
            "largest_instant_increase_C": max(v["largest_instant_increase_C"] for v in data),
            "reference_kWh": sum(r["summaries"][arm]["facility_kWh"] for r in items),
            "projection_kWh": sum(r["summaries"]["projected"]["facility_kWh"] for r in items),
            "seeds": [r["seed"] for r in items],
        }
    return out


def audit():
    payload = gzip.decompress((HERE/"native.json.gz").read_bytes())
    raw = json.loads(payload)
    require(raw["source"] == P["hashes"], "Source provenance")
    require(sha(raw) == hashlib.sha256(payload).hexdigest(), "Noncanonical payload")
    index = {(x["faults"], x["seed"], x["weather"]): x for x in raw["cases"]}
    keys = list(product((False, True), P["fresh_seeds"], P["climates"]))
    require(len(raw["cases"]) == len(index) and set(index) == set(keys), "Unregistered sample")
    pairs = []
    for faults, seed, weather in keys:
        case = index[faults, seed, weather]
        inputs, arms = case["inputs"], case["arms"]
        base = index[faults, seed, "original"]["inputs"]
        require(set(arms) == set(ARMS) and sha(inputs) == case["input_sha256"], "Arm or input mismatch")
        require(inputs["key"] == seed and len(inputs["events"]) == 2*int(faults) and
                inputs["events"] == base["events"] and inputs["demand"] == base["demand"] and
                base["demand"] == index[False, seed, "original"]["inputs"]["demand"], "Stratum pairing")
        for old, dry, wet in zip(base["ambient"], inputs["ambient"], inputs["wet"], strict=True):
            close(dry, old + (2 if weather in ("linked_warming", "dry_only") else 0), "Dry bulb")
            used = dry if weather == "linked_warming" else old
            close(wet, used-(6+.18*max(25-used, 0))+(2 if weather == "wet_only" else 0), "Wet bulb")
        pairs.append(dict(seed=seed, faults=faults, weather=weather, events=inputs["events"],
                          input_sha256=case["input_sha256"],
                          summaries={key: a["summary"] for key, a in arms.items()},
                          diagnostics={key: evaluate_arm(a, inputs, raw["columns"]) for key, a in arms.items()},
                          certificate=certificate(arms),
                          **{k: contrast(arms[k], arms["projected"]) for k in ("equal", "packed")}))
    return dict(domain_id="D14", scope="simulated bounded diagnostic only", versions=raw["versions"],
                payload_sha256=sha(raw), source=raw["source"], controls=controls(raw),
                code_lf_sha256={name: file_sha(name) for name in ("protocol.json", "dispatch.py", "run.py", "check.py")},
                comparisons=grouped(pairs), sensors=sensors(index), cases=pairs,
                uncertainty=dict(paired_units_per_stratum=8, median_interval="min and max of paired effects",
                                 assumptions="Independent continuous seed effects. Ties retained.",
                                 endpoints=["facility_kWh", "energy_per_completed_node_h"],
                                 individual_coverage=1-2/256, four_comparisons_per_endpoint_at_least=1-8/256,
                                 all_eight_intervals_at_least=1-16/256,
                                 scope="No simultaneous 95% guarantee over both endpoints together."))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    result = audit()
    path = HERE / "results.json"
    if args.write:
        path.write_bytes((json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n").encode())
    require(result == json.loads(path.read_bytes()), "Offline receipt mismatch")
    print("D14 verified", len(result["cases"]), "matched contexts")
    for name, row in result["comparisons"].items():
        print(name, row["joint_gains"], "of 8", row["reference_minus_projection"]["facility_kWh"])


if __name__ == "__main__":
    main()
