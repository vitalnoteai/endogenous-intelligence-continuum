"""Four ways to practise from one starting checkpoint, as on page 8 of the architecture (EIC-Architecture.pdf, December 22, 2026).

    unaided     no source. The learner stays as it was; whatever another arm gains is measured from here
    single      one source alone, for each source
    uniform     each block of practice comes from a source drawn evenly
    adaptive    EIC compares the sources from the same state, goes on with the one that leads, and stops when none helps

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


class Leader:
    """Decides when to compare the sources again and when to go on with the one that leads.

    What a block brings depends on how far the learner is: the first block helps most, whatever it holds. Gains of different moments
    therefore say little about the sources. So the sources are compared from one and the same state, one block each, and only the best
    of these branches is kept; the others are charged. As long as the same source wins, the next comparison waits twice as long.
    (An earlier version compared gains across moments. It settled on whichever source it met first; see practice/hypertraining.)"""

    def __init__(self):
        self.now, self.wait, self.since = None, 1, 0

    def compares(self):
        return self.now is None or self.since >= self.wait

    def won(self, source):
        self.wait = self.wait * 2 if source == self.now else 1
        self.now, self.since = source, 0


def practise(start, pools, arm, gap, look, seed=0):
    """One arm. start() gives a fresh learner from the checkpoint, with learn(rows), fork() and saved(). pools: source -> rows it may learn from.
    look(learner): the development result. Returns the learner and the record of every block."""
    rng, learner = random.Random(f"{arm}:{seed}"), start()
    if fingerprint(learner.saved()) != gap.parent:
        raise ValueError("this arm does not start from the checkpoint of the gap")
    if arm not in ("unaided", "uniform", "adaptive") and arm.split(":", 1)[1:] not in [[s] for s in pools]:
        raise ValueError(f"no such arm: {arm}")
    left = {s: rng.sample(rows, len(rows)) for s, rows in sorted(pools.items())}
    leader, spent, record, began = Leader(), 0, [], time.process_time()
    now = first = look(learner)

    def block(source, size, why, chance=1.0):
        """One branch from the present state. Nothing is taken from the source yet."""
        nonlocal spent
        rows, new = left[source][-size:], learner.fork()
        new.learn(rows)
        after = look(new)
        spent += len(rows)
        record.append(dict(block=len(record) + 1, source=source, why=why, chance=round(chance, 3), lessons=len(rows), development=round(after, 4), gain=round(after - now, 4), kept=False))
        return after, new, source, rows, record[-1]

    def keep(branch):
        nonlocal now, learner
        now, learner, source, rows, entry = branch
        del left[source][len(left[source]) - len(rows):]
        entry["kept"] = True

    while arm != "unaided" and spent < gap.lessons:
        open_, size = [s for s in left if left[s]], min(gap.block, gap.lessons - spent)
        if arm.startswith("single:"):
            open_ = [s for s in open_ if s == arm.split(":", 1)[1]]
        if not open_:
            break
        if arm != "adaptive":
            source = rng.choice(open_)
            keep(block(source, size, "its turn", 1 / len(open_)))
        elif leader.compares() or leader.now not in open_:
            if gap.lessons - spent < len(open_):
                break
            size = min(size, (gap.lessons - spent) // len(open_))
            best = max((block(s, size, "compared") for s in open_), key=lambda b: b[0])
            if best[0] <= now:                                 # no source helps from here: none is the best teacher
                record.append(dict(block=len(record) + 1, source=NONE, why="no source helped", chance=1.0, lessons=0, development=round(now, 4), gain=0.0, kept=True))
                break
            keep(best)
            leader.won(best[2])
        else:
            keep(block(leader.now, size, "it leads"))
            leader.since += 1
    return learner, dict(arm=arm, seed=seed, parent=gap.parent, start=round(first, 4), end=round(now, 4), lessons=sum(r["lessons"] for r in record if r["kept"]), charged=spent,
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
