"""Work on a live system: look, find what is missing, take the next step of the best route, look again.

The same loop as everywhere else. The current state is every situation that fits what was seen, because some of it is
out of sight. The desired state is the aim with no limit broken. A route is worked out again after every step, only
its first step is taken, and that step goes out through `effects`: with permission, once, and read back. When a move
keeps doing something other than what the description says, the description is wrong and is corrected from what was seen.
"""
from collections import Counter
from dataclasses import dataclass, replace
from heapq import heappop, heappush
from itertools import count, product

from .effects import DONE, READY, REFUSED, UNCLEAR, WAITING, Wish
from .explore import Engine, TooLarge
from .loop import Step, pursue
from .systems import BOOL, NOBODY, NUMBER, Unfit, dump, reference, top, tree

WIDEST = 3000         # situations kept in mind at once, and sets of them looked at for one route
ROUNDS = 5            # times one step is taken from the same place before that is called going in circles
UNLIKELY = 0.2        # a move that works less often than this is no longer counted on
ACTION = "move"       # the name of the port that carries out moves; the target of the effect is the move's name


@dataclass(frozen=True)
class Trouble:
    kind: str                     # "unclear", "broken", "short" or "watch"
    says: str

    def __str__(self):
        return self.says


class Model:
    """What EIC takes the live system to be, and what it has seen each move do."""

    def __init__(self, system, seen=()):
        self.system, self.engine, self.seen = system, Engine(system), list(seen)
        self.keys = list(self.engine.slot)
        self.closed = {}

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
        return dict(self.engine.after(s))

    def route(self, belief, good, allowed):
        """The surest way from here to where `good` holds, as the first call to make; or None.

        First a way that works whatever is out of sight. If there is none, a way that works in the largest share of the
        situations that fit, as long as its first step can do no harm in any of them.
        """
        calls = {i: 1 / p for i, (m, a) in enumerate(self.engine.calls)
                 if m.by and (p := self.chance(m.name, a)) >= UNLIKELY and allowed(m)}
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
            for i in {i for i, _ in self.engine.after(next(iter(b)))} & calls.keys():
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
            for i, t in self.engine.after(s):
                m, _ = self.engine.calls[i]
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
        m = self.system.move(name)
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


WAIT = "wait"
NOTHING = object()


class Operation:
    """The loop's words for a live system."""
    lasting = True

    def __init__(self, system, live, outside, aims, watch=0, due=0.0):
        """live: `state()` -> {(record, members): value} for what can be seen now, and `wait()`.

        aims: (formula, {name: member}, {name: kind}) triples that must hold together.
        """
        self.model, self.live, self.outside, self.watch, self.due = Model(system), live, outside, watch, due
        self.aims, self.belief, self.sent, self.view = aims, None, None, None
        self.looks, self.done, self.found, self.odd = 0, [], [], 0
        self.been, self.held = Counter(), 0            # steps taken from the same place; how often the aim was reached

    # ---- current state

    def picture(self, case, control):
        for key in [d["key"] for d in self.outside.duties(case) if d["phase"] == UNCLEAR]:
            self.outside.settle(case, key)
        unclear = [d for d in self.outside.duties(case) if d["phase"] == UNCLEAR]
        view = {k: v for k, v in self.live.state().items() if k in self.model.engine.slot}
        if self.belief is None:
            self.belief = self.model.known(view)
        else:
            self._after(case, view)
        self.view = view
        return dict(unclear=unclear, belief=self.belief)

    def _after(self, case, view):
        sent, self.sent = self.sent, None
        said = self.model.spread(self.belief)
        if sent is not None:
            m, a = self.model.engine.calls[sent]
            moved = self.model.step(self.belief, sent, careful=False)
            said = self.model.fitting(moved, view) if moved else frozenset()
            clean = all(self.model.closure(s) == {s} for s in self.belief)     # nothing else could have happened
            self.model.seen.append({"move": m.name, "with": a, "before": self.view, "after": view, "as_said": bool(said), "clean": clean})
            case.learn(f"step:{len(self.model.seen)}", {"move": m.name, "with": a, "as_said": bool(said)}, "measured", "live")
            self.outside.outcome(case, self.key_sent, dict(m.sets) if said else "something else", "live")
            if not said:
                self._correct(case, m.name)
        self.belief = self.model.fitting(said, view)
        if not self.belief:
            if sent is None:
                self.odd += 1
                case.learn(f"odd:{self.odd}", "something changed that no described move explains", "measured", "live")
            self.belief = self.model.fitting(self.model.known(view), view)

    def _correct(self, case, name):
        m = self.model.corrected(name)
        if m is None or m == self.model.system.move(name):
            return
        try:
            system = replace(self.model.system, moves=tuple(m if x.name == name else x for x in self.model.system.moves))
            fresh = Model(system, self.model.seen)
        except Unfit as e:
            self.found.append(dict(move=name, cannot_say=str(e)))
            return
        for x in fresh.seen:
            if x["move"] == name and x["clean"]:
                x["as_said"] = True                       # it does what the corrected description says
        try:
            harm = fresh.engine.breach()
        except TooLarge:
            harm = None
        fact = dict(move=name, sets=dict(m.sets), instead_of=dict(self.model.system.move(name).sets),
                    now_breaks=harm and dict(limit=harm.limit, steps=[[n, dict(a)] for n, a in harm.steps]))
        self.model = fresh
        self.found.append(fact)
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
        for allowed in (permitted, lambda m: True):       # a longer way within what is allowed comes before asking for more
            i = self.model.route(picture["belief"], self.good, allowed)
            if i is not None:
                yield Step(WAIT if i == WAIT else self._says(i), 1, i)
        if any(m.sure for m in self.model.system.moves):
            yield Step("wait and look again", 1, WAIT)

    def _says(self, i):
        m, a = self.model.engine.calls[i]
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
            return case
        self.looks = 0
        m, a = self.model.engine.calls[step.do]
        n = self.outside.count(case, ACTION)
        wish = Wish(ACTION, m.name, {"with": a, "n": n}, dict(m.sets), "look again and choose another route", self.due)
        phase = self.outside.make(case, wish)
        if phase == WAITING:
            return None
        if phase in (DONE, REFUSED, READY):
            self.sent, self.key_sent = (step.do if phase == DONE else None), self.outside.key(case, wish)
            if phase != DONE:                             # it was not carried out: that counts against relying on it
                self.model.seen.append({"move": m.name, "with": a, "before": self.view, "after": self.view, "as_said": False, "clean": False})
        else:
            self.sent = None
            self.belief = self.belief | (self.model.step(self.belief, step.do, careful=False) or frozenset())
        self.done.append((step.says, phase))
        return case

    def mark(self, case, step, problem):
        """The same step from the same place is worth repeating a few times, since things happen in between, not for ever."""
        failed = sum(not x["as_said"] for x in self.model.seen)
        moment = self.live.moment() if step.do == WAIT and hasattr(self.live, "moment") else None
        return step.do, self.belief, failed, self.held, moment, min(self.been[step.do, self.belief], ROUNDS)

    def key(self, case):
        return case.rev

    def distance(self, picture):
        return sum(not self.good(s) for s in picture["belief"]) / max(1, len(picture["belief"]))


def _fill(system, some):
    from .systems import members
    return members(system.sizes, tuple(some.items()))


def operate(case, system, live, outside, aims, control, watch=0):
    """Bring a live system to its aims and keep it there for `watch` looks. Says what it learned on the way."""
    work = Operation(system, live, outside, [(x["reach"], dict(x.get("with", {})), dict(x.get("some", {}))) for x in aims], watch)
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
    result = dict(met=met, why=why, steps=work.done, found=work.found, odd=work.odd, waiting_for=asks if not met else [],
                  still_to_check=[d["target"] for d in outside.duties(case)])
    case.learn("operated", result, "measured" if met else "inferred", "EIC")
    return result
