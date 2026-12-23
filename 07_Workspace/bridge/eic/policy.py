"""Learned judgement about where effort is likely to pay.

Two small models read the visible features of a goal. One estimates how likely each operation is to
appear in its answer, which sets the price of using it. It learns from requests EIC has solved and
from problems it set itself. The other estimates which approach will solve the goal, which sets the
approach's share of effort. It learns from requests only: problems made for practice show what an
operation is good for, but how often each approach is needed there is an accident of how they were
made. Every kind of request counts the same, however much work it took, and a choice of approach is
trusted only once it has foreseen what solved kinds of request it was not shown.

Both start uninformed and can only shift effort: nothing is ever ruled out.
"""
from collections import Counter
from math import log2, sqrt
from statistics import fmean, stdev

import numpy as np

from .language import FNS, OPS, phrase_words

SPAN = 5.0              # the most bits learning may add to an operation's own price
FLOOR = 0.25            # share of effort that ignores what has been learned
WEIGHT = 40.0           # what one kind of request teaches about operations. One problem EIC set itself teaches 1
VOTES = 8.0             # what one kind of request teaches about approaches, against as many votes shared equally by all approaches
FOLDS = 10              # a choice of approach is examined on this many groups of kinds, each foreseen from the others


HINT = 4.0              # the most bits saved when the request's wording names what an operation does
PHRASES = phrase_words()
SHARED = Counter(w for own in PHRASES.values() for w in own)


def hinted(words):
    """Operations whose plain description shares words with the request, and the bits that saves.

    A word that describes few operations says much about which one is meant; "number" says nothing.
    """
    stems, out = {w[:6].lower() for w in words}, {}
    for name, own in PHRASES.items():
        saved = max((log2(len(PHRASES) / SHARED[w]) - 2 for w in own & stems), default=0)
        if saved > 0:
            out[name] = min(HINT, saved)
    return out


def _sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


class Model:
    """How likely each of several things is, going by the visible features of a goal. `single`: exactly one of them is the case."""

    def __init__(self, single=False):
        self.single, self.features, self.names, self.seen = single, {}, [], 0
        self.base, self.weights = np.zeros(0), np.zeros((0, 1))

    def fit(self, examples, prior=None, steps=220, decay=2.0, hold=6.0, often=3):
        """examples: [(features, the names that applied, weight)]. Features met less often than `often` are left out.

        With a prior, judgement moves away from it only as far as the new lessons justify.
        """
        if not examples:
            return prior or self
        before = prior if prior is not None and prior.names else None
        counts = Counter(x for f, _, _ in examples for x in f)
        self.features = {x: i for i, x in enumerate(sorted({x for x, c in counts.items() if c >= often} | set(before.features if before else ())))}
        self.names = sorted({n for _, used, _ in examples for n in used} | set(before.names if before else ()))
        place, w = {n: i for i, n in enumerate(self.names)}, np.array([e[2] for e in examples], dtype=np.float32)
        x, y = (np.zeros((len(examples), width), dtype=np.float32) for width in (len(self.features) + 1, len(self.names)))
        x[:, -1] = 1
        for r, (f, used, _) in enumerate(examples):
            x[r, [self.features[name] for name in f if name in self.features]] = 1
            y[r, [place[n] for n in used]] = 1
        self.base = (w @ y + 0.5) / (w.sum() + 1)
        if before:
            past = min(before.seen, 4000)
            old = np.full(len(self.names), 0.5 / (past + 1))
            old[[place[n] for n in before.names]] = before.base
            self.base = (old * past + self.base * w.sum()) / (past + w.sum())
        self.weights = self._train(x, y, w, before._carried(self) if before else None, steps, decay, hold)
        self.seen = len(examples) + (before.seen if before else 0)
        return self

    def _carried(self, new):
        """These weights laid out for another set of features and names, with a mark on those that were known."""
        shape = len(new.features) + 1, len(new.names)
        moved, held = np.zeros(shape, dtype=np.float32), np.zeros(shape, dtype=bool)
        moved[-1] = self.weights[-1].min() - 1          # something never seen before starts out less likely than anything known
        at = np.ix_([*(new.features[f] for f in self.features), -1], [new.names.index(n) for n in self.names])
        moved[at] = self.weights[[*self.features.values(), -1]]
        held[at] = True
        return moved, held

    def _train(self, x, y, w, known, steps, decay, hold):
        """Penalised logistic regression by accelerated gradient descent, pulled toward what was known before."""
        n = w.sum()
        base = np.clip((w @ y + 0.5) / (n + 1), 1e-4, 1 - 1e-4)
        weights = np.zeros((x.shape[1], y.shape[1]), dtype=np.float32)
        weights[-1] = np.log(base) if self.single else np.log(base / (1 - base))
        penalty = np.full(weights.shape, decay / n, dtype=np.float32)
        penalty[-1] = 0
        if known is not None:
            weights = known[0].copy()
            penalty[known[1]] = hold / n
        origin = weights.copy() if known is not None else np.zeros_like(weights)
        speed = np.zeros_like(weights)
        # The steepest the slope can change bounds the step; a softmax bends twice as fast as a sigmoid.
        rate = 1.0 / (max(1.0, float((x ** 2).sum(axis=1).max())) * (0.5 if self.single else 0.25) + float(penalty.max()))
        for step in range(steps):
            ahead = weights + 0.9 * speed
            slope = x.T @ ((self._likely(x @ ahead) - y) * w[:, None]) / n + penalty * (ahead - origin)
            speed = 0.9 * speed - rate * slope
            weights = weights + speed
        return weights

    def _likely(self, z):
        if not self.single:
            return _sigmoid(z)
        p = np.exp(z - z.max(axis=-1, keepdims=True))
        return p / p.sum(axis=-1, keepdims=True)

    def likely(self, features):
        """The probability of each name, for a goal that looks like this."""
        x = np.zeros(len(self.features) + 1, dtype=np.float32)
        x[[self.features[f] for f in features if f in self.features] + [-1]] = 1
        return self._likely(x @ self.weights)

    def state(self):
        return {"features": sorted(self.features, key=self.features.get), "names": self.names, "seen": self.seen,
                "base": [round(float(v), 5) for v in self.base], "weights": [[round(float(v), 3) for v in row] for row in self.weights]}

    @classmethod
    def load(cls, state, single=False):
        out = cls(single)
        if state and state["names"]:
            out.features, out.names, out.seen = {f: i for i, f in enumerate(state["features"])}, list(state["names"]), state["seen"]
            out.base, out.weights = np.array(state["base"], dtype=np.float32), np.array(state["weights"], dtype=np.float32)
        return out


def shared(model, features, names, floor=FLOOR):
    """How effort is split among the approaches. The square root is the best split among uncertain bets."""
    if not model.names:
        return {n: 1 / len(names) for n in names}
    promise = {n: sqrt(p) for n, p in zip(model.names, model.likely(features).tolist())}
    low = min(promise.values())
    promise = {n: promise.get(n, low) for n in names}
    total = sum(promise.values())
    return {n: (1 - floor) * v / total + floor / len(names) for n, v in promise.items()}


def foreseeing(kinds, names, prior=None):
    """A model of which approach will work, and a report on how it did with kinds of request it was not shown.

    kinds: for each kind of request, [(features, the approach that worked)]. What was learned here is used only if it would have
    given more effort to what worked than what was held before, or than equal shares, by more than chance explains.
    """
    kinds = [held for held in ([(f, t) for f, t in rows if t in names] for rows in kinds) if held]

    def learned(kinds, start=None):
        met = Counter(x for held in kinds for x in {x for f, _ in held for x in f})
        telling = {x for x, n in met.items() if n > 1} | set(start.features if start else ())     # what only one kind has says nothing about others
        rows = [([x for x in f if x in telling], [t], VOTES / len(held)) for held in kinds for f, t in held]
        rows += [] if start else [([], [n], VOTES / len(names)) for n in names]
        return Model(single=True).fit(rows, start, decay=1.0, often=1)

    plans = {"equal shares": lambda rest: Model(single=True), "requests solved here": learned}
    if prior is not None and prior.names:
        plans = {"as inherited": lambda rest: prior, **plans, "inherited, then requests solved here": lambda rest: learned(rest, prior)}
    marks = {}
    for name, plan in plans.items():
        marks[name] = []
        for i in range(min(FOLDS, len(kinds))):
            model = plan([held for j, held in enumerate(kinds) if j % FOLDS != i])
            marks[name] += [fmean(log2(shared(model, f, names)[t]) for f, t in held) for held in kinds[i::FOLDS]]
    best = next(iter(plans))
    for name in plans:
        gain = [a - b for a, b in zip(marks[name], marks[best])]
        if len(gain) > 1 and fmean(gain) > stdev(gain) / sqrt(len(gain)):
            best = name
    return plans[best](kinds), {"kinds": len(kinds), "from": best, "effort where it worked": {n: round(2 ** fmean(m), 4) for n, m in marks.items() if m}}


class Policy:
    def __init__(self, operations=None, approaches=None):
        self.operations, self.approaches, self.report = operations or Model(), approaches or Model(single=True), {}

    def fit(self, lessons, names=(), prior=None):
        """lessons: [(features, operations used, the approach that worked or None, kind of request or None for practice)]

        names: every approach there is. With a prior, judgement moves away from it only as far as the new lessons justify.
        """
        kinds, rows = {}, []
        for looks, used, worked, kind in lessons:
            if kind is None:
                rows.append((looks, used, 1.0))
            else:
                kinds.setdefault(kind, []).append((looks, used, worked))
        rows += [(looks, used, WEIGHT / len(held)) for held in kinds.values() for looks, used, _ in held]
        self.operations = Model().fit(rows, prior.operations if prior else None)
        self.approaches, self.report = foreseeing([[(looks, worked) for looks, _, worked in held] for held in kinds.values()], names, prior.approaches if prior else None)
        return self

    # -------------------------------------------------- advice

    def prices(self, features, words=()):
        """Price of each operation, in bits, for a goal that looks like this, in a request with these words."""
        own = lambda n: OPS[n].bits if n in OPS else FNS[n].bits if n in FNS else 5
        out, model = {}, self.operations
        if model.names:
            for name, likely, usual in zip(model.names, model.likely(features).tolist(), model.base.tolist()):
                shift = log2(max(usual, 1e-3) / max(likely, 1e-4))
                out[name] = max(1.5, own(name) + max(-SPAN, min(SPAN, shift)))
        for n, saved in (hinted(words) if words else {}).items():
            out[n] = max(1.5, out.get(n, own(n)) - saved)
        return out

    def tactics(self, features, names, floor=FLOOR):
        """Each approach's share of effort, for a goal that looks like this."""
        return shared(self.approaches, features, names, floor)

    # -------------------------------------------------- storage

    def state(self):
        return {"operations": self.operations.state(), "approaches": self.approaches.state()}

    @classmethod
    def load(cls, state):
        if state and "op_weights" in state:         # an earlier version learned its choice of approach from practice, which misled it
            state = {"operations": {**{k: state[k] for k in ("features", "seen", "base")}, "names": state["ops"], "weights": state["op_weights"]}}
        return cls(Model.load((state or {}).get("operations")), Model.load((state or {}).get("approaches"), single=True))
