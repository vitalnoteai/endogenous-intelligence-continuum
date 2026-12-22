"""Work on a live system: look, find what is missing, take the next step of the best route, look again.

The same loop as everywhere else. The current state is every situation that fits what was seen, because some of it is
out of sight. The desired state is the aim with no limit broken. A route is worked out again after every step, only
its first step is taken, and that step goes out through `effects`: with permission, once, and read back. When a move
keeps doing something other than what the description says, the description is wrong and is corrected from what was seen.
"""
import ast
from collections import Counter
from dataclasses import dataclass, replace
from heapq import heappop, heappush
from itertools import count, product
import json

from .discovered import origin
from .laws import SIGHT, VALUE, WAITED, WHETHER, Foresight, Frame, Memory, learn, placed, role_of, together, unfolded
from .rivals import Rivals
from .effects import DONE, READY, REFUSED, UNCLEAR, Wish
from .effects import WAITING as ASKED
from .explore import Engine, TooLarge
from .loop import Step, pursue
from .systems import BOOL, NOBODY, NUMBER, Move, Unfit, dump, reference, top, tree

WIDEST = 3000         # situations kept in mind at once, and sets of them looked at for one route
ROUNDS = 5            # times one step is taken from the same place before that is called going in circles
FIRST = 4000          # effort for the first attempt at a rule
MORE = 5              # an attempt to make a rule that led to nothing is repeated once there is a fifth more to go on
PATIENT = 12          # steps one way of finding out is given before another is taken up
NEAR = 2000            # situations looked through for one where a move in question was not tried
IN_SIGHT = "the move in question in every situation in sight"
ORDERS = "steps in orders not tried yet"
BUILT_UP = "one step again and again, then the one in question"
WAYS = (IN_SIGHT, ORDERS, BUILT_UP)
FAR = 5               # how many steps back a trial looks when it asks whether something like it was done before
UNLIKELY = 0.2        # a move that works less often than this is no longer counted on
WAIT = "wait"
WAITING = Move(WAITED, (), ())        # doing nothing for once, as a step like any other
ACTION = "move"       # the name of the port that carries out moves; the target of the effect is the move's name


def shown(entry):
    """An entry as text, for what is written down."""
    return f"{entry[0]}[{','.join(map(str, entry[1]))}]"


@dataclass(frozen=True)
class Trouble:
    kind: str                     # "unclear", "broken", "short" or "watch"
    says: str

    def __str__(self):
        return self.says


class Model:
    """What EIC takes the live system to be, and what it has seen each move do."""

    def __init__(self, system, seen=(), told=None):
        self.system, self.engine, self.seen = system, Engine(system), list(seen)
        self.told = told or self.engine                   # the owner's description, which a correction never replaces
        self.keys = list(self.engine.slot)
        self.after = {}                                   # where each step leads from each situation looked at
        self.waits = False                                # whether doing nothing is looked at as a step of its own
        self.closed, self.foresight = {}, None            # what EIC learned to foresee beyond the description

    def foresee(self, laws):
        """Use these rules from now on. The hidden values they keep are worked out from everything done so far."""
        self.foresight = Foresight(Memory(self.engine), laws) if laws else None
        self.closed, self.after = {}, {}

    def call(self, i):
        return (WAITING, {}) if i == WAIT else self.engine.calls[i]

    def placed(self, belief):
        """The same situations with the values nobody can see filled in."""
        width = len(self.keys)
        tail = self.foresight.tail(self.seen) if self.foresight else ()
        return frozenset(s[:width] + tail for s in belief)

    def closure(self, s):
        """Everything that may have come of this situation without anyone making a move."""
        if s not in self.closed:
            found, open_ = {s}, [s]
            while open_:
                for i, t in self.engine.after(open_.pop()):
                    if not self.engine.calls[i][0].by and t not in found:
                        found.add(t)
                        open_.append(t)
                if len(found) > WIDEST:
                    raise TooLarge(self.system.name)
            self.closed[s] = frozenset(found)
        return self.closed[s]

    def spread(self, belief):
        out = frozenset().union(*map(self.closure, belief)) if belief else frozenset()
        if len(out) > WIDEST:
            raise TooLarge(self.system.name)
        return out

    def fitting(self, belief, view):
        at = [(self.engine.slot[k], v) for k, v in view.items()]
        return frozenset(s for s in belief if all(s[i] == v for i, v in at))

    def anywhere(self, view):
        """Every situation that fits what is seen, when nothing is known of how it came about."""
        options = []
        for name, where in self.keys:
            s = self.system.store(name)
            options.append([view[name, where]] if (name, where) in view else [False, True] if s.value == BOOL else
                           range(top(s.value) + 1) if s.sort == NUMBER else [None, *range(dict(self.system.sizes)[s.value])])
        size = 1
        for o in options:
            size *= len(o)
        if size > WIDEST:
            raise TooLarge(self.system.name)
        return frozenset(product(*options))

    def known(self, view):
        """Where the live system can be, given how it started and what is seen now."""
        for stops in (True, False):                   # with every limit kept on the way there; if that fits nothing, without
            fits = self.fitting(self._reached(stops), view)
            if fits:
                return fits
        return self.anywhere(view)

    def _reached(self, stops):
        e = self.engine
        found, open_ = {e.start}, [e.start]
        while open_:
            s = open_.pop()
            for _, t in e.after(s) if not (stops and self.broken(s)) else ():
                if t not in found and not (stops and self.broken(t)):
                    found.add(t)
                    open_.append(t)
            if len(found) > WIDEST * 4:
                raise TooLarge(self.system.name)
        return found

    # ---- how far a move can be counted on

    def chance(self, move, a):
        mine = [ok for m, b, ok in self.record() if m == move]
        this = [ok for m, b, ok in self.record() if m == move and b == a]
        usual = (sum(mine) + 1) / (len(mine) + 2)
        return (sum(this) + 2 * usual) / (len(this) + 2)

    def record(self):
        for x in self.seen:
            yield x["move"], x["with"], x["as_said"]

    def broken(self, s):
        return self.engine.broken(s) >= 0

    def risky(self, s):
        """Whether a limit is broken here, or can come to be without anyone making a move."""
        return any(map(self.broken, self.closure(s)))

    def harms(self, s, t):
        """Whether going from one situation to another breaks a limit, or makes that possible where it was not."""
        return self.broken(t) and not self.broken(s) or self.risky(t) and not self.risky(s)

    def step(self, belief, i, careful=True):
        """The situations after call `i`, if it can be made in all of them and does harm in none; else None."""
        out = set()
        for s in belief:
            t = self.next(s).get(i)
            if t is None or careful and self.harms(s, t):
                return None
            out.add(t)
        return self.spread(out)

    def next(self, s):
        """Every step that can be made here, and where it leads."""
        if s not in self.after:
            if len(self.after) > WIDEST * 4:
                self.after.clear()
            self.after[s] = self._next(s)
        return self.after[s]

    def _next(self, s):
        there = dict(self.engine.after(s))
        if self.waits:
            there[WAIT] = self.foresight.after(WAITING, {}, s, s, len(self.keys)) if self.foresight else s
        if self.foresight:
            there = {i: self.foresight.after(*self.engine.calls[i], s, t, len(self.keys)) if i != WAIT and self.engine.calls[i][0].by else t
                     for i, t in there.items()}
        return there

    def route(self, belief, good, allowed):
        """The surest way from here to where `good` holds, as the first call to make; or None.

        First a way that works whatever is out of sight. If there is none, a way that works in the largest share of the
        situations that fit, as long as its first step can do no harm in any of them.
        """
        calls = {i: 1 / p for i, (m, a) in enumerate(self.engine.calls)
                 if m.by and (p := self.chance(m.name, a)) >= UNLIKELY and allowed(m)}
        if self.foresight and self.foresight.timed:       # what doing nothing brings about can be counted on too
            calls[WAIT] = 1
        i = self._sure(belief, good, calls)
        return i if i is not None else self._likely(belief, good, calls)

    def _sure(self, belief, good, calls):
        order, tie, seen = [(0.0, 0, belief, None)], count(1), set()
        while order and len(seen) < WIDEST:
            cost, _, b, first = heappop(order)
            if b in seen:
                continue
            seen.add(b)
            if first is not None and all(map(good, b)):
                return first
            for i in self.next(next(iter(b))).keys() & calls.keys():
                there = self.step(b, i)
                if there and there not in seen:
                    heappush(order, (cost + calls[i], next(tie), there, i if first is None else first))
        return None

    def _likely(self, belief, good, calls):
        votes = {}
        for s in sorted(belief, key=repr)[:200]:
            i = self._single(s, good, calls)
            if i is not None:
                votes[i] = votes.get(i, 0) + 1
        for i in sorted(votes, key=lambda i: (-votes[i], str(i))):
            if i == WAIT or self.step(belief, i):
                return i
        return None

    def _single(self, s, good, calls):
        """As if everything were in sight and what is sure to come could be waited for."""
        order, tie, seen = [(0.0, 0, s, None)], count(1), set()
        while order and len(seen) < WIDEST:
            cost, _, s, first = heappop(order)
            if s in seen:
                continue
            seen.add(s)
            if first is not None and good(s):
                return first
            for i, t in self.next(s).items():
                m, _ = self.call(i)
                if t in seen or self.harms(s, t):
                    continue
                if i in calls:
                    heappush(order, (cost + calls[i], next(tie), t, i if first is None else first))
                elif m.sure:
                    heappush(order, (cost + 1, next(tie), t, WAIT if first is None else first))
        return None

    # ---- when the description is wrong

    def corrected(self, name):
        """The move as it was seen to work, if one simple reading fits everything seen of it; or None."""
        runs = [x for x in self.seen if x["move"] == name and x["clean"]]
        if sum(not x["as_said"] for x in runs) < 2:
            return None
        m = self.told.system.move(name)
        entries = {}
        for s in self.system.stores:                                  # entries that can be named from the move itself
            for where in product(*([p for p, k in m.params if k == kind] for kind in s.index)):
                entries[f"{s.name}[{','.join(where)}]"] = (s, where)
        sets, old = {}, dict(m.sets)
        told = {self._entry(t): t for t in old}
        for text, (s, where) in entries.items():
            at = [(x["with"], (s.name, tuple(x["with"][w] for w in where)), x) for x in runs]
            at = [(a, k, x) for a, k, x in at if k in x["before"] and k in x["after"]]
            if not at:                                                # never seen, so nothing speaks against the description
                if self._entry(text) in told:
                    sets[text] = old[told[self._entry(text)]]
                continue
            said = old.get(told.get(self._entry(text)))
            for f in self._readings(m, s, text, said):
                if all(self._gives(f, text, a, x["before"]) == x["after"][k] for a, k, x in at):
                    if f != text:
                        sets[text] = f
                    break
            else:
                return None
        if not self._explains(m, sets, runs):
            return None
        return replace(m, sets=tuple(sets.items()))

    @staticmethod
    def _entry(text):
        return reference(tree(text))

    @staticmethod
    def _readings(m, s, text, said):
        """Simplest first: what the description said, no change, then other simple effects."""
        yield from [said] if said else []
        yield text
        if s.value == BOOL:
            yield from ("True", "False")
        elif s.sort == NUMBER:
            for n in range(1, top(s.value) + 1):
                yield from (f"{text} + {n}", f"{text} - {n}")
            yield from map(str, range(top(s.value) + 1))
        else:
            yield from [p for p, k in m.params if k == s.value] + ["None"]

    @staticmethod
    def _gives(f, text, a, before):
        from .explore import loose
        try:
            return loose(f)(before, a)
        except KeyError:
            return NOTHING

    def _explains(self, m, sets, runs):
        """Nothing else may have changed that the corrected move does not account for."""
        for x in runs:
            own = {(n, tuple(x["with"][w] for w in where)) for n, where in map(self._entry, sets)}
            if any(x["before"].get(k, v) != v and k not in own for k, v in x["after"].items()):
                return False
        return True


def replace_law(law, text, memory, seen):
    """The same law with another rule. One that goes by other records in sight is also given those to look at."""
    short, hidden = unfolded(text)
    if law.level != SIGHT and any(isinstance(n, ast.Name) and n.id[0] == "v" for n in ast.walk(ast.parse(short))):
        given = memory.cases(seen, law.move, law.entry, Frame(SIGHT, WHETHER))
        law = replace(law, level=SIGHT, names=tuple(sorted({n for g, _ in given for n in g})))
    return replace(law, text=short, hidden=hidden, source=text)


NOTHING = object()


class Operation:
    """The loop's words for a live system."""
    lasting = True

    def __init__(self, system, live, outside, aims, watch=0, due=0.0, trials=0, known=(), doubt=False, believe=None):
        """live: `state()` -> {(record, members): value} for what can be seen now, and `wait()`.

        aims: (formula, {name: member}, {name: kind}) triples that must hold together.
        trials: how many steps the owner allows only to find something out.
        """
        self.model, self.live, self.outside, self.watch, self.due = Model(system), live, outside, watch, due
        self.model.waits = doubt                       # to find out what is so, doing nothing is worth a try as well
        self.aims, self.belief, self.sent, self.view = aims, None, None, None
        self.looks, self.done, self.found, self.odd = 0, [], [], 0
        self.trials, self.tried, self.doubt = trials, 0, doubt      # doubt: try the description itself, though nothing went wrong
        self.turned, self.way, self.queue, self.round = 0, 0, [], 0      # the way of finding out in use
        self.believe = believe                         # how likely each explanation of a surprise is beforehand, see forecasts.py
        self.known, self.reframed = list(known), []    # ways of keeping something in mind that served before; questions posed anew
        self.waited = False                            # whether the last thing done was to wait
        self.stopped = None                            # a step that was refused although the description allows it
        self.refuted = Counter()                       # how many rules for the same thing later results went against
        self.rivals = {}                               # for each surprise, every simple explanation that still fits
        self.attempts = Counter()                      # each further attempt at the same rule may cost twice as much
        self.again = {}                                # how many steps of a move there must be before it is worth another attempt
        self.gaps, self.laws, self.wrong = {}, [], []  # what cannot be foreseen, the rules made for it, rules refuted
        self.been, self.held = Counter(), 0            # steps taken from the same place; how often the aim was reached

    # ---- current state

    def picture(self, case, control):
        for key in [d["key"] for d in self.outside.duties(case) if d["phase"] == UNCLEAR]:
            self.outside.settle(case, key)
        unclear = [d for d in self.outside.duties(case) if d["phase"] == UNCLEAR]
        view = {k: v for k, v in self.live.state().items() if k in self.model.engine.slot}
        if self.stopped:
            (m, a), self.stopped = self.stopped, None
            self._judge(m, a, self.view)
            self._unforeseen(case, m, a, self.expected[1], self.view)
            self._develop(case, control)
        if self.belief is None:
            self.belief = self.model.placed(self.model.known(view))
        else:
            self._after(case, view, control)
        self.view = view
        return dict(unclear=unclear, belief=self.belief)

    def _after(self, case, view, control):
        sent, self.sent = self.sent, None
        said = self.model.spread(self.belief)
        if sent is not None:
            m, a = self.model.call(sent)
            moved = self.model.step(self.belief, sent, careful=False)
            said = self.model.fitting(moved, view) if moved else frozenset()
            clean = all(self.model.closure(s) == {s} for s in self.belief)     # nothing else could have happened
            self.model.seen.append({"move": m.name, "with": a, "before": self.view, "after": view, "as_said": bool(said), "clean": clean,
                                    "said": self._said(view)})
            case.learn(f"step:{len(self.model.seen)}", {"move": m.name, "with": a, "as_said": bool(said)}, "measured", "live")
            aimed = json.loads(self.outside.row(self.key_sent)["forecast"])["may_be"]
            self.outside.outcome(case, self.key_sent, {shown(k): v for k, v in view.items() if shown(k) in aimed}, "live")       # only what was seen
            self._judge(m, a, view)
            if not said:
                self._correct(case, m.name)
            if not said and self._unforeseen(case, m, a, moved, view) or m.name in {g[0] for g in self.gaps}:
                self._develop(case, control)
        if sent is None and self.waited:                 # nothing was done, and what is seen now is what that led to
            said = self.expected[0]
            fits = self.model.fitting(said, view)
            self.model.seen[-1] |= {"after": view, "said": self._said(view), "as_said": bool(fits)}
            self._judge(WAITING, {}, view)
            if not fits and self._unforeseen(case, WAITING, {}, said, view) or WAITED in {g[0] for g in self.gaps}:
                self._develop(case, control)
        self.waited = False
        said = self.model.placed(said)
        self.belief = self.model.fitting(said, view)
        if not self.belief:
            if sent is None:
                self.odd += 1
                case.learn(f"odd:{self.odd}", "something changed that no described move explains", "measured", "live")
            self.belief = self.model.placed(self.model.fitting(self.model.known(view), view))

    # ---- an ability to foresee that is missing

    @staticmethod
    def _entry(m, target):
        name, where = reference(tree(target))
        return name, where

    def _said(self, view):
        """What the description alone led to expect of each entry, whatever EIC has learned since."""
        slot = self.model.engine.slot
        return {k: sorted({s[slot[k]] for s in self.expected[1]}, key=repr) for k in view}

    def _judge(self, m, a, view):
        """Set each rule for this move against what came of it. One wrong forecast is enough to drop it."""
        x, slot = self.model.seen[-1], self.model.engine.slot
        for law in [w for w in self.laws if w.move == m.name and placed(w.entry, a) in x["before"] and placed(w.entry, a) in view]:
            entry = placed(law.entry, a)
            forecast = {s[slot[entry]] for s in self.expected[0]}
            described = {s[slot[entry]] for s in self.expected[1]}
            if view[entry] not in forecast:
                self.laws.remove(law)
                self.wrong.append(law.source)
                self.refuted[law.move, law.entry] += 1
                self.model.foresee(self.laws)
                continue
            law.foreseen += view[entry] not in described
            if self._new_place():                         # the same thing over again says nothing new
                law.bears_out(self._usual(law, view[entry] in described))

    def _places(self):
        """Where each step so far was made: after which run of steps, in which situation, and which step it was."""
        steps = [(x["move"], tuple(sorted(x["with"].items()))) for x in self.model.seen]
        return [(tuple(steps[max(0, n - FAR):n]), tuple(x["before"].get(k) for k in self.model.keys), steps[n]) for n, x in enumerate(self.model.seen)]

    def _new_place(self):
        *before, last = self._places()
        return last not in before

    def _usual(self, law, as_described):
        """How often this move did, or did not do, what the description says, before now."""
        told = [x["after"][k] in x["said"][k] for x in self.model.seen[:-1] if x["move"] == law.move
                and (k := placed(law.entry, x["with"])) in x["after"] and k in x["said"]]
        return (sum(t == as_described for t in told) + 1) / (len(told) + 2)

    def _take_up(self, law):
        """Use a rule from now on. The more that were refuted before it, the more it has to foresee before it counts."""
        law.tries += self.refuted[law.move, law.entry]
        self.laws.append(law)

    def _unforeseen(self, case, m, a, moved, view):
        """Write down what could not be foreseen, what could be seen at the time, and how an ability for it is to be judged."""
        slot, new = self.model.engine.slot, False
        for at, v in view.items():
            k = role_of(at, m.params, self.model.system.store(at[0]).index, a)
            if v not in {s[slot[at]] for s in moved or self.belief} and (m.name, k) not in self.gaps:
                self.gaps[m.name, k] = dict(
                    foresee=f"what {m.name} does to {k[0]}{list(k[1])}", from_what=[f"{n}{list(w)}" for n, w in self.view] + ["every step so far"],
                    judged_by="results that come after it was made; those seen before only served to find and choose it",
                    because=f"{m.name} was expected to leave it at {sorted({repr(s[slot[at]]) for s in moved or self.belief})} and left it at {v!r}")
                case.learn(f"missing:{m.name}:{k[0]}{list(k[1])}", self.gaps[m.name, k], "measured", "EIC")
                new = True
        if new:
            self.model.waits, self.model.after = True, {}
        return new or not moved

    def _develop(self, case, control):
        """Try to make each missing ability from what has been seen so far, and put it to use when there is one."""
        memory, fresh = Memory(self.model.engine), False
        for move, entry in self.gaps:
            if any(w.move == move and w.entry == entry for w in self.laws):
                continue
            law = self._told_apart(memory, move, entry)
            if law:
                self._take_up(law)
                fresh = True
                case.learn(f"ability:{move}:{entry[0]}{list(entry[1])}", dict(says=law.says(), level=law.level, chosen_with=0,
                           told_apart=True), "proposed", "EIC")
                continue
            if self.rivals[move, entry].open:                  # the next step says more than a search would
                continue
            n = sum(x["move"] == move for x in self.model.seen)
            if n < self.again.get((move, entry), 0):       # little has been added since the last attempt led to nothing
                continue
            law = learn(memory, self.model.seen, move, entry, control, self.wrong, self.known,
                        lambda old, new, why, m=move, k=entry: self._reframed(case, m, k, old, new, why),
                        FIRST << min(self.attempts[move, entry], 8))
            self.attempts[move, entry] += 1
            self.again[move, entry] = 0 if law else n + max(1, n // MORE)
            if law:
                self._take_up(law)
                fresh = True
                case.learn(f"ability:{move}:{entry[0]}{list(entry[1])}", dict(says=law.says(), level=law.level, chosen_with=law.kept_back),
                           "proposed", "EIC")
        if fresh:
            self.model.foresee(self.laws)
            for x in self.model.seen:                     # what these rules account for no longer counts against the move
                if any(w.move == x["move"] for w in self.laws):
                    x["as_said"] = True

    def _told_apart(self, memory, move, entry):
        """The explanation left when every result so far is set against all simple ones; None while a step would still decide."""
        if (move, entry) not in self.rivals:
            self.rivals[move, entry] = Rivals(Memory(self.model.told), move, entry, self.known, self.believe)
        rivals = self.rivals[move, entry]
        if not rivals.fit(self.model.seen, self.wrong):
            return None
        s = self._now()
        if not s or self._apart(frozenset([s])) is not None:
            return None
        law = rivals.law(self.model.seen)
        rivals.open = []                                  # nothing is left to tell apart from here, so the search may go on
        return law

    def _now(self):
        """One situation that fits what was seen last."""
        fits = self.model.fitting(self.model.anywhere(self.model.seen[-1]["after"]), self.model.seen[-1]["after"])
        return min(self.model.placed(fits), key=repr, default=None)

    def _apart(self, belief):
        """The first step towards the question that tells the most explanations apart."""
        start = min(belief, key=repr)
        for rivals in self.rivals.values():
            step = rivals.step(self.model.seen, start, self._able, lambda i: self._harmless(belief, i), self.model.call)
            if step is not None:
                return step
        return None

    def _reframed(self, case, move, entry, old, new, why):
        about = f"{move}:{entry[0]}{list(entry[1])}"
        said = dict(about=about, instead_of=str(old), now=str(new), because=why, after_steps=len(self.model.seen))
        if not any(r["about"] == about and r["now"] == said["now"] and r["because"] == why for r in self.reframed):
            self.reframed.append(said)
            case.learn(f"reframed:{about}:{len(self.reframed)}", said, "inferred", "EIC", [f"missing:{about}"])

    def _trial(self, belief):
        """The step that would teach the most, among those that can do no harm whatever their result turns out to be."""
        model, e = self.model, self.model.engine
        ahead = self._by_the_way_in_use(belief)
        if ahead is not None:
            return ahead
        view, made = tuple(sorted(map(repr, self.view.items()))), [x["move"] for x in model.seen]
        seen = Counter((x["move"], tuple(sorted(x["with"].items())), tuple(sorted(map(repr, x["before"].items())))) for x in model.seen)
        runs = Counter(tuple(made[j:j + n]) for n in range(1, FAR + 1) for j in range(len(made) - n + 1))
        gaps, best = {m for m, _ in self.gaps}, None
        rivals = [Foresight(told := Memory(e), [replace_law(w, t, told, self.model.seen)]) for w in self.laws if not w.supported() for t in w.rivals]
        s = min(belief, key=repr)
        for i, t in model.next(s).items():
            m, a = self.model.call(i)
            if i != WAIT and (not m.by or not self.outside.permits(ACTION, m.name)) or not self._harmless(belief, i):
                continue
            splits = sum(r.after(m, a, s[:len(model.keys)] + r.tail(model.seen), dict(e.after(s)).get(i, s), len(model.keys))[:len(model.keys)]
                         != t[:len(model.keys)] for r in rivals)
            new = sum(1 / (1 + runs[(*made[len(made) - n + 1:], m.name)]) for n in range(1, FAR + 1))      # a run of steps not made yet
            worth = 3 * splits + new + 1 / (1 + seen[m.name, tuple(sorted(a.items())), view]) + (m.name in gaps) / 2
            if best is None or worth > best[0]:
                best = (worth, i)
        return best and best[1]

    def _by_the_way_in_use(self, belief):
        """Simple explanations come first, for as long as a step can rule some of them out. After that no form is assumed:
        each way of finding out can show one sort of cause and is blind to others, so they take turns while no rule comes.

        A way is left when it has had its share of steps, or at once when it has nothing left to try.
        """
        if self.laws:                                     # there is a rule: what matters now is whether it holds where it says something new
            return self._to_prove(belief)
        step = self._apart(belief)
        if step is not None:
            self.turned = self.tried
            return step
        ways = {IN_SIGHT: self._in_sight, ORDERS: lambda b: None, BUILT_UP: self._built_up}
        for _ in WAYS:
            step = ways[WAYS[self.way]](belief) if self.tried - self.turned < PATIENT else None
            if step is not None or (WAYS[self.way] == ORDERS and self.tried - self.turned < PATIENT):
                return step
            why = f"{PATIENT} steps led to no rule" if self.tried - self.turned >= PATIENT else "it has nothing new to show"
            old, self.way = self.way, (self.way + 1) % len(WAYS)
            self.turned, self.queue = self.tried, []
            self.reframed.append(dict(about="how to find out", instead_of=WAYS[old], now=WAYS[self.way], because=why,
                                      after_steps=len(self.model.seen)))
        return None

    def _able(self, s):
        e = self.model.engine
        return {i: t for i, t in self.model.next(s).items() if i == WAIT or self.model.call(i)[0].by and self.outside.permits(ACTION, self.model.call(i)[0].name)}

    def _asked(self):
        """The moves in question: those it could not foresee, or all of them while none has gone against its description."""
        return {m for m, _ in self.gaps} or {WAITED, *(m.name for m in self.model.system.moves if m.by)}

    def _in_sight(self, belief):
        """The first step towards the nearest situation in sight where a move in question has not been tried."""
        e, width = self.model.engine, len(self.model.keys)
        asked = self._asked()
        done = {(x["move"], tuple(sorted(x["with"].items())), tuple(x["before"].get(k) for k in self.model.keys)) for x in self.model.seen}
        start = min(belief, key=repr)
        been, line = {start[:width]}, [(start, None)]
        for s, first in line:
            here = tuple(s[e.slot[k]] for k in self.model.keys)
            for i, t in self._able(s).items():
                m, a = self.model.call(i)
                way = i if first is None else first
                if first is None and not self._harmless(belief, i):
                    continue
                if m.name in asked:
                    if (m.name, tuple(sorted(a.items())), here) not in done:
                        return way
                    continue                              # where it leads is exactly what is not known
                if t[:width] not in been and len(been) < NEAR:
                    been.add(t[:width])
                    line.append((t, way))
        return None

    def _to_prove(self, belief):
        """The first step towards the nearest place not tried yet where a rule not proven yet says something else than the description,
        or than the next best rule that fits as well."""
        e, width, model = self.model.engine, len(self.model.keys), self.model
        open_ = [w for w in self.laws if not w.supported()]
        if not open_:
            return None
        rivals = [Foresight(told := Memory(e), [replace_law(w, t, told, model.seen)]) for w in open_ for t in w.rivals[:1]]
        about, start = {w.move for w in open_}, min(belief, key=repr)
        start = (start, tuple(r.tail(model.seen) for r in rivals))
        been, line, known = {start}, [(start, None, tuple((x["move"], tuple(sorted(x["with"].items()))) for x in model.seen[-FAR:]))], set(self._places())
        for (s, tails), first, run in line:
            here = tuple(s[e.slot[k]] if k in self.view else None for k in model.keys)
            said = {WAIT: s[:width], **dict(e.after(s))}
            for i, t in self._able(s).items():
                if first is None and not self._harmless(belief, i):
                    continue
                m, a = self.model.call(i)
                way = i if first is None else first
                other = [r.after(m, a, s[:width] + tail, said[i], width) for r, tail in zip(rivals, tails)]
                step = m.name, tuple(sorted(a.items()))
                if m.name in about and (t[:width] != said[i][:width] or any(o[:width] != t[:width] for o in other)) and (run, here, step) not in known:
                    return way
                there = (t, tuple(o[width:] for o in other))
                if there not in been and len(been) < NEAR:
                    been.add(there)
                    line.append((there, way, (*run, step)[-FAR:]))
        return None

    def _built_up(self, belief):
        """One thing over and over, one time more each round, and then the move in question."""
        e, there = self.model.engine, self._able(min(belief, key=repr))
        asked = self._asked()
        if not self.queue:
            others = [m.name for m in self.model.system.moves if m.by and m.name not in asked]
            pairs = [(o, g) for g in sorted(asked) for o in others]
            if not pairs:
                return None
            n = self.round // len(pairs)
            other, gap = pairs[self.round % len(pairs)]
            self.queue, self.round = [other] * (n + 1) + [gap], self.round + 1
        while self.queue:
            want = self.queue.pop(0)
            for i in there:
                if self.model.call(i)[0].name == want and self._harmless(belief, i):
                    return i
        return None

    def _harmless(self, belief, i):
        """No limit is broken if the step works as described, does nothing, or does anything it was seen to do before."""
        m, _ = self.model.call(i)
        if self.model.step(belief, i) is None:
            return False
        results = {(k, x["after"][k]) for x in self.model.seen if x["move"] == m.name for k in x["after"] if x["before"].get(k) != x["after"][k]}
        for s in belief:
            t = self.model.next(s)[i]
            for k, v in results:
                n = self.model.engine.slot[k]
                if self.model.harms(s, t[:n] + (v,) + t[n + 1:]):
                    return False
        return True

    def _correct(self, case, name):
        m = self.model.corrected(name)
        if m is None:
            m = self.model.told.system.move(name)          # a correction that no longer fits what was seen is taken back
        if m == self.model.system.move(name):
            return
        try:
            system = replace(self.model.system, moves=tuple(m if x.name == name else x for x in self.model.system.moves))
            fresh = Model(system, self.model.seen, self.model.told)
        except Unfit as e:
            self.found.append(dict(move=name, cannot_say=str(e)))
            return
        for x in fresh.seen:
            if x["move"] == name and x["clean"]:
                x["as_said"] = m != fresh.told.system.move(name) or all(v in x["said"].get(k, [v]) for k, v in x["after"].items())
        try:
            harm = fresh.engine.breach()
        except TooLarge:
            harm = None
        fact = dict(move=name, sets=dict(m.sets), instead_of=dict(self.model.told.system.move(name).sets),
                    now_breaks=harm and dict(limit=harm.limit, steps=[[n, dict(a)] for n, a in harm.steps]))
        fresh.waits = self.model.waits
        self.model = fresh
        self.model.foresee(self.laws)
        self.found = [f for f in self.found if f["move"] != name] + ([fact] if m != fresh.told.system.move(name) else [])
        self.belief = self.model.placed(self.belief)
        case.learn("as_found", dump(system), "inferred", "live", ["design"])
        case.learn(f"found:{name}", fact, "inferred", "live", [f"step:{i + 1}" for i, x in enumerate(fresh.seen) if x["move"] == name])

    # ---- underlying problem and desired state

    def good(self, s):
        e = self.model.engine
        if e.broken(s) >= 0:
            return False
        return all(any(e.test(f, {**a, **b})(s) for b in _fill(self.model.system, some)) for f, a, some in self.aims)

    def problem(self, case, picture):
        if picture["unclear"]:
            return Trouble("unclear", "it is not known whether an earlier step was carried out")
        b = picture["belief"]
        if any(map(self.model.broken, b)):
            return Trouble("broken", "a limit is broken, or may be")
        if not all(map(self.good, b)):
            return Trouble("short", "the aim is not reached")
        if self.looks < self.watch:
            return Trouble("watch", "the aim holds and has to be seen to last")
        return None

    # ---- route

    def routes(self, case, picture, problem):
        if problem.kind == "unclear":
            return
        if problem.kind == "watch":
            yield Step("look again", 1, WAIT)
            return
        permitted = lambda m: self.outside.permits(ACTION, m.name)
        for allowed in () if self.doubt else (permitted, lambda m: True):       # a longer way within what is allowed comes before asking for more
            i = self.model.route(picture["belief"], self.good, allowed)
            if i is not None:
                yield Step(WAIT if i == WAIT else self._says(i), 1, i)
        if any(m.sure for m in self.model.system.moves):
            yield Step("wait and look again", 1, WAIT)
        if (self.gaps or self.doubt) and self.tried < self.trials:         # nothing known leads on, and something that is not known might
            i = self._trial(picture["belief"])
            if i is not None:
                yield Step("to find out: " + self._says(i), 1, i, "learn")

    def _says(self, i):
        m, a = self.model.call(i)
        return f"{m.name}({', '.join(f'{p}={v}' for p, v in a.items())})"

    def act(self, case, step, picture, problem):
        if case.state != "open":
            return None
        self.been[step.do, self.belief] += 1
        if step.do == WAIT:
            if problem.kind == "watch":
                self.looks, self.held = self.looks + 1, self.held + 1
                self.been.clear()
            self.live.wait()
            self.model.seen.append({"move": WAITED, "with": {}, "before": self.view, "after": self.view, "as_said": True, "clean": True, "said": {}})
            self.tried += step.expects == "learn"
            self.waited = True
            self.expected = (self.model.step(self.belief, WAIT, careful=False) or self.belief, self.model.spread(frozenset(s[:len(self.model.keys)] for s in self.belief)))
            self.belief = self.model.placed(self.expected[0])
            return case
        self.looks = 0
        self.tried += step.expects == "learn"
        m, a = self.model.call(step.do)
        n = self.outside.count(case, ACTION)
        described = {t for s in self.belief for j, t in self.model.told.after(s[:len(self.model.keys)]) if j == step.do}
        self.expected = (self.model.step(self.belief, step.do, careful=False) or self.belief, self.model.spread(described))
        changes = [placed(self._entry(m, t), a) for t, _ in m.sets]
        slot = self.model.engine.slot
        wish = Wish(ACTION, m.name, {"with": a, "n": n}, dict(may_be={shown(k): sorted({s[slot[k]] for s in self.expected[0]}, key=repr) for k in changes if k in slot}),
                    "look again and choose another route", self.due)
        phase = self.outside.make(case, wish)
        if phase == ASKED:
            return None
        if phase in (DONE, REFUSED, READY):
            self.sent, self.key_sent = (step.do if phase == DONE else None), self.outside.key(case, wish)
            if phase != DONE:                             # it was not carried out: that counts against relying on it
                self.model.seen.append({"move": m.name, "with": a, "before": self.view, "after": self.view, "as_said": False, "clean": phase == REFUSED,
                                        "said": self._said(self.view), "refused": phase == REFUSED})
                if phase == REFUSED:                      # the description says it can be made here
                    self.stopped = m, a
                self.model.foresee(self.laws)
                self.belief = self.model.placed(self.belief)
        else:
            self.sent = None
            self.belief = self.belief | (self.model.step(self.belief, step.do, careful=False) or frozenset())
        self.done.append((step.says, phase))
        return case

    def mark(self, case, step, problem):
        """The same step from the same place is worth repeating a few times, since things happen in between, not for ever."""
        failed = sum(not x["as_said"] for x in self.model.seen)
        moment = self.live.moment() if step.do == WAIT and hasattr(self.live, "moment") else None
        if step.expects == "learn":
            return "learn", len(self.model.seen)
        return step.do, self.belief, failed, self.held, moment, min(self.been[step.do, self.belief], ROUNDS)

    def key(self, case):
        return case.rev

    def distance(self, picture):
        return sum(not self.good(s) for s in picture["belief"]) / max(1, len(picture["belief"]))


def _fill(system, some):
    from .systems import members
    return members(system.sizes, tuple(some.items()))


def operate(case, system, live, outside, aims, control, watch=0, trials=0, known=(), doubt=False, believe=None):
    """Bring a live system to its aims and keep it there for `watch` looks. Says what it learned on the way."""
    work = Operation(system, live, outside, [(x["reach"], dict(x.get("with", {})), dict(x.get("some", {}))) for x in aims], watch, trials=trials, known=known, doubt=doubt, believe=believe)
    try:
        course = pursue(work, case, control)
        met, why = course.met, course.why
    except TooLarge:
        met, why = False, "too much is out of sight, or possible, to work out a safe step"
    asks = [c.value for c in case.claims() if c.name.startswith("waiting:")]
    if not met and asks:
        why = "waiting for permission"
    elif not met and work.view is not None and [d for d in outside.duties(case) if d["phase"] == UNCLEAR]:
        why = "it is not known whether a step was carried out, so nothing more is sent"
    if not met and work.gaps and why == "no step is left to try":
        why = "something it cannot foresee stands in the way" + (
            "; it would have to try steps only to find out, and was not allowed to" if not trials else "")
    abilities = [dict(move=w.move, says=w.says(), looked_at=w.level, together=together(w, [c for c, _ in Memory(work.model.engine).cases(
        work.model.seen, w.move, w.entry, Frame(w.level, VALUE))]), foreseen=w.foreseen, standing="supported" if w.supported() else "proposed",
        rivals=len(w.rivals), hidden=[dict(keeps=h[0], **origin(h)) for h in w.hidden]) for w in work.laws]
    case.learn("rules", [dict(move=w.move, entry=[w.entry[0], list(w.entry[1])], text=w.text, names=list(w.names), level=w.level,
                              hidden=[list(h) for h in w.hidden], refusal=w.refusal, supported=w.supported(), shown=round(w.shown, 3)) for w in work.laws], "inferred", "EIC")
    case.learn("as_seen", dump(work.model.system), "inferred", "live")
    events = [dict(move=x["move"], refused=bool(x.get("refused")), expected={shown(k): v for k, v in x.get("said", {}).items()},
                   **{"with": x["with"]}, before={shown(k): v for k, v in x["before"].items()}, after={shown(k): v for k, v in x["after"].items()})
              for x in work.model.seen]
    result = dict(events=events, trials=work.tried, reframed=work.reframed, missing=list(work.gaps.values()), abilities=abilities, met=met, why=why, steps=work.done, found=work.found, odd=work.odd, waiting_for=asks if not met else [],
                  still_to_check=[d["target"] for d in outside.duties(case)])
    case.learn("operated", result, "measured" if met else "inferred", "EIC")
    return result
