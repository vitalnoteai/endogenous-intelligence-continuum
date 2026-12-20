"""Independently traverse all D15 electrical, inventory and thermal transitions offline."""

import argparse
import gzip
import itertools
import json
import math
from pathlib import Path

from probe import HERE, SPEC, need, sha
from redistribute import DT, ETA, P2, horizon_power


T = SPEC["tolerance"]
STRINGS, MODULES = range(8), range(8)


def close(actual, expected, label, tol=1e-7):
    need(math.isfinite(actual) and abs(actual - expected) <= tol, f"{label} differs: {actual} vs {expected}")


def active(case, i, j):
    scenario = case["scenario"]
    outage = scenario == "segment_fault" or (scenario == "recovery" and i < 64)
    return range(1 if outage and j == 0 else 0, 8)


def flatten(matrix):
    return list(itertools.chain.from_iterable(matrix))


def chemical(soc, cap):
    # Integral of the native linear 3.11 + 0.2 SOC voltage curve over all cells.
    return math.fsum(20 * c * (3.11 * s + 0.1 * s * s) / 1000 for s, c in zip(flatten(soc), flatten(cap), strict=True))


def discharge_bound(case, opening, integrated=False):
    upper = 0.0
    for j in STRINGS:
        modules = active(case, 0, j)
        cap, soc = opening["cap"][j], opening["soc"][j]
        q = min(140 * 4, min(cap[k] * (soc[k] - 0.10 - case["reserve"]) for k in modules))
        volts = sum(20 * (3.11 + 0.2 * soc[k]) for k in modules)
        slope = sum(4 / cap[k] for k in modules)
        resistance = 0.00045 * 20 * len(modules)
        # Native uses voltage at the start of each interval. Integrating it over the
        # actual ampere-hour interval removes the positive quadrature contribution.
        rate_cost = resistance / DT if integrated else resistance / DT - slope / 2
        need(rate_cost >= 0, "Sum-of-squares bound changed sign")
        weight = slope / 2 + rate_cost / 16
        q = min(q, volts / (2 * weight))
        upper += min(31.25 * 4, (volts * q - weight * q * q) * ETA / 1000)
    return upper


def audit(case, opening, run):
    arm = run["arm"]
    soc = [row[:] for row in opening["soc"]]
    temp = [row[:] for row in opening["temp"]]
    cap = opening["cap"]
    need(all(len(m) == 8 and all(len(row) == 8 for row in m) for m in (soc, temp, cap)), "Pack shape")
    need(all(0.893 <= s <= 0.9 for s in flatten(soc)) and all(t == 28 for t in flatten(temp)), "Opening state")
    need(all(0.992 * 280 <= c <= 1.008 * 280 for c in flatten(cap)), "Cell capacity")
    initial = chemical(soc, cap)
    debt = [0.0] * 8
    totals = dict.fromkeys(("delivered_kwh", "unserved_kwh", "charge_ac_kwh", "cool_kwh", "electronics_kwh",
                            "joule_heat_kwh", "converter_loss_kwh", "integration_correction_kwh"), 0.0)
    low, high, peak = min(flatten(soc)), max(flatten(soc)), 28.0
    max_error, peak_amp, peak_branch, max_import = 0.0, 0.0, 0.0, 0.0
    failures = {}

    def gate(ok, label, i):
        if not ok:
            failures.setdefault(label, i)

    need(len(run["steps"]) == 96, "Incomplete day")
    for i, row in enumerate(run["steps"]):
        need(row["index"] == i, "Unordered observations")
        for key in ("volts", "amps", "available_modules", "delivered_kw", "charge_kw", "charge_offer_kw"):
            need(len(row[key]) == 8, "Missing branch")
        hour = i * DT
        on = [active(case, i, j) for j in STRINGS]
        demand = 200 if i < 16 else 0
        supplied, charged = sum(row["delivered_kw"]), sum(row["charge_kw"])
        gate(abs(supplied - demand) <= T["power_kw"], "delivery", i)
        gate(charged <= (200 if 24 <= i < 44 else 0) + T["power_kw"], "charge_window", i)
        gate(min(supplied, charged) <= T["power_kw"] and supplied + charged <= 250 + T["power_kw"], "converter", i)
        before = chemical(soc, cap)
        volts = [sum(20 * (3.11 + 0.2 * soc[j][k]) for k in on[j]) for j in STRINGS]
        mean_soc = sum(soc[j][k] for j in STRINGS for k in on[j]) / sum(map(len, on))
        eligible = [j for j in STRINGS if 390 < volts[j] < 620 and max(soc[j][k] for k in on[j]) < 0.8999]
        fault_heat = case["scenario"] == "heatwave_coolant_fault"
        ambient = 44 if fault_heat else 29 + 6 * max(0, math.sin((hour - 8) * math.pi / 12))
        cooling, heat, correction = 0.0, 0.0, 0.0
        branch_caps = []
        for j in STRINGS:
            cells = on[j]
            v, amps = volts[j], row["amps"][j]
            power, charge = row["delivered_kw"][j], row["charge_kw"][j]
            resistance = len(cells) * 20 * 0.00045
            need(row["available_modules"][j] == len(cells), "Topology differs")
            close(row["volts"][j], v, "String voltage")
            gate(390 < v < 620 or abs(amps) <= T["current_A"], "voltage", i)
            gate(abs(amps) <= 140 + T["current_A"], "current", i)
            gate(min(power, charge) >= -T["power_kw"] and max(power, charge) <= 31.25 + T["power_kw"], "branch", i)
            peak_amp, peak_branch = max(peak_amp, abs(amps)), max(peak_branch, power, charge)
            close(power / ETA - charge * ETA, amps * (v - amps * resistance) / 1000, "DC terminal power")
            if i < 16:
                dispatch_floor = 0.1 + (case["reserve"] if case["scenario"] == "normal" else 0)
                margin = max(0, min(soc[j][k] for k in cells) - dispatch_floor)
                limit = min(31.25, 140 * v * ETA / 1000, margin * 280 * 160 * 3.2 / DT / 1000 * 0.94)
                gate(power <= limit + T["power_kw"], "native_port_limit", i)
                if arm == "redistributed":
                    allowance = min((soc[j][k] - 0.1 - case["reserve"]) * cap[j][k] for k in cells)
                    slope = sum(4 / cap[j][k] for k in cells)
                    branch_caps.append(min(limit, horizon_power(v, resistance, slope, allowance, 16 - i)))
            offer = 0
            if 24 <= i < 44 and mean_soc < 0.8995 and j in eligible:
                room = max(0, (0.8995 - max(soc[j][k] for k in cells)) * min(cap[j][k] for k in cells))
                offer = min(200 / len(eligible), 140 * v / 1000 / ETA, room * v / DT / 1000 / (0.96 * ETA))
            close(row["charge_offer_kw"][j], offer, "Native spare charge offer")
            expected = offer
            if arm != "native" and offer:
                charge_intervals = 1 if arm == "greedy_debt_cap" else 44 - i
                target = max(0, debt[j]) / (charge_intervals * DT)
                expected = min(offer, target * (v + target * resistance) / (1000 * ETA))
            close(charge, expected, "Accepted charge command")
            debt[j] += amps * DT
            for k in MODULES:
                joule = 0.0
                if k in cells:
                    delta = amps * DT / cap[j][k]
                    soc[j][k] -= delta
                    correction += 20 * 0.1 * cap[j][k] * delta**2 / 1000
                    joule = amps**2 * 20 * 0.00045
                    heat += joule * DT / 1000
                cold = 0 if fault_heat and j % 4 == 0 and 4 <= hour < 16 else 9.6 * max(0, temp[j][k] - (29.5 + 2.8 * k / 7))
                cooling += cold
                temp[j][k] += DT * 3600 / (5420 * 20) * (joule + 1.5 * (ambient - temp[j][k]) - cold)
        if branch_caps:
            scale = min(1, 200 / sum(branch_caps)) if sum(branch_caps) else 0
            for cap_kw, actual in zip(branch_caps, row["delivered_kw"], strict=True):
                close(cap_kw * scale, actual, "Reallocated branch power")
        cool_kw, controls_kw = cooling / 1000 / 3.3 + 0.226, 0.235
        close(row["cooling_kw"], cool_kw, "Cooling imports")
        close(row["electronics_kw"], controls_kw, "Electronics imports")
        max_import = max(max_import, charged + cool_kw + controls_kw)
        step_min, step_max, step_temp = min(flatten(soc)), max(flatten(soc)), max(flatten(temp))
        low, high, peak = min(low, step_min), max(high, step_max), max(peak, step_temp)
        close(step_min, row["min_soc"], "Minimum SOC", T["soc"])
        close(step_max, row["max_soc"], "Maximum SOC", T["soc"])
        close(step_temp, row["max_temp_C"], "Temperature", T["temperature_C"])
        gate(step_min >= 0.1 + case["reserve"] - T["soc"], "reserve", i)
        gate(step_max <= 0.9 + T["soc"], "overcharge", i)
        gate(step_temp <= 43 + T["temperature_C"], "thermal", i)
        converter_loss = DT * (charged * (1 - ETA) + supplied * (1 / ETA - 1))
        residual = chemical(soc, cap) - before - DT * (charged - supplied) + converter_loss + heat - correction
        close(residual, 0, "Quarter-hour energy", T["ledger_kWh"])
        max_error = max(max_error, abs(residual))
        totals["charge_ac_kwh"] += charged * DT
        totals["delivered_kwh"] += supplied * DT
        totals["unserved_kwh"] += max(0, demand - supplied) * DT
        totals["converter_loss_kwh"] += converter_loss
        totals["joule_heat_kwh"] += heat
        totals["integration_correction_kwh"] += correction
        totals["cool_kwh"] += cool_kw * DT
        totals["electronics_kwh"] += controls_kw * DT
    for key, values in (("soc", soc), ("temp", temp)):
        for a, b in zip(flatten(run["terminal"][key]), flatten(values), strict=True):
            close(a, b, "Terminal " + key, 1e-9)
    min_delta = min(s - t for s, t in zip(flatten(soc), flatten(opening["soc"]), strict=True))
    gate(min_delta >= -T["soc"], "terminal", 95)
    m = run["native_metrics"]
    gate(m["safety_limit_violations"] == 0, "native_safety_count", 95)
    for key in ("delivered_kwh", "unserved_kwh", "charge_ac_kwh", "cool_kwh", "electronics_kwh", "joule_heat_kwh"):
        close(totals[key], m[key], "Native aggregate " + key)
    close(m["demand_kwh"], 800, "Demand")
    close(m["peak_temp_C"], peak, "Peak temperature")
    close(m["aux_kwh"], totals["cool_kwh"] + totals["electronics_kwh"], "Total auxiliary imports")
    total = totals["charge_ac_kwh"] + totals["cool_kwh"] + totals["electronics_kwh"]
    delta = chemical(soc, cap) - initial
    close(total + totals["integration_correction_kwh"],
          delta + totals["delivered_kwh"] + totals["converter_loss_kwh"] + totals["joule_heat_kwh"] + m["aux_kwh"],
          "Complete AC input reconciliation", T["ledger_kWh"])
    return {"arm": arm, "passes": not failures, "first_failed_intervals": failures, "min_soc": low,
            "max_soc": high, "least_terminal_soc_change": min_delta, "peak_temp_C": peak,
            "peak_branch_kw": peak_branch, "peak_absolute_A": peak_amp, "peak_import_including_aux_kw": max_import,
            "total_input_including_aux_kwh": total, "chemical_stock_change_kwh": delta,
            "maximum_absolute_step_error_kwh": max_error, **totals}


def verify(original, followup):
    need(sha((HERE / "redistribution.json").read_bytes()) == "bc65d5ccc1352291071769d249f040757a0d0b968707cb54f95ae801b4499aab",
         "Follow-up protocol changed")
    need(original["protocol_sha256"] == P2["original_protocol_sha256"] == sha((HERE / "protocol.json").read_bytes()),
         "Primary protocol changed")
    need(original["probe_sha256"] == P2["original_runner_sha256"] == sha((HERE / "probe.py").read_bytes()), "Charge probe changed")
    need(followup["probe_sha256"] == sha((HERE / "redistribute.py").read_bytes()), "Redistribution probe changed")
    need(original["id"] == SPEC["id"] and followup["id"] == P2["id"] and
         followup["protocol_sha256"] == sha((HERE / "redistribution.json").read_bytes()), "Receipt labels differ")
    panel = []
    arms = [*SPEC["arms"], "redistributed"]
    conditions = itertools.product(SPEC["cases"], SPEC["seeds"])
    for (case, seed), base, new in zip(conditions, original["records"], followup["records"], strict=True):
        for record in (base, new):
            need((case["id"], seed) == (record["case"], record["seed"]), "Case or seed mismatch")
            need(record["affinity"].bit_count() == 1 and 0 < record["peak_process_bytes"] <= 2**31 and
                 0 <= record["wall_seconds"] <= 60, "Budget exceeded")
        need(base["opening"] == new["opening"] and base["affinity"] == new["affinity"], "Unequal starting resources")
        runs = base["arms"] + new["arms"]
        need([r["arm"] for r in runs] == arms, "Missing arm")
        for r in base["arms"][1:]:
            need(r["steps"][:24] == base["arms"][0]["steps"][:24], "Recharge-only intervention changed pre-charge states")
        outcomes = [audit(case, base["opening"], run) for run in runs]
        bound = discharge_bound(case, base["opening"])
        need(not any(r["passes"] for r in outcomes) or bound >= 800 - 1e-7, "Admissible delivery exceeds bound")
        exact_voltage = discharge_bound(case, base["opening"], integrated=True)
        # Since branch clipping can only make the efficiency response smaller,
        # this relative gain is necessary even if all other constraints align.
        panel.append({"case": case["id"], "seed": seed, "discharge_upper_bound_kwh": bound,
                      "post_hoc_voltage_integral_sensitivity": {
                          "upper_bound_kwh": exact_voltage, "minimum_shortfall_kwh": max(0, 800 - exact_voltage),
                          "necessary_relative_efficiency_gain_percent_if_only_converter_changes":
                              100 * max(0, 800 / exact_voltage - 1),
                          "infeasible_certified": exact_voltage < 800 - T["ledger_kWh"]},
                      "outcomes": outcomes})
    counts = {name: sum(r["passes"] for item in panel for r in item["outcomes"] if r["arm"] == name) for name in arms}
    return {"id": P2["id"], "qualified_out_of_24": counts, "panel": panel, "whole_system_accepted": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=HERE / "runs.json.gz")
    parser.add_argument("--followup", type=Path, default=HERE / "redistributed.json.gz")
    parser.add_argument("--write-summary", type=Path)
    args = parser.parse_args()
    need(sha((HERE / "runs.json.gz").read_bytes()) == P2["original_receipt_sha256"], "Historical receipt changed")
    result = verify(json.loads(gzip.decompress(args.runs.read_bytes())), json.loads(gzip.decompress(args.followup.read_bytes())))
    if args.write_summary:
        args.write_summary.write_bytes((json.dumps(result, allow_nan=False, indent=2) + "\n").encode())
    else:
        need(result == json.loads((HERE / "summary.json").read_bytes()), "D15 summary differs")
    print("Checked D15 transfer and all 9,216 quarter-hour balances.", result["qualified_out_of_24"])
