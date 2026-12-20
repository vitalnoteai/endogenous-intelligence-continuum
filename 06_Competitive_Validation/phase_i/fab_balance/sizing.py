"""Exact necessary capital, connected load and equipment for a target nominal pass rate."""
from fractions import Fraction
import math


def resources(tools, allocation):
    return {"machines":sum(allocation.values()),
            "purchase_usd":sum(tools[k][3]*n for k,n in allocation.items()),
            "tool_kw":sum(tools[k][2]*n for k,n in allocation.items())}


def rates(tools, visits, uniform=False):
    availability = Fraction("0.865") * Fraction("0.99")
    return {k:Fraction(24*t[1], visits[k])*availability*
            (Fraction("0.9425") if k=="MET" and not uniform else 1) for k,t in tools.items()}


def optimize(tools, visits, uniform=False):
    cap = resources(tools, {k:v[0] for k,v in tools.items()})
    per_tool = rates(tools,visits,uniform)
    levels = sorted({rate*n for rate in per_tool.values() for n in range(1,cap["machines"]+1)})
    best = None
    for level in levels:
        counts = {k:math.ceil(level/rate) for k,rate in per_tool.items()}
        usage = resources(tools,counts)
        row = {"rate_fraction":str(level), "tools":counts, "resources":usage}
        over = [k for k in cap if usage[k]>cap[k]]
        if over:
            if best is None:
                raise ValueError("No feasible equipment mix")
            return {"optimum":best, "first_infeasible":row, "binding_budgets":over}
        best = row
    raise ValueError("Upper bound was not reached")
