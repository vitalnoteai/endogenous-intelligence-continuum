"""Fits the weights of a set of views to lessons. Only training needs this; it uses numpy."""
import copy
import math

import numpy as np

from .views import NONE, Sense, look

HOLD, STEPS = 4.0, 40             # pull of the weights towards zero, and the most steps of one fit
OFTEN = 15                        # lessons a feature must appear in before it gets a weight; what is seen once teaches nothing
COMMON = .05                      # a link between two words met in more than this share of the lessons is left out: it tells little and costs most


class Table:
    """What each view sees in each lesson, worked out once and used by every candidate."""

    def __init__(self, items, answers, groups):
        self.items, self.groups = items, np.array(groups)
        self.first = np.cumsum([0] + [len(x["history"]) + 1 for x in items])              # where the rows of a lesson begin
        self.of = np.repeat(np.arange(len(items)), np.diff(self.first))
        self.right = np.array([self.first[k] + (len(x["history"]) if a is None else a) for k, (x, a) in enumerate(zip(items, answers))])
        self.seen = {}

    def view(self, v):
        if v not in self.seen:
            names, rows, cols, amounts, r = {}, [], [], [], 0
            for x in self.items:
                for i in [*range(len(x["history"])), NONE]:
                    for f, a in look(v, x, i).items():
                        if a:
                            rows.append(r), cols.append(names.setdefault(f, len(names))), amounts.append(a)
                    r += 1
            rows, cols, amounts = np.array(rows, int), np.array(cols, int), np.array(amounts, float)
            lessons = np.unique(np.stack([cols, self.of[rows]]), axis=1)[0] if len(rows) else cols
            count = np.bincount(lessons, minlength=len(names))
            keep = (count >= OFTEN) & ((v[0] != "link") | (count <= COMMON * len(self.items)))
            new, inside = np.cumsum(keep) - 1, keep[cols]
            self.seen[v] = [f for f, k in zip(names, keep) if k], rows[inside], new[cols[inside]], amounts[inside]
        return self.seen[v]


def shares(scores, of, n):
    top = np.full(n, -np.inf)
    np.maximum.at(top, of, scores)
    e = np.exp(scores - top[of])
    total = np.bincount(of, e, n)
    return e / total[of], np.log(total) + top


def fit(table, views, use, hold=HOLD, steps=STEPS):
    """Weights for these views from the lessons in `use` (a mask). Returns (views, offsets, weights)."""
    parts, at = [table.view(v) for v in views], 0
    offsets, rows, cols, amounts = [], [], [], []
    for names, r, c, a in parts:
        offsets.append(at)
        rows.append(r), cols.append(c + at), amounts.append(a)
        at += len(names)
    rows, cols, amounts = (np.concatenate(x) if x else np.array([], int) for x in (rows, cols, amounts))
    keep, n = use[table.of], len(table.items)
    inside = keep[rows]
    r, c, a, size = rows[inside], cols[inside], amounts[inside], len(table.of)
    weight = use / max(1, use.sum())
    right = table.right[use]

    def value(w):
        s = np.bincount(r, a * w[c], size)
        p, log = shares(s, table.of, n)
        loss = float((log * weight).sum() - s[right].sum() / max(1, use.sum()) + hold * (w @ w) / 2 / use.sum())
        g = p * weight[table.of]
        g[right] -= 1 / use.sum()
        return loss, np.bincount(c, a * g[r], at) + hold * w / use.sum()
    w = lbfgs(value, np.zeros(at), steps) if at else np.zeros(0)
    return dict(views=views, offsets=offsets, w=w, rows=rows, cols=cols, amounts=amounts)


def lbfgs(value, w, steps, memory=8):
    f, g = value(w)
    past = []
    for _ in range(steps):
        d, alphas = -g, []
        for s, y, rho in reversed(past):
            alphas.append(rho * (s @ d))
            d = d - alphas[-1] * y
        if past:
            s, y, _ = past[-1]
            d = d * ((s @ y) / (y @ y))
        for (s, y, rho), alpha in zip(past, reversed(alphas)):
            d = d + (alpha - rho * (y @ d)) * s
        slope, t = g @ d, 1.0 if past else 1 / max(1e-9, np.abs(g).sum())
        while True:
            f2, g2 = value(w + t * d)
            if f2 <= f + 1e-4 * t * slope or t < 1e-8:
                break
            t /= 2
        s, y = t * d, g2 - g
        done = f - f2 < 1e-6
        if s @ y > 1e-12:
            past = [*past, (s, y, 1 / (s @ y))][-memory:]
        w, f, g = w + s, f2, g2
        if done:
            break
    return w


def score(table, fitted, use):
    """Bits gained over guessing in each lesson of `use`."""
    n = len(table.items)
    s = np.bincount(fitted["rows"], fitted["amounts"] * fitted["w"][fitted["cols"]], len(table.of)) if len(fitted["w"]) else np.zeros(len(table.of))
    p, _ = shares(s, table.of, n)
    return np.log2(np.maximum(p[table.right], 1e-12) * np.diff(table.first))[use]


def by_family(table, views, folds, hold=HOLD):
    """Mean bits on families left out of the fit, each family counting the same. folds: families left out together."""
    out = {}
    for left in folds:
        aside = np.isin(table.groups, left)
        fitted = fit(table, views, ~aside, hold)
        for g in left:
            out[g] = float(score(table, fitted, table.groups == g).mean())
    return out


def sense(table, views, about=None, hold=HOLD, small=1e-4):
    """The trained state from all lessons of the table."""
    f = fit(table, views, np.ones(len(table.items), bool), hold)
    weights = {}
    for v, at in zip(views, f["offsets"]):
        names = table.view(v)[0]
        weights["|".join(v)] = {name: round(float(x), 5) for name, x in zip(names, f["w"][at:at + len(names)]) if abs(x) > small}
    return Sense(views, weights, about)


class Learner:
    """A set of views whose weights are fitted anew to all lessons it was given so far, for `arms.practise`. A row names its lesson in
    the table as `at`. `start`: lessons the checkpoint had already seen."""

    def __init__(self, table, views, start=(), about=None):
        self.table, self.views, self.about = table, list(views), about or {}
        self.taken = np.zeros(len(table.items), bool)
        self.taken[list(start)] = True
        self._fit()

    def _fit(self):
        self.fitted = fit(self.table, self.views, self.taken) if self.taken.any() else None

    def fork(self):
        """Another learner in the same state. The table is shared; it does not change."""
        new = copy.copy(self)
        new.taken = self.taken.copy()
        return new

    def learn(self, rows):
        self.taken[[r["at"] for r in rows]] = True
        self._fit()

    def bits(self, rows):
        """Mean bits over guessing on these lessons, each group counting the same."""
        use = np.zeros(len(self.table.items), bool)
        use[[r["at"] for r in rows]] = True
        if self.fitted is None:
            return 0.0
        got, groups = score(self.table, self.fitted, use), self.table.groups[use]
        return float(np.mean([got[groups == g].mean() for g in np.unique(groups)]))

    def saved(self, small=1e-4):
        weights = {"|".join(v): {} for v in self.views}
        if self.fitted is not None:
            for v, at in zip(self.views, self.fitted["offsets"]):
                names = self.table.view(v)[0]
                weights["|".join(v)] = {name: round(float(x), 5) for name, x in zip(names, self.fitted["w"][at:at + len(names)]) if abs(x) > small}
        return Sense(self.views, weights, dict(self.about, lessons=int(self.taken.sum()))).saved()
