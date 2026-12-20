"""Temporal exam. Generate an independent draw per family, lineage and case."""
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYMBOLS = ("d", "f", "h", "k", "m", "s", "v", "z")
SPLITS = {"development": 120, "private": 160}


def rng(seed, *suffix):
    h = hashlib.sha256((seed + "|" + "|".join(map(str, suffix))).encode("ascii"))
    return random.Random(int.from_bytes(h.digest(), "big"))


def confuse(r, label, k, noise):
    return (label + r.randrange(1, k)) % k if r.random() < noise else label


def roster(r, held):
    # Routing stations after a staffing change. Old routing has more history.
    k = r.choice((2, 3, 4))
    count = r.randint(max(k, 3), 6)
    positions = r.sample(range(1, 27), count)
    mapping = [i % k for i in range(count)]
    r.shuffle(mapping)
    old_n = r.randint(7, 10)
    new_n = r.randint(3, 5)
    noise = r.uniform(0.03, 0.13)
    revised = list(mapping)
    changed = r.sample(range(count), r.randint(max(2, count - 2), count) if held else count)
    step = r.randrange(1, k)
    for i in changed:
        revised[i] = (mapping[i] + (r.randrange(1, k) if held else step)) % k
    selected = r.choice(changed)
    events = []
    for table, repeats in ((mapping, old_n), (revised, new_n)):
        visits = []
        for _ in range(repeats):
            visits.extend(r.sample(range(count), count))
        if held:
            r.shuffle(visits)
        for i in visits:
            events.append((confuse(r, table[i], k, noise), positions[i]))
    return events, positions[selected], revised[selected], k


def loom(r, held):
    # Weaving schedule. Independent settings describe product widths.
    period = r.choice((5, 7, 9, 11) if held else (4, 6, 8, 10))
    k = r.randint(2, min(4, period))
    length = r.randint(max(36, 5 * period), min(94, 11 * period))
    noise = r.uniform(0.05, 0.16)
    while True:
        motif = list(range(k))
        motif += ([r.randrange(k) for _ in range(period - k)] if held else
                  [i % k for i in range(period - k)])
        r.shuffle(motif)
        if all(any(motif[i] != motif[i % p] for i in range(period))
               for p in range(1, period) if period % p == 0):
            break
    widths = r.sample(range(1, 27), r.randint(4, 12))
    events = [(confuse(r, motif[i % period], k, noise), r.choice(widths)) for i in range(length)]
    return events, r.choice(widths), motif[length % period], k


def kiln(r, held):
    # A binary inspection threshold drifts during warm-up or cool-down.
    length = r.randint(45, 88)
    lo, hi = r.uniform(5.0, 9.0), r.uniform(17.0, 21.0)
    begin, end = (hi, lo) if r.random() < 0.5 else (lo, hi)
    at_half = r.choice((0.28, 0.32, 0.67, 0.72)) if held else 0.5
    noise = r.uniform(0.02, 0.10)
    events = []
    for i in range(length):
        f = i / length
        phase = (2 * f * at_half if f <= .5 else at_half + 2 * (f - .5) * (1 - at_half))
        boundary = begin + (end - begin) * phase
        setting = r.randint(1, 25)
        events.append((confuse(r, int(setting >= boundary), 2, noise), setting))
    # Upcoming work is concentrated near the latest boundary, on both sides.
    query = r.choice([x for x in range(1, 26) if 1.65 <= abs(x - end) <= 4.6])
    return events, query, int(query >= end), 2


def lift(r, held):
    # A lift signals early or late relative to the previous stop. Some devices
    # also have a neutral range. Different routes for the two splits.
    length = r.randint(39, 80)
    k = r.choice((2, 3))
    tolerance = r.randint(1, 3) if k == 3 else 0
    noise = r.uniform(0.03, 0.11)
    loc = r.randint(1, 20)
    events = []
    for t in range(length + 1):
        radius = r.randint(4, 9) if held and r.random() < .8 else 20
        pool = [x for x in range(max(1, loc - radius), min(20, loc + radius) + 1)
                if x != loc or k == 3]
        if t == length:
            near = [x for x in pool if abs(x - loc) <= 6]
            if near:
                pool = near
        setting = r.choice(pool)
        clean = 0 if setting < loc - tolerance else 1 if setting > loc + tolerance else 2
        if t == length:
            return events, setting, clean, k
        events.append((confuse(r, clean, k, noise), setting))
        loc = setting


def depot(r, held):
    # Stationary control. Destinations are fixed. Independent recording errors.
    k = r.randint(2, 4)
    count = r.randint(max(k, 3), 6)
    docks = r.sample(range(1, 26), count)
    tables = [i % k for i in range(count)]
    r.shuffle(tables)
    rounds = r.randint(10, 15)
    visits = list(range(count)) * rounds
    r.shuffle(visits)
    if held:
        # Mild changes in the frequency of docks, no changes in their labels.
        pivot = r.randint(8, len(visits) - 9)
        head, tail = visits[:pivot], visits[pivot:]
        for region in (head, tail):
            favored = r.randrange(count)
            region.sort(key=lambda i: r.random() + (0.45 if i == favored else 0.0))
        visits = head + tail
    noise = r.uniform(0.16, 0.29)
    events = [(confuse(r, tables[i], k, noise), docks[i]) for i in visits]
    selected = r.randrange(count)
    return events, docks[selected], tables[selected], k


FAMILIES = (roster, loom, kiln, lift, depot)


def draw(r, family, held):
    for _ in range(128):
        raw, query, target, k = family(r, held)
        if {y for y, _ in raw} != set(range(k)):
            continue
        symbols = r.sample(SYMBOLS, k)
        events = [[symbols[y], x, r.randint(1, 9)] for y, x in raw]
        assert 24 <= len(events) <= 96
        assert all(1 <= x <= 26 for _, x, _ in events)
        assert symbols[target] in {e[0] for e in events}
        return {"case": {"events": events, "query": query},
                "family": family.__name__, "target": symbols[target]}
    raise RuntimeError("draw exhausted")


def produce(name):
    held = name == "private"
    seed = (HERE / (name + ".seed")).read_text(encoding="ascii").strip()
    data = [draw(rng(seed, name, family.__name__, i), family, held)
            for family in FAMILIES for i in range(SPLITS[name])]
    rng(seed, name, "order").shuffle(data)
    assert len({json.dumps(x["case"]) for x in data}) == len(data)
    out = (HERE / (name + ".json"))
    blob = (json.dumps(data, separators=(",", ":")) + "\n").encode("ascii")
    if out.exists() and out.read_bytes() != blob:
        raise RuntimeError("refusing to overwrite existing dataset")
    out.write_bytes(blob)
    print(name, len(data), hashlib.sha256(blob).hexdigest())


if __name__ == "__main__":
    for split in sys.argv[1:]:
        produce(split)
