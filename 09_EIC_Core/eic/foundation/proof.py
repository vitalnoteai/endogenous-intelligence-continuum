"""Show that no design can do what is asked, where that can be shown.

Members who act alone touch only what they hold, so what one does alone and what another does alone can both happen, in
any design, with neither knowing. If each must be able to bring something about alone, and the two together always
break a limit, then the request contradicts itself and no search will help.
"""
from itertools import combinations, product

from .explore import loose
from .systems import BOOL, NUMBER, members, references, top, tree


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


def _values(store, sizes):
    if store.value == BOOL:
        return [False, True]
    if store.sort == NUMBER:
        return list(range(top(store.value) + 1))
    return [None, *range(sizes[store.value])]
