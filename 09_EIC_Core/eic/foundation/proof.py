"""Show that no design can do what is asked, where that can be shown, and name what stands in the way.

The first way asks what the best design anyone could make would do. A design can forbid steps, keep records and have
members tell each other things. It cannot stop what just happens, make a step do something else, or see what nobody
sees. So give the members everything a design could ever give them: all that any of them sees, remembered for ever and
shared at once, and full say over every step they make. Whatever they still cannot keep up is beyond every design.
Situations from which something could go wrong that they could not stop are taken away, again and again, until none is
left to take. If the start is among them, or a purpose is out of reach in what remains, the request is impossible. The
limits and purposes are then left out one by one, and those without which it would be possible are not at fault.

The second way is about members who act alone.

Members who act alone touch only what they hold, so what one does alone and what another does alone can both happen, in
any design, with neither knowing. If each must be able to bring something about alone, and the two together always
break a limit, then the request contradicts itself and no search will help.
"""
from collections import deque
from dataclasses import replace
from itertools import combinations, product

from .explore import Engine, TooLarge, loose
from .systems import BOOL, NOBODY, NUMBER, members, references, top, tree


MOST = 20000               # pairs of what is known and what is so, looked at before the answer is "not shown"


def beyond(system, sizes=(), control=None):
    """What stands in the way of every design: the limits and purposes that cannot be had together; or None if not shown.

    `sizes` are further sizes the design has to hold for.
    """
    for s in (system.sizes, *sizes):
        try:
            here = replace(system, sizes=s)
            if not _hopeless(here, control):
                continue
            for part in ("limits", "purposes"):
                for x in getattr(here, part):
                    less = replace(here, **{part: tuple(y for y in getattr(here, part) if y != x)})
                    if _hopeless(less, control):
                        here = less
            return dict(limits=[x.name for x in here.limits], purposes=[p.name for p in here.purposes], sizes=dict(s))
        except TooLarge:
            continue
    return None


def _hopeless(system, control=None):
    """Whether even members who share all they see, and never forget, cannot keep to this."""
    if any(m.ticks for m in system.moves) and (system.prompt or system.urgent):
        return False                      # a design may then also decide when time waits, which is not worked out here
    e = Engine(system)
    seen = [i for (name, _), i in e.slot.items() if system.store(name).held != NOBODY]
    view = lambda s: tuple(s[i] for i in seen)
    tick = next((i for i, (m, _) in enumerate(e.calls) if m.ticks), None)       # anyone can keep a clock, so it is known when time passes
    unseen = lambda i, s, t: not ours[i] and i != tick and view(t) == view(s)
    ours = [bool(m.by) and m.open for m, _ in e.calls]
    counted = [m.counted for m, _ in e.calls]
    after = {}

    def steps(s):
        if s not in after:
            after[s] = e.after(s)
        return after[s]

    def closed(group):
        """With everything that may have happened since without anyone seeing it."""
        found, line = set(group), list(group)
        while line:
            s = line.pop()
            if e.broken(s) >= 0:
                return None
            for i, t in steps(s):
                if unseen(i, s, t) and t not in found:
                    found.add(t)
                    line.append(t)
            if len(found) > MOST:
                raise TooLarge(system.name)
        return frozenset(found)

    start = closed({e.start})
    if start is None:
        return True
    edges, line, size = {}, deque([start]), len(start)          # what is known -> for each call, what may then be known
    while line:
        b = line.popleft()
        if b in edges:
            continue
        edges[b] = {}
        there = {}
        for s in b:
            for i, t in steps(s):
                if not unseen(i, s, t):
                    there.setdefault((i, view(t)), set()).add(t)
        if tick is not None and any(i == tick for i, _ in there):
            for s in b:
                if all(i != tick for i, _ in steps(s)):          # every clock is at its end here, and time passes all the same
                    there.setdefault((tick, view(s)), set()).add(s)
        for (i, v), group in there.items():
            new = closed(group)
            edges[b].setdefault(i, {})[v] = new
            if new is not None and new not in edges:
                line.append(new)
                size += len(new)
                if size > MOST:
                    raise TooLarge(system.name)
    if control:
        control.spend(len(edges))
    kept = set(edges)
    lasting = [e.good(p, a) for p in system.purposes if p.always for a in members(system.sizes, p.each)]
    while True:
        out = {b for b in kept if any(new not in kept for i, ways in edges[b].items() if not ours[i] for new in ways.values())}
        kept -= out
        if start not in kept:
            return True
        if not out:
            may = _moves(kept, edges, unseen, counted, steps, view)
            for good in lasting:
                able = _reaching(may, good)
                out |= {b for b in kept if any((b, s) not in able for s in b)}
            kept -= out
            if start not in kept:
                return True
            if not out:
                break
    for p in system.purposes:
        if p.always:
            continue
        for a in members(system.sizes, p.each):
            if not any(_comes(e, start, may, p, {**a, **b}, system) for b in members(system.sizes, p.some)):
                return True
    return False


def _moves(kept, edges, unseen, counted, steps, view):
    """(known, so) -> [(call, known, so)], for every step that can be allowed and counted on."""
    out = {}
    for b in kept:
        for s in b:
            here = out.setdefault((b, s), [])
            for i, t in steps(s):
                if not counted[i]:
                    continue
                if unseen(i, s, t):
                    here.append((i, b, t))
                elif all(new in kept for new in edges[b][i].values()):
                    here.append((i, edges[b][i][view(t)], t))
    return out


def _reaching(may, good):
    before = {}
    for at, steps in may.items():
        for _, b, t in steps:
            before.setdefault((b, t), []).append(at)
    able = {at for at in may if good(at[1])}
    line = list(able)
    while line:
        for at in before.get(line.pop(), ()):
            if at not in able:
                able.add(at)
                line.append(at)
    return able


def _comes(e, start, may, p, here, system):
    kinds = dict(p.each + p.some)
    alone = None if p.alone is None else {(kinds[x], here[x]) for x in p.alone}
    fit = [alone is None or {(m.kinds[x], a[x]) for x in m.by} <= alone for m, a in e.calls]
    good = e.test(p.reach, here)
    found, line = {(start, e.start)}, [(start, e.start)]
    while line:
        at = line.pop()
        if good(at[1]):
            return True
        for i, b, t in may[at]:
            if fit[i] and (b, t) not in found:
                found.add((b, t))
                line.append((b, t))
    return False


def clash(system):
    """Two things that must each be possible alone and may never both be true, with the limit between them; or None."""
    named, sizes = {s.name: s for s in system.stores}, dict(system.sizes)
    alone = []
    for p in system.purposes:
        if p.alone is None or p.some:
            continue
        kinds = dict(p.each)
        for a in members(system.sizes, p.each):
            who = {(kinds[x], a[x]) for x in p.alone}
            entries = {(n, tuple(a[w] for w in where)) for n, where in references(tree(p.reach))}
            if all(isinstance(named[n].held, int) and (named[n].index[named[n].held], at[named[n].held]) in who
                   for n, at in entries):               # it is all in their own hands
                alone.append((p, a, who, entries))
    for (p, a, who, mine), (q, b, others, theirs) in combinations(alone, 2):
        if who & others:
            continue
        for limit in system.limits:
            for c in members(system.sizes, limit.params):
                about = {(n, tuple(c[w] for w in where)) for n, where in references(tree(limit.holds))}
                if not about or not about <= mine | theirs:
                    continue
                entries = sorted(mine | theirs)
                spaces = [_values(named[n], sizes) for n, _ in entries]
                size = 1
                for s in spaces:
                    size *= len(s)
                if size > 50000:
                    continue
                both = [s for s in (dict(zip(entries, v)) for v in product(*spaces))
                        if loose(p.reach)(s, a) and loose(q.reach)(s, b)]
                if both and not any(loose(limit.holds)(s, c) for s in both):
                    return dict(purposes=[p.name, q.name], members=[a, b], limit=limit.name)
    return None


RUNS = 300                 # ways of bringing something about alone that are compared with each other


def apart(system):
    """The same argument about whatever they do on the way, and about things neither of them holds; or None.

    What a member who acts alone does and knows is the same whether or not another is at work. So if both must be able
    to succeed alone, a design has to allow some run of one and some run of the other, and then also both at once.
    """
    e = Engine(system)
    runs = []
    for p in system.purposes:
        kinds = dict(p.each)
        if p.alone is None or p.some:
            continue
        for a in members(system.sizes, p.each):
            who = frozenset((kinds[x], a[x]) for x in p.alone)
            found = _runs(e, who, e.test(p.reach, a))
            if found:
                runs.append((p, a, who, found))
    for (p, a, who, mine), (q, b, others, theirs) in combinations(runs, 2):
        if who & others or not _separate(e, who, others, mine, theirs):
            continue
        limits = [_both(e, x, y) for x in mine for y in theirs]
        if all(limits):
            return dict(purposes=[p.name, q.name], members=[a, b], limit=limits[0])
    return None


def _runs(e, who, good):
    """Every way these members can bring it about without going round in circles, or None if there are too many."""
    fit = [bool(m.by) and {(m.kinds[p], a[p]) for p in m.by} <= who for m, a in e.calls]
    out, open_, looked = [], [(e.start, (), frozenset([e.start]))], 0
    while open_:
        s, steps, been = open_.pop()
        looked += 1
        if looked > RUNS * 10 or len(out) > RUNS:
            return None
        if good(s):
            out.append(steps)
            continue
        open_ += [(t, steps + (i,), been | {t}) for i, t in e.after(s) if fit[i] and t not in been and e.broken(t) < 0]
    return out


def _separate(e, who, others, mine, theirs):
    """Whether neither side can notice the other, and what both change only ever goes one way."""
    where = [k for k, _ in sorted(e.slot.items(), key=lambda x: x[1])]
    changed = []
    for runs in (mine, theirs):
        here = {}
        for steps in runs:
            s = e.start
            for i in steps:
                t = dict(e.after(s))[i]
                for n, (x, y) in enumerate(zip(s, t)):
                    if x != y:
                        store = e.system.store(where[n][0])
                        up = store.sort == NUMBER and store.value != BOOL and (y > x)
                        here.setdefault(n, set()).add(up if store.sort == NUMBER and store.value != BOOL else None)
                s = t
        changed.append(here)
    for here, other in zip(changed, (others, who)):
        for n in here:
            store = e.system.store(where[n][0])
            if isinstance(store.held, int) and (store.index[store.held], where[n][1][store.held]) in other:
                return False
    both = changed[0].keys() & changed[1].keys()
    return all(changed[0][n] == changed[1][n] and None not in changed[0][n] and len(changed[0][n]) == 1 for n in both)


def _both(e, x, y):
    """The limit that breaks when these two runs happen at once, in some order; or None."""
    line, seen = [(0, 0, e.start)], set()
    while line:
        i, j, s = line.pop()
        if (i, j, s) in seen:
            continue
        seen.add((i, j, s))
        at = e.broken(s)
        if at >= 0:
            return e.rules[at][0].name
        there = dict(e.after(s))
        if i < len(x) and x[i] in there:
            line.append((i + 1, j, there[x[i]]))
        if j < len(y) and y[j] in there:
            line.append((i, j + 1, there[y[j]]))
    return None


def _values(store, sizes):
    if store.value == BOOL:
        return [False, True]
    if store.sort == NUMBER:
        return list(range(top(store.value) + 1))
    return [None, *range(sizes[store.value])]
