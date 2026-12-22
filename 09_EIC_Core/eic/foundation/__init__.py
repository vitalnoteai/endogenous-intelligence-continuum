"""The foundation of EIC: one record, one loop, and the means to make abilities it does not have yet."""
from . import discovered, mechanisms
from .effects import Outside
from .keeping import Library, reflect
from .laws import Law
from .loop import Control
from .making import abilities
from .operate import operate
from .record import Record
from .rules import TRUE, UNKNOWN
from .skills import Maker, want
from .systems import load
from .work import Work

OWN = "EIC itself"


def rules(case):
    """The rules of a case that have foreseen what its description had wrong."""
    return [Law(x["move"], (x["entry"][0], tuple(x["entry"][1])), x["text"], tuple(x["names"]), x["level"], tuple(map(tuple, x["hidden"])),
                refusal=x.get("refusal", False)) for x in case.value("rules") or () if x["supported"]]


class EIC:
    """What everything outside the foundation talks to."""

    def __init__(self, path=":memory:", outside=None):
        """outside: ports by action, for what EIC may be allowed to change (see effects.py)."""
        self.record = Record(path)
        self.outside = Outside(self.record, outside or {})
        self.own = self.record.open(OWN)
        self.library = Library(self.own)
        self.maker = Maker(self.own)

    def ask(self, id, description, words="", source="owner"):
        """Start a piece of work, or tell an open one something new. What rested on the old word is done again."""
        case = self.record.open(id, words)
        case.learn("asked", description, "measured", source)
        return case

    def pursue(self, id, effort=400000, seconds=120.0, learn=True):
        """Work on a case until its targets are met or a limit is reached, then on what the work taught EIC."""
        case, control = self.record.open(id), Control(effort, seconds)
        work = Work(abilities(self.library), ["answer"], self.maker)
        course = work.go(case, control)
        if course.met:
            design = case.value("design")
            if learn:
                self.library.suggest(case.value("conditions")["unstated"], id)
            if learn and design["method"]:
                reflect(self.own, design["method"], load(case.value("system")), Control(effort, seconds),
                        [k.split()[-1] for k in design["kept"]])
        return dict(met=course.met, why=course.why, steps=work.done, effort=control.spent,
                    answer=case.value("answer"), question=case.value("question"))

    def want(self, id, name, needs, cases, source="owner"):
        """Say that a claim is to be worked out from others, with cases of what it should come to."""
        want(self.record.open(id), name, needs, cases, source)

    def reach(self, id, target, effort=400000, seconds=60.0):
        """Work until one claim of a case is known, making the ability for it when there is none."""
        case, control = self.record.open(id), Control(effort, seconds)
        work = Work(abilities(self.library), [target], self.maker)
        course = work.go(case, control)
        return dict(met=course.met, why=course.why, value=case.value(target), steps=work.done, able=case.value("able:" + target),
                    question=None if course.met else case.value("question"), ask_next=case.value("ask next"), effort=control.spent)

    def suggested(self):
        """BCSO links EIC's own work points to, with the cases that showed each. They change nothing until approved."""
        return {c.name[5:]: c.value for c in self.own.claims() if c.name.startswith("link:") and c.source == "EIC"
                and self.own.status(c.name) == UNKNOWN}

    def approve(self, link, owner, yes=True):
        """The owner's word on a suggested link. It holds for this project; BCSO's own files are never written."""
        if link not in self.suggested():
            raise ValueError("no such suggestion")
        self.own.learn("link:" + link, yes, "measured", owner)

    def operate(self, id, live, aims, effort=2000, seconds=120.0, watch=0, trials=0):
        """Carry a finished design out in the live system it was made for, until the aims hold there.

        Every step needs a grant from the owner: `eic.outside.grant(id, owner, "move", move name, seconds, uses)`.
        """
        case = self.record.open(id)
        if case.status("answer") != TRUE:
            return dict(met=False, why="there is no finished design to carry out", steps=[], found=[], waiting_for=[])
        system = load(case.value("as_found") or case.value("design")["system"])
        return self._carry_out(case, system, live, aims, Control(effort, seconds), watch, trials)

    def examine(self, id, live, trials, effort=400000, seconds=120.0):
        """Try the description of a live system, though nothing has gone against it yet, and find rules for what it leaves out.

        Makes no design and has no aim but to find out. It makes at most `trials` steps, each under a grant from the owner.
        """
        case = self.record.open(id)
        return self._carry_out(case, load(case.value("asked")), live, [dict(reach="False")], Control(effort, seconds), 0, trials, True)

    def _carry_out(self, case, system, live, aims, control, watch, trials, doubt=False):
        known = [*discovered.kept(self.own), *(k for k in mechanisms.known() if k not in discovered.kept(self.own))]
        got = operate(case, system, live, self.outside, aims, control, watch, trials, known, doubt)
        for law in rules(case):
            discovered.keep(self.own, law, case.id)
        return got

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
