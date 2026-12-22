"""Scores the reader and the choice of dimensions on the engineer's requests, and writes the rules' starting record.

    python practice/understanding/score.py            both sets
    python practice/understanding/score.py --track    also writes eic/understanding/track.json, from `develop` only
"""
from datetime import date
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from eic.foundation import EIC  # noqa: E402
from eic.understanding.reader import Grammar  # noqa: E402
from eic.understanding.reality import Reality, supplied  # noqa: E402

LABEL = dict(kind="kind", outcome="outcome", deadline="deadline", rules="rule", why="reason", receiver="receiver")


def score(name):
    cases, right, rules = json.loads((HERE / f"{name}.json").read_text(encoding="utf-8")), dict.fromkeys(LABEL, 0), {}
    reality, hits, fixed, judged = Reality(EIC().own), 0, 0, 0
    usual = {d["name"].split()[0] for d in sorted(supplied(), key=lambda d: -d["usual"])[:5]}
    for c in cases:
        found = {f.setting: f for f in Grammar().read(c["text"], None, date(2026, 12, 22))}
        for setting, label in LABEL.items():
            f = found.get(setting)
            ok = (f.value if f else None) == c[label] if setting in ("kind", "outcome") else bool(f) == bool(c[label])
            right[setting] += ok
            if f:
                a, b = rules.get(f.rule, (0, 0))
                rules[f.rule] = [a + ok, b + (not ok)]
        want = set(c["dimensions"].split())
        if want:
            looked = {d["name"].split()[0] for d in reality.assess(c["text"])["looked"]}
            judged, hits, fixed = judged + 1, hits + (len(looked & want) >= min(2, len(want))), fixed + (len(usual & want) >= min(2, len(want)))
    return dict(set=name, requests=len(cases), right=right, dimensions=dict(judged=judged, two_found=hits, always_the_same_five=fixed)), rules


if __name__ == "__main__":
    for name in ("develop", "held"):
        result, rules = score(name)
        print(json.dumps(result))
        if name == "develop" and "--track" in sys.argv:
            about = "How often each reading rule was right on the 26 practice requests in practice/understanding/develop.json. Counted lightly: see experience.py."
            (HERE.parents[1] / "eic/understanding/track.json").write_text(json.dumps(dict(about=about, rules=dict(sorted(rules.items()))), indent=1) + "\n")
