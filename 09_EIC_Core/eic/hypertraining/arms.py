"""Four ways to practise from one starting checkpoint, as on page 8 of the architecture (EIC-Architecture.pdf, December 22, 2026).

    unaided     no source. The learner stays as it was; whatever another arm gains is measured from here
    single      one source alone, for each source
    uniform     each block of practice comes from a source drawn evenly
    adaptive    EIC picks the source of each block from what each has brought so far for its cost, "none of them" among them

Every arm starts from the same checkpoint and may spend the same number of lessons. Blocks that brought nothing are charged and
kept in the record. An arm sees development results only. The final cases are never handed to this module: it writes
frozen states with fingerprints, and `judge.py` tests those elsewhere.

A gap (`Gap`) is written down first: what fails, how it is measured, which gain matters, what may be spent.
"""
from collections import defaultdict
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import random
import re
import time

NONE = "none"


@dataclass(frozen=True)
class Gap:
    skill: str
    failure: str                       # what was seen to fail, and where that is on record
    parent: str                        # fingerprint of the checkpoint every arm starts from
    metric: str
    gain: float                        # the smallest gain that matters
    lessons: int                       # what one arm may spend
    block: int


def fingerprint(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def families(rows, key=("group", "text"), least=5):
    """A family number for each row. Rows belong together when they come from one conversation or room, or when they say the same but
    for numbers. Short sayings such as "yes please" tie nothing together."""
    top = list(range(len(rows)))

    def find(i):
        while top[i] != i:
            top[i] = top[top[i]]
            i = top[i]
        return i
    first = {}
    for i, r in enumerate(rows):
        said = re.findall(r"[^\W\d_]+|#", re.sub(r"\d+", "#", r[key[1]].lower()))
        for k in [("from", r[key[0]])] + ([("says", *said)] if len(said) >= least else []):
            top[find(i)] = find(first.setdefault(k, i))
    return [find(i) for i in range(len(rows))]


def reserve(rows, share=.2, salt="eic", **k):
    """Whether each row is set aside for development. Whole families go together, by a fingerprint of their members and nothing else."""
    of, names = families(rows, **k), defaultdict(list)
    for i, f in enumerate(of):
        names[f].append(str(rows[i]["group"]))
    aside = {f: int(hashlib.sha256(f"{salt}:{min(n)}".encode()).hexdigest()[:8], 16) / 16 ** 8 < share for f, n in names.items()}
    return [aside[f] for f in of]


class Picker:
    """Learns which source brings most for its cost. Each block's gain is one sighting; less is made of old ones, since what helps
    changes as the learner grows. The chance of every pick is recorded, so that the record can be used again."""

    def __init__(self, sources, rng, fade=.8, spread=.02):
        self.rng, self.fade, self.spread = rng, fade, spread
        self.seen = {s: [0.0, 0.0] for s in sources}           # sum of gains for each 1,000 lessons, and how many sightings stand behind it

    def _drawn(self):
        return {s: g / (n + .5) + self.rng.gauss(0, self.spread / (n + .25) ** .5) for s, (g, n) in self.seen.items()}

    def pick(self, open_):
        won = defaultdict(int)
        for _ in range(200):
            d = self._drawn()
            won[max(open_, key=d.get)] += 1
        pick = self.rng.choices(list(won), list(won.values()))[0]
        return pick, won[pick] / 200

    def learn(self, source, gain, cost):
        for s in self.seen.values():
            s[0], s[1] = s[0] * self.fade, s[1] * self.fade
        self.seen[source][0] += 1000 * gain / max(1, cost)
        self.seen[source][1] += 1


def practise(start, pools, arm, gap, look, seed=0):
    """One arm. start() gives a fresh learner from the checkpoint, with learn(rows) and saved(). pools: source -> rows it may learn from.
    look(learner): the development result. Returns the learner and the record of every block."""
    rng, learner = random.Random(f"{arm}:{seed}"), start()
    if fingerprint(learner.saved()) != gap.parent:
        raise ValueError("this arm does not start from the checkpoint of the gap")
    left = {s: rng.sample(rows, len(rows)) for s, rows in sorted(pools.items())}
    picker, spent, record, began = Picker([*left, NONE], rng), 0, [], time.process_time()
    now = first = look(learner)
    while arm != "unaided" and spent < gap.lessons:
        open_ = [s for s in left if left[s]]
        if arm.startswith("single:"):
            source, chance = arm.split(":", 1)[1], 1.0
            if source not in open_:
                break
        elif arm == "uniform":
            source, chance = (rng.choice(open_), 1 / len(open_)) if open_ else (NONE, 1.0)
        elif arm == "adaptive":
            source, chance = picker.pick([*open_, NONE])
        else:
            raise ValueError(f"no such arm: {arm}")
        size = min(gap.block, gap.lessons - spent)
        rows = [left[source].pop() for _ in range(min(size, len(left[source])))] if source != NONE else []
        if rows:
            learner.learn(rows)
        after = look(learner) if rows else now
        picker.learn(source, after - now, len(rows) or size)
        spent += len(rows) or size                             # doing nothing uses up its turn as well, or it would be free
        record.append(dict(block=len(record) + 1, source=source, chance=round(chance, 3), lessons=len(rows), development=round(after, 4), gain=round(after - now, 4)))
        now = after
    return learner, dict(arm=arm, seed=seed, parent=gap.parent, start=round(first, 4), end=round(now, 4), lessons=sum(r["lessons"] for r in record), charged=spent,
                         seconds=round(time.process_time() - began, 1), blocks=record, state=fingerprint(learner.saved()))


def freeze(folder, gap, runs):
    """Writes every arm's record, and of each arm the state that did best in development, before anyone outside sees them. runs: (learner, record)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    best = {}
    for learner, record in runs:
        if record["arm"] not in best or record["end"] > best[record["arm"]][1]["end"]:
            best[record["arm"]] = learner, record
    names = {arm: re.sub(r"\W+", "-", arm.lower()) + ".json" for arm in best}
    for arm, (learner, _) in best.items():
        (folder / names[arm]).write_text(json.dumps(learner.saved()), encoding="utf-8")
    manifest = dict(schema="eic-arms-1", gap=asdict(gap), runs=[r for _, r in runs], frozen={arm: dict(file=names[arm], state=r["state"], seed=r["seed"]) for arm, (_, r) in best.items()},
                    cost=dict(lessons=sum(r["charged"] for _, r in runs), seconds=round(sum(r["seconds"] for _, r in runs), 1)))
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return manifest
