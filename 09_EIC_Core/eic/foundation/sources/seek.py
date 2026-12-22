"""EIC looks for a fact when knowing it could change what it does, and only for as long as that is worth the looking.

The current state is a choice and what is believed about the facts under it. The underlying problem is the doubt that is left.
The routes are looks: one request to one source for everything it may have on one quantity. Things already settled are asked
for along with the rest, because what a source says about them shows how far to trust it on the others. Each look
is valued by how the choice would stand after every answer it might give, against what looking there has cost before.
"""
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import random
import time

from ..loop import Step, pursue
from ..record import now
from ..rules import TRUE
from ..work import Ability
from .align import ENOUGH, line
from .ports import Unavailable, rounding, squashed
from .weigh import Alone, Belief, Choice, Report, View, believe, chance, known

LOOK, SAID, TRUST = "look:", "said:", "trust:"
HEARD = "what sources said"
SAMPLE = 60                           # things compared to find out what a field means
FUTURES, INNER = 40, 200              # answers imagined for a look, and situations looked at in each
SPREAD = 40                           # values an owner's limits are stood for by


def wanted(of, what, unit="", when="", kind="", between=None, within=None, private=False, lasts=None):
    """A fact by what it is: `what` of `of`, in `unit`. between: the least and most it can be. within: a difference that does not matter.
    lasts: seconds after which something read about it is too old to use. private: never named to any source."""
    if not str(of).strip() or not str(what).strip():
        raise ValueError("a fact needs a thing and a quantity")
    if between and not between[0] < between[1]:
        raise ValueError("the least has to be below the most")
    return dict(of=str(of), what=str(what), unit=str(unit), when=str(when), kind=str(kind), between=list(between) if between else None,
                within=within, private=bool(private), lasts=lasts)


def _about(d):
    return "|".join(squashed(d[k]) for k in ("what", "unit", "when"))


class Heard:
    """What every source said, how often it proved right, and what its fields mean. Shared by all work of one record."""

    def __init__(self, record):
        self.record, self.case = record, record.open(HEARD, "What outside sources said, and how it held up.", "EIC")

    def counts(self, source):
        return self.case.value(TRUST + source) or [0.0, 0]

    def fresh(self, name, lasts):
        """What was read under this name, unless it is older than it may be."""
        held = self.case.best(name)
        if not held or self.case.status(name) != TRUE:
            return None
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(held[-1].value["arrived"])).total_seconds()
        return held[-1].value if lasts is None or age <= lasts else None

    def barred(self, source):
        return self.case.value("barred:" + source)

    def judge(self, source, key, right, against):
        """One thing the source said, set against something better known. right: 1, 0, or a share when it gave several values."""
        self.case.learn(f"judged:{source}|{key}", [right, against], "measured", "comparison")
        seen = [c.value[0] for c in self.case.claims() if c.name.startswith(f"judged:{source}|")]
        self.case.learn(TRUST + source, [round(sum(seen), 6), len(seen)], "inferred", "EIC")

    def judged(self, source, key):
        return self.case.status(f"judged:{source}|{key}") == TRUE

    def tally(self, source, asked, answered, seconds):
        old = self.case.value("tally:" + source) or [0, 0, 0, 0.0]
        self.case.learn("tally:" + source, [old[0] + 1, old[1] + asked, old[2] + answered, round(old[3] + seconds, 3)], "measured", "EIC")

    def answers(self, source):
        _, asked, answered, _ = self.case.value("tally:" + source) or (0, 0, 0, 0)
        return (answered + 1) / (asked + 2)

    def seconds(self, source, sources):
        """What a look there takes, going by earlier ones; for a source not asked yet, what the others took."""
        def mean(s):
            t = self.case.value("tally:" + s)
            return t[3] / t[0] if t else None
        others = [m for m in map(mean, sources) if m]
        return max(1e-3, mean(source) or (sum(others) / len(others) if others else 1.0))

    def usual(self, d):
        got = self.case.value("usual:" + _about(d))
        return tuple(got["values"]) if got and len(got["values"]) >= ENOUGH else ()

    def true(self):
        """Facts the owner or a trial of EIC's own has settled, which a source can be tried on."""
        return {c.name[5:]: c.value for c in self.case.claims() if c.name.startswith("true:")}


class Sources:
    """The sources the owner put within reach. Each request needs a grant: outside.grant(id, owner, "read", source name, seconds, uses)."""

    def __init__(self, sources, outside, clock=time.time):
        self.all, self.outside, self.clock = {s.name: s for s in sources}, outside, clock
        self.version = {}             # source -> a mark of the last page it sent, so that a changed one can be told from the same
        self.sent = {}                # source -> when it was last asked
        self.until = {}               # source -> when it asked to be asked again

    def wait(self, name):
        """Seconds until this source may be asked again."""
        return max(0.0, self.until.get(name, 0.0) - time.monotonic())

    def permitted(self, heard):
        return [n for n in self.all if self.outside.permits("read", n) and not heard.barred(n)]

    def through(self, case, name, control, heard):
        """A way to send one request to this source: checked, counted and written down each time."""
        db = self.outside.record.db

        def send(get, about):
            why = control.refuses()
            if why or self.wait(name):
                raise Unavailable(why or f"{name} asked to wait")
            with self.outside.record.together():
                row = db.execute("SELECT id FROM grants WHERE action='read' AND target=? AND live=1 AND uses>0 AND until>? ORDER BY until",
                                 (name, self.clock())).fetchone()
                if row is None or case.state != "open" or heard.barred(name):
                    raise PermissionError(f"reading {name} is not permitted")
                db.execute("UPDATE grants SET uses=uses-1 WHERE id=?", (row["id"],))
                case._note("asked a source", source=name, about=about[:300], grant=row["id"])
            control.spend()
            try:
                last, gap = self.sent.get(name), getattr(self.all[name], "gap", 0.0)
                time.sleep(max(0.0, last + gap - time.monotonic()) if last is not None else 0.0)
                self.sent[name] = time.monotonic()
                page = get()
                self.version[name] = hashlib.sha256(repr(page).encode()).hexdigest()[:16]
                return page
            except Unavailable as e:
                if e.again is not None:
                    self.until[name] = time.monotonic() + e.again
                raise
        return send


@dataclass(frozen=True)
class Look:
    """Ask `source` for some facts about one quantity. `known` are settled ones, asked for to see whether the source is right."""
    source: str
    facts: tuple
    known: tuple = ()

    def __str__(self):
        return f"ask {self.source} for {', '.join(self.facts) or 'nothing new'}" + (f" and for {len(self.known)} things already known" if self.known else "")


@dataclass
class State:
    """Where the work stands: read again from the case after every look."""
    view: object
    reports: dict
    doubt: object
    trust: dict


class Question:
    """The loop's words for a choice that rests on facts nobody has yet."""
    lasting = True

    def __init__(self, sources, heard, name, choice=None, price=None, accept=0.0):
        """choice: None when the fact `name` is wanted for itself. price: what a second and a look cost, in the measure of the choice."""
        self.sources, self.heard, self.name, self.choice = sources, heard, name, choice
        self.price, self.accept, self.failed, self.verdict = price, accept, {}, ""
        self.facts = choice.facts if choice else [name]

    # ---- the current state

    def _reports(self, case, f):
        out = []
        for c in case.claims():
            if c.name.startswith(f"{SAID}{f}:") and c.value["values"] and c.source not in self.barred:
                v = c.value
                out.append(Report(c.source, tuple(v["values"]), self._right(c.source), tuple(v["origins"]), tuple(v["rounding"])))
        return out

    def _right(self, source, more=(0, 0)):
        right, of = self.heard.counts(source)
        return (right + more[0] + 1) / (of + more[1] + 2)

    def settled(self, case, f):
        """The value of a fact somebody measured, which no report competes with."""
        best = [c for c in case.best(f) if c.kind == "measured"]
        return float(best[-1].value) if best and case.status(f) == TRUE and type(best[-1].value) in (int, float) else None

    def _prior(self, d):
        if d and d["between"]:
            lo, hi = d["between"]
            return tuple(lo + (hi - lo) * (i + 0.5) / SPREAD for i in range(SPREAD)), (lo, hi)
        return self.heard.usual(d) if d else (), (float("-inf"), float("inf"))

    def picture(self, case, control):
        self.barred = {n for n in self.sources.all if self.heard.barred(n)}
        reports, settled, beliefs = {}, {}, {}
        for f in self.facts:
            settled[f], reports[f] = self.settled(case, f), self._reports(case, f)
        self.want = {f: case.value(LOOK + f) for f in self.facts}
        if self.choice is None:
            d = self.want[self.name]
            edges = {v: p for r in reports[self.name] for v, p in zip(r.values, r.rounding)}
            same = lambda a, b: abs(a - b) <= max(d["within"] or 0, edges.get(a, 0) + edges.get(b, 0))
            self.same = {self.name: same}
            belief = known(settled[self.name]) if settled[self.name] is not None else self._belief(self.name, reports[self.name])
            view = Alone(self.name, belief, same)
        else:
            # What two values of a fact have in common depends on the others, so they are first taken as each source gave them.
            start = {f: known(settled[f]) if settled[f] is not None else
                     Belief([((v,), 1 / (n + 1)) for v in vs], 1 / (n + 1), *self._prior(self.want[f]))
                     for f in self.facts for vs in [sorted({v for r in reports[f] for v in r.values})] for n in [len(vs)]}
            first = View(self.choice, start, control)
            self.same = {f: first.same(f) for f in self.facts}
            beliefs = {f: start[f] if settled[f] is not None else self._belief(f, reports[f]) for f in self.facts}
            view = View(self.choice, beliefs, control)
        self.done = {(c.source, c.name.split(":")[1]) for c in case.claims() if c.name.startswith(SAID)}
        trust = {n: self.heard.counts(n) for n in self.sources.all}
        return State(view, reports, view.doubt(), trust)

    def _belief(self, f, reports):
        usual, within = self._prior(self.want[f])
        return believe(reports, self.same[f], usual, within, len(self.choice.options) if self.choice else 2)

    # ---- the underlying problem, and what a look could do about it

    def problem(self, case, state):
        if state.doubt.wrong <= self.accept:
            self.verdict = "nothing that is still open could change it" if not state.doubt.wrong else "as sure as the owner asked for"
            return None
        looks = self._looks(case, state)
        if not looks:
            self.verdict = "no permitted source is left that could tell more"
            return Lack(f"{self.name} is still open", ())
        valued = sorted(((self._gain(state, (x,)) / self._cost(x), i, x) for i, x in enumerate(looks)), key=lambda v: (-v[0], v[1]))
        order = [x for _, _, x in valued]
        if self.price and state.doubt.loss is not None:
            # One more opinion may be unable to change anything where two could, so looks are also weighed together.
            worth = max(self._saved(state, order[:n]) - sum(self._charge(x) for x in order[:n])
                        for n in [2 ** i for i in range(len(order).bit_length())])
            if worth <= 0:
                self.verdict = "what more looking could save is less than it costs"
                return None
        return Lack(f"{self.name} may be wrong with chance {state.doubt.wrong:.2f}", tuple(order))

    def _looks(self, case, state):
        out, quantities, true = [], {}, self.heard.true()
        for f in self.facts:
            if state.view.matters[f] and self.want[f] and not self.want[f]["private"]:
                quantities.setdefault((_about(self.want[f]), self.want[f]["kind"]), []).append(f)
        for s in self.sources.permitted(self.heard):
            for (about, kind), facts in quantities.items():
                new = tuple(f for f in facts if (s, f) not in self.done and self._may(s, f))
                told = any(r.source == s for f in facts for r in state.reports[f])
                tests = [k for k, t in sorted(true.items()) if (_about(t["want"]), t["want"]["kind"]) == (about, kind)
                         and not self.heard.judged(s, k) and self._may(s, k)][:SAMPLE] if new or told else []
                if new or tests:
                    out.append(Look(s, new, tuple(tests)))
        return out

    def _may(self, source, fact):
        """Not asked in vain already, or asked at a bad moment that can be waited out."""
        left = self.control.seconds * (1 - self.control.reserve) - (time.monotonic() - self.control.began)
        if self.sources.wait(source) >= left:
            return False
        if (source, fact) not in self.failed:
            return True
        held_up = self.failed[source, fact][1]              # the source that was busy: this one, or one it is compared with
        return held_up is not None and self.sources.wait(held_up) < left

    def _wait(self, look):
        busy = {self.failed[look.source, f][1] for f in (*look.facts, *look.known) if (look.source, f) in self.failed}
        return max((self.sources.wait(s) for s in (*(busy - {None}), look.source)), default=0.0)

    def _cost(self, look):
        return self.heard.seconds(look.source, self.sources.all) + self._wait(look)

    def _charge(self, look):
        return self.price.get("look", 0) + self.price.get("second", 0) * self._cost(look)

    def _gain(self, state, looks):
        return self._foreseen(state, looks)[0]

    def _saved(self, state, looks):
        return self._foreseen(state, looks)[1]

    def _foreseen(self, state, looks):
        """How much surer the choice would be after these looks, and how much less it would lose, over the answers they may bring."""
        surer = saved = 0.0
        base = state.view.doubt(draws=INNER, quick=True)
        for n in range(FUTURES):
            rng, reports, more, touched, truth, truly = random.Random(f"{n}"), {f: list(r) for f, r in state.reports.items()}, {}, set(), {}, {}
            for x in looks:
                a, b = more.get(x.source, (0, 0))
                right, of = state.trust[x.source]
                if x.source not in truly:            # how good the source is, is itself not known, only how it did so far
                    truly[x.source] = rng.betavariate(right + 1, of - right + 1)
                here = [rng.random() < self.heard.answers(x.source) for _ in (*x.facts, *x.known)]
                for told in here[len(x.facts):]:
                    a, b = (a + (rng.random() < truly[x.source]), b + 1) if told else (a, b)
                if b:
                    more[x.source] = a, b
                    touched |= {f for f in self.facts if any(r.source == x.source for r in reports[f])}
                for f, told in zip(x.facts, here):
                    if not told:
                        continue
                    belief = state.view.beliefs[f]
                    if f not in truth:
                        truth[f] = self._value(belief, f, rng, True)
                    v = truth[f] if rng.random() < truly[x.source] else self._value(belief, f, rng, False)
                    reports[f].append(Report(x.source, (v,), 0.5, (x.source,), (0.0,)))
                    touched.add(f)
            if not touched:
                continue
            change = {f: self._belief(f, [replace(r, right=self._right(r.source, more.get(r.source, (0, 0)))) for r in reports[f]]) for f in touched}
            then = state.view.doubt(change, INNER, True)
            surer += then.sure - base.sure
            saved += (base.loss or 0) - (then.loss or 0)
        return surer / FUTURES, saved / FUTURES

    def _value(self, belief, f, rng, true):
        """What a source could say: a value as likely as it is believed, or anything at all when the source is wrong."""
        if true:
            v = belief.draw(rng)
            if v is not None:
                return v
        elif belief.usual:
            return rng.choice(belief.usual)
        else:
            ways = max(len(self.choice.options) if self.choice else 2, len(belief.groups) + 1)
            for values, _ in belief.groups:
                if rng.random() < chance(values, self.same[f], (), ways):
                    return values[0]
        taken = [v for values, _ in belief.groups for v in values]
        free = [v for v in belief.places() if not any(v == t or self.same[f](v, t) for t in taken)]
        return rng.choice(free or belief.places())

    # ---- the next step

    def routes(self, case, state, problem):
        for x in problem.looks:
            yield Step(str(x), self._cost(x), x, self.name)

    def mark(self, case, step, problem):
        return step.do, tuple(sorted(self.sources.until.items()))      # asked again only after a source said when to come back

    def key(self, case):
        return case.rev

    def distance(self, state):
        return state.doubt.wrong

    def act(self, case, step, state, problem):
        x, true = step.do, self.heard.true()
        asked = {f: self.want[f] for f in x.facts} | {k: true[k]["want"] for k in x.known}
        time.sleep(self._wait(x))
        began, why, busy = time.monotonic(), "it has nothing on this", None
        try:
            said = find(self.sources, self.heard, case, x.source, asked, self.control)
        except (Unavailable, PermissionError) as e:
            said, why = {}, str(e)
            busy = max(self.sources.all, key=self.sources.wait)
            busy = busy if self.sources.wait(busy) else None
        self.heard.tally(x.source, len(asked), len(said), time.monotonic() - began)
        for k in x.known:
            if k in said:
                self.heard.judge(x.source, k, agreement(said[k], true[k]), "a fact already settled")
        renew(case, self.heard, x.source)
        case.learn(TRUST + x.source, self.heard.counts(x.source), "inferred", "EIC")
        for f in asked:
            self.failed.pop((x.source, f), None)
            if f not in said:
                self.failed[x.source, f] = why, busy
        for f in x.facts:
            if f in said:
                case.learn(f"{SAID}{f}:{x.source}", said[f], "measured", x.source, [LOOK + f, TRUST + x.source])
            else:
                case.learn(f"no answer:{f}:{x.source}", why, "measured", x.source)
        return case

    def go(self, case, control):
        self.control = control
        course = pursue(self, case, control)
        return course, self.picture(case, control)


@dataclass(frozen=True)
class Lack:
    says: str
    looks: tuple

    def __str__(self):
        return self.says


# ---- reading one fact from one source

def find(sources, heard, case, name, asked, control):
    """{key: what this source says} for facts about one quantity, in the unit asked for. What it has nothing on is left out."""
    s, send, out = sources.all[name], sources.through(case, name, control, heard), {}
    d = next(iter(asked.values()))
    memo = {k: f"read:{name}|{squashed(w['of'])}|{squashed(w['kind'])}|{_about(w)}" for k, w in asked.items()}
    for k, w in asked.items():
        held = heard.fresh(memo[k], w.get("lasts"))
        if held:
            out[k] = held
    left = {k: w for k, w in asked.items() if k not in out}
    how = meaning(sources, heard, case, name, d, control, [w["of"] for w in left.values()]) if left else None
    if how is None:
        return out
    read = s.read(send, sorted({w["of"] for w in left.values()}), [how["field"]], d["when"])[how["field"]]
    got = {k: [x for x in read.get(w["of"], []) if not w["kind"] or not x.kinds or squashed(w["kind"]) in map(squashed, x.kinds)] for k, w in left.items()}
    met = sorted({x.unit for k in got if not turned(got[k], how, d) for x in got[k] if x.unit})
    if met and d["unit"]:                       # it knows, but says it in another unit
        lines = units(s, send, how, d, met)
        if lines != how["lines"]:
            claim = how["claim"]
            how = {k: v for k, v in how.items() if k != "claim"} | dict(lines=lines)
            heard.case.learn(claim, how, "inferred", "EIC")
            how["claim"] = claim
    for k, xs in got.items():
        values = turned([x for x in xs if not x.under], how, d) or turned(xs, how, d)
        if not values:
            continue
        readings, numbers, edges = zip(*values)
        out[k] = dict(values=list(numbers), rounding=list(edges), origins=sorted({o for x in readings for o in x.origins}),
                      readings=[x.plain() for x in readings], field=how["field"], read_as=how["how"], url=s.url, licence=s.licence,
                      conditions=sorted({c for x in readings for c in x.under}), things=len({x.item for x in readings}),
                      arrived=now(), version=sources.version.get(name))
        heard.case.learn(memo[k], out[k], "measured", name, [how["claim"]])
    return out


def turned(readings, how, d):
    """(reading, value, rounding) for every reading whose unit is the one asked for or can be turned into it."""
    out = []
    for x in readings:
        by = how["lines"].get(x.unit, (1.0, 0.0) if squashed(x.unit) == squashed(d["unit"]) else None)
        if by:
            out.append((x, by[0] * x.value + by[1], abs(by[0]) * rounding(x.text)))
    return out


def meaning(sources, heard, case, name, d, control, names=()):
    """Which field of the source holds this quantity, and how to turn it into the unit asked for.

    A source that names its units is taken at its word for which field is called that. For any other, the name proves
    nothing: the field has to lie on a line with values EIC has from elsewhere.
    """
    claim = f"field:{name}|{_about(d)}"
    if heard.case.status(claim) == TRUE:
        return heard.case.value(claim) | dict(claim=claim)
    s, send = sources.all[name], sources.through(case, name, control, heard)
    fields = s.fields(send, d["what"], d["when"])
    if not fields:
        return None
    named = [f for f, _, unit in fields if unit is not None]
    if named:
        best = named[0] if len(named) == 1 else max(named, key=lambda f: len(s.read(send, [d["of"]], [f], d["when"])[f]))
        how = dict(field=best, lines={}, how="its name in the source")
        heard.case.learn(claim, how, "inferred", "EIC")
        return how | dict(claim=claim)
    by_unit, partner = _known(sources, heard, case, name, d, control, s.things(send, [*names, d["of"], *(t["want"]["of"] for t in heard.true().values())]))
    by_unit = {u: pairs for u, pairs in by_unit.items() if len(pairs) >= ENOUGH}
    if not by_unit:
        return None
    ids = [f for f, _, _ in fields]
    read = s.read(send, sorted({n for pairs in by_unit.values() for n in pairs}), ids, d["when"])
    found = []
    for unit, pairs in by_unit.items():
        for f in ids:
            both = [(x.value, y, rounding(x.text), e) for n, xs in read[f].items() if len(xs) == 1 and n in pairs for x in xs for y, e in [pairs[n]]]
            got = line(both, len(ids) * len(by_unit))
            if got:
                found.append((got.luck, f, unit, got))
    rests = [TRUST + p for p in partner]
    if d["unit"] in by_unit:
        heard.case.learn("usual:" + _about(d), dict(values=sorted(y for y, _ in by_unit[d["unit"]].values()), of=sorted(by_unit[d["unit"]])),
                          "measured", "EIC", rests)
    for luck, f, unit, got in sorted(found, key=lambda x: x[:3]):
        slope, offset = got.slope, got.offset
        if squashed(unit) != squashed(d["unit"]):             # it holds the quantity in another unit, which has to be turned into this one
            p = sources.all[partner[0]]
            told = heard.case.value(f"field:{p.name}|{_about(d)}")
            lines = units(p, sources.through(case, p.name, control, heard), told, d, [unit])
            if unit not in lines:
                continue
            slope, offset = lines[unit][0] * slope, lines[unit][0] * offset + lines[unit][1]
        how = dict(field=f, lines={"": [slope, offset]}, luck=luck,
                   how=f"{got.on} of {got.of} things have the values {', '.join(partner) or 'already known'} gives, in {unit or 'plain numbers'}")
        heard.case.learn(claim, how, "inferred", "EIC", rests)
        return how | dict(claim=claim)
    heard.case.learn(f"no field:{name}|{_about(d)}", dict(looked_at=len(ids), compared_on={u: len(p) for u, p in by_unit.items()}), "measured", "EIC")
    return None


def units(s, send, how, d, met):
    """How to turn other units into the one asked for, from things the source gives in both. Nothing about units is built in."""
    lines = dict(how["lines"])
    for unit in met if hasattr(s, "both") else ():
        pairs = [(x.value, y.value, rounding(x.text), rounding(y.text)) for x, y in s.both(send, how["field"], unit, d["unit"])]
        got = line(pairs, len(met))
        if got:
            lines[unit] = [got.slope, got.offset]
    return lines


def _known(sources, heard, case, name, d, control, things):
    """{unit: {thing: (value, rounding)}} of the same quantity from elsewhere, and from whom: what is settled already, and what a
    source that names its units says about a part of these things."""
    names = {squashed(n): n for n in things}
    own = {names[squashed(t["want"]["of"])]: (t["value"], t["rounding"]) for t in heard.true().values()
           if _about(t["want"]) == _about(d) and squashed(t["want"]["of"]) in names}
    if len(own) >= ENOUGH or not things:
        return {d["unit"]: own}, []
    chosen = random.Random(0).sample(sorted(names), min(SAMPLE, len(names)))
    spelled = {names[n]: names[n] for n in chosen} | {names[n].lower(): names[n] for n in chosen}
    for other in sources.permitted(heard):
        s = sources.all[other]
        if other == name or not getattr(s, "says_units", False):
            continue
        how = meaning(sources, heard, case, other, d, control)
        read = s.read(sources.through(case, other, control, heard), sorted(spelled), [how["field"]], d["when"])[how["field"]] if how else {}
        out = {d["unit"]: {}}
        for n, xs in read.items():
            if len({x.item for x in xs}) > 1:                                  # several things go by this name
                continue
            for u in {x.unit for x in xs}:
                here = [x for x in xs if x.unit == u]
                if len(here) == 1:
                    out.setdefault(u, {})[spelled[n]] = here[0].value, rounding(here[0].text)
        if any(len(p) >= ENOUGH for p in out.values()):
            heard.case.learn(TRUST + other, heard.counts(other), "inferred", "EIC")
            out[d["unit"]] |= own
            return out, [other]
    return {d["unit"]: own}, []


def agreement(said, t):
    """The share of what a source said that agrees with a settled fact, as near as both are printed or as the owner said is near enough."""
    near = [abs(v - t["value"]) <= max(t["want"]["within"] or 0, (e + t["rounding"]) * (1 + 1e-9)) for v, e in zip(said["values"], said["rounding"])]
    return sum(near) / len(near)


# ---- what holds afterwards

def renew(case, heard, source):
    """Put a source's record in a case. When it got worse, everything that rested on the old one falls and is weighed again."""
    now, held = heard.counts(source), case.claims(TRUST + source)
    if held and held[-1].value != now:
        said = [c for c in case.claims() if c.name.startswith(SAID) and c.source == source]
        case.learn(TRUST + source, now, "inferred", "EIC")
        for c in said:                                     # what it said is still what it said
            case.learn(c.name, c.value, c.kind, source, [LOOK + c.name.split(":")[1], TRUST + source])


def settle(case, heard, name, value, source, record):
    """A better word on a fact than any report: the owner's, or a trial of EIC's own. Every source is held to it."""
    want = case.value(LOOK + name)
    case.learn(name, value, "measured", source)
    if not want:
        return []
    key = f"{squashed(want['of'])}|{_about(want)}"
    t = dict(want={**want, "private": False}, value=float(value), rounding=rounding(str(value)))
    if not want["private"]:
        heard.case.learn("true:" + key, t, "measured", source)
    wrong = []
    for c in case.claims():
        if c.name.startswith(f"{SAID}{name}:"):
            share = agreement(c.value, t)
            worse = share < 1
            heard.judge(c.source, key, share, source)
            if worse:
                case.withdraw(c.name, f"{source} found {value}")
                wrong.append(c.source)
    for s in wrong:
        for id in record.cases():
            if id != HEARD:
                renew(record.open(id), heard, s)
    return wrong


def discredit(record, heard, source, why, owner):
    """The owner's word that a source is not to be believed. Everything that came from it falls, in every piece of work."""
    heard.case.learn("barred:" + source, why, "measured", owner)
    for id in record.cases():
        case = record.open(id)
        for c in case.claims():
            if c.source == source and (c.name.startswith((SAID, "read:"))):
                case.withdraw(c.name, why)
        if case.claims(TRUST + source):
            case.withdraw(TRUST + source, why)


def concluded(question, case, state, course):
    """Write down what came of it, resting on what was said, so that it falls with it."""
    rests, facts, true = [], {}, question.heard.true()
    for f in question.facts:
        b, r = state.view.beliefs[f], state.reports[f]
        rests += [LOOK + f, *(f"{SAID}{f}:{x.source}" for x in r), *(TRUST + x.source for x in r)]
        top = b.top
        facts[f] = dict(matters=bool(state.view.matters[f]), known=top is not None and b.other == 0 and len(b.groups) == 1,
                        likely=[dict(values=list(v), chance=round(p, 3)) for v, p in sorted(b.groups, key=lambda g: -g[1])], else_=round(b.other, 3),
                        said_by=[x.source for x in r], no_answer={s: why for (s, g), (why, _) in question.failed.items() if g == f})
        if facts[f]["matters"]:                           # an open gap says what would close it
            want = question.want[f]
            alike = want and [t for t in true.values() if _about(t["want"]) == _about(want)]
            facts[f]["would_settle"] = [f"a measurement of {f}"] + ([] if want and want["private"] else ["another permitted source that has it"]) + \
                (["measured values of the same quantity for other things, to try the sources on"] if want and not alike else [])
        if r and question.settled(case, f) is None:
            upon = [LOOK + f, *(f"{SAID}{f}:{x.source}" for x in r), *(TRUST + x.source for x in r)]
            old = [c for c in case.claims(f) if c.kind == "inferred"]
            if top[1] > 0.5:                              # likelier than everything else together
                best = max((x for x in r if set(x.values) & set(top[0])), key=lambda x: x.right)
                v = next(v for v in best.values if v in top[0])
                v = int(v) if v == int(v) and abs(v) < 2 ** 53 else v
                if [c.source for c in old] not in ([], ["EIC"]):
                    case.withdraw(f, "weighed again")
                case.learn(f, v, "inferred", "EIC", upon)
            else:                                         # it stays a conflict that anyone can see
                if old:
                    case.withdraw(f, "weighed again")
                for x in r:
                    case.learn(f, x.values[0], "inferred", x.source, upon)
    return rests, facts


class Seeker:
    """Gives the loop a route to a fact that was described but that nobody has: see `work.Ability`."""

    def __init__(self, sources, heard):
        self.sources, self.heard = sources, heard

    def abilities(self, case):
        return [Ability(f"look for {c.name[len(LOOK):]}", "03", (c.name[len(LOOK):],), {c.name: TRUE},
                        lambda k, control, n=c.name[len(LOOK):]: self._look(k, n, control), 4,
                        also=(f"{SAID}{c.name[len(LOOK):]}:*", TRUST + "*", "no answer:*")) for c in case.claims() if c.name.startswith(LOOK)]

    def _look(self, case, name, control):
        q = Question(self.sources, self.heard, name)
        part = control.part(0.6)
        course, state = q.go(case, part)
        concluded(q, case, state, course)


class Joined:
    """Several makers of abilities as one, for `Work`."""

    def __init__(self, *makers):
        self.makers = makers

    def abilities(self, case):
        return [a for m in self.makers for a in m.abilities(case)]


def decide(record, sources, heard, case, name, options, facts, least, price, accept, control):
    """Choose among options, looking for whatever could change the choice for as long as that is worth it."""
    choice = Choice(options, least)
    for f in choice.facts:
        if f in facts and isinstance(facts[f], dict):
            case.learn(LOOK + f, wanted(**facts[f]), "measured", "owner")
        elif f in facts:
            case.learn(f, facts[f], "measured", "owner")
        elif case.status(f) != TRUE and not case.value(LOOK + f):
            raise ValueError(f"nothing says what {f} is")
    q = Question(sources, heard, name, choice, price, accept)
    course, state = q.go(case, control)
    rests, told = concluded(q, case, state, course)
    d = state.doubt
    out = dict(choice=d.choice, wrong=round(d.wrong, 3), loss=d.loss, why=q.verdict if course.met or course.why == "no step is left to try" else course.why,
               steps=course.steps, facts=told, left_alone=[f for f in q.facts if q.settled(case, f) is None and not told[f]["said_by"]
                                                           and not told[f]["no_answer"]])
    case.learn("decision:" + name, {k: out[k] for k in ("choice", "wrong", "why", "facts")}, "inferred", "EIC", [*rests, *(f for f in q.facts if case.claims(f))])
    return out
