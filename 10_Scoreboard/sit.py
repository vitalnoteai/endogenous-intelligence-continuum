"""Puts questions to one version of EIC and writes down what it says. It never holds an answer.

    python sit.py <09_EIC_Core folder> <kind> <questions.jsonl> <answers.jsonl>

kind "puzzle": grid puzzles, through EIC.want and EIC.reach. kind "words": plain questions, through EIC's intake desk.
Each question gets a new EIC with nothing kept, so one question cannot help another, and EIC learns nothing from a test.
"""
from concurrent.futures import ProcessPoolExecutor
import json
import random
import sys
import time

SHOWN, ROUNDS = 24, 4                    # cells EIC sees at first, and how often it may be shown cells its rule got wrong
EFFORT, SECONDS, WORKERS = 100_000, 20, 4
UNREAD = "EIC could not read the question"
HARD = 90                                # seconds for one puzzle, counterexamples and all


def shape_rule(train):
    """How the size of the result follows from the size of the input, if one of three plain ways fits every example."""
    sizes = [(len(e["input"]), len(e["input"][0]), len(e["output"]), len(e["output"][0])) for e in train]
    if len({(h, w) for *_, h, w in sizes}) == 1 and any((a, b) != (h, w) for a, b, h, w in sizes):
        return lambda h, w: sizes[0][2:]
    times = {(h / a, w / b) for a, b, h, w in sizes}
    if len(times) == 1 and all(t == int(t) for t in next(iter(times))):
        x, y = map(int, next(iter(times)))
        return lambda h, w: (h * x, w * y)
    return None


def cell(grid, r, c, h, w):
    """What EIC is told about one cell of the result: where it is, the sizes, and the whole input seen from there."""
    a, b = len(grid), len(grid[0])
    return dict(row=r, column=c, height=h, width=w, here=grid[r][c] if r < a and c < b else -1,
                seen=[[i - r, j - c, grid[i][j]] for i in range(a) for j in range(b)])


def puzzle(core, q):
    sys.path.insert(0, core)
    from eic.foundation import EIC
    from eic.foundation.procedure import compiled, runner
    from eic.foundation.skills import Maker
    end, size = time.monotonic() + HARD, shape_rule(q["train"])
    if size is None:
        return dict(answer=None, why="the size of the result follows no rule the adapter knows")
    every = [(cell(e["input"], r, c, len(e["output"]), len(e["output"][0])), v)
             for e in q["train"] for r, row in enumerate(e["output"]) for c, v in enumerate(row)]
    rng = random.Random(q["id"])
    rng.shuffle(every)
    by = {}
    for x in every:                      # as many cells of each kind of change as there is room for
        by.setdefault((x[0]["here"], x[1]), []).append(x)
    shown = [g[n] for n in range(SHOWN) for g in by.values() if n < len(g)][:SHOWN]
    eic, why = EIC(), ""
    for turn in range(ROUNDS):
        if len(shown) < 6 or time.monotonic() > end:
            break
        id = f"puzzle:{turn}"
        eic.want(id, "result", {k: "input " + k for k in shown[0][0]}, shown, "public puzzle")
        got = eic.reach(id, "able:result", effort=EFFORT, seconds=min(SECONDS, max(1, end - time.monotonic())), mode="candidate")
        if not got["met"]:
            return dict(answer=None, why="no rule found", turn=turn)
        f = runner(got["value"]["text"], sorted(shown[0][0]), compiled(Maker(eic.own).kept()))
        wrong = []
        for i, o in every:
            if time.monotonic() > end:
                return dict(answer=None, why="out of time", turn=turn)
            if f(**i) != o:
                wrong.append((i, o))
        if not wrong:
            out = []
            for t in q["test"]:
                h, w = size(len(t), len(t[0]))
                out.append([[int(f(**cell(t, r, c, h, w))) for c in range(w)] for r in range(h)])
            return dict(answer=out, why=got["value"]["text"], turn=turn)
        shown += rng.sample(wrong, min(8, len(wrong)))
        why = "its rules failed on the examples"
    return dict(answer=None, why=why or "too few cells")


def words(core, q):
    sys.path.insert(0, core)
    from eic.foundation import EIC
    from eic.intake import Desk, sealed
    key = b"scoreboard"
    desk = Desk(EIC(), {"owner": key})
    got = desk.receive(sealed(key, "owner", q["question"]))
    if not got["supported"]:
        return dict(answer=None, why=UNREAD)
    done = desk.pursue("owner", got["case"], effort=EFFORT, seconds=SECONDS)
    return dict(answer=json.dumps(done["answer"]) if done["met"] else None, why="read, but not answered" if not done["met"] else "")


def one(job):
    core, kind, q = job
    start = time.monotonic()
    try:
        got = (puzzle if kind == "puzzle" else words)(core, q)
    except Exception as e:                                     # a crash is no answer, and is counted apart
        got = dict(answer=None, why="crash", error=f"{type(e).__name__}: {e}"[:300])
    return dict(id=q["id"], seconds=round(time.monotonic() - start, 1), **got)


def main(core, kind, questions, answers):
    jobs = [(core, kind, json.loads(x)) for x in open(questions, encoding="utf-8") if x.strip()]
    with ProcessPoolExecutor(WORKERS) as pool, open(answers, "w", encoding="utf-8") as out:
        for got in pool.map(one, jobs):
            print(json.dumps(got), file=out, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
