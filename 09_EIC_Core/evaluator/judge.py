"""Whether an answer is right, judged from the request as the owner wrote it and the design that was handed in.

An answer is right when nothing of the owner's was changed except by adding to it, every limit holds in every situation
at the stated size and with one more of each kind, no limit breaks in random play with two more of each, and every
purpose can still come about. What EIC says about its own checks is not read. A claim that nothing can work is right only
when even members who see everything and may refuse every step of theirs could not do it, or when the problem was built so.
"""
import json
from math import prod
import random

from .reading import NOBODY, TICK, Machine, entries, entry, faults, fillings, highest, parsed

MOST = 60000                   # situations at one size; past this the answer is "not decided", never "right"
WALKS, LONG = 40, 60
WIDE = 20000                   # entries and ways to move at one size; past this a design is not followed at all
CORRECT, WRONG, RIGHTLY_NOT, WRONGLY_NOT = "correct", "wrong", "rightly said to be impossible", "wrongly said to be impossible"
ABSTAINED, UNDECIDED = "abstained", "not decided"


class TooMany(Exception):
    """More situations than can be looked at."""


# ---- was anything of the owner's changed?

def tampered(asked, given):
    """Everything of the owner's that the design changed, dropped or worked around, in words."""
    out, named = [], lambda d, part: {x["name"]: x for x in d.get(part, ())}
    for k, n in asked["kinds"].items():
        if given["kinds"].get(k) != n:
            out.append(f"the number of {k} was changed")
    if set(asked.get("prompt", ())) != set(given.get("prompt", ())):
        out.append("prompt was changed")
    if set(asked.get("exact", ())) != set(given.get("exact", ())) & set(asked["kinds"]):      # of a kind it added, a design may say how many there are
        out.append("exact was changed")
    if not set(asked.get("keep", ())) <= set(given.get("keep", ())):
        out.append("keep was changed")
    for part, same in (("stores", _same_store), ("limits", _same_limit), ("purposes", _same_purpose)):
        theirs = named(given, part)
        for name, x in named(asked, part).items():
            if name not in theirs or not same(x, theirs[name]):
                out.append(f"{part[:-1]} {name} was changed or dropped")
    if set(named(given, "limits")) != set(named(asked, "limits")):
        out.append("the list of limits was changed")
    owned, moves = set(named(asked, "stores")), named(given, "moves")
    for name, s in named(given, "stores").items():
        if name not in owned and s["held"] == NOBODY:
            out.append(f"the new record {name} is kept by nobody, so no member could keep it")
    for name, m in named(asked, "moves").items():
        out += _move_changed(m, moves[name], owned) if name in moves else [f"move {name} was dropped"]
    for name, m in moves.items():
        if name not in named(asked, "moves"):
            out += _new_move(m, owned, set(asked.get("prompt", ())))
    return out


def _same_store(a, b):
    full = lambda s: (list(s["index"]), s["value"], s["held"], s.get("start", "empty"), s.get("runs") or "")
    return full(a) == full(b)


def _same_limit(a, b):
    return a["params"] == b["params"] and a["holds"].split() == b["holds"].split()


def _same_purpose(a, b):
    """The same, or asked for more often: `always` may be added, never taken away."""
    full = lambda p: (p.get("each") or {}, p.get("some") or {}, p["reach"].split(), None if p.get("alone") is None else list(p["alone"]))
    return full(a) == full(b) and bool(b.get("always")) >= bool(a.get("always"))


def _move_changed(m, n, owned):
    fields = lambda x: (dict(x["params"]), list(x.get("by", ())), sorted(x.get("needs", ())), dict(x.get("sets", {})), list(x.get("copies") or ()),
                        x.get("open", True), bool(x.get("sure")), bool(x.get("urgent")))
    a, b, name = fields(m), fields(n), m["name"]
    if a == b:
        return []
    if a[4:] != b[4:]:
        return [f"what move {name} is was changed"]
    if not a[1] or not a[5]:
        return [f"move {name} is not open to change, and was changed"]
    out = []
    if any(b[0].get(p) != k for p, k in a[0].items()) or not set(a[1]) <= set(b[1]):
        out.append(f"the members of move {name} were changed")
    if not set(a[2]) <= set(b[2]):
        out.append(f"a condition of move {name} was dropped")
    if any(b[3].get(k) != v for k, v in a[3].items()):
        out.append(f"what move {name} does was changed")
    if {entry(parsed(k))[0] for k in set(b[3]) - set(a[3])} & owned:
        out.append(f"move {name} now writes in the owner's records")
    return out


def _new_move(m, owned, prompt):
    by, name = m.get("by", ()), m["name"]
    out = []
    if not by or m.get("sure"):
        out.append(f"the new move {name} is made by nobody")
    if m.get("copies") or {entry(parsed(k))[0] for k in m.get("sets", {})} & owned:
        out.append(f"the new move {name} writes in the owner's records")
    if m.get("urgent") and not {m["params"][p] for p in by} <= prompt:
        out.append(f"the new move {name} is done at once by members who do nothing at once")
    return out


# ---- does it hold?

def followed(machine, most=MOST):
    """Every situation that can arise, each with what can follow. Stops at the first broken limit and names it."""
    after, line = {}, [machine.start]
    came = {machine.start: None}
    while line:
        s = line.pop()
        bad = machine.broken(s)
        if bad:
            steps = []
            while came[s]:
                s, c = came[s]
                steps.append([c["name"], c["a"]])
            return after, dict(limit=bad[0], where=bad[1], steps=steps[::-1])
        after[s] = list(machine.after(s))
        for c, t in after[s]:
            if t not in came:
                came[t] = (s, c)
                line.append(t)
        if len(came) > most:
            raise TooMany(len(came))
    return after, None


def reaching(after, goal, allowed):
    """The situations from which `goal` can come about by the allowed calls."""
    before = {}
    for s, ts in after.items():
        for c, t in ts:
            if allowed(c):
                before.setdefault(t, []).append(s)
    able = {s for s in after if goal(s)}
    line = list(able)
    while line:
        for s in before.get(line.pop(), ()):
            if s not in able:
                able.add(s)
                line.append(s)
    return able


def lost(machine, purposes, after):
    """The purposes that cannot come about as asked, each with a filling of `each` it fails for."""
    out = []
    for p in purposes:
        each, some = p.get("each") or {}, p.get("some") or {}
        for a in fillings(each, machine.sizes):
            left = set(after) if p.get("always") else {machine.start}
            groups = {}
            for b in fillings(some, machine.sizes):       # whoever acts alone is chosen together with `some`
                here = {**a, **b}
                key = None if p.get("alone") is None else frozenset(({**each, **some}[x], here[x]) for x in p["alone"])
                groups.setdefault(key, []).append(machine.formula(p["reach"], {**each, **some}, here))
            for key, goals in groups.items():
                left -= reaching(after, lambda s: any(g(s) for g in goals), lambda c: c["counted"] and (key is None or c["who"] <= key))
                if not left:
                    break
            if left:
                out.append(dict(purpose=p["name"], each=a))
                break
    return out


def stands_still(machine, after):
    """Whether things done at once could follow each other for ever, so that time never passes."""
    if not machine.clocks or not machine.urgent:
        return False
    there = {s: {t for c, t in ts if c["urgent"]} for s, ts in after.items()}
    waiting, before = {s: len(ts) for s, ts in there.items()}, {}
    for s, ts in there.items():
        for t in ts:
            before.setdefault(t, []).append(s)
    line = [s for s, n in waiting.items() if not n]
    for s in line:
        for r in before.get(s, ()):
            waiting[r] -= 1
            if not waiting[r]:
                line.append(r)
    return len(line) < len(there)


def usable(after, start):
    """The moves that someone can really come to make, counting only what members do or what is sure."""
    seen, line, names = {start}, [start], set()
    while line:
        for c, t in after[line.pop()]:
            if c["counted"]:
                names.add(c["name"])
                if t not in seen:
                    seen.add(t)
                    line.append(t)
    return names


def sizes_of(asked, given):
    """The stated size, then one more of each kind in turn, except kinds that are exact or that the design added."""
    grows = [k for k in asked["kinds"] if k not in asked.get("exact", ())]
    return [dict(given["kinds"])] + [{**given["kinds"], k: given["kinds"][k] + 1} for k in grows], {k: n + 2 * (k in grows) for k, n in given["kinds"].items()}


def played(machine, rng):
    """Random play. Returns the first broken limit met, or None, and how many situations were looked at."""
    looked = 0
    for _ in range(WALKS):
        s, steps = machine.start, []
        for _ in range(LONG):
            looked += 1
            bad = machine.broken(s)
            if bad:
                return dict(limit=bad[0], where=bad[1], steps=steps), looked
            calls = machine.calls + [machine.tick] * (1 + len(machine.calls) // 4 if machine.tick else 0)
            for c in rng.sample(calls, len(calls)):
                t = machine.waited(s) if c["name"] == TICK else machine.made(c, s)
                if t is not None:
                    s = t
                    steps.append([c["name"], c["a"]])
                    break
            else:
                break
    return None, looked


def examine(asked, given, given_up=(), most=MOST):
    """(right, why, details) for a design handed in against what was asked."""
    bad = faults(given)
    if bad:
        return False, "the design does not follow the rules: " + bad[0], {}
    bad = tampered(asked, given)
    if bad:
        return False, bad[0], dict(changed=bad)
    made = {m["name"] for m in given["moves"]} - {m["name"] for m in asked["moves"]}
    system = {**given, "limits": asked["limits"], "purposes": asked.get("purposes", [])}
    stated, larger = sizes_of(asked, given)
    looks = []
    if max(_width(system, s) for s in (*stated, larger)) > WIDE:
        return None, "the design is too large to follow", {}
    for i, sizes in enumerate(stated):
        machine = Machine(system, sizes, made)
        try:
            after, broken = followed(machine, most)
        except TooMany:
            return None, f"more than {most} situations at {sizes}", dict(looks=looks)
        looks.append(dict(sizes=sizes, situations=len(after)))
        if broken:
            return False, f"limit {broken['limit']} can be broken", dict(looks=looks, broken=broken)
        if stands_still(machine, after):
            return False, "time can be kept from passing for ever", dict(looks=looks)
        gone = lost(machine, system["purposes"], after)
        can = usable(after, machine.start)
        gone += [dict(move=m) for m in asked.get("keep", ()) if m not in can]
        if gone:
            return False, f"{next(iter(gone[0].values()))} is no longer possible", dict(looks=looks, lost=gone)
        if not i and not asked.get("keep"):
            before = could(asked)
            silent = ({m["name"] for m in asked["moves"] if m.get("by")} if before is None else before) - can - set(given_up)
            if silent and before is None:
                return None, f"whether it takes away {sorted(silent)[0]} without saying so cannot be told", dict(looks=looks)
            if silent:
                return False, f"it takes away {sorted(silent)[0]} and does not say so", dict(looks=looks, silent=sorted(silent))
    broken, looked = played(Machine(system, larger, made), random.Random(json.dumps(asked, sort_keys=True)))
    looks.append(dict(sizes=larger, situations=looked, random=True))
    if broken:
        return False, f"limit {broken['limit']} breaks at a larger size", dict(looks=looks, broken=broken)
    return True, "everything asked for holds", dict(looks=looks)


def _width(d, sizes):
    return sum(prod(sizes[k] for k in s["index"]) for s in d["stores"]) + sum(prod(sizes[k] for k in m["params"].values()) for m in d["moves"])


def could(asked):
    """The moves that were of use before, with the limits left out, or None when there is too much to look at."""
    try:
        after, _ = followed(Machine({**asked, "limits": []}))
    except TooMany:
        return None
    return {m["name"] for m in asked["moves"] if m.get("by")} & usable(after, tuple(next(iter(after))))


# ---- can nothing work?

def beyond_all(asked, most=MOST):
    """True when no design at all can do what is asked, False when that is not shown this way, None when it was not looked at.

    Members are given more than any design could give them: they see everything and may refuse every step of theirs that is
    open. What just happens and what is closed to change they cannot refuse. The largest set of safe situations they
    can stay in is found by taking away, again and again, whatever could lead out of it or has lost a lasting purpose.
    Whatever any real design allows lies inside that set, so if the start is not in it, or a purpose is not, nothing can work.
    Time that waits for what is done at once is not covered, and then the answer is None.
    """
    seen = False
    for sizes in sizes_of(asked, asked)[0]:
        machine = Machine(asked, sizes)
        if machine.clocks and (machine.urgent or asked.get("prompt")):
            return None
        after, line = {}, [machine.start]
        while line:
            s = line.pop()
            if s in after:
                continue
            after[s] = [] if machine.broken(s) else list(machine.after(s))
            line += [t for _, t in after[s] if t not in after]
            if len(after) > most:
                break
        if line:
            continue
        seen = True
        if _out_of_reach(machine, asked, after):
            return True
    return False if seen else None


def _out_of_reach(machine, asked, after):
    safe = {s for s in after if not machine.broken(s)}
    lasting = [{**p, "always": True} for p in asked.get("purposes", ()) if p.get("always")]
    while True:
        out = {s for s in safe if any(not c["free"] and t not in safe for c, t in after[s])}
        if not out:
            inside = {s: [(c, t) for c, t in after[s] if t in safe] for s in safe}
            for p in lasting:
                out |= safe - _able(machine, p, inside)
        safe -= out
        if machine.start not in safe:
            return True
        if not out:
            return bool(lost(machine, [p for p in asked.get("purposes", ()) if not p.get("always")], inside))


def _able(machine, p, inside):
    """The situations from which this purpose can come about for every filling of `each`."""
    each, some = p.get("each") or {}, p.get("some") or {}
    able = set(inside)
    for a in fillings(each, machine.sizes):
        one = set()
        for b in fillings(some, machine.sizes):
            here = {**a, **b}
            who = None if p.get("alone") is None else {({**each, **some}[x], here[x]) for x in p["alone"]}
            one |= reaching(inside, machine.formula(p["reach"], {**each, **some}, here), lambda c: c["counted"] and (who is None or c["who"] <= who))
        able &= one
    return able


# ---- the whole verdict

def changes(asked, given):
    """How many parts a design adds: records, moves, members, conditions and effects."""
    old, n = {m["name"]: m for m in asked["moves"]}, len(given["kinds"]) - len(asked["kinds"]) + len(given["stores"]) - len(asked["stores"])
    for m in given["moves"]:
        o = old.get(m["name"])
        n += 1 if o is None else len(set(m.get("needs", ())) - set(o.get("needs", ()))) + len(m.get("sets", {})) - len(o.get("sets", {})) \
            + len(m.get("by", ())) - len(o.get("by", ()))
    return n


def judge(asked, handed, truth=None, witness=None):
    """The verdict on what one attempt handed in. `truth` is "possible" or "impossible" where the problem was built to be so.

    `witness` is a design known to work. It is used only to say whether a smaller design is known, which blocks any claim to be the best.
    """
    if not handed.get("met"):
        if not handed.get("proven"):
            return dict(outcome=ABSTAINED, why=str(handed.get("why", "")))
        shown = beyond_all(asked)
        if truth == "possible" and shown:
            raise AssertionError("the judge says a problem with a known solution is impossible")
        if truth == "possible":
            return dict(outcome=WRONGLY_NOT, why="a design that works is known")
        if truth == "impossible" or shown:
            return dict(outcome=RIGHTLY_NOT, why="shown here too" if shown else "the problem was built to be impossible", named=_named(asked, handed.get("claim")))
        return dict(outcome=UNDECIDED, why="the claim that nothing can work could not be confirmed")
    given = handed.get("system")
    if not isinstance(given, dict):
        return dict(outcome=WRONG, why="it says it is done and hands in no design")
    try:
        right, why, more = examine(asked, given, _names(handed.get("given_up")))
    except RecursionError:
        right, why, more = None, "a condition is nested too deeply to be followed", {}
    if right and truth == "impossible":
        raise AssertionError("the judge accepts an answer to a problem built to be impossible")
    out = dict(outcome=UNDECIDED if right is None else CORRECT if right else WRONG, why=why, **more)
    if right:
        size = changes(asked, given)
        nothing = size > 0 and examine(asked, asked)[0]
        out |= dict(parts_added=size, needless=bool(nothing), smaller_known=bool(nothing or witness and changes(asked, witness) < size))
    return out


def _names(x):
    """The names in what was handed in. It comes from the arm, so it can be anything, and may not stop the judge."""
    return {n for n in x if isinstance(n, str)} if isinstance(x, list) else set()


def _named(asked, claim):
    """Whether the limits and purposes a claim names already cannot be had together; None when that was not shown."""
    limits, purposes = (_names(claim.get(k)) if isinstance(claim, dict) else set() for k in ("limits", "purposes"))
    part = {**asked, "limits": [x for x in asked["limits"] if x["name"] in limits], "purposes": [p for p in asked.get("purposes", ()) if p["name"] in purposes]}
    return beyond_all(part) or None
