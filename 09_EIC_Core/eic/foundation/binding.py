"""Which BCSO classes the parts of an unknown system may be cases of: several for each part, with odds, and "none of these".

A part is known by what it does to the others, never by its name. What is seen between two parts is written as evidence of a
few sorts: one lowers an amount, raises it, makes another possible, stands in its way. For each sort it was counted, on systems
whose parts had been named by hand, how often BCSO states a matching relation between the right classes. Where BCSO states one,
that speaks for the two classes by as much as such a relation is rarer between classes in general. Where it states none, it
speaks against them, a little. All parts are weighed together, since what one part is depends on what the others are.

"None of these" is weighed like a class: it explains any evidence as well as chance does. So a part about which little is
known stays mostly unnamed, and the odds say so.

Whose work this is: the sorts of evidence, and which relations answer to them, are the engineer's reading of BCSO. The rates in
RATES are counted by practice/calibrate_binding.py. Which class a part belongs to is worked out here for each system.
"""
import ast
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from weakref import WeakKeyDictionary

import numpy as np

from ..ontology import load
from .matching import _against, _wants
from .systems import BOOL, NUMBER, reference, references, top, tree

ACT, STATE = "act", "state"                  # what a part is: something done or happening, or something kept
UNSEEN = "(unseen)"                          # the name of a record nobody described, when evidence speaks of one

# sort of evidence -> the groups of relations that answer to it; "-" means the link runs the other way round
READS = {
    "lowers": dict(uses=("BCSOR:015", "BCSOR:016", "BCSOR:023"), opposes=("BCSOR:111", "BCSOR:126", "BCSOR:021")),
    "raises": dict(fills=("BCSOR:017",), causes=("BCSOR:024", "BCSOR:025", "BCSOR:046")),
    "turns on": dict(causes=("BCSOR:024", "BCSOR:025", "BCSOR:046")),
    "turns off": dict(opposes=("BCSOR:111", "BCSOR:126", "BCSOR:021")),
    "opens": dict(leads=("BCSOR:105", "BCSOR:044", "-BCSOR:045"), gates=("BCSOR:115", "-BCSOR:041")),
    "shuts": dict(opposes=("BCSOR:111", "BCSOR:126")),
    "needs": dict(needs=("BCSOR:041", "BCSOR:018", "-BCSOR:115")),
    "undoes": dict(undoes=("BCSOR:126", "BCSOR:021", "-BCSOR:126", "-BCSOR:021")),
}
ACTS = {"Occurrent", "Event", "Planned process", "Process aggregate", "Regulatory process", "Control process", "Adaptive process", "Information flow",
        "Entity or process", "Process or relational structure"}
STATES = {"Quality", "Quality or information-bearing entity", "Quality or disposition", "System quality", "Disposition", "Entity aggregate", "Dependent continuant",
          "Dependent continuant or process", "Specifically dependent continuant", "System state specification"}


@dataclass(frozen=True)
class Rates:
    """What the odds rest on. Counted, see practice/calibrate_binding.py; not chosen by hand."""
    stated: dict = field(default_factory=dict)       # (sort, group) -> how often BCSO states it between the right classes
    kinds: dict = field(default_factory=dict)        # (what the part is, what the class is) -> how often
    none: float = 0.5                                # how often a part fits no class

    def __hash__(self):
        return id(self)


@dataclass(frozen=True)
class Tie:
    """Something one part does to another, with where it was seen: in the description, or in what happened."""
    source: str
    sort: str
    target: str
    seen: str = "described"


# ---- what is seen

def _guard(node, stores):
    """Whether a condition only keeps an amount within its range. Every bounded amount has those, so they say nothing."""
    if not (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.left, ast.Subscript) and isinstance(node.comparators[0], ast.Constant)):
        return False
    s, n, o = stores[reference(node.left)[0]], node.comparators[0].value, node.ops[0]
    if s.sort != NUMBER:
        return False
    return isinstance(o, ast.Gt) and n == 0 or isinstance(o, ast.GtE) and n == 1 or isinstance(o, ast.Lt) and n == top(s.value) or isinstance(o, ast.LtE) and n == top(s.value) - 1


def _toggle(node, target, value):
    """Whether a condition only says that a switch is not yet the way the move puts it."""
    entry, on = (node.operand, False) if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not) else (node, True)
    return isinstance(entry, ast.Subscript) and ast.unparse(entry) == ast.unparse(tree(target)) and value == str(not on)


def ties(system, events=()):
    """What the description shows between its parts, corrected by what was seen to happen."""
    out, stores = [], {s.name: s for s in system.stores}
    moves = [m for m in system.moves if not m.ticks]
    sets = {m.name: [(reference(tree(a))[0], tree(b), b) for a, b in m.sets] for m in moves}
    needs = {m.name: [f for f in m.needs if not _guard(tree(f), stores) and not any(_toggle(tree(f), a, b) for a, b in m.sets)] for m in moves}
    for m, changes in sets.items():
        for s, node, text in changes:
            if stores[s].sort == NUMBER and isinstance(node, ast.BinOp):
                out.append(Tie(m, "lowers" if isinstance(node.op, ast.Sub) else "raises", s))
            elif stores[s].sort == NUMBER and text == "0":
                out.append(Tie(m, "lowers", s))
            elif stores[s].value == BOOL and text in ("True", "False"):
                out.append(Tie(m, "turns on" if text == "True" else "turns off", s))
        for f in needs[m]:
            out += [Tie(m, "needs", s) for s, _ in references(tree(f))]
        for n, wants in needs.items():
            for w in map(_wants, map(tree, wants)) if n != m else ():
                for s, _, text in changes:
                    if w and w[0] == s:
                        out.append(Tie(m, "opens" if w[1](text) else "shuts", n))
        for n, others in sets.items():
            if n < m and any(s == t and _against(a, b) for s, a, _ in changes for t, b, _ in others):
                out.append(Tie(m, "undoes", n))
    return _as_seen(list(dict.fromkeys(out)), events)


def _as_seen(described, events):
    """A change the description claims and that mostly did not come is dropped. One it does not mention and that always came is added."""
    went = defaultdict(lambda: [0, 0, 0])                         # (move, record) -> times it fell, stayed, rose
    for x in events:
        for k, v in x["after"].items():
            b = x["before"].get(k)
            if type(v) in (int, bool) and type(b) in (int, bool):
                went[x["move"], k.split("[")[0] if isinstance(k, str) else k[0]][(v > b) - (v < b) + 1] += 1
    out = []
    for t in described:
        fell, stayed, rose = went.get((t.source, t.target), (0, 0, 0))
        did = rose if t.sort in ("raises", "turns on") else fell
        if t.sort in ("lowers", "raises", "turns on", "turns off") and 2 * did < fell + stayed + rose:
            continue
        out.append(t)
    known = {(t.source, t.target) for t in described if t.sort in ("lowers", "raises", "turns on", "turns off")}
    names = {t.source for t in described} | {x["move"] for x in events}
    for (m, s), (fell, stayed, rose) in sorted(went.items()):
        if m in names and (m, s) not in known and not stayed and (fell == 0) != (rose == 0):
            out.append(Tie(m, "raises" if rose else "lowers", s, "seen"))
    return out


def parts(system):
    """Each part and what it is."""
    return {**{m.name: ACT for m in system.moves if not m.ticks}, **{s.name: STATE for s in system.stores}}


# ---- what BCSO says

class Reading:
    """BCSO as arrays: for every sort of evidence, how much it speaks for each pair of classes. The last place is "none"."""

    def __init__(self, graph, rates):
        self.graph, self.rates, self.ids = graph, rates, sorted(graph.labels)
        self.at, n = {c: i for i, c in enumerate(self.ids)}, len(self.ids)
        self.kind = _kinds(graph, self.ids)
        self.stated, by = {}, defaultdict(list)
        for k in graph.links:
            if k.relation != "is_a" and k.source in self.at and k.target in self.at:
                by[k.relation].append((self.at[k.source], self.at[k.target]))
        for sort, groups in READS.items():
            for group, relations in groups.items():
                on = np.zeros((n, n), bool)
                for r in relations:
                    for a, b in by.get(r.lstrip("-"), ()):
                        on[(b, a) if r[0] == "-" else (a, b)] = True
                self.stated[sort, group] = on
        self.speaks, self._chains = {}, {}
        for sort in READS:
            source, target = (ACT, ACT) if sort in ("opens", "shuts", "undoes") else (ACT, STATE)
            self.speaks[sort] = self._speaks(sort, self.prior(source)[:-1], self.prior(target)[:-1])

    def prior(self, what):
        """How likely each class is for a part before anything is seen of it, "none" included."""
        share = np.array([self.rates.kinds.get((what, k), 1 / 3) for k in (ACT, STATE, "")])
        many = np.array([max(1, (self.kind == i).sum()) for i in range(3)])
        return np.append((share / many)[self.kind] * (1 - self.rates.none), self.rates.none)

    def _speaks(self, sort, source, target):
        """How much more often such evidence is met between these classes than between any. Its average over all pairs is 1."""
        n = len(self.ids)
        out = np.ones((n + 1, n + 1))
        both = np.outer(source / source.sum(), target / target.sum())
        for group in READS[sort]:
            on, h = self.stated[sort, group], self.rates.stated.get((sort, group), 0.0)
            usual = float(both[on].sum())
            if 0 < usual < 1 and h > usual:                      # never stated, or no more often than for any two classes: no evidence
                out[:n, :n] *= np.where(on, h / usual, (1 - h) / (1 - usual))
        return out

    def chain(self, one, other):
        """How much BCSO speaks for two parts doing `one` and `other` to the same unseen record, for every pair of classes they may be."""
        if (one, other) not in self._chains:
            self._chains[one, other] = (self.speaks[one] * self.prior(STATE)) @ self.speaks[other].T
        return self._chains[one, other]


def _kinds(graph, ids):
    above = {k.source: k.target for k in graph.links if k.relation == "is_a"}
    out = []
    for c in ids:
        for _ in range(20):
            if c not in above:
                break
            c = above[c]
        root = c.partition(":")[2]
        out.append(0 if root in ACTS else 1 if root in STATES else 2)
    return np.array(out)


_READ = WeakKeyDictionary()


def reading(graph=None, rates=None):
    graph, rates = graph or load(), rates or RATES
    held = _READ.setdefault(graph, {})
    if rates not in held:
        held[rates] = Reading(graph, rates)
    return held[rates]


# ---- all parts together

class Binding:
    """What each part may be. `odds[part]` runs over the classes in `reading.ids` and then "none"; it adds up to 1."""

    def __init__(self, what, found, read, news=None):
        self.what, self.ties, self.reading, self.news = dict(what), list(found), read, dict(news or {})
        for t in self.ties:
            for p in (t.source, t.target):
                self.what.setdefault(p, STATE)                  # only a record can be spoken of without being described
        self.odds, self.settled = self._weigh()

    def _weigh(self, rounds=60):
        read, pairs = self.reading, {}
        for t in self.ties:
            if t.source != t.target:
                a, b = sorted((t.source, t.target))
                w = read.speaks[t.sort] if t.source == a else read.speaks[t.sort].T
                pairs[a, b] = pairs[a, b] * w if (a, b) in pairs else w
        own = {p: read.prior(k) * self.news.get(p, 1.0) for p, k in self.what.items()}
        own = {p: v / v.sum() for p, v in own.items()}
        told = {(x, y): np.ones(len(read.ids) + 1) for a, b in pairs for x, y in ((a, b), (b, a))}
        near = defaultdict(list)
        for x, y in told:
            near[y].append(x)
        settled = False
        for _ in range(rounds):                                 # each part tells its neighbours what it makes of the rest, until nothing changes
            new = {}
            for x, y in told:
                mine = own[x].copy()
                for z in near[x]:
                    if z != y:
                        mine *= told[z, x]
                w = pairs[x, y].T if (x, y) in pairs else pairs[y, x]
                out = w @ (mine / mine.sum())
                new[x, y] = 0.5 * told[x, y] + 0.5 * out / out.mean()
            moved = max((float(np.abs(new[k] - told[k]).max() / told[k].max()) for k in told), default=0.0)
            told = new
            if moved < 1e-6:
                settled = True
                break
        odds = {}
        for p in own:
            v = own[p].copy()
            for z in near[p]:
                v *= told[z, p]
            odds[p] = v / v.sum()
        return odds, settled or not told

    def none(self, part):
        return float(self.odds[part][-1])

    def candidates(self, part, most=5, least=0.001):
        """The likeliest classes of a part, best first, each with its odds."""
        v, read = self.odds[part], self.reading
        order = sorted(range(len(read.ids)), key=lambda i: (-v[i], read.ids[i]))[:most]
        return [dict(id=read.ids[i], label=read.graph.labels[read.ids[i]], odds=round(float(v[i]), 4)) for i in order if v[i] >= least]

    def said(self, most=5):
        """Plain data, for the record and for other parts of EIC. What is left after the listed classes and "none" is spread over the rest."""
        out = {}
        for p in self.odds:
            c = self.candidates(p, most)
            out[p] = dict(candidates=c, none=round(self.none(p), 4), others=round(max(0.0, 1 - self.none(p) - sum(x["odds"] for x in c)), 4))
        return dict(parts=out, evidence=[dict(source=t.source, sort=t.sort, target=t.target, seen=t.seen) for t in self.ties], settled=self.settled)

    def with_ties(self, more):
        return Binding(self.what, [*self.ties, *(t for t in more if t not in self.ties)], self.reading, self.news)

    def with_news(self, news):
        """Weighed again, with how well each class of a part forecast what has happened since."""
        return Binding(self.what, self.ties, self.reading, {p: self.news.get(p, 1.0) * news.get(p, 1.0) for p in {*self.news, *news}})


def bind(system, events=(), graph=None, rates=None):
    """The classes the parts of this system may belong to, from its description and what was seen of it."""
    return Binding(parts(system), ties(system, events), reading(graph, rates))


RATES = Rates({("lowers", "uses"): 0.44447, ("lowers", "opposes"): 0.11121, ("raises", "fills"): 0.4, ("raises", "causes"): 0.1002, ("turns on", "causes"): 0.00034,
               ("turns off", "opposes"): 0.00018, ("opens", "leads"): 0.00023, ("opens", "gates"): 6e-05, ("shuts", "opposes"): 0.00012, ("needs", "needs"): 0.00035,
               ("undoes", "undoes"): 4e-05},
              {(ACT, ACT): 0.7828, (ACT, STATE): 0.0859, (ACT, ""): 0.1313, (STATE, ACT): 0.141, (STATE, STATE): 0.641, (STATE, ""): 0.2179}, 0.5402)
