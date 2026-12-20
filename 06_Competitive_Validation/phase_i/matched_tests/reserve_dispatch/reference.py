"""Enumerate the registered control grid with a nonnegative stage-cost bound."""
from math import inf


def options(p, state, demand):
    """Yield (action, state, cost, service) without importing the candidate kernel."""
    qc, qr, stock, burden = state
    critical, routine, source = demand
    critical += qc
    routine += qr
    base = max(0., p.capacity * source - p.capacity_loss * burden)
    cap = min(stock, p.mobilize_cap)
    recharge = min(p.recharge_cap, max(0., base - min(base, critical)),
                   max(0., (p.reserve_cap - stock) / p.charge_eff))
    levels = {0., cap * .25, cap * .5, cap * .75, cap, max(0., min(cap, critical - base))}
    for give in sorted(levels):
        if give > 1e-8:
            charges = [0.]
        else:
            # The original grid permits simultaneous sub-tolerance transfers.
            high = recharge if not give else min(p.recharge_cap, max(0., base - min(base, critical)),
                                                max(0., (p.reserve_cap - stock + give) / p.charge_eff))
            charges = sorted({0., high * .5, high})
        yc = min(critical, base + give)
        dc = max(0., critical - yc)
        wear = p.decay * burden + p.burden_per_m * give
        for take in charges:
            yr = min(routine, max(0., base + give - yc - take))
            dr = max(0., routine - yr)
            reserve = min(p.reserve_cap, max(0., stock - give + p.charge_eff * take))
            queues = (dc, dr) if p.mode == "queued" else (0., 0.)
            score = (30 * dc / p.capacity + 2.0 * dr / p.capacity
                     + 3.2 * (p.capacity_loss * wear) / p.capacity
                     + 1.2 * (1.0 - reserve / p.reserve_cap)
                     + .12 * give / max(p.mobilize_cap, 1e-12))
            yield (give, take), (*queues, reserve, wear), score, (yc, yr, dc, dr, base)


def exact(p, initial, forecast, discount, *, prune=True):
    """The first leaf at a tied minimum wins. All future score increments are nonnegative."""
    best = inf
    choice = None
    visits = 0
    cuts = 0
    factors = [discount ** i for i in range(len(forecast))]

    def search(state, depth, total, first):
        nonlocal best, choice, visits, cuts
        for action, next_state, score, _ in options(p, state, forecast[depth]):
            if score < 0:
                raise ValueError("Negative stage score invalidates pruning")
            visits += 1
            cost = total + factors[depth] * score
            first_move = first if depth else action
            if prune and cost >= best:
                cuts += 1
            elif depth + 1 == len(forecast):
                if cost < best:
                    best, choice = cost, first_move
            else:
                search(next_state, depth + 1, cost, first_move)

    search(initial, 0, 0., None)
    if choice is None:
        raise ValueError("No admissible sequence")
    return choice, best, visits, cuts


def beam(p, initial, forecast, discount, width):
    """Offline reconstruction of the native stable, bounded-width search."""
    frontier = [(0., initial, None)]
    for k, demand in enumerate(forecast):
        next_layer = []
        for cost, state, first in frontier:
            for action, new, score, _ in options(p, state, demand):
                next_layer.append((cost + discount ** k * score, new, first if k else action))
        frontier = sorted(next_layer, key=lambda item: item[0])[:width]
    return frontier[0][2], frontier[0][0]
