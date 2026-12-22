"""Which classes that act or change have nothing read about what drives them, what ends them, how much, how long: cards/gaps.csv.

"nothing read" is counted, not "nothing there": the reader misses statements in prose (JUDGED.md).
"""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eic.foundation import cards                                         # noqa: E402
from eic.foundation.binding import reading                               # noqa: E402

SAYS_NOTHING = {"has to be declared", "has to hold", "must not be"}      # what makes a case of the class, not how it behaves

if __name__ == "__main__":
    r = reading()
    linked = {c: 0 for c in r.ids}
    for k in r.graph.links:
        for c in (k.source, k.target):
            if k.relation != "is_a" and c in linked:
                linked[c] += 1
    rows = []
    for c, kind in zip(r.ids, r.kind):
        if kind == 2:
            continue
        held = cards.of(c)
        gone = [s for s in cards.SLOTS if held[s] == cards.UNKNOWN or all(x["says"] in SAYS_NOTHING for x in held[s])]
        rows.append(dict({"class": c, "label": r.graph.labels[c], "kind": ("act", "state")[kind], "links": linked[c], "unknown": len(gone)}, **{s: "unknown" if s in gone else "read" for s in cards.SLOTS}))
    rows.sort(key=lambda x: (-x["links"], x["class"]))
    with open(Path(__file__).with_name("gaps.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "classes that act or change;", {s: sum(x[s] == "read" for x in rows) for s in cards.SLOTS}, "read;",
          sum(x["unknown"] == 6 for x in rows), "with nothing at all;", sum(x["unknown"] == 0 for x in rows), "complete")
