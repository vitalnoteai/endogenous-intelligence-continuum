"""Cases for trying out practice/commit_compare.py, made from the labelled systems by the engineer who wrote both. Not evidence.

    python practice/commit_own.py cases.json labels.json
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labelled import SYSTEMS                                           # noqa: E402

# system: (what is left out, what is wanted, steps, other starts)
CASES = {
    "hoist": (("lift", "runs out", 3, "rest"), "h[a] == 5", 7, {}), "stock": (("refill", "needs first", 1, "order"), "made[a] == 4", 7, {}),
    "gate": (("act", "runs out", 2, "grant"), "done[a] == 3", 6, {}), "line": (("serve", "runs out", 2, "pause"), "waiting[a] == 0", 6, {"waiting": 4}),
    "shop": (("mend", "runs out", 2, "restock"), "wear[a] == 0", 6, {"wear": 4}), "shield": (("expose", "takes several", 3, None), "safe[a]", 4, {}),
    "dose": (("give", "runs out", 2, "gap"), "effect[a] == 4", 6, {}), "tank": (("put", "needs first", 1, "valve"), "level[a] == 3", 5, {}),
    "outbreak": (("clear", "needs first", 1, "closed"), "n[a] == 0", 5, {"n": 3}), "stages": (("check", "needs first", 1, "clean"), "stage[a] == 1", 4, {}),
    "leak": (("w", "fades", 1, None), "w[a] == 3", 6, {}), "cells": (("grow", "comes late", 1, None), "count[a] == 1", 7, {}),
    "pool": (None, "work[a] == 4", 6, {}),
}

if __name__ == "__main__":
    cases = []
    for name, (left, wanted, steps, starts) in CASES.items():
        d = json.loads(json.dumps(SYSTEMS[name].description))
        for s in d["stores"]:
            s["start"] = starts.get(s["name"], s["start"])
        cases.append(dict(name=name, description=d, wanted=wanted, steps=steps, hidden=left and dict(zip(("part", "sort", "n", "other"), left))))
    Path(sys.argv[1]).write_text(json.dumps(cases, indent=1), encoding="utf-8")
    Path(sys.argv[2]).write_text(json.dumps({n: {p: sorted(c) for p, c in SYSTEMS[n].labels.items()} for n in CASES}, indent=1), encoding="utf-8")
