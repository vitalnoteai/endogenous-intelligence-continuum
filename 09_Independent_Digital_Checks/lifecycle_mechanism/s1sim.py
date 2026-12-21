"""Open clean-room simulator built from the published equations S1-S19 (Supplement S1).

The authoritative v0.4 generator is private. This file implements every published
equation and fills the parts S1 leaves to private source code (dependency graph, baseline
demands, action table, demand shocks, initial state) with declared random stand-ins drawn
per seed. It therefore cannot reproduce the manuscript's numbers. It tests the mechanism
class: when do the 19 lifecycle field components change what an S17/S19 controller does?

Vectorised over candidate courses: every state array has shape (C, N).
"""
import numpy as np

N = 17
NAMES = ["perception", "causal_model", "evidence", "verification", "memory", "planning",
         "action_delivery", "coordination", "resources", "care_infrastructure", "recovery",
         "learning", "communication", "prevention", "monitoring", "adaptation", "governance"]
IX = {n: i for i, n in enumerate(NAMES)}
J_SET = [IX[n] for n in ("resources", "coordination", "evidence", "care_infrastructure", "action_delivery")]
J_SIGMA = [IX[n] for n in ("causal_model", "evidence", "verification")]
J_D = [IX[n] for n in ("care_infrastructure", "coordination", "action_delivery")]
OMEGA = np.array([.35, .35, .12, .18, .24, .30, .10, .12, .08, -.025, .10, .10, .12, .30, .08, .28, .20, .33, .12])
ACTIONS = ("capacity", "integrity", "reserve", "support", "debt")
T_CYCLES = 90


def pos(x):
    return np.maximum(0.0, x)


class World:
    """Declared stand-ins for the parts S1 does not publish, drawn from one seed."""
    def __init__(self, seed, budget=10.0):
        g = np.random.default_rng(seed)
        a = np.zeros((N, N))
        for i in range(N):  # each function depends on 2-3 others
            for j in g.choice([k for k in range(N) if k != i], size=g.integers(2, 4), replace=False):
                a[j, i] = g.uniform(0.15, 0.6)  # a[j, i]: strength of dependency of i on j
        self.a = a
        self.beta = g.uniform(0.35, 0.65, N)
        self.surge = np.ones((T_CYCLES + 8, N))
        for i in g.choice(N, size=4, replace=False):  # a hidden surge on four functions
            t0, peak, width = g.integers(10, 50), g.uniform(2.0, 3.0), g.integers(15, 35)
            t = np.arange(T_CYCLES + 8)
            self.surge[:, i] *= 1 + (peak - 1) * np.clip(1 - np.abs(t - t0 - width / 2) / (width / 2), 0, 1)
        self.surge *= np.exp(g.normal(0, 0.03, self.surge.shape))
        self.factor = g.uniform(0.55, 1.25, (len(ACTIONS), N))  # hidden action effectiveness
        self.init = dict(c=np.ones(N), q=g.uniform(0.9, 1.0, N), r=g.uniform(0.5, 0.7, N),
                         s=np.full(N, 0.05), b=np.zeros(N), sig=np.full(N, 0.10), W=np.array(float(budget)))


def demand(st, beta, v, a, propagate=True):
    v = np.clip(v, 0.30, 3.0)
    d0 = np.maximum(0.04, beta * v)
    d = d0.copy()
    supply = st["c"] * st["q"] + st["s"]
    for _ in range(9):
        if propagate:
            short = pos(1 - supply / np.maximum(0.05, d))  # (C, N) over sources j
            dt = d0 + beta * (short @ a)
        else:
            dt = d0
        d = 0.5 * d + 0.5 * dt
    return d


def summaries(st, d, a, F, eps, g, propagate=True):
    supply = st["c"] * st["q"] + st["s"]
    m = supply / np.maximum(0.04, d) - 1
    u = d / np.maximum(0.04, supply)
    D = pos(-m).sum(-1)
    e = pos(u - 0.82) @ a if propagate else np.zeros_like(u)
    R = pos(0.45 - st["r"]).mean(-1)
    Q = (1 - st["q"]).mean(-1)
    U = pos(u - 1).mean(-1)
    V = st["sig"].mean(-1)
    B = st["b"].mean(-1)
    S = st["s"].sum(-1)
    W, M = st["W"], 0.0
    phi = np.stack([D + pos(-0.02 - m.min(-1)), F + R, U, S / N + R, Q + B, e.mean(-1), V, V + eps, F + 0 * V,
                    W / 60 + 0 * V, eps + 0 * V, eps + V, eps + F + 0 * V, B + R, (S + M) / N, F + B, B + Q,
                    (pos(1 - st["q"][..., J_SET]) + pos(0.55 - st["r"][..., J_SET])).sum(-1) / 5, V + eps + g], -1)
    return dict(m=m, u=u, D=D, e=e, R=R, Q=Q, U=U, V=V, B=B, S=S, phi=phi)


def z2_pre(st, d, a, prop):
    z = summaries(st, d, a, 0.0, 0.0, 0.0, propagate=prop)
    return z["D"] + pos(-z["m"].min(-1))


def score(st, z, use_P=True):
    R35 = pos(0.35 - st["r"]).sum(-1)
    Q80 = pos(0.80 - st["q"]).sum(-1)
    P = z["phi"] @ OMEGA if use_P else 0.0
    return -13 * z["D"] - 2.2 * R35 - 1.1 * Q80 - P - 0.40 * st["b"].sum(-1) - 0.12 * z["S"] - 0.45 * z["V"] + 0.025 * st["W"]


def transition(st, z, n_actions, couple=True, reserve_dynamics=True):
    phi = z["phi"] if couple else np.zeros_like(z["phi"])
    p = lambda k: phi[..., k - 1:k]  # phi_k as column for broadcasting
    rec, care, res, evi = IX["recovery"], IX["care_infrastructure"], IX["resources"], IX["evidence"]
    h = (st["r"][..., rec] * st["q"][..., rec])[..., None]
    f = st["q"][..., care][..., None]
    u, e, r, s, b = z["u"], z["e"], st["r"], st["s"], st["b"]
    o = pos(u - 1)
    dr = (0.035 * pos(1.11 - u) * np.maximum(0.1, h) * np.maximum(0.2, f) * (1 + 0.08 * np.minimum(2, p(14)))
          - 0.067 * pos(u - 0.72) - 0.17 * o - 0.009 * s * (1 + 0.10 * p(15)))
    if not reserve_dynamics:
        dr = np.zeros_like(dr)
    ds = 0.018 * np.minimum(0.6, o) * pos(r - 0.18) * (1 + 0.15 * p(3)) - 0.015 * s - 0.007
    dq = (0.016 * pos(1 - u) * np.maximum(0.1, h) * np.maximum(0.2, f)
          - 0.050 * o * (1 + 0.3 * b) * (1 + 0.06 * p(5)) - 0.013 * (r < 0.14))
    db = 0.040 * o + 0.013 * e * (1 + 0.10 * p(6)) - 0.014 * pos(1 - u) * h
    dsig = np.zeros_like(r)
    dsig[..., J_SIGMA] += 0.003 * np.minimum(2, p(12))
    dsig += -0.001 * pos(1 - p(7)) * st["q"][..., evi][..., None]
    if reserve_dynamics:
        dr[..., res] -= 0.004 * z["S"] * (1 + 0.07 * phi[..., 3])
        dr[..., care] -= 0.0025 * n_actions * (1 + 0.05 * phi[..., 17])
        dr[..., IX["coordination"]] -= 0.002 * n_actions * (1 + 0.05 * phi[..., 17])
    new = dict(r=np.clip(r + dr, 0, 1), q=np.clip(st["q"] + dq, 0.10, 1), s=pos(s + ds), b=pos(b + db),
               sig=np.clip(st["sig"] + dsig, 0.005, 1),
               c=st["c"] + 0.05 * (1 - st["c"]),  # stand-in: delivered capacity relaxes back
               W=np.minimum(60, st["W"] + 0.10 * st["q"][..., res] * st["q"][..., care]))
    return new


def deliver(st, course, eff):
    """Apply one course (action index k, target i) with S16 gain times effectiveness eff[k, i]."""
    k, i = course
    st = {key: v.copy() for key, v in st.items()}
    gamma = np.clip(0.45 + np.min(st["q"][..., J_D] * st["r"][..., J_D], -1), 0.25, 1)
    x = gamma * eff[k, i]
    if ACTIONS[k] == "capacity":
        st["c"][..., i] += 0.15 * x
    elif ACTIONS[k] == "integrity":
        st["q"][..., i] = np.minimum(1, st["q"][..., i] + 0.10 * x)
    elif ACTIONS[k] == "reserve":
        st["r"][..., i] = np.minimum(1, st["r"][..., i] + 0.15 * x)
    elif ACTIONS[k] == "support":
        st["s"][..., i] += 0.12 * x
    else:
        st["b"][..., i] = pos(st["b"][..., i] - 0.20 * x)
    st["r"][..., IX["resources"]] = pos(st["r"][..., IX["resources"]] - 0.01)  # collateral draw
    st["W"] = st["W"] - 2.0
    return st


COURSES = [None] + [(k, i) for k in range(len(ACTIONS)) for i in range(N)]


def run(world, H=4, use_P=True, couple=True, model="exact", connect=False, policy="predictive", omega=None):
    """One 90-cycle episode. Returns mean deficit D per cycle and the decision sequence."""
    global OMEGA
    saved = OMEGA
    if omega is not None:
        OMEGA = omega
    try:
        st = {k: np.array(v, dtype=float) for k, v in world.init.items()}
        hist, decisions, Ds, F_prev, eps = [], [], [], 0.0, 0.0
        est = np.full((len(ACTIONS), N), 0.85)  # forecasts never see the hidden factor
        prop = model != "stripped"
        for t in range(T_CYCLES):
            v_now = world.surge[t]
            hist.append(v_now)
            slope = np.clip((hist[-1] - hist[-min(5, len(hist))]) / max(1, min(5, len(hist)) - 1), -0.10, 0.13)
            F, g = (F_prev if connect is True else 0.0), 0.0
            e_ = eps if connect is True else 0.0
            # ---- choose a course ----
            if policy == "none":
                choice = None
            elif policy == "reactive":
                z = summaries(st, demand(st, world.beta, v_now, world.a), world.a, F, e_, g)
                choice = (0, int(np.argmin(z["m"]))) if z["D"] > 0 and st["W"] >= 2 else None
            else:
                C = len(COURSES)
                sim = {k: np.repeat(np.asarray(v, dtype=float)[None, ...], C, 0) for k, v in st.items()}
                for ci, course in enumerate(COURSES[1:], 1):
                    one = deliver({k: v[ci] for k, v in sim.items()}, course, est)
                    for k in sim:
                        sim[k][ci] = one[k]
                n_act = np.array([0] + [1] * (C - 1), dtype=float)
                Jh, path_D = np.zeros(C), np.zeros(C)
                for h in range(1, H + 1):
                    vf = v_now + slope * h
                    Fc = F
                    if connect == "course":  # S1's F: mean of [-m_min]+ + D over this course's own forecast snapshots
                        Fc = path_D / (h - 1) if h > 1 else np.zeros(C)
                    d = demand(sim, world.beta, vf, world.a, propagate=prop)
                    z = summaries(sim, d, world.a, Fc, e_, g, propagate=prop)
                    sim = transition(sim, z, n_act if h == 1 else 0 * n_act, couple, reserve_dynamics=prop)
                    d2 = demand(sim, world.beta, v_now + slope * (h + 1), world.a, propagate=prop)
                    F2 = (path_D + z2_pre(sim, d2, world.a, prop)) / h if connect == "course" else F
                    z2 = summaries(sim, d2, world.a, F2, e_, g, propagate=prop)
                    Jh += score(sim, z2, use_P)
                    path_D += z2["D"] + pos(-z2["m"].min(-1))
                G = (Jh - Jh[0]) / H - 0.64 * 1.0 * np.array([0] + [1] * (C - 1))
                G[1:][st["W"] < 2] = -np.inf
                best = int(np.argmax(G))
                choice = COURSES[best] if G[best] > 0 else None
                F_forecast = path_D[best if choice is not None else 0] / H
            decisions.append(choice)
            # ---- plant step (hidden effectiveness, true structure) ----
            if choice is not None:
                st = deliver(st, choice, world.factor)
            d = demand(st, world.beta, v_now, world.a)
            z = summaries(st, d, world.a, F, e_, g)
            nxt = transition(st, z, 1.0 if choice is not None else 0.0, couple)
            dn = demand(nxt, world.beta, world.surge[t + 1], world.a)
            zn = summaries(nxt, dn, world.a, 0.0, 0.0, 0.0)
            if policy == "predictive":
                eps = float(abs(F_forecast - (zn["D"] + pos(-zn["m"].min())))) if connect else 0.0
                F_prev = F_forecast if connect else 0.0
            st = nxt
            Ds.append(float(zn["D"]))
        return float(np.mean(Ds)), decisions
    finally:
        OMEGA = saved
