"""Learned judgement about where effort is likely to pay.

Two small models read the visible features of a goal. One estimates how likely each operation is to
appear in its answer, which sets the price of using it. The other estimates which tactic is likely
to solve it, which sets the tactic's share of effort. Both start uninformed, learn only from solved
work and self-set practice, and can only shift effort: nothing is ever ruled out.
"""
from collections import Counter
from math import log2

import numpy as np

from .language import FNS, OPS, phrase_words

SPAN = 5.0              # the most bits learning may add to an operation's own price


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


class Policy:
    def __init__(self):
        self.features, self.ops, self.names = {}, [], []
        self.op_weights = np.zeros((0, 1))
        self.tactic_weights = np.zeros((0, 1))
        self.base = np.zeros(0)
        self.seen = 0

    # -------------------------------------------------- learning

    def fit(self, examples, steps=220, decay=2.0):
        """examples: [(features, operations used, tactic that solved it or None, weight)]."""
        examples = [e for e in examples if e[0]]
        if not examples:
            return self
        counts = {}
        for f, _, _, _ in examples:
            for x in f:
                counts[x] = counts.get(x, 0) + 1
        self.features = {x: i for i, x in enumerate(sorted(x for x, c in counts.items() if c >= 3))}
        self.ops = sorted({o for _, used, _, _ in examples for o in used})
        self.names = sorted({t for _, _, t, _ in examples if t})
        x = np.zeros((len(examples), len(self.features) + 1), dtype=np.float32)
        x[:, -1] = 1
        y = np.zeros((len(examples), len(self.ops)), dtype=np.float32)
        place = {o: i for i, o in enumerate(self.ops)}
        w = np.array([e[3] for e in examples], dtype=np.float32)
        for r, (f, used, _, _) in enumerate(examples):
            for name in f:
                if name in self.features:
                    x[r, self.features[name]] = 1
            for o in used:
                y[r, place[o]] = 1
        self.base = (w @ y + 0.5) / (w.sum() + 1)
        self.op_weights = self._train(x, y, w, steps, decay, softmax=False)
        solved = [r for r, e in enumerate(examples) if e[2]]
        if solved and len(self.names) > 1:
            t = np.zeros((len(solved), len(self.names)), dtype=np.float32)
            where = {n: i for i, n in enumerate(self.names)}
            for i, r in enumerate(solved):
                t[i, where[examples[r][2]]] = 1
            self.tactic_weights = self._train(x[solved], t, w[solved], steps, decay, softmax=True)
        self.seen = len(examples)
        return self

    @staticmethod
    def _train(x, y, w, steps, decay, softmax):
        """Penalised logistic regression by accelerated gradient descent."""
        n = w.sum()
        base = np.clip((w @ y + 0.5) / (n + 1), 1e-4, 1 - 1e-4)
        weights = np.zeros((x.shape[1], y.shape[1]), dtype=np.float32)
        weights[-1] = np.log(base) if softmax else np.log(base / (1 - base))
        speed = np.zeros_like(weights)
        rate = 4.0 / max(1.0, float((x ** 2).sum(axis=1).max()))
        penalty = np.full((x.shape[1], 1), decay / n, dtype=np.float32)
        penalty[-1] = 0
        for step in range(steps):
            ahead = weights + 0.9 * speed
            z = x @ ahead
            if softmax:
                z -= z.max(axis=1, keepdims=True)
                p = np.exp(z)
                p /= p.sum(axis=1, keepdims=True)
            else:
                p = _sigmoid(z)
            slope = x.T @ ((p - y) * w[:, None]) / n + penalty * ahead
            speed = 0.9 * speed - rate * slope
            weights = weights + speed
        return weights

    # -------------------------------------------------- advice

    def vector(self, features):
        x = np.zeros(len(self.features) + 1, dtype=np.float32)
        x[-1] = 1
        for f in features:
            i = self.features.get(f)
            if i is not None:
                x[i] = 1
        return x

    def prices(self, features, words=()):
        """Price of each operation, in bits, for a goal that looks like this."""
        hints = hinted(words) if words else {}
        if not len(self.ops):
            return {n: max(1.5, (OPS[n].bits if n in OPS else FNS[n].bits) - saved) for n, saved in hints.items()}
        p = _sigmoid(self.vector(set(features) | {f"says:{w}" for w in words}) @ self.op_weights)
        out = {}
        for name, likely, usual in zip(self.ops, p, self.base):
            own = OPS[name].bits if name in OPS else FNS[name].bits if name in FNS else 5
            shift = float(np.log2(max(usual, 1e-3) / max(float(likely), 1e-4)))
            out[name] = max(1.5, own + max(-SPAN, min(SPAN, shift)))
        for n, saved in hints.items():
            out[n] = max(1.5, out.get(n, OPS[n].bits if n in OPS else FNS[n].bits) - saved)
        return out

    def tactics(self, features, names, words=()):
        """Relative promise of each tactic. The square root is the best split of effort among uncertain bets."""
        if not self.names or not len(self.tactic_weights):
            return {}
        z = self.vector(set(features) | {f"says:{w}" for w in words}) @ self.tactic_weights
        p = np.exp(z - z.max())
        p /= p.sum()
        known = {n: float(np.sqrt(v)) for n, v in zip(self.names, p)}
        low = min(known.values())
        return {n: known.get(n, low) for n in names}

    # -------------------------------------------------- storage

    def state(self):
        return {"features": sorted(self.features, key=self.features.get), "ops": self.ops, "tactics": self.names, "seen": self.seen,
                "base": [round(float(v), 5) for v in self.base],
                "op_weights": [[round(float(v), 3) for v in row] for row in self.op_weights],
                "tactic_weights": [[round(float(v), 3) for v in row] for row in self.tactic_weights]}

    @classmethod
    def load(cls, state):
        out = cls()
        if state:
            out.features = {f: i for i, f in enumerate(state["features"])}
            out.ops, out.names, out.seen = list(state["ops"]), list(state["tactics"]), state["seen"]
            out.base = np.array(state["base"], dtype=np.float32)
            out.op_weights = np.array(state["op_weights"], dtype=np.float32)
            out.tactic_weights = np.array(state["tactic_weights"], dtype=np.float32)
        return out
