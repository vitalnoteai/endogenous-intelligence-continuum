"""Turns ALFRED (MIT license) into lessons that tie people's own sentences to what was observed to happen.

    python -m eic.hypertraining.grounded alfred_folder out_folder

In ALFRED people watched a household task being done and wrote one sentence for each step. A lesson is one such sentence
and the steps of that task: which step is it about? What a learner sees of a step is what was done, to what, and where, as
codes that say nothing. No name of an object or an action reaches it, so whatever it comes to take "slice" or "microwave"
to mean, it found by predicting. The folder has the form of `understanding/training.py`, which sets whole rooms aside.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import sys

from ..understanding.language import disconnected
from ..understanding.training import gather, measure, train

ABOUT = {"name": "ALFRED", "made by": "Shridhar et al., University of Washington, Allen Institute for AI and others", "license": "MIT", "part": "words",
         "link": "https://github.com/askforalfred/alfred", "date": "2020", "changes made": "steps written as codes, sentences kept as people wrote them"}
FEWEST = 3                       # different steps a task must have, so that there is something to choose from


def code(kind, name):
    return [kind, hashlib.sha256(f"alfred:{kind}:{name}".encode()).hexdigest()[:8]]


def step(done):
    """What was there in one step. A thing keeps its code whether it is acted on or a place that is gone to."""
    action, things = done["discrete_action"]["action"], done["discrete_action"]["args"]
    return sorted([code("did", action), *(code("thing", x) for x in things if x)])


def lessons(task):
    """(event name -> what was there, rows) of one task. Two steps in which the same was there are one event."""
    steps = [step(p) for p in task["plan"]["high_pddl"] if p["discrete_action"]["action"] != "NoOp"]
    name = lambda s: hashlib.sha256(json.dumps(s).encode()).hexdigest()[:12]
    events = {name(s): s for s in steps}
    rows = []
    for person in task["turk_annotations"]["anns"]:
        if len(person["high_descs"]) == len(steps) and len(events) >= FEWEST:
            rows += [dict(text=text.strip(), by="person", group=task["scene"]["floor_plan"], event=name(s), among=sorted(events)) for text, s in zip(person["high_descs"], steps)]
    return events, rows


def build(folder, out):
    out, events, rows = Path(out), {}, []
    for path in sorted(Path(folder).glob("**/traj_data.json")):
        if "tests_" not in str(path):
            new, more = lessons(json.loads(path.read_text(encoding="utf-8")))
            events |= new
            rows += more
    out.mkdir(parents=True, exist_ok=False)
    write = lambda name, some: (out / name).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in some), encoding="utf-8", newline="\n")
    write("events.jsonl", [dict(id=k, concepts=v) for k, v in sorted(events.items())])
    write("lessons.jsonl", rows)
    (out / "source.json").write_text(json.dumps(ABOUT, indent=1) + "\n", encoding="utf-8")
    return dict(events=len(events), rows=len(rows))


def hits(chances, events, rows):
    """Whether each row was answered rightly; a tie is wrong. chances: (text, events) -> how likely each one is."""
    out = []
    for r in rows:
        p = chances(r["text"], [events[e] for e in r["among"]])
        out.append(p[r["among"].index(r["event"])] == max(p) and p.count(max(p)) == 1)
    return out


def ahead(rows, a, b, draws=2000, seed=0):
    """How many more points a has than b, with the 95% range when rooms are drawn anew."""
    rng, rooms = random.Random(seed), defaultdict(lambda: [0, 0])
    for r, x, y in zip(rows, a, b):
        rooms[r["group"]][0] += x - y
        rooms[r["group"]][1] += 1
    rooms = list(rooms.values())
    share = lambda some: sum(d for d, _ in some) / sum(n for _, n in some)
    drawn = sorted(share(rng.choices(rooms, k=len(rooms))) for _ in range(draws))
    return dict(gap=round(share(rooms), 4), low=round(drawn[int(.025 * draws)], 4), high=round(drawn[int(.975 * draws) - 1], 4), rooms=len(rooms))


def study(folder, seeds=(1, 2, 3), lessons=20000):
    """The declared test on the rooms set aside. Returns the report and the best lexicon by practice rooms."""
    parts, records = gather([folder])
    p = parts["words"]
    events, held, rng = p["events"], p["held"], random.Random(0)
    wrong = [dict(r, event=rng.choice(r["among"])) for r in p["learn"]]
    usual = Counter(r["event"] for r in p["learn"])
    runs, said = {}, {}
    for seed in seeds:
        for name, rows in (("learned", p["learn"]), ("shuffled", wrong)):
            lexicon, how = train(events, rows, p["practice"], lessons, seed=seed)
            runs[name, seed] = lexicon, how | dict(practice=measure(lexicon, events, p["practice"])["bits"])
            with disconnected():
                said[name, seed] = hits(lexicon.predict, events, held)
    said["usual step", 0] = hits(lambda _, some: [usual[e.id] for e in some], events, held)
    right = {k: sum(v) / len(held) for k, v in said.items()}
    worst = min((k for k in right if k[0] == "learned"), key=right.get)
    rival = max((k for k in right if k[0] != "learned"), key=right.get)
    best = max((k for k in runs if k[0] == "learned"), key=lambda k: runs[k][1]["practice"])
    name = lambda k: f"{k[0]} {k[1]}".removesuffix(" 0")
    return dict(schema="eic-grounded-1", asked=len(held), guessing=round(sum(1 / len(r["among"]) for r in held) / len(held), 4), right={name(k): round(v, 4) for k, v in right.items()},
                worst_over_best_comparison=dict(ahead(held, said[worst], said[rival]), of=[name(worst), name(rival)]), runs={name(k): how for k, (_, how) in runs.items()},
                source=records[0], kept=name(best)), runs[best][0]


if __name__ == "__main__":
    print(json.dumps(build(*sys.argv[1:3])))
