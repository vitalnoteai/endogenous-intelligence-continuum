"""The outside judge. It holds the answers; what is judged runs in another process and never gets them.

    python -m eic.hypertraining.judge test_folder report.json name=state.json name=state.json ...

The other process gets the items and the trained state on its input, and nothing else. It runs in an empty folder with
every connection and program start blocked in Python (`understanding.language.disconnected`). That is no sandbox of the
operating system. The report carries a fingerprint of everything that went in. A test folder is used once: the judge
writes `spent.json` into it, and refuses a second run unless it is told that this is a repeat.

Always beside the trained states, so that a gain means something:
    guessing    every exchange alike
    latest      half the chance for no change, a quarter for the last exchange, the rest shared: about what the lessons show
    same words  half for no change, the rest leaning to the exchanges that share telling words with the message
    cue words   the last exchange if the message holds a word such as "instead", "actually" or "how about", else no change
"""
from collections import defaultdict
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile

CORE = Path(__file__).resolve().parents[2]
DRAWS = 2000
WORKER = """
import json, re, sys
sys.path.insert(0, sys.argv[1])
from eic.hypertraining.views import Sense, NONE, look
from eic.understanding.language import disconnected
CUE = re.compile(r"\\b(instead|actually|rather|change|changed|sorry|(how|what) about|make (it|that))\\b", re.I)
job = json.load(sys.stdin)
states = {n: Sense.restored(s) for n, s in job["states"].items()}
out = {n: [] for n in [*states, "guessing", "latest", "same words", "cue words"]}
with disconnected():
    for x in job["items"]:
        n = len(x["history"])
        for name, s in states.items():
            out[name].append(s.chances(x))
        out["guessing"].append([1 / (n + 1)] * (n + 1))
        out["latest"].append([.25 / (n - 1)] * (n - 1) + [.25, .5])
        amount = [sum(look(("share", now, "both", "word"), x, i)["amount"] for now in ("message", "heard")) for i in range(n)]
        total = sum(amount) or 1
        out["same words"].append([.25 / n + .25 * (a / total if any(amount) else 1 / n) for a in amount] + [.5])
        cue = bool(CUE.search(x["message"]))
        out["cue words"].append([(.3 if cue else .2) / (n - 1)] * (n - 1) + ([.5, .2] if cue else [.2, .6]))
json.dump(out, sys.stdout)
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def lines(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]


def answered(items, states, seconds=1800):
    payload = json.dumps(dict(items=items, states=states)).encode()
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run([sys.executable, "-I", "-c", WORKER, str(CORE)], input=payload, cwd=empty, capture_output=True, timeout=seconds,
                              env={"PATH": "/usr/bin:/bin"})
    if done.returncode:
        raise RuntimeError(done.stderr.decode()[-2000:])
    return json.loads(done.stdout)


def marks(chances, answer):
    """What one answer is worth. found: only for messages that change something, the right exchange named; a tie is wrong.
    right: the whole answer, as it would be used: no change where nothing is changed, else a change and the right exchange."""
    *each, none = chances
    if abs(sum(chances) - 1) > 1e-6 or min(chances) < 0:
        raise ValueError("these are not chances")
    right = none if answer is None else each[answer]
    top = max(each)
    there = answer is not None and each[answer] == top and each.count(top) == 1
    return dict(found=None if answer is None else float(there), right=float(none >= .5 if answer is None else none < .5 and there),
                noticed=float((none < .5) == (answer is not None)),
                bits=math.log2(max(right, 1e-6) * len(chances)))


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def table(rows, name):
    """Each service counts the same, whatever its size."""
    by = defaultdict(list)
    for r in rows:
        by[r["service"]].append(r["marks"][name])
    each = {s: {k: mean([m[k] for m in ms]) for k in ("right", "found", "noticed", "bits")} for s, ms in by.items()}
    return dict({k: round(mean([e[k] for e in each.values()]), 4) for k in ("right", "found", "noticed", "bits")}, services={s: {k: v and round(v, 4) for k, v in e.items()} for s, e in each.items()})


def gap(rows, a, b, what, seed=0):
    """How much better a is than b, with the range left when conversations are drawn anew within each service."""
    rng, by = random.Random(seed), defaultdict(lambda: defaultdict(list))
    for r in rows:
        x, y = r["marks"][a][what], r["marks"][b][what]
        if x is not None:
            by[r["service"]][r["conversation"]].append(x - y)
    pools = [[(sum(v), len(v)) for v in talks.values()] for talks in by.values()]
    once = lambda pick: mean([sum(s for s, _ in p) / sum(n for _, n in p) for p in map(pick, pools)])
    drawn = sorted(once(lambda p: rng.choices(p, k=len(p))) for _ in range(DRAWS))
    return dict(gap=round(once(lambda p: p), 4), low=round(drawn[int(.025 * DRAWS)], 4), high=round(drawn[int(.975 * DRAWS) - 1], 4), conversations=sum(map(len, pools)))


def judge(folder, states, against, repeat=False):
    folder, spent = Path(folder), Path(folder) / "spent.json"
    if spent.exists() and not repeat:
        raise RuntimeError("This test was used before. A second result on it is a repeat, not an unseen test.")
    items, answers = lines(folder / "items.jsonl"), {a["id"]: a for a in lines(folder / "answers.jsonl")}
    if {x["id"] for x in items} != set(answers) or len(items) != len(answers) or any(set(x) != {"id", "history", "heard", "message"} for x in items):
        raise ValueError("items and answers do not belong together, or an item carries more than its text")
    prints = {n: sha(json.dumps(s, sort_keys=True).encode()) for n, s in states.items()}
    entry = dict(states=prints, repeat=spent.exists())
    spent.write_text(json.dumps((json.loads(spent.read_text()) if spent.exists() else []) + [entry], indent=1) + "\n")
    said = answered(items, states)
    rows = [dict(service=answers[x["id"]]["service"], conversation=answers[x["id"]]["conversation"],
                 marks={n: marks(said[n][k], answers[x["id"]]["answer"]) for n in said}) for k, x in enumerate(items)]
    return dict(schema="eic-judge-3", unseen=not entry["repeat"], cases=len(rows), changes=sum(a["answer"] is not None for a in answers.values()),
                prints=dict(entry["states"], items=sha((folder / "items.jsonl").read_bytes()), answers=sha((folder / "answers.jsonl").read_bytes())),
                results={n: table(rows, n) for n in said},
                gaps={f"{a} over {b}": {w: gap(rows, a, b, w) for w in ("right", "found", "noticed", "bits")} for a, b in against})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("folder"), p.add_argument("out"), p.add_argument("states", nargs="+")
    p.add_argument("--repeat", action="store_true")
    a = p.parse_args()
    states = {n: json.loads(Path(f).read_text(encoding="utf-8")) for n, f in (s.split("=", 1) for s in a.states)}
    first = next(iter(states))
    report = judge(a.folder, states, [(first, o) for o in [*list(states)[1:], "cue words", "latest", "same words", "guessing"]], a.repeat)
    with open(a.out, "x", encoding="utf-8") as f:
        json.dump(report, f, indent=1)
    print(json.dumps({k: {m: v[m] for m in ("right", "found", "noticed", "bits")} for k, v in report["results"].items()}, indent=1))
