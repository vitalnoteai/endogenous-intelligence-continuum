"""The whole training pipeline on a small world made by the engineer, in a language of random letters.

    python practice/understanding/pipeline.py make <folder> [places]    writes a source folder of the right form; more places, more rare words
    python practice/understanding/pipeline.py run <folder> [lessons]    check, set aside, learn, test
    python practice/understanding/pipeline.py ways <folder> [lessons]   the ways of picking the next lesson, at equal numbers of lessons
    python practice/understanding/pipeline.py size                      lessons per second and memory by size of vocabulary

Nothing here says how well real language will be learned. It shows that each step of the pipeline does what it is for.
"""
import json
from pathlib import Path
import random
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from eic.understanding.language import Event, Lexicon  # noqa: E402
from eic.understanding.training import check, final, read, split, train  # noqa: E402
from words_from_events import GROUPS, events, word  # noqa: E402

PLACES = 60                       # things that differ between systems besides relations, such as where it happens


def make(folder, places=PLACES, seed=5, systems=160, each=60):
    """Random systems whose events have relations and circumstances, talked about with a skewed vocabulary."""
    rng, used, folder = random.Random(seed), set(), Path(folder)
    says = {("relation", g[0]): [word(rng, used) for _ in range(3)] for g in set(GROUPS.values())} | {("class", f"p{i}"): [word(rng, used)] for i in range(places)}
    plain = [word(rng, used) for _ in range(40)]
    weight, rows, seen = [1 / (i + 2) for i in range(places)], [], []
    for n in range(systems):
        here = [Event(e.id, e.concepts | {("class", f"p{i}") for i in rng.choices(range(places), weight, k=2)}) for e in events(rng, n, False)]
        if len(here) < 3:
            continue
        seen += here
        for _ in range(each):
            e = rng.choice(here)
            about = {("relation", GROUPS[c[1]][0]) if c[0] == "relation" else c for c in e.concepts if c[0] != "name"}
            if rng.random() < .1:                              # one in ten is about something else
                about = set(rng.sample(sorted(says), 2))
            text = [rng.choice(says[c]) for c in sorted(about) if rng.random() < .75] + rng.choices(plain, k=rng.randint(2, 5))
            rng.shuffle(text)
            rows.append(dict(text=" ".join(text), event=e.id, among=[x.id for x in here], group=f"w{n}", by="made-up language"))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "source.json").write_text(json.dumps({"name": "Made-up world", "made by": "the engineer's program pipeline.py", "license": "CC0-1.0", "part": "words", "link": "none, made here",
                                                    "date": "2026-12-22"}))
    (folder / "events.jsonl").write_text("\n".join(json.dumps(dict(id=e.id, concepts=sorted(e.concepts))) for e in seen))
    (folder / "lessons.jsonl").write_text("\n".join(map(json.dumps, rows)))


def size():
    for v in (1000, 5000, 20000):
        rng, used = random.Random(1), set()
        while len(used) < v:
            used.add("".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=6)))
        says, x, weight, start, n = sorted(used), Lexicon(), [1 / (i + 3) for i in range(v)], time.monotonic(), 0
        while time.monotonic() - start < 12:
            here = [Event("", frozenset(("class", c) for c in rng.choices(range(v), weight, k=5))) for _ in range(8)]
            x.learn(" ".join(says[c] for _, c in here[0].concepts), here, 0)
            n += 1
        print(json.dumps(dict(words=v, lessons_a_second=round(n / 12), memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))), flush=True)


if __name__ == "__main__":
    what, folder, lessons = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "", int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    if what == "make":
        make(folder, int(sys.argv[3]) if len(sys.argv) > 3 else PLACES)
    elif what == "size":
        size()
    else:
        about, seen, rows = read(folder)
        verdict, good = check(about, seen, rows)
        parts, prints = split(good)
        print(json.dumps(verdict), json.dumps({k: (len(v), prints[k][:8]) for k, v in parts.items()}))
        if verdict["ready"] and what == "run":
            lexicon, how = train(seen, parts["learn"], parts["practice"], lessons)
            print(json.dumps({k: v for k, v in how.items() if k != "curve"}), json.dumps(how["curve"][::4]))
            print(json.dumps(final(lexicon, seen, parts["held"])))
        elif verdict["ready"]:
            for way in ("by lot", "new words", "unsure", None):
                got = [train(seen, parts["learn"], parts["practice"], lessons, seed=s, way=way) for s in range(5)]
                scores = [final(x, seen, parts["held"]) for x, _ in got]
                print(json.dumps(dict(way=way or "EIC's own choice", lessons=lessons, right=round(sum(s["right"] for s in scores) / 5, 3),
                                      bits=[round(s["bits"], 2) for s in scores], seconds=round(sum(h["seconds"] for _, h in got) / 5, 1))), flush=True)
