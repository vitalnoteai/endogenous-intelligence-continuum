"""What to do next with work whose results are measured.

A treatment is worth what it brings for the time it takes. Nobody lays that down for it: how much each kind of step has lowered the reading
is counted, on all earlier work and with more weight on the work at hand. What has brought nothing twice in a row makes room for something
else, and when nothing promises enough any more, the work is handed over.
"""
from math import log

HOPE, LEAST = 0.3, 0.1              # how much a step is expected to bring as long as nobody has tried it, which is a quarter less error, and how much it has to promise to be worth beginning at all
OPEN, MISS = 0.8, 0.6               # how likely it is at the outset that a piece of work can still be improved, and how often a step then misses all the same
FLOOR, MOST = 0.005, 2.0            # below this, one reading is as good as another, and no single success counts for more than this
CHANGE, READER = "a change by whoever wrote it", "a change after somebody else has read it"
SIZE = {CHANGE: 2900, READER: 4300}                 # word parts that such a step mostly takes, as long as nobody has seen how long it really does
AFRESH = 7000                       # and the same for work that is begun again


def gain(before, after, floor=FLOOR):
    """How far a step has lowered a reading. Half as much error counts the same wherever it began. floor: below this, one reading is as good as another."""
    if before is None or after is None:
        return 0.0
    return min(MOST, max(0.0, log(max(before, floor) / max(after, floor))))


def hope(here):
    """How likely it is that the work can still be improved, as a share of what it was at the outset. Every step that brings nothing speaks against it, whatever its kind, and one that helps settles the question."""
    missed = MISS ** next((i for i, (_, g) in enumerate(reversed(here)) if g > 0), len(here))
    return missed / (OPEN * missed + 1 - OPEN)


def promise(kind, record, here, pace):
    """(how much one more step of this kind is expected to bring, in how many seconds). record: {kind: (steps, what they brought in all, their seconds)} from earlier work. here: [(kind, what it brought)] on this work.
    What earlier work has shown weighs as much as one step on this one."""
    n, brought, seconds = record.get(kind, (0, 0.0, 0.0))
    mine = [g for k, g in here if k == kind]
    return hope(here) * ((HOPE + brought) / (1 + n) + sum(mine)) / (1 + len(mine)), (SIZE.get(kind, AFRESH) / pace + seconds) / (1 + n)


def choice(kinds, record, here, pace, left=lambda seconds: True):
    """The kind of step that promises most for its time, or None if none promises enough. left: is there time for a step of so many seconds? Of equals the first one is taken."""
    held = [(k, *promise(k, record, here, pace)) for k in kinds]
    return max((h for h in held if h[1] > LEAST + 1e-9 and left(h[2])), key=lambda h: h[1] / h[2], default=(None,))[0]


def counted(record, steps):
    """The record with the steps of a finished piece of work: [(kind, what it brought, seconds)]."""
    out = {k: list(x) for k, x in record.items()}
    for kind, brought, seconds in steps:
        n, g, s = out.get(kind, (0, 0.0, 0.0))
        out[kind] = [n + 1, round(g + brought, 4), round(s + seconds, 1)]
    return out
