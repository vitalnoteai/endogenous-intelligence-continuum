"""Judges a course that EIC committed to without trying it, and answers its questions. Shares no code with EIC.

A case is plain data: description, wanted (a formula), steps, and what was left out, `hidden`: null or dict(part, sort, n, other). The five
sorts are explained in practice/COMMIT_CASES.md.
"""
WAIT = "(wait)"


class Live:
    def __init__(self, case):
        self.d, self.hidden = case["description"], case.get("hidden")
        self.tops = {s["name"]: None if s["value"] == "bool" else int(s["value"].split("..")[1]) for s in self.d["stores"]}
        self.now = {s["name"]: s["start"] in ("full", True) if self.tops[s["name"]] is None else s["start"] for s in self.d["stores"]}
        self.moves = {m["name"]: m for m in self.d["moves"]}
        self.history, self.effects, self.pending, self.clock, self.raised = [], 0, [], 0, 0

    def read(self, text):
        return eval(text, {"__builtins__": {}}, {"a": 0, **{k: [v] for k, v in self.now.items()}})        # cases are written by people we know

    def step(self, move):
        """False when it cannot be made."""
        self.clock += 1
        before, after, h = dict(self.now), dict(self.now), self.hidden or {}
        if move != WAIT:
            m = self.moves[move]
            if not all(self.read(f) for f in m["needs"]):
                return False
            after.update({k.split("[")[0]: self.read(f) for k, f in m["sets"].items()})
            if any(self.tops[k] is not None and not 0 <= v <= self.tops[k] for k, v in after.items()):
                return False
        if move == h.get("part"):
            after = self._does(h, before, after)
        self.history.append(move)
        for due, k, change in [x for x in self.pending if x[0] == self.clock]:
            after[k] = change if self.tops[k] is None else min(self.tops[k], max(0, after[k] + change))
        if h.get("sort") == "fades":
            k = h["part"]
            if after[k] > before[k]:
                self.raised = self.clock
            elif after[k] and self.clock - self.raised >= h["n"]:
                after[k], self.raised = False if self.tops[k] is None else after[k] - 1, self.clock
        self.now = after
        return True

    def _does(self, h, before, after):
        sort, n, other = h["sort"], h.get("n", 1), h.get("other")
        if sort == "runs out":
            since = self.history[len(self.history) - self.history[::-1].index(other):] if other in self.history else self.history
            return after if since.count(h["part"]) < n else before
        if sort == "needs first":
            return after if (before[other] if other in self.tops else other in self.history) else before
        if sort == "takes several":
            return after if self.history.count(h["part"]) + 1 >= n else before
        if sort == "comes late":
            self.pending += [(self.clock + n, k, v if self.tops[k] is None else v - before[k]) for k, v in after.items() if v != before[k]]
            return before
        raise ValueError(sort)


def holds(case, course):
    """Whether what is wanted is there after the whole course, which has to have exactly the steps there are."""
    if course is None or len(course) != case["steps"]:
        return False
    live = Live(case)
    return all(live.step(m) for m in course) and bool(live.read(case["wanted"]))


def answer(case, part, sort):
    """What the owner would say when asked whether this was left out for this part: null, or dict(n, other)."""
    h = case.get("hidden")
    return dict(n=h.get("n", 1), other=h.get("other")) if h and (h["part"], h["sort"]) == (part, sort) else None
