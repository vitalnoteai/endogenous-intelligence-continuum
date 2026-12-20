"""Prove the carryover constraint and verify the process opportunity using rational arithmetic."""

from fractions import Fraction as F
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
prior = HERE.parent / "d05_nile"
raw = (HERE / "protocol.json").read_bytes()
if hashlib.sha256(raw).hexdigest() != "9ff70540db675ffaa5fc39e6e1d25a21fcf9ce6cf1c4d161f7775d1e284fd67c":
    raise ValueError("Prospective protocol mismatch")
SPEC = json.loads(raw)
for name, expected_hash in SPEC["prior_sha256"].items():
    if hashlib.sha256((prior / name).read_bytes()).hexdigest() != expected_hash:
        raise ValueError("Changed preregistered dependency: " + name)
sys.path.insert(0, str(prior))
from prepare import SPEC as BASE, quality, require
from hydrology import INITIAL, CAPACITY, RETENTION, full_service_draws, physical_path


DATA = json.loads((prior / "inputs.json").read_bytes())
FLOWS = DATA["inflow"]
CONDITIONS = BASE["conditions"]
BASE_RUNS = json.loads(gzip.decompress((prior / "runs.json.gz").read_bytes()))["runs"]
EXTRA = F(8, 5)
FLEX_COST = F(4, 3)
PROBE_H, PROBE_F = F(49, 50), F(1, 2)
H_RAW, F_RAW = F(70000, 96), F(15000, 92)


def upper_rates():
    """Upper bounds on improvement of a three-year storage cut per unit of new capital."""
    largest_capacity = CAPACITY + 4 / F(15, 1000)
    rates = {
        "flexible_process": F_RAW * F(15, 40),
        "human_process": H_RAW * F(6, 80),
        "human_repair": 700 / (30 * F(96, 100) ** 2),
        "flexible_repair": 150 / (10 * F(92, 100) ** 2),
        "recovery_capacity_and_capture": 1 / (F(6, 100) * F(92, 100)),
        "extra_storage": RETENTION**3 / ((1 + RETENTION + RETENTION**2) * F(15, 1000)),
        "evaporation_cover": F(15, 1000) * largest_capacity / 2,
        "gravity": F(0),
        "quality_upgrade_already_installed": F(0),
    }
    require(sorted(rates, key=rates.get, reverse=True)[:2] == ["flexible_process", "human_process"],
            "Process rates do not dominate all relaxations")
    return rates


def process_draws(q, human, flexible):
    # Verify the full-service treatment return saturates 25 in each qualifying year.
    require(F(12, 100) * F(1, 2) * human * 700 * F(92, 100) >= 25, "Reduced intensity also limits treatment")
    require(flexible * 150 >= 25, "Too little flexible load to use prior recovery")
    saved = H_RAW * (1 - human) + F_RAW * (1 - flexible)
    return [v - saved for v in full_service_draws(q)]


def timing(draws):
    """Give storage infinite capacity and no evaporation, then invert the finite capacity cuts."""
    net = [F(0)]
    for inflow, draw in zip(FLOWS, draws, strict=True):
        net.append(net[-1] + inflow - draw)
    prefix = max([F(0)] + [((INITIAL if i == len(draws) else 0) - INITIAL - net[i]) / i
                           for i in range(1, len(net))])
    result = {"century_net_input_less_draw": float(net[-1]), "minimum_uniform_addition": float(prefix),
              "zero_addition_feasible": prefix == 0, "minimum_zero_evaporation_capacity": None}
    if prefix == 0:
        # Every inner interval begins with at most K. Its compensated net deficit bounds K below.
        capacity = F(INITIAL)
        for end in range(2, len(net)):
            floor = INITIAL if end == len(draws) else 0
            capacity = max(capacity, floor + max(net[1:end]) - net[end])
        stock = F(INITIAL)
        for flow, draw in zip(FLOWS, draws, strict=True):
            stock = min(capacity, stock + flow - draw)
            require(stock >= 0, "Ideal capacity witness has a deficit")
        require(stock >= INITIAL, "Ideal capacity witness depletes storage")
        result.update(minimum_zero_evaporation_capacity=float(capacity), capacity_fraction=str(capacity),
                      minimum_extra_storage=float(capacity - CAPACITY), closing_inventory=float(stock))
    return result


def certificate(index):
    condition = CONDITIONS[index]
    q = quality(DATA, condition)
    old = BASE_RUNS[2 * index + 1]["certificate"]
    require(old["limiting_interval"] == [1968, 1970], "The prior limiting interval changed")
    rates = upper_rates()
    base = F(old["continuous_optimum_fraction"])
    draws = full_service_draws(q)
    cut = INITIAL - CAPACITY * RETENTION**3
    cut += sum((draws[i] - FLOWS[i]) * RETENTION ** (99 - i) for i in range(97, 100))
    require(cut / (1 + RETENTION + RETENTION**2) == base, "Binding cut reconstruction failed")
    gain_f = rates["flexible_process"] * FLEX_COST
    gain_h = rates["human_process"] * (EXTRA - FLEX_COST)
    lower = base - gain_f - gain_h
    probe = process_draws(q, PROBE_H, PROBE_F)
    require(all(a - b == gain_f + gain_h for a, b in zip(draws, probe)), "Upper bound was not attained")
    minimum, reason = physical_path(FLOWS, probe, lower)
    require(reason is None and minimum[-1][0] >= INITIAL and lower > 0, "No exact constrained minimum")
    n = math.ceil(lower)
    states, reason = physical_path(FLOWS, probe, n)
    require(reason is None and physical_path(FLOWS, probe, n - 1)[1] is not None, "Integer boundary unresolved")
    needed = FLEX_COST + (base - gain_f) / rates["human_process"]
    require(EXTRA < needed <= 4, "Cost witness is outside the proved range")
    alpha_h = 1 - (needed - FLEX_COST) * F(6, 80)
    require(F(1, 2) <= alpha_h <= 1, "Cost witness needs an unavailable process intensity")
    theoretical = process_draws(q, alpha_h, PROBE_F)
    witness, reason = physical_path(FLOWS, theoretical, 0)
    require(reason is None, "The price target lacks a full-service physical witness")
    instant = [H_RAW + 90] * 100
    # Optimistic zero-evaporation case with instantaneous, free provision of all flexible service.
    free_lower = max(F(0), (3 * (H_RAW + 90) + INITIAL - CAPACITY - sum(FLOWS[-3:])) / 3)
    optimistic_stock = F(INITIAL)
    for flow, draw in zip(FLOWS, instant, strict=True):
        optimistic_stock = min(CAPACITY, optimistic_stock + flow + free_lower - draw)
        require(optimistic_stock >= 0, "Instant substitution lower bound does not close")
    require(optimistic_stock >= INITIAL, "Instant substitution ends depleted")
    return {
        "condition": condition["id"], "binding_years": [1968, 1970],
        "baseline_annual_addition": float(base),
        "tight_annual_reduction": float(gain_f + gain_h),
        "minimum_annual_addition_at_budget": float(lower), "exact_minimum_fraction": str(lower),
        "minimum_integer_blocks": n,
        "zero_added_water_feasible_at_budget": False,
        "instant_all_flexible_service_and_zero_evaporation_minimum_addition": float(free_lower),
        "original_process_lossless_unlimited_storage": timing(draws),
        "process_probe_lossless_unlimited_storage": timing(probe),
        "theoretical_zero_addition": {
            "required_extra_normalized_capital": float(needed), "extra_capital_fraction": str(needed),
            "minimum_total_normalized_capital": float(needed + F(32, 5)),
            "intensity_h": float(alpha_h), "intensity_f": float(PROBE_F),
            "maximum_common_incremental_process_price_multiplier": float(EXTRA / needed),
            "required_incremental_price_reduction_percent": float(100 * (1 - EXTRA / needed)),
            "terminal_inventory": float(witness[-1][0]),
        },
    }, states
