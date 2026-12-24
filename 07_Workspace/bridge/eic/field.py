"""Seventeen coupled functions sharing one state, and three gates on every action.

This follows the governing diagram (manuscript Figures 1 and 2). Each function carries capacity,
ordinary demand, integrity, support, present demand, uncertainty and unpaid debt, all measured from
what the system has actually done. Shortage in one function weakens those that depend on it. The
manuscript states the number of dependencies (28) and some of them; the rest are a reconstruction,
so every strength is a starting guess that experience revises.
"""
from math import exp

from translator.finite import reserve

FUNCTIONS = ("perception", "memory", "knowledge", "reasoning", "causal model", "planning", "learning", "meta-learning", "verification",
             "action delivery", "resources", "coordination", "environment", "recovery", "governance", "care infrastructure", "evidence")

STATED = [("resources", "learning"), ("resources", "verification"), ("resources", "reasoning"), ("evidence", "causal model"),
          ("evidence", "verification"), ("care infrastructure", "action delivery"), ("coordination", "action delivery"),
          ("recovery", "learning"), ("recovery", "memory")]
SUPPOSED = [("perception", "evidence"), ("perception", "reasoning"), ("memory", "knowledge"), ("memory", "perception"), ("knowledge", "reasoning"),
            ("knowledge", "planning"), ("reasoning", "planning"), ("reasoning", "knowledge"), ("causal model", "planning"), ("planning", "coordination"),
            ("learning", "knowledge"), ("learning", "meta-learning"), ("meta-learning", "learning"), ("verification", "knowledge"),
            ("verification", "governance"), ("action delivery", "environment"), ("environment", "evidence"), ("governance", "action delivery"),
            ("care infrastructure", "resources")]
EDGES = STATED + SUPPOSED

# Which functions each kind of action works for, and which it leans on. Starting guesses, revised by observation.
EFFECT = {
    "recognise": {"memory": 1.0, "perception": 0.4}, "read": {"perception": 1.0, "memory": 0.3}, "attempt": {"reasoning": 1.0, "knowledge": 0.4},
    "explore": {"reasoning": 0.8, "knowledge": 0.4, "causal model": 0.2}, "qualify": {"verification": 1.0, "governance": 0.4},
    "audit": {"verification": 1.0, "evidence": 0.4},
    "deliver": {"action delivery": 1.0, "environment": 0.3}, "ask": {"evidence": 1.0, "environment": 0.4}, "use skill": {"coordination": 1.0, "action delivery": 0.4},
    "practise": {"learning": 1.0, "reasoning": 0.1}, "tune": {"meta-learning": 1.0, "learning": 0.3}, "compress": {"knowledge": 0.6, "memory": 0.3},
    "recheck": {"recovery": 1.0, "verification": 0.3}, "rest": {"resources": 0.5},
    "understand": {"perception": 1.0, "memory": 0.3}, "look up": {"evidence": 1.0, "knowledge": 0.5, "environment": 0.3}, "compute": {"reasoning": 1.0, "causal model": 0.3},
    "apply skill": {"coordination": 1.0, "reasoning": 0.3}, "compose": {"planning": 0.6, "action delivery": 0.4}, "check": {"verification": 1.0, "governance": 0.4},
    "reconsider": {"planning": 0.8, "recovery": 0.5}, "hypothesize": {"reasoning": 1.0, "causal model": 0.5, "knowledge": 0.4}, "follow examples": {"reasoning": 1.0, "verification": 0.6}, "apply rule": {"action delivery": 1.0, "environment": 0.3},
    "reflect": {"learning": 1.0, "recovery": 0.4}, "lay out": {"learning": 1.0, "recovery": 0.4}, "make tool": {"learning": 1.0, "knowledge": 0.5}, "tell apart": {"learning": 1.0, "knowledge": 0.5}, "try tool": {"verification": 1.0, "learning": 0.5}, "opinion": {"reasoning": 1.0, "verification": 0.4}, "think": {"reasoning": 1.0},
    "build": {"action delivery": 0.8, "verification": 0.4}, "measure": {"verification": 1.0}, "prepare tests": {"verification": 0.6, "perception": 0.3}, "use tool": {"coordination": 1.0, "reasoning": 0.3},
}
HORIZON = 4


class Field:
    """Margins of the seventeen functions, their course over the next cycles, and what an action would change."""

    def __init__(self, stored=None):
        stored = stored or {}
        self.weights = {tuple(k.split(">")): v for k, v in stored.get("weights", {}).items()} or {e: 0.35 for e in EDGES}
        self.debt = {f: stored.get("debt", {}).get(f, 0.0) for f in FUNCTIONS}
        self.effect = {a: dict(v) for a, v in {**EFFECT, **(stored.get("effect") or {})}.items()}
        self.cells, self.updates = {}, stored.get("updates", 0)

    def state(self):
        return {"weights": {">".join(k): round(v, 4) for k, v in self.weights.items()}, "debt": {k: round(v, 3) for k, v in self.debt.items()},
                "effect": {a: {k: round(x, 3) for k, x in v.items()} for a, v in self.effect.items()}, "updates": self.updates}

    def observe(self, measured):
        """measured: function -> (capacity, integrity, demand, uncertainty, support)."""
        self.cells = {}
        for f in FUNCTIONS:
            capacity, integrity, demand, uncertainty, support = measured.get(f, (1.0, 1.0, 0.0, 0.2, 0.0))
            self.cells[f] = {"capacity": capacity, "integrity": integrity, "demand": demand, "baseline": 0.1, "uncertainty": uncertainty,
                             "support": support, "debt": self.debt[f]}
        margins = self.margins({f: c["demand"] for f, c in self.cells.items()}, self.debt)
        for f in FUNCTIONS:
            self.cells[f]["margin"] = margins[f]
            # Unmet demand accrues as debt; slack repays it.
            self.debt[f] = max(0.0, min(5.0, 0.9 * self.debt[f] + 0.2 * max(0.0, -margins[f]) - 0.05 * max(0.0, min(1.0, margins[f]))))
        return margins

    def margins(self, demand, debt):
        """All functions computed from one snapshot, then updated together."""
        raw = {}
        for f in FUNCTIONS:
            c = self.cells[f]
            raw[f] = (c["capacity"] * c["integrity"] + c["support"]) / max(0.04, c["baseline"] + demand[f] + 0.3 * debt[f]) - 1
        short = {f: 1 - exp(-max(0.0, -raw[f]) * 2) for f in FUNCTIONS}
        out = {}
        for f in FUNCTIONS:
            loss = 1.0
            for (a, b), w in self.weights.items():
                if b == f:
                    loss *= 1 - w * short[a]
            c = self.cells[f]
            out[f] = (c["capacity"] * c["integrity"] * loss + c["support"]) / max(0.04, c["baseline"] + demand[f] + 0.3 * debt[f]) - 1
        return out

    def report(self):
        out = []
        for f, c in self.cells.items():
            demand = c["baseline"] + c["demand"] + 0.3 * c["debt"]
            margin = c.get("margin", 0.0)
            out.append({"name": f, "demand": round(demand, 2), "able": round((margin + 1) * max(0.04, demand), 2), "load": round(1 / max(0.05, margin + 1), 3),
                        "margin": round(margin, 3), "debt": round(c["debt"], 2)})
        return out

    def shortage(self, margins):
        return sum(max(0.0, -m) for m in margins.values())

    def course(self, action=None):
        """Total shortage over the next cycles if this action is taken, or if nothing is."""
        demand = {f: c["demand"] for f, c in self.cells.items()}
        debt, total = dict(self.debt), 0.0
        for step in range(HORIZON):
            if action and step == 0:
                for f, size in self.effect.get(action, {}).items():
                    demand[f] = max(0.0, demand[f] - size)
            margins = self.margins(demand, debt)
            total += self.shortage(margins)
            for f in FUNCTIONS:
                debt[f] = max(0.0, min(5.0, 0.9 * debt[f] + 0.2 * max(0.0, -margins[f])))
        return total

    def benefit(self, action):
        """Shortage avoided by an action, compared with leaving things alone."""
        return self.course() - self.course(action)

    def learn(self, action, before, after):
        """Move the believed effect of an action, and the strength of the links behind it, toward what happened."""
        self.updates += 1
        mine = self.effect.setdefault(action, {})
        for f in set(mine) | {g for g in FUNCTIONS if abs(before.get(g, 0) - after.get(g, 0)) > 0.4}:
            seen = max(-2.0, min(2.0, before.get(f, 0) - after.get(f, 0)))
            mine[f] = 0.95 * mine.get(f, 0.0) + 0.05 * seen
        self.effect[action] = {f: v for f, v in mine.items() if abs(v) > 0.02}

    def blame(self, function, failed):
        """A failure while a supplier was short strengthens that link; success despite shortage weakens it."""
        for (a, b), w in self.weights.items():
            if b == function and self.cells.get(a, {}).get("margin", 0) < 0:
                self.weights[a, b] = min(0.9, w + 0.02) if failed else max(0.02, w - 0.02)


# ---------------------------------------------------------------- the three gates

def service(needs, workers, horizon):
    """Service access: can the work people are waiting for reach a worker before its deadline?"""
    if not needs:
        return {"open": True, "asked": 0, "met": 0}
    jobs = [{"id": str(n), "units": max(1, int(u)), "deadline": max(0, min(int(horizon), int(d)))} for n, u, d in needs[:40]]
    # Work can start on a worker up to `slot` seconds from now; a unit is one worker-second.
    lots = [{"id": f"w{w}s{s}", "capacity": 5, "available": s * 5, "routes": {j["id"]: 5 for j in jobs}} for w in range(min(6, workers))
            for s in range(max(1, min(8, int(horizon) // 5)))]
    flow = reserve(lots[:60], jobs, max(1, int(horizon)))
    return {"open": flow["feasible"], "asked": flow["required"], "met": flow["delivered"]}


def stability(opened, closed, backlog, limit):
    """Compensatory stability: are obligations being closed at least as fast as they are opened?"""
    ratio = opened / max(1.0, closed)
    return {"open": ratio < 1.0 or backlog <= limit, "ratio": round(ratio, 3), "backlog": backlog}


def recovery(previous, tested):
    """Recovery viability: may this change be adopted? Only if it was tested and can be undone."""
    return {"open": bool(tested) and previous is not None, "tested": bool(tested), "reversible": previous is not None}
