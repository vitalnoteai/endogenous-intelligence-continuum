"""Closed resource budget with a causal response to observed evaporative pressure."""
import random


def schedule(p, year, arm, weather):
    n, budget, cap = p["window"], p["allocation_mm"], p["cap_mm"]
    weights = [1.6 if 55 <= i <= 117 else .52 for i in range(n)]
    if arm == "reverse":
        weights.reverse()
    if arm == "shuffle":
        random.Random(p["shuffle_seed"]+year).shuffle(weights)
    result = []
    for i in range(n):
        target = budget/(n-i)
        if arm == "early":
            target = cap
        elif arm == "feedback":
            deficit = sum(et-rain for rain, et in weather[max(0,i-7):i])
            target *= 1.5 if deficit > 28 else .5 if deficit < 14 else 1.
        elif arm in ("calendar", "reverse", "shuffle"):
            target = budget*weights[i]/sum(weights[i:])
        elif arm != "uniform":
            raise ValueError(arm)
        amount = min(budget, cap, max(target, budget - (n-i-1)*cap))
        result.append(amount)
        budget -= amount
    if abs(budget) > 1e-8:
        raise ValueError("Budget stranded")
    return result
