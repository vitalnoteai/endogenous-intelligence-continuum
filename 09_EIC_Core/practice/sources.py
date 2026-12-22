"""Practice for looking facts up: made-up sources whose faults are known, so that every choice can be checked.

    python3 practice/sources.py [cases] [first seed]

Each case is a choice between three options over eight facts, two for each of four quantities. The last two quantities are in every
option alike or have too little weight to change anything; EIC is not told which. One look is one request for one quantity. The sources differ in how often they are right and how long they take, one of
them copies another, and nothing says so except the origin it names. The owner has measured a few other things.
The same number of looks, or no limit, is given to each way of looking:

    eic       as built
    all       asks every source for every fact, then weighs the answers in the same way
    random    asks at random, as often as EIC did, then weighs the answers in the same way
    first     asks one source for each fact and believes it, up to as many looks as EIC used
    none      asks nothing and guesses from the owner's limits

Written by the engineer: practice, not evidence.
"""
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.foundation import EIC                                                      # noqa: E402
from eic.foundation.loop import Control                                             # noqa: E402
from eic.foundation.sources.ports import Reading                                    # noqa: E402
from eic.foundation.sources.seek import Look, Question                              # noqa: E402
from eic.foundation.sources.weigh import Choice                                     # noqa: E402


class Planted:
    """A source with known faults. right: how often it tells the truth. copies: a source it repeats, faults and all."""
    licence, says_units, url = "made up", True, "planted"

    def __init__(self, name, truth, right, rng, copies=None, tells=True, holes=0.0):
        self.name, self.publishers, self.asked, self.said = name, (name,), 0, {}
        for thing, v in truth.items():
            if copies:
                if thing in copies.said:
                    self.said[thing] = copies.said[thing]
            elif rng.random() >= holes:
                self.said[thing] = v if rng.random() < right else rng.randrange(0, 101)
        self.origins = () if not tells else (copies.name,) if copies else (name,)

    def things(self, send, names):
        return send(lambda: list(self.said), "what it has")

    def fields(self, send, words, when):
        return [(words, words, "")]

    def read(self, send, names, fields, when=""):
        self.asked += 1
        got = send(lambda: {n: [Reading(str(self.said[n]), item=n, origins=self.origins)] for n in names if n in self.said}, f"{names}")
        return {fields[0]: got}


def case(seed):
    rng = random.Random(seed)
    truth = {f"thing {i}": rng.randrange(0, 101) for i in range(20)}
    good, fair = rng.uniform(0.85, 0.98), rng.uniform(0.6, 0.8)
    a = Planted("alpha", truth, good, rng, holes=0.1)
    b = Planted("beta", truth, fair, rng)
    c = Planted("gamma", truth, rng.uniform(0.3, 0.5), rng)
    d = Planted("delta", truth, 0, rng, copies=c)
    sources = [a, b, c, d]
    rng.shuffle(sources)
    x = [f"f{i}" for i in range(8)]
    k = [rng.randint(1, 5) for _ in range(4)]
    options = dict(one=f"{k[0]} * f0 + {k[1]} * f1 + 3 * f4 + f5", two=f"{k[2]} * f2 + {k[3]} * f3 + 3 * f4 + f5",
                   three=f"{rng.randint(150, 350)} + 3 * f4 + f5 + 0.01 * f6 - 0.01 * f7")
    facts = {f: dict(of=f"thing {i}", what=f"amount {i // 2}", between=(0, 100)) for i, f in enumerate(x)}
    return truth, sources, options, facts, {f"thing {i}": truth[f"thing {i}"] for i in range(12, 18)}


def started(seed):
    truth, sources, options, facts, measured = case(seed)
    e = EIC(sources=sources)
    for s in sources:
        e.outside.grant("may " + s.name, "owner", "read", s.name, 9999, 9999)
    for i, (thing, v) in enumerate(measured.items()):
        e.fact("owner's own", f"m{i}", thing, f"amount {i // 3}", between=(0, 100))
        e.tell("owner's own", f"m{i}", v)
    return e, truth, sources, options, facts


class Other(Question):
    """The same weighing of answers, with another way to pick the looks."""

    def __init__(self, *a, way, looks, rng):
        super().__init__(*a)
        self.way, self.left, self.rng = way, looks, rng

    def problem(self, case, state):
        looks = [Look(s, new) for s in self.sources.all for q in range(4)
                 if (new := tuple(f for f in self.facts[2 * q:2 * q + 2] if (s, f) not in self.done and (s, f) not in self.failed))]
        if self.way == "first":
            looks = [x for x in looks if not any(f == x.facts[0] for _, f in self.done)]
        if not looks or self.left <= 0:
            return None
        if self.way != "all":
            self.rng.shuffle(looks)
        self.left -= 1
        from eic.foundation.sources.seek import Lack
        return Lack("looks", tuple(looks))


def run(seed, price):
    e, truth, sources, options, facts = started(seed)
    choice = Choice(options)
    real = choice.worth({f: truth[d["of"]] for f, d in facts.items()})
    best = max(real.values())
    got = e.decide("c", "which", options, facts, price=price, seconds=60)
    looks = sum(e.heard.case.value("tally:" + s.name, [0])[0] for s in sources)
    idle = [f for f in ("f4", "f5", "f6", "f7") if got["facts"][f]["said_by"] or got["facts"][f]["no_answer"]]
    out = dict(eic=(best - real[got["choice"]], looks, got["wrong"]), idle=len(idle))
    for way, n in (("all", 10 ** 6), ("random", looks), ("first", looks), ("none", 0)):
        e, _, sources, options, facts = started(seed)
        work = e.record.open("c")
        for f, d in facts.items():
            e.fact("c", f, **d)
        q = Other(e.sources, e.heard, "which", choice, None, 0.0, way=way, looks=n, rng=random.Random(seed))
        _, state = q.go(work, Control(400000, 60))
        used = sum(e.heard.case.value("tally:" + s.name, [0])[0] for s in sources)
        out[way] = (best - real[state.doubt.choice], used, state.doubt.wrong)
    return out


if __name__ == "__main__":
    n, first = int(sys.argv[1]) if len(sys.argv) > 1 else 20, int(sys.argv[2]) if len(sys.argv) > 2 else 0
    price = dict(look=1.0)
    rows = [run(s, price) for s in range(first, first + n)]
    print(json.dumps(dict(cases=n, first=first, price=price, ways={w: dict(
        right=sum(r[w][0] == 0 for r in rows), lost=round(sum(r[w][0] for r in rows) / n, 2), looks=round(sum(r[w][1] for r in rows) / n, 2),
        lost_with_looks=round(sum(r[w][0] + price["look"] * r[w][1] for r in rows) / n, 2),
        said_wrong=round(sum(r[w][2] for r in rows) / n, 3)) for w in ("eic", "all", "random", "first", "none")},
        looked_at_facts_that_cannot_matter=sum(r["idle"] for r in rows))))
