"""The foundation of EIC: one record, one loop, and the means to make abilities it does not have yet."""
import time
import uuid

from . import discovered, doubts, mechanisms, uses
from .advance import improve
from .attending import Attending
from .binding import bind
from .coordinate import Coordinator
from .duties import Duties
from .effects import Outside
from .events import Log
from .forecasts import Believing
from .keeping import Library, reflect
from .laws import Law
from .loop import Control
from .making import MUST, abilities
from .modes import CANDIDATE, MADE, READ_ONLY, Run, release
from .operate import operate
from .order import Order
from .proposals import Rules
from .record import Record
from .rules import TRUE, UNKNOWN
from .skills import Maker, want
from .sources import Joined, Heard, Seeker, Sources, decide, discredit, settle, wanted
from .systems import load
from .work import Work

OWN = "EIC itself"


def rules(case):
    """The rules of a case that have foreseen what its description had wrong."""
    return [Law(x["move"], (x["entry"][0], tuple(x["entry"][1])), x["text"], tuple(x["names"]), x["level"], tuple(map(tuple, x["hidden"])),
                refusal=x.get("refusal", False)) for x in case.value("rules") or () if x["supported"]]


def stopped_by(case, why):
    """Why a piece of work ended. When the search for a design ran out of time, effort or memory, that is the reason, and
    not that the work around it then had nothing left to do."""
    asked = case.value("question")
    return asked["why"] if isinstance(asked, dict) and asked.get("why") else "it was shown that it cannot be done" if isinstance(asked, dict) \
        and asked.get("proven") else why


TRUST = "trust in BCSO's forecasts"


def believing(system, own):
    """How likely each explanation of a surprise is beforehand, when BCSO's links are read through what the parts may be; else None."""
    if uses.by(uses.PROPOSALS) != "parts":
        return None
    return Believing(system, uses.graph(uses.PROPOSALS), (own.value(TRUST) or {}).get("bits", 0.0), uses.cards())


def earned(own, case):
    """Add what a finished case showed about BCSO's forecasts, once for each case."""
    held, shown = own.value(TRUST) or dict(bits=0.0, cases=[]), sum(x.get("shown", 0.0) for x in case.value("rules") or () if x["supported"])
    if shown and case.id not in held["cases"]:
        own.learn(TRUST, dict(bits=round(held["bits"] + shown, 3), cases=[*held["cases"], case.id]), "measured", "EIC")


class EIC:
    """What everything outside the foundation talks to."""

    def __init__(self, path=":memory:", outside=None, clock=time.time, sources=()):
        """outside: ports by action, for what EIC may be allowed to change (see effects.py).

        sources: places it may read facts from (see sources/). Without any it looks nothing up. Each also needs a grant.
        """
        self.record = Record(path)
        self.outside = Outside(self.record, outside or {}, clock)
        self.own = self.record.open(OWN)
        self.sources = Sources(sources or (), self.outside, clock)
        self.heard = Heard(self.record) if sources else None
        self.library = Library(self.own)                 # for looking at; a run gets its own copy, see modes.py

    def ask(self, id, description, words="", source="owner", stand=None):
        """Start a piece of work, or tell an open one something new. What rested on the old word is done again.

        stand: what is known to happen in use and the result has to stand, as BCSO relations (probe.UNCERTAIN, probe.HAZARD).
        """
        case = self.record.open(id, words)
        case.learn("asked", description, "measured", source)
        if stand is not None or not case.claims(MUST):
            case.learn(MUST, sorted(stand or ()), "measured", source)
        return case

    def pursue(self, id, effort=400000, seconds=120.0, learn=True, mode=None):
        """Work on a case until its targets are met or a limit is reached, then on what the work taught EIC.

        mode: what the run may read and keep of what EIC has learned, see modes.py. Without one, `learn` decides.
        The work on what it taught EIC comes out of the same effort and time.
        """
        case, control, run = self.record.open(id), Control(effort, seconds), Run(self.own, mode or (CANDIDATE if learn else READ_ONLY))
        library = Library(run.own, run=run)
        work = Work(abilities(library), ["answer"], self._maker(run))
        course = work.go(case, control)
        spent = control.spent
        if course.met and run.mode == CANDIDATE:
            design = case.value("design")
            library.suggest(case.value("conditions")["unstated"], id)
            if design["method"]:
                rest = control.part(1.0)
                reflect(run.own, design["method"], load(case.value("system")), rest, [k.split()[-1] for k in design["kept"]])
        kept = run.finish(course.met)
        case.mark("CC", "settled the budget", effort=control.spent, of=control.effort, seconds=round(time.monotonic() - control.began, 2),
                  of_seconds=round(control.seconds, 2), beside=control.account[-8:])
        if run.mode == CANDIDATE and course.met:
            case.mark("EV", "looked whether something here is of use elsewhere", kept=[n for n in kept.learned if n.startswith(MADE)], not_kept=[n for n in kept.learned if n.startswith("held:")])
        return dict(met=course.met, why=course.why if course.met else stopped_by(case, course.why), steps=work.done, effort=spent, learning_effort=control.spent - spent,
                    mode=run.mode, learned=list(kept.learned), not_kept=list(kept.conflicts), answer=case.value("answer"), question=case.value("question"))

    def _maker(self, run):
        return Joined(Maker(run.own), Seeker(self.sources, self.heard)) if self.heard else Maker(run.own)

    def fact(self, id, name, of, what, **more):
        """Say what a fact is that nobody here has: `what` of `of`, see `sources.wanted`. EIC looks for it if something rests on it."""
        self.record.open(id).learn("look:" + name, wanted(of, what, **more), "measured", "owner")

    def tell(self, id, name, value, source="owner"):
        """A fact somebody measured. Sources that said otherwise lose standing, here and in all other work. Returns which did."""
        case = self.record.open(id)
        if self.heard:
            return settle(case, self.heard, name, value, source, self.record)
        case.learn(name, value, "measured", source)
        return []

    def decide(self, id, name, options, facts=None, least=False, price=None, accept=0.0, effort=400000, seconds=120.0):
        """Choose among options whose worth is worked out from facts. EIC looks up only what could change the choice.

        options: {name: formula}. facts: {name: value, or what the fact is, see `sources.wanted`}.
        price: dict(look=, second=), what looking costs in the measure of the options. accept: chance of being wrong the owner accepts.
        """
        if not self.heard:
            self.heard = Heard(self.record)
        return decide(self.record, self.sources, self.heard, self.record.open(id), name, options, facts or {}, least, price, accept,
                      Control(effort, seconds))

    def commit(self, id, wanted, steps, ask=None, questions=3):
        """Settle on a course for something that can be done only once and not tried first, see doubts.py.

        wanted: a formula on the records that has to hold after exactly `steps` steps. ask(part, sort): somebody who can say what the
        description left out there. Without one, what it waits for comes back; answer it with `doubts.told` and ask again.
        """
        case = self.record.open(id)
        return doubts.commit(case, load(case.value("asked")), wanted, steps, ask, questions)

    def discredit(self, source, why, owner):
        """The owner's word that a source is not to be believed. What rested on it falls, in every piece of work."""
        discredit(self.record, self.heard, source, why, owner)

    def want(self, id, name, needs, cases, source="owner"):
        """Say that a claim is to be worked out from others, with cases of what it should come to."""
        want(self.record.open(id), name, needs, cases, source)

    def reach(self, id, target, effort=400000, seconds=60.0, learn=True, mode=None):
        """Work until one claim of a case is known, making the ability for it when there is none."""
        case, control, run = self.record.open(id), Control(effort, seconds), Run(self.own, mode or (CANDIDATE if learn else READ_ONLY))
        work = Work(abilities(Library(run.own, run=run)), [target], self._maker(run))
        course = work.go(case, control)
        run.finish(course.met)
        return dict(met=course.met, why=course.why, value=case.value(target), steps=work.done, able=case.value("able:" + target),
                    question=None if course.met else case.value("question"), ask_next=case.value("ask next"), effort=control.spent)

    def advance(self, seconds=1800.0, task=None, say=lambda *_: None):
        """Let EIC work on one of its own ways for a while (processor seconds), with nobody's problem at hand.

        Without a task it is how the search for designs chooses its next idea. It practises on work it sets itself. Another way is kept only when it did better, on work drawn after
        it was chosen, than the way in use. It can be released or withdrawn by name like anything else EIC made.
        """
        run = Run(self.own, CANDIDATE)
        told = improve(run.own, task or Order(), seconds, say=say)
        kept = run.finish(True, evidence=True)
        return dict(kept=told.kept, why=told.why, gap=told.gap, tried=told.tried, used=told.used, confirmed=told.confirmed, learned=list(kept.learned))

    def suggested(self):
        """BCSO links EIC's own work points to, with the cases that showed each. They change nothing until approved."""
        return {c.name[5:]: c.value for c in self.own.claims() if c.name.startswith("link:") and c.source == "EIC"
                and self.own.status(c.name) == UNKNOWN}

    def approve(self, link, owner, yes=True):
        """The owner's word on a suggested link. It holds for this project; BCSO's own files are never written."""
        if link not in self.suggested():
            raise ValueError("no such suggestion")
        self.own.learn("link:" + link, yes, "measured", owner)

    def release(self, name, owner, yes=True):
        """The owner's word that something EIC made may be used in runs that only take what is released."""
        release(self.own, name, owner, yes)

    def operate(self, id, live, aims, effort=2000, seconds=120.0, watch=0, trials=0, learn=True, mode=None):
        """Carry a finished design out in the live system it was made for, until the aims hold there.

        Every step needs a grant from the owner: `eic.outside.grant(id, owner, "move", move name, seconds, uses)`.
        """
        case = self.record.open(id)
        if case.status("answer") != TRUE:
            return dict(met=False, why="there is no finished design to carry out", steps=[], found=[], waiting_for=[])
        system = load(case.value("as_found") or case.value("design")["system"])
        return self._carry_out(case, system, live, aims, Control(effort, seconds), watch, trials, False, mode or (CANDIDATE if learn else READ_ONLY))

    def examine(self, id, live, trials, effort=400000, seconds=120.0, learn=True, mode=None):
        """Try the description of a live system, though nothing has gone against it yet, and find rules for what it leaves out.

        Makes no design and has no aim but to find out. It makes at most `trials` steps, each under a grant from the owner.
        """
        case = self.record.open(id)
        return self._carry_out(case, load(case.value("asked")), live, [dict(reach="False")], Control(effort, seconds), 0, trials, True,
                               mode or (CANDIDATE if learn else READ_ONLY))

    def _carry_out(self, case, system, live, aims, control, watch, trials, doubt, mode):
        run = Run(self.own, mode)
        served = discovered.kept(run.own)
        known = [*served, *(k for k in mechanisms.known() if k not in served)]
        got = operate(case, system, live, self.outside, aims, control, watch, trials, known, doubt, believe := believing(system, run.own))
        if believe:
            case.learn("classes", believe.said(got["events"]), "inferred", "EIC")
        for law in rules(case):
            discovered.keep(run.own, law, case.id)
        earned(run.own, case)
        run.finish(got["met"], evidence=True)             # these rules foresaw what came later, whether or not the aim was reached
        return got

    def attend(self, id, feeds, ways=(), limits=Rules(), units=None, near=None):
        """Stay with a case while time goes by: `.run(seconds)` on what this returns, or `.turn()` for a single look.

        feeds: the sources of readings, see attending.py. ways: functions that take the case's events and give a way of
        thinking, see shadow.py; without any, only what is owed is followed up. limits: the owner's, see proposals.Rules.
        Every step needs a grant from the owner.
        """
        case = self.record.open(id)
        log = Log(case, [f.name for f in feeds], units, near)
        return Attending(Coordinator(case, log, self.outside, limits, [w(log) for w in ways], uuid.uuid4().hex), feeds)

    def owed(self):
        """Every outcome that still has to be looked at, in any case, soonest first: what to go on with after a restart."""
        return Duties(self.record, self.outside.clock).open()

    def matched(self, id):
        """Which BCSO classes the parts of a case may belong to, as plain data (binding.py): several each, with odds, and "none"."""
        case = self.record.open(id)
        return case.value("classes") or bind(load(case.value("asked"))).said()

    def build_on(self, id, new, limits=(), purposes=()):
        """Start a piece of work on the system of case `id` as it turned out to be, with what EIC found in it written in.

        Only rules that foresaw what the description had wrong are used. The limits and purposes are the owner's.
        """
        found = self.record.open(id)
        description, about = discovered.written(load(found.value("as_seen")), rules(found))
        description |= dict(limits=[*description["limits"], *limits], purposes=[*description["purposes"], *purposes])
        case = self.ask(new, description, source="EIC")
        case.learn("built_on", dict(case=id, **about), "inferred", "EIC")
        return about
