"""What each source of word knowledge adds, on the engineer's own cases: with it, without it, and with its contents mixed up by lot.

    python3 practice/understanding/without.py ["mixed kinds" [seed]]

The cases were written by the author of the reader. The figures steer the work and are no evidence of understanding.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import outside  # noqa: E402
from eic.understanding import knowledge, situation  # noqa: E402

ARMS = (("full",), ("no kinds",), ("no consequences",), *(("mixed kinds", str(seed)) for seed in range(1, 6)))


def arrange(arm, seed):
    if arm == "no kinds":
        knowledge._kinds = lambda: {}
    elif arm == "mixed kinds":                                # every word gets the kinds of another word
        table = knowledge._kinds()
        names, rows = sorted(table), [table[k] for k in sorted(table)]
        random.Random(seed).shuffle(rows)
        mixed = dict(zip(names, rows))
        knowledge._kinds = lambda: mixed
    elif arm == "no consequences":
        situation.toward = lambda words, outcome: .9


def run(arm, name):
    facts, picks = Counter(), []
    for case in json.loads((HERE / f"{name}.json").read_text()):
        mind, id = outside.mind(case, "both")
        got = {e["id"]: e["value"] for e in mind.view(id)["understood"]}
        for setting, true in case["truth"].items():
            facts["silent" if setting not in got else "right" if outside.same(setting, got[setting], true) else "wrong"] += 1
        if case["needed"]:
            picks.append(outside.ranked(mind.order(id), case))
    return dict(arm=arm, cases=name, **facts, ranked=round(sum(picks) / len(picks), 3))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        arrange(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
        for name in ("own_develop", "own_check"):
            print(json.dumps(run(sys.argv[1], name)))
    else:                                                     # each arm in its own process: they change shared tables
        import subprocess
        for p in [subprocess.Popen([sys.executable, __file__, *a]) for a in ARMS]:
            p.wait()
