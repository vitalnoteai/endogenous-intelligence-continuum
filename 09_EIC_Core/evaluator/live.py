"""Does BCSO help EIC to find out what a live system does that its description leaves out? Same systems, same number of steps, one arm each.

    python -m evaluator.live out.json --trials 8 15 30 --shuffles 3

EIC runs in a process of its own with one setting of its mechanism proposals (eic/foundation/uses.py). What it hands in is a rule, as
text. The rule is judged here by other code: the live system and the rule both go through 400 fresh random steps, and the
rule is right only if it foretells every one. A system counts once, whatever number of steps it was tried with. The systems are practice
systems by EIC's engineer (practice/labelled.py), so this is development evidence only.
"""
import argparse
import ast
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
import random
import sys

from .stats import compared

ROOT = Path(__file__).resolve().parents[1]
FRESH, EFFORT, SECONDS = 400, 60000, 60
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


def one(job):
    name, arm, trials = job
    sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
    import eic.foundation as foundation
    from eic.foundation import uses
    from labelled import SYSTEMS
    s = SYSTEMS[name]
    if arm.get("labels"):
        foundation.bind = lambda system, events=(), graph=None, bind=foundation.bind: named(bind(system, events, graph), s.labels)
    uses.switch(proposals=arm["proposals"])
    eic, twin = foundation.EIC(), Twin(s.description, s.truth)
    eic.outside.ports["move"] = port = Port(twin)
    eic.ask("rig", s.description)
    for m in s.description["moves"]:
        eic.outside.grant(m["name"], "owner", "move", m["name"], 1000, 1000)
    try:
        got = eic.examine("rig", port, trials=trials, effort=EFFORT, seconds=SECONDS, mode="clean")
    except Exception as e:                                   # a crash is a failed attempt, not a missing one
        return dict(system=name, arm=arm["name"], trials=trials, right=False, foretold=0.0, bare=0.0, crashed=f"{type(e).__name__}: {e}")
    rules = eic.record.open("rig").value("rules") or []
    share, bare = right(rules, s.description, s.truth)
    return dict(system=name, arm=arm["name"], trials=trials, right=share == 1.0 and bool(rules or bare == 1.0), foretold=share, bare=bare, steps=got["trials"],
                shown=[x.get("shown", 0.0) for x in rules], says=[a["says"] for a in got["abilities"]])


def named(binding, labels):
    """A control: the right classes, written in by hand."""
    import numpy as np
    for p in binding.odds:
        v = np.zeros_like(binding.odds[p])
        v[[binding.reading.at[c] for c in labels.get(p, ())] or [-1]] = 1
        binding.odds[p] = v / v.sum()
    return binding


def arms(shuffles):
    parts = lambda links: dict(links=links, by="parts")
    return [dict(name="no BCSO", proposals="off"), dict(name="pool", proposals="as it is"),
            *(dict(name=f"pool, links scrambled {i}", proposals={"scrambled": i}) for i in range(shuffles)), dict(name="parts", proposals=parts("as it is")),
            dict(name="parts, right classes given", proposals=parts("as it is"), labels=True),
            *(dict(name=f"parts, targets shuffled {i}", proposals=parts({"targets": i})) for i in range(shuffles)),
            *(dict(name=f"right classes, targets shuffled {i}", proposals=parts({"targets": i}), labels=True) for i in range(shuffles))]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out")
    p.add_argument("--trials", type=int, nargs="+", default=[8, 15, 30])
    p.add_argument("--shuffles", type=int, default=3)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    sys.path.insert(0, str(ROOT / "practice"))
    from labelled import SYSTEMS
    chosen = arms(a.shuffles)
    jobs = [(n, arm, t) for t in a.trials for n in SYSTEMS for arm in chosen]
    with ProcessPoolExecutor(a.workers, mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=1) as pool:
        rows = list(pool.map(one, jobs))
    of = lambda arm: {(r["system"], r["trials"]): r for r in rows if r["arm"] == arm}
    out = dict(standing="development, systems by the same engineer", limits=dict(effort=EFFORT, seconds=SECONDS), rows=rows, arms={}, comparisons=[])
    for arm in chosen:
        mine = [r for r in rows if r["arm"] == arm["name"]]
        out["arms"][arm["name"]] = {f"right at {t}": sum(r["right"] for r in mine if r["trials"] == t) for t in a.trials} | dict(
            of=len(SYSTEMS), foretold=round(sum(r["foretold"] for r in mine) / len(mine), 3), crashed=sum("crashed" in r for r in mine))
    pairs = [("pool", "no BCSO"), ("parts", "no BCSO"), ("parts", "pool"), ("parts, right classes given", "pool"),
             *(("pool", f"pool, links scrambled {i}") for i in range(a.shuffles)), *(("parts", f"parts, targets shuffled {i}") for i in range(a.shuffles)), *(("parts, right classes given", f"right classes, targets shuffled {i}") for i in range(a.shuffles))]
    for new, old in pairs:
        x, y = of(new), of(old)
        got = compared([(k[0], int(x[k]["right"]), int(y[k]["right"])) for k in sorted(x)], 0.1, {}, 1 - 0.05 / len(pairs))
        out["comparisons"].append(dict(new=new, old=old, **{k: got[k] for k in ("verdict", "why", "effect", "interval", "families", "runs")}))
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(dict(arms=out["arms"], comparisons=out["comparisons"]), indent=1))


if __name__ == "__main__":
    main()
