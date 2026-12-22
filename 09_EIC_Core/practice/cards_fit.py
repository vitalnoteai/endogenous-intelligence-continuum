"""Do the cards of the right classes describe what a labelled system does unseen, better than cards that belong to something else?

    python practice/cards_fit.py [--deals 5000]

No search and no EIC, only the content: for each system, whether what the card states about the slot agrees with what is so (hidden_ways.py).
Slots without a statement are left out. The same count is made for cards dealt out again in three ways.
"""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

from eic.foundation import cards                                         # noqa: E402
from eic.foundation.binding import reading                               # noqa: E402
from hidden_ways import WAYS                                             # noqa: E402
from labelled import SYSTEMS                                             # noqa: E402


def questions():
    """(system, slot, the way it is, the classes that would be right) for every labelled part."""
    return [(n, slot, way, sorted(SYSTEMS[n].labels[part])) for n, (part, so) in WAYS.items() if part in SYSTEMS[n].labels for slot, way in so.items()]


def score(held, asked):
    """(stated, agreeing): a question counts once, by the share of its classes that agree among those that state anything."""
    stated, right = 0, 0.0
    for _, slot, way, classes in asked:
        said = [held[c][slot] for c in classes if held[c][slot] != cards.UNKNOWN]
        if said:
            stated += 1
            right += sum(way in s for s in said) / len(said)
    return stated, right


def relied(held, asked, kinds, without=()):
    """How much more often than chance the cards were right, from 0 to 1, pulled towards 0 as if two more questions had shown nothing."""
    over = room = 0.0
    for name, slot, way, classes in asked:
        said = [held[c][slot] for c in classes if held[c][slot] != cards.UNKNOWN] if name not in without else []
        known = [v[slot] for v in held.values() if v[slot] != cards.UNKNOWN]
        usual = sum(way in s for s in known) / len(known) if known else 0.0
        if said and usual < 1:
            over += sum(way in s for s in said) / len(said) - usual
            room += 1 - usual
    return max(0.0, over / (room + 2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--deals", type=int, default=5000)
    n = p.parse_args().deals
    r = reading()
    kinds = {c: int(k) for c, k in zip(r.ids, r.kind)}
    asked = questions()
    real = cards.dealt("as it is", 0, kinds)
    for name, slot, way, classes in asked:
        print(f"{name:9} {slot:10} is {way:7}", "; ".join(f"{r.graph.labels[c]}: {'unknown' if real[c][slot] == cards.UNKNOWN else ' '.join(sorted(real[c][slot]))}" for c in classes))
    stated, right = score(real, asked)
    print(f"\nreal cards: {len(asked)} questions, {stated} with a statement, {right:.2f} agree")
    known = {s: sum(real[c][s] != cards.UNKNOWN for c in real) for s in cards.WAYS}
    print("classes with a statement, of", len(real), known)
    print(f"relied on: {relied(real, asked, kinds):.3f}")
    for how in ("classes", "same kind", "values"):
        got = [score(cards.dealt(how, i, kinds), asked) for i in range(n)]
        print(f"{how:10} mean {sum(s for s, _ in got) / n:.2f} stated, {sum(x for _, x in got) / n:.2f} agree; as many or more agree in {sum(x >= right - 1e-9 for _, x in got) / n:.3f} of deals")
