"""EIC's own abilities as a case of their own, worked on by the same loop as anything else.

The current state is what it can do. The underlying problem is a method that has not been shown to help anywhere but
where it came from. The desired state is a method that works elsewhere, saves effort against going without it, and can
be taken back.
"""
from dataclasses import replace
import hashlib
import json
import math
import random

from .contest import SURE, by_chance
from .growth import Design, Growth, sort_of
from .loop import Control
from .rules import TRUE, judge, open_parts
from .search import learned, search
from .shared import fits, says
from .systems import BOOL, NUMBER, Limit, Move, Purpose, Store, System, dump, load
from .work import Ability, Work
import re

LEAST_PAIRS, MOST_PAIRS = 5, 12      # five that all say the same are the fewest that chance does not explain
TIMES = 12          # going without gets this many times the effort the method needed, before it counts as not found


def key(form):
    return hashlib.sha256(json.dumps(form, sort_keys=True).encode()).hexdigest()[:10]


class Library:
    """The kept methods, offered to a search wherever their roles can be played."""

    def __init__(self, own, trying=None, methods=None, lore=None, run=None):
        self.own, self.trying, self.held, self._lore, self.run = own, trying, methods, lore, run

    def copy(self):
        return Library(None, methods=self.methods(), lore=self.lore())

    def links(self):
        """The links between BCSO classes that the owner has approved for this project."""
        return list(dict.fromkeys(tuple(c.name[5:].split("|")) for c in self.own.claims() if c.name.startswith("link:")
                and self.own.status(c.name) == TRUE)) if self.own else []

    def suggest(self, links, where):
        """Put links a finished design showed in front of the owner. A suggestion is never believed by itself."""
        for link in links:
            name = "link:" + "|".join(link)
            seen = next((c.value for c in self.own.claims(name) if c.source == "EIC"), [])
            self.own.learn(name, sorted({*seen, where}), "proposed", "EIC")

    def habits(self):
        """What earlier work showed about which sorts of change end up in an answer."""
        return self.lore().get("habits") or {}

    def lore(self):
        """All that was learned about searching, as plain data."""
        if self.own is None:
            return self._lore or {}
        way, frame = self.own.value("way:which idea comes next"), self.own.value("way:how a problem is taken up")
        return {**({"frame": frame["rule"]} if frame else {}), **(self.own.value("search lore") or {}), "habits": self.own.value("search habits") or {}, **({"rule": way["rule"]} if way else {})}

    def practise(self, found, edits):
        """Add one piece of work, finished or not, to what is known about searching."""
        if self.own is None:
            return
        if self.run:                                 # in a run nothing is learned from a search before its result is checked
            self.run.practice.append((found, tuple(edits)))
            return
        now = {k: list(v) for k, v in self.habits().items()}
        for sort, n in found.tried.items():
            now.setdefault(sort, [0, 0])[1] += n
        for sort in {sort_of(e) for e in edits}:
            now.setdefault(sort, [0, 0])[0] += 1
        self.own.learn("search lore", learned({k: v for k, v in self.lore().items() if k not in ("habits", "rule", "frame")}, found, edits), "measured", "past work")
        self.own.learn("search habits", now, "measured", "past work")

    def methods(self):
        if self.held is not None:
            return self.held
        trial = {"trial": self.trying} if self.trying else {}         # everything it has, and the one on trial
        return trial | {c.name[5:]: self.own.value("method:" + c.name[5:]) for c in self.own.claims()
                if c.name.startswith("kept:") and self.own.status(c.name) == TRUE}

    def fits(self, design, problem):
        """Wherever a method's roles can be played, at any point in the work. Whether it helps here is then tried, not assumed."""
        later = bool(design.edits) or problem.kind != "limit"
        for id, form in self.methods().items():
            if f"kept method {id}" in design.origin:
                continue
            for edits in fits(form, design.system):
                yield f"kept method {id}", edits, 1.0 + later


def reflect(own, form, system, control, start=()):
    """Work on EIC's own abilities after a piece of work produced a method. Returns how it went."""
    id = key(form)
    problem = "problem:" + hashlib.sha256(json.dumps(dump(system), sort_keys=True).encode()).hexdigest()[:10]
    own.learn(problem, dump(system), "measured", "past work")
    if own.status("kept:" + id) == TRUE:
        own.learn("method:" + id, form, "simulated", "EIC")
        return None
    same = known(Library(own), form, system)
    if same:                    # an existing method does this already: what is new is one more place where it worked
        places = own.value("used:" + same, [])
        own.learn("used:" + same, sorted({*places, problem}), "measured", "past work")
        return None
    own.learn("made:" + id, dict(form=form, where=problem, built_on=list(start)), "measured", "past work")
    return Work(_abilities(id), ["kept:" + id]).go(own, control)


def known(library, form, system):
    """The kept method that makes the same changes to this system, whatever order its roles are written in."""
    mine = {frozenset(map(str, plain(e))) for e in fits(form, system)}
    for id, old in library.methods().items():
        if any(frozenset(map(str, plain(e))) in mine for e in fits(old, system)):
            return id
    return None


def plain(edits):
    """Changes with the names of a new move's own members taken in order, so two spellings of one move compare equal."""
    out = []
    for e in edits:
        text, own_names = str(e), []
        for x in edits:
            if x.do == "move" and x.item.name in text:
                own_names = sorted(p for p, _ in x.item.params)
        for i, p in enumerate(own_names):
            text = re.sub(rf"\b{p}\b", f"p{i}", text)
        out.append(text)
    return out


def _abilities(id):
    n = {k: f"{k}:{id}" for k in ("made", "method", "trial", "undo", "kept")}
    return [
        Ability("separate the method from the answer", "EV1-2", (n["method"],), {n["made"]: TRUE}, lambda c, k: _separate(c, n)),
        Ability("try it on another problem, with it and without it", "EV4-5", (n["trial"],), {n["method"]: TRUE},
                lambda c, k: _elsewhere(c, k, n), 5),
        Ability("take it out and see that nothing else fails", "EV8", (n["undo"],), {n["method"]: TRUE}, lambda c, k: _undo(c, n)),
        Ability("keep it, with its conditions", "EV7-9", (n["kept"],), {n["trial"]: TRUE, n["undo"]: TRUE}, lambda c, k: _keep(c, n)),
    ]


def _separate(own, n):
    own.learn(n["method"], own.value(n["made"])["form"], "simulated", "EIC", [n["made"]])


def _elsewhere(own, control, n):
    form, home = own.value(n["method"]), own.value(n["made"])["where"]
    past = [(c.name, load(c.value), False) for c in own.claims() if c.name.startswith("problem:") and c.name != home]
    mine = [("made by EIC from the first problem", relative(load(own.value(home))), True)]
    out = []
    for name, system, own_made in past[-2:] + mine:
        if Growth().problem(Design(system), Growth().picture(Design(system), control)) is None:
            continue                                                       # nothing is wrong there to solve
        out.append(dict(on=name, made_by_eic=own_made, **_compared(own, form, system, control.part(0.5), control)))
    worked = [x for x in out if x["used"]]           # where its roles cannot be played it was not of use, and that is noted
    good = helped(worked)
    own.learn(n["trial"], dict(good=good, runs=out) if good else False, "simulated", "EIC", [n["method"]])
    if not good:
        own.learn(n["trial"].replace("trial", "held"), out, "simulated", "EIC", [n["method"]])


def _compared(own, form, system, part, control):
    """The same problem with the method and without it, again and again from different draws of chance, until it is clear
    which takes less or the means are used. One such pair says little: how long a search takes depends on luck as well."""
    ours, without = Library(own, form), Library(own) if Library(own).methods() else None
    pairs = []
    for seed in range(MOST_PAIRS):
        use, spent = pursue_on(system, ours, part.part(0.5), seed)
        for c in (part, control):
            c.spend(spent)
        if "kept method trial" not in use.steps and not pairs:
            return dict(met=use.met, used=False, effort=spent)
        bare, alone = pursue_on(system, without, Control(max(300, TIMES * spent), 25.0, stopped=control.stopped), seed)
        for c in (part, control):
            c.spend(alone)
        pairs.append((use.met, spent, bare.met, alone))
        found = judged(pairs)
        if found["better"] or found["worse"] or part.refuses():
            break
    return dict(used=True, pairs=[list(p) for p in pairs], **found)


def judged(pairs):
    """What pairs of (reached with it, effort with it, reached without it, effort without it) say about a method."""
    ahead, middle = [_saved(*p) for p in pairs], lambda n: sorted(p[n] for p in pairs)[len(pairs) // 2]
    sure = lambda xs: len(pairs) >= LEAST_PAIRS and by_chance(xs, random.Random(0)) <= SURE
    return dict(met=sum(p[0] for p in pairs) * 2 > len(pairs), effort=middle(1), without=middle(3), without_met=sum(p[2] for p in pairs) * 2 > len(pairs),
                better=sure(ahead), worse=sure([-x for x in ahead]))


def _saved(met, effort, without_met, without):
    """What the method saved in one pair, as a ratio. One that found nothing took all it was given and more."""
    if not met and not without_met:
        return 0.0
    return math.log(max(1, without) * (1 if without_met else 2)) - math.log(max(1, effort) * (1 if met else 2 * TIMES))


def helped(runs):
    """Whether a method earned its place: it reached the answer with less, more surely than chance explains, on one problem at
    least, and took more on none. That going without it failed as well earns nothing."""
    return any(x["met"] and x["better"] for x in runs) and not any(x["worse"] for x in runs)


def pursue_on(system, library, control, seed=None):
    """seed: alone and from this draw of chance, so that the same call gives the same course."""
    return search(system, library, control, workers=None if seed is None else 1, seed=seed).course, control.spent


def _undo(own, n):
    """Answers already given carry their own changes, so taking a method out must leave the other methods as they were."""
    before = Library(own).methods()
    claim = own.claims(n["kept"])
    own.learn(n["undo"], not claim and n["kept"][5:] not in before and
              all(own.status("method:" + m) == TRUE for m in before), "simulated", "EIC", [n["method"]])


def _keep(own, n):
    form, trial = own.value(n["method"]), own.value(n["trial"])
    outside = [r for r in trial["runs"] if r["used"] and not r["made_by_eic"]]
    facts = dict(mapping_kind=True, validation_vector=True, within_boundary=True, maturity_sufficient=bool(outside) or None,
                 counterexamples_addressed=all(r["used"] for r in trial["runs"]) or None, consequence_permitted=True,
                 evidence_exists=True, fresh=True, evidence_scope=True, provenance=True, integrity=True,
                 dependence_policy=bool(outside) or None, uncertainty_policy=True, governance=None)
    own.learn(n["kept"], dict(says=says(form), needs=dict(kinds=form["kinds"], records=form["stores"]),
                              scope="this project", built_on=own.value(n["made"])["built_on"], saved=trial["runs"], sharing=judge("P012", facts),
                              before_sharing=open_parts("P012", facts)), "simulated", "EIC", [n["method"], n["trial"], n["undo"]])


# ---- a related problem of EIC's own

def turned(s):
    """The start of a record whose index has been turned round."""
    return f"at:{len(s.index) - 1 - int(s.start[3:])}" if str(s.start).startswith("at:") else s.start


def relative(system):
    """The same sort of trouble in a different body: other names, records listed the other way round, and every record
    that could only be filled can now also be emptied by whoever holds it."""
    kinds = {k: f"sort{i}" for i, (k, _) in enumerate(system.sizes)}
    names = {s.name: f"record{i}" for i, s in enumerate(system.stores)}

    def turn(text):
        for old, new in names.items():
            text = re.sub(rf"\b{re.escape(old)}\[([^\]]*)\]",
                          lambda m: f"{new}[{','.join(reversed([p.strip() for p in m[1].split(',')]))}]", text)
        return text

    def pairs(params):
        return tuple((p, kinds[k]) for p, k in params)

    stores = tuple(Store(names[s.name], tuple(kinds[k] for k in reversed(s.index)), kinds.get(s.value, s.value),
                         len(s.index) - 1 - s.held if isinstance(s.held, int) else s.held, turned(s), s.runs) for s in system.stores)
    moves = tuple(replace(m, name=f"act{i}", params=pairs(m.params), needs=tuple(map(turn, m.needs)),
                          sets=tuple((turn(a), turn(b)) for a, b in m.sets)) for i, m in enumerate(system.moves))
    back = []
    for s in stores:
        if isinstance(s.held, int) and s.sort != NUMBER and not any(e == "None" or e == "False" for m in moves for a, e in m.sets if a.startswith(s.name)):
            params = tuple((f"p{i}", k) for i, k in enumerate(s.index))
            entry = f"{s.name}[{','.join(p for p, _ in params)}]"
            filled = entry if s.value == BOOL else f"{entry} != None"
            back.append(Move(f"undo_{s.name}", params, (params[s.held][0],), (filled,),
                             ((entry, "False" if s.value == BOOL else "None"),)))
    return System("a relative of " + system.name, tuple((kinds[k], n) for k, n in system.sizes), stores, moves + tuple(back),
                  tuple(Limit(x.name, pairs(x.params), turn(x.holds)) for x in system.limits),
                  tuple(Purpose(p.name, pairs(p.each), pairs(p.some), turn(p.reach), p.alone, p.always) for p in system.purposes),
                  exact=tuple(kinds[k] for k in system.exact), keep=tuple(f"act{i}" for i, m in enumerate(system.moves) if m.name in system.keep))
