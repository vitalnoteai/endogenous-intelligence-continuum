"""Exact interval certificate and independent accounting on the frozen design."""

from fractions import Fraction as F
import math

from prepare import SPEC, require


RETENTION = F(1979, 2000)
INITIAL = 375
CAPACITY = 500
CAPITAL = 6.4
TOL = SPEC["criteria"]["native_arithmetic_tolerance_volume"]
MASS_TOL = SPEC["criteria"]["mass_balance_tolerance_volume"]
TRACE_TOL = SPEC["criteria"]["physical_trace_tolerance"]


def full_service_draws(quality):
    prior_reuse = [0] + [25 if q < 0.96 else 0 for q in quality[:-1]]
    return [F(700 * 100, 96) + 90 + F((150 - reclaimed) * 100, 92) for reclaimed in prior_reuse]


def physical_path(flows, draws, addition):
    """Maximum carryover under mandatory overflow. Return the first failed constraint."""
    storage = F(INITIAL)
    states = []
    for i, (flow, draw) in enumerate(zip(flows, draws, strict=True)):
        remainder = RETENTION * storage + flow + addition - draw
        storage = min(CAPACITY, remainder)
        states.append((storage, max(0, remainder - CAPACITY)))
        if storage < 0:
            return states, {"year": 1871 + i, "failure": "annual_service", "short_by": float(-storage)}
    if storage < INITIAL:
        return states, {"year": 1970, "failure": "terminal_storage", "short_by": float(INITIAL - storage)}
    return states, None


def certify(flows, quality):
    """Enumerate every storage interval to obtain an exact lower bound and feasible witness."""
    draws = full_service_draws(quality)
    optimum = F(0)
    limiting_years = None
    for start in range(len(flows)):
        upper = F(INITIAL if start == 0 else CAPACITY)
        multiplier = F(0)
        for end in range(start, len(flows)):
            upper = RETENTION * upper + flows[end] - draws[end]
            multiplier = RETENTION * multiplier + 1
            floor = INITIAL if end == len(flows) - 1 else 0
            bound = (floor - upper) / multiplier
            if bound > optimum:
                optimum = bound
                limiting_years = [1871 + start, 1871 + end]
    exact, reason = physical_path(flows, draws, optimum)
    require(reason is None, "Lower bound has no exact feasible witness")
    blocks = math.ceil(optimum)
    states, reason = physical_path(flows, draws, blocks)
    require(reason is None, "Rounded certificate is infeasible")
    predecessor = physical_path(flows, draws, blocks - 1)[1] if blocks else None
    require(blocks == 0 or predecessor is not None, "Predecessor succeeded")
    return {
        "limiting_interval": limiting_years,
        "continuous_optimum_fraction": str(optimum),
        "continuous_optimum": float(optimum),
        "continuous_terminal_storage": float(exact[-1][0]),
        "integer_optimum": blocks,
        "predecessor_failure": predecessor,
        "zero_addition_failure": physical_path(flows, draws, 0)[1],
        "reference_terminal_storage": float(states[-1][0]),
        "reference_terminal_reclaimed": 25 if quality[-1] < 0.96 else 0,
        "reference_storage_spill": [[float(s), float(waste)] for s, waste in states],
    }


def qualifies(rows, quality):
    required = ("human_service", "ecological_service", "flexible_service")
    targets = tuple(SPEC["obligations"][k] for k in ("human", "ecological", "flexible"))
    for row, q in zip(rows, quality, strict=True):
        if any(abs(row[k] - target) > TOL for k, target in zip(required, targets)):
            return False
        if (row["mass_residual"] > MASS_TOL or row["quality_violation"] != 0 or
                abs(row["backlog"]) > TOL or not -TOL <= row["reservoir"] <= CAPACITY + TOL or
                abs(row["qualified_reuse"] - (25 if q < 0.96 else 0)) > TOL):
            return False
    return rows[-1]["reservoir"] >= INITIAL - TOL


def annual_energy(human_draw, flexible_draw, reused, generated):
    pumping = 0.2725 * ((19.68 * human_draw + 14.76 * flexible_draw) / 0.78 + 12 * reused)
    # Treatment is charged when qualifying water is produced, including the last year.
    return pumping + 1.8 * generated


def reference_accounts(quality, certificate):
    """Compute full-service physical totals at the certified integer boundary."""
    reused = [0] + [25 if q < 0.96 else 0 for q in quality[:-1]]
    paths = certificate["reference_storage_spill"]
    human = 700 / 0.96
    flexible = [(150 - r) / 0.92 for r in reused]
    return {
        "model_cost": CAPITAL,
        "gross_fresh_draw": float(sum(full_service_draws(quality))),
        "distribution_loss": sum(0.04 * human + 0.08 * f for f in flexible),
        "energy_gwh": sum(annual_energy(human, f, r, 25 if q < 0.96 else 0)
                          for f, r, q in zip(flexible, reused, quality, strict=True)),
        "evaporation": 0.0105 * (INITIAL + sum(s for s, _ in paths[:-1])),
        "spill": sum(spill for _, spill in paths),
        "ending_storage": paths[-1][0],
        "reuse_delivered": sum(reused),
        "qualified_reuse_generated": sum(25 for q in quality if q < 0.96),
    }
