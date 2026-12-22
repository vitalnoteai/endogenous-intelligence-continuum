"""Count the rates that eic/foundation/binding.py rests on, and see whether its odds are honest on systems left out of the count.

    python practice/calibrate_binding.py            the rates, and the check with one system left out at a time
    python practice/calibrate_binding.py --shuffles 20

The rates are shares, smoothed towards what holds for any two classes. For every system in labelled.py they are counted on the
other seventeen, the parts of that one are bound, and the odds are set against its labels. The same is done with BCSO's targets
shuffled. Development material: the systems and labels are by the engineer who wrote the matcher.
"""
import argparse
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
from eic.foundation.binding import ACT, READS, STATE, Binding, Rates, parts, reading, ties      # noqa: E402
from eic.foundation.matching import shuffled                                                   # noqa: E402
from eic.foundation.systems import load                                                        # noqa: E402
from eic.ontology import load as bcso                                                          # noqa: E402
from labelled import SYSTEMS                                                                   # noqa: E402

SMOOTH = 4.0            # what is usual counts like this many labelled cases
READY = {n: (load(s.description), s.labels) for n, s in SYSTEMS.items()}


def count(names, graph):
    """The rates over these systems."""
    bare = reading(graph, FLAT)
    seen, stated, kinds, none, total = {}, {}, {}, 0, 0
    for name in names:
        system, labels = READY[name]
        for p, what in parts(system).items():
            total += 1
            none += p not in labels
            for c in labels.get(p, ()):
                k = (ACT, STATE, "")[bare.kind[bare.at[c]]]
                kinds[what, k] = kinds.get((what, k), 0) + 1 / len(labels[p])
        for t in ties(system):
            if t.source in labels and t.target in labels:
                pairs = [(bare.at[a], bare.at[b]) for a in labels[t.source] for b in labels[t.target]]
                for g in READS[t.sort]:
                    seen[t.sort, g] = seen.get((t.sort, g), 0) + 1
                    stated[t.sort, g] = stated.get((t.sort, g), 0) + any(bare.stated[t.sort, g][x] for x in pairs)
    usual = {k: float(v.mean()) for k, v in bare.stated.items()}
    share = {}
    for what in (ACT, STATE):
        n = sum(kinds.get((what, k), 0) for k in (ACT, STATE, ""))
        share |= {(what, k): (kinds.get((what, k), 0) + SMOOTH / 3) / (n + SMOOTH) for k in (ACT, STATE, "")}
    return Rates({k: round((stated.get(k, 0) + SMOOTH * usual[k]) / (seen.get(k, 0) + SMOOTH), 5) for k in usual},
                 {k: round(v, 4) for k, v in share.items()}, round((none + SMOOTH / 2) / (total + SMOOTH), 4)), seen, stated


FLAT = Rates()


def left_out(graph, use_ties=True):
    """[(part, what was given to the right answer, whether it is a class, rank, the odds of the first choice, whether that was right)]"""
    out = []
    for name in READY:
        rates, *_ = count([n for n in READY if n != name], graph)
        system, labels = READY[name]
        b = Binding(parts(system), ties(system) if use_ties else [], reading(graph, rates))
        for p in parts(system):
            v, at = b.odds[p], [b.reading.at[c] for c in labels.get(p, ())] or [len(b.reading.ids)]
            best, order = int(np.argmax(v)), np.argsort(-v[:-1], kind="stable")
            rank = min(int(np.where(order == i)[0][0]) + 1 for i in at) if p in labels else None
            out.append((f"{name}.{p}", float(v[at].sum()), p in labels, rank, float(v[best]), best in at, b.candidates(p, 5)))
    return out


def summed(rows):
    named = [r for r in rows if r[2]]
    return dict(parts=len(rows), log_loss=round(-sum(log(max(1e-9, r[1])) for r in rows) / len(rows), 3),
                named_log_loss=round(-sum(log(max(1e-9, r[1])) for r in named) / len(named), 3),
                first_right=sum(r[3] == 1 for r in named), in_first_five=sum(r[3] <= 5 for r in named), named=len(named),
                stated_odds=round(sum(r[4] for r in rows) / len(rows), 3), came_true=round(sum(r[5] for r in rows) / len(rows), 3))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--shuffles", type=int, default=5)
    p.add_argument("--parts", action="store_true", help="show every part")
    a = p.parse_args()
    graph = bcso()
    rates, seen, stated = count(READY, graph)
    print("stated between the right classes:", {k: f"{stated[k]}/{seen[k]}" for k in seen})
    print(f"RATES = Rates({rates.stated},\n    {rates.kinds}, {rates.none})")
    rows = left_out(graph)
    if a.parts:
        for r in rows:
            print(f"{r[0]:20} right answer {r[1]:.3f} rank {r[3]}  first {r[4]:.2f} {'yes' if r[5] else 'no '}", [(c["label"], c["odds"]) for c in r[6][:4]])
    print("BCSO as it is   ", summed(rows))
    print("no evidence used", summed(left_out(graph, False)))
    for i in range(a.shuffles):
        print(f"targets shuffled {i}", summed(left_out(shuffled(graph, i))))


if __name__ == "__main__":
    main()
