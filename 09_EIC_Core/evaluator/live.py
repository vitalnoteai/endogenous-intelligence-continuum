"""A live system followed by the evaluator's own small reading, and the judge of rules about it.

A rule is handed in as text. The live system and the rule both go through 400 fresh random steps, and the rule is right only if it foretells every
one. No code of EIC is used here. `practice/live_systems.py` runs EIC on such systems and hands its rules in.
"""
import ast
import random

FRESH = 400
WAITED = "(waited)"


class Twin:
    """A live system, followed here by the evaluator's own small reading of a description with one member."""

    def __init__(self, description, truth):
        self.d, self.truth, self.memory = description, truth, {}
        self.tops = {s["name"]: int(s["value"][3:]) if ".." in s["value"] else None for s in description["stores"]}
        self.now = {s["name"]: s["start"] if self.tops[s["name"]] is not None else False for s in description["stores"]}
        self.moves = {m["name"]: m for m in description["moves"]}

    def value(self, text):
        return eval(text, {"__builtins__": {}}, {"a": 0, **{k: [v] for k, v in self.now.items()}})      # texts from practice/labelled.py only

    def open(self):
        out = [WAITED]
        for m in self.moves.values():
            said = self.said(m["name"])
            if all(self.value(f) for f in m["needs"]) and all(self.tops[k] is None or 0 <= v <= self.tops[k] for k, v in said.items()):
                out.append(m["name"])
        return out

    def said(self, move):
        """What the description says it leads to."""
        return self.now if move == WAITED else {**self.now, **{k.split("[")[0]: self.value(f) for k, f in self.moves[move]["sets"].items()}}

    def step(self, move):
        """Make the step. True when it was carried out, False when it was refused."""
        before, after = dict(self.now), dict(self.said(move))
        if self.truth(before, after, None if move == WAITED else move, self.memory) is False:
            return False
        self.now = after
        return True


class Port:
    """What EIC is given to work on: it can look, wait and send a step."""
    sure = True

    def __init__(self, twin):
        self.twin, self.kept = twin, {}

    def state(self):
        return {(k, (0,)): v for k, v in self.twin.now.items()}

    def wait(self):
        self.twin.step(WAITED)

    def send(self, key, target, body):
        if target not in self.twin.open() or not self.twin.step(target):
            raise PermissionError("not now")
        self.kept[key] = body
        return dict(key=key)

    def look(self, key, target):
        return self.kept.get(key)


def right(rules, description, truth, seed=0):
    assert len(description["kinds"]) == 1 and set(description["kinds"].values()) == {1}, "the numbering of records in a rule is only read here for one member"
    """The share of fresh steps foretold, with and without the rules. 1.0 for the first means they are right."""
    live, r = Twin(description, truth), random.Random(seed)
    moves, stores = [m["name"] for m in description["moves"]], [s["name"] for s in description["stores"]]
    hidden = [[(compile(b, "rule", "eval"), ast.literal_eval(s)) for b, s in x["hidden"]] for x in rules]
    held = [[s for _, s in h] for h in hidden]
    row = lambda name: tuple(int(name == n) for n in (*moves, WAITED))
    plain, last, hit, bare = (lambda v: int(v) if v is not None else -1), None, 0, 0
    names = {"__builtins__": {}, "max": max, "min": min}
    for _ in range(FRESH):
        move = r.choice(live.open())
        said, before = live.said(move), dict(live.now)
        told = {k: plain(v) for k, v in said.items()}
        for x, h in zip(rules, held):
            if x["move"] == move:
                record = x["entry"][0]
                given = {"d": plain(said[record]), "e": plain(before[record]), **{f"v{i}": plain(before[s]) for i, s in enumerate(stores)}, **{f"f{i}": v for i, v in enumerate(h)}}
                told[record] = plain(eval(x["text"], names, given))
        done = live.step(move)
        came = {k: plain(v) for k, v in live.now.items()}
        hit += told == came
        bare += {k: plain(v) for k, v in said.items()} == came
        this = row(move if done else "")
        held = [[eval(b, names, dict(s=v, x=this, p=last or this)) for (b, _), v in zip(h, vs)] for h, vs in zip(hidden, held)]
        last = this
    return hit / FRESH, bare / FRESH
