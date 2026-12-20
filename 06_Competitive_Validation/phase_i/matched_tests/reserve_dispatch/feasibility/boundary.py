"""Causal stock and wear envelope for the three reserve profiles."""
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
import json

P = json.loads(Path(__file__).with_name("protocol.json").read_bytes())
EPS = P["numerical_tolerance"]


def continuous(p, state, demand):
    """Current observation only. Serving excess work from storage cannot create future capacity."""
    qc, qr, stock, wear = state
    c, r, source = demand
    work = (c+qc) + (r+qr)
    base = max(0., p.capacity*source-p.capacity_loss*wear)
    give = min(p.mobilize_cap, stock, max(0., work-base))
    charge = min(p.recharge_cap, max(0., base-work), max(0., (p.reserve_cap-stock)/p.charge_eff))
    return give, charge


def exact_envelope(profile, demands):
    """Return a monotone feasibility test using exact rationals for the given binary inputs."""
    p = SimpleNamespace(**{k:Fraction(x) for k,x in profile.items() if type(x) in (int,float)})
    inputs = [(Fraction(c)+Fraction(r), Fraction(s)*p.capacity) for c,r,s in demands]

    def test(factor):
        wear = Fraction(0)
        stock = p.reserve_cap
        for t, (work, source) in enumerate(inputs):
            delta = work*factor - max(0, source-p.capacity_loss*wear)
            give = max(0, delta)
            if give > min(stock,p.mobilize_cap):
                cause = "release rating" if p.mobilize_cap <= stock else "usable stock"
                return {"step": t, "constraint": cause, "gap": float(give-min(stock,p.mobilize_cap))}
            take = min(max(0,-delta), p.recharge_cap, (p.reserve_cap-stock)/p.charge_eff)
            stock += take*p.charge_eff-give
            wear = p.decay*wear + p.burden_per_m*give
            if t >= len(inputs)-P["persistence_steps"]:
                if stock < p.reserve_cap:
                    return {"step": t, "constraint": "closing stock", "gap": float(p.reserve_cap-stock)}
                excess = p.capacity_loss*wear - p.burden_threshold*p.capacity
                if excess > 0:
                    return {"step": t, "constraint": "residual burden", "gap": float(excess)}
        return None
    return test


def bracket(profile, demands):
    test = exact_envelope(profile, demands)
    lo, hi = Fraction(0), Fraction(1)
    while test(hi) is None:
        hi *= 2
    while hi-lo > Fraction(str(P["bracket_width"])):
        mid = (lo+hi)/2
        if test(mid) is None:
            lo = mid
        else:
            hi = mid
    return {"lower": float(lo), "upper": float(hi), "upper_failure": test(hi),
            "nominal_failure": test(Fraction(1))}


def priority(dc, dr, stock, wear, action):
    # Equal treatment of floating roundoff in balanced continuous withdrawals.
    return (dc if dc > 1e-12 else 0., dr if dr > 1e-12 else 0., -stock, wear, *action)
