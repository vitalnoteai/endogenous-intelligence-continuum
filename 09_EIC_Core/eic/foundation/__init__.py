"""The foundation of EIC: one record, one loop, and the means to make abilities it does not have yet."""
from .effects import Outside
from .keeping import Library, reflect
from .loop import Control
from .making import abilities
from .operate import operate
from .record import Record
from .rules import TRUE
from .systems import load
from .work import Work

OWN = "EIC itself"


class EIC:
    """What everything outside the foundation talks to."""

    def __init__(self, path=":memory:", outside=None):
        """outside: ports by action, for what EIC may be allowed to change (see effects.py)."""
        self.record = Record(path)
        self.outside = Outside(self.record, outside or {})
        self.own = self.record.open(OWN)
        self.library = Library(self.own)

    def ask(self, id, description, words="", source="owner"):
        """Start a piece of work, or tell an open one something new. What rested on the old word is done again."""
        case = self.record.open(id, words)
        case.learn("asked", description, "measured", source)
        return case

    def pursue(self, id, effort=400000, seconds=120.0, learn=True):
        """Work on a case until its targets are met or a limit is reached, then on what the work taught EIC."""
        case, control = self.record.open(id), Control(effort, seconds)
        work = Work(abilities(self.library), ["answer"])
        course = work.go(case, control)
        if course.met:
            design = case.value("design")
            if learn and design["method"]:
                reflect(self.own, design["method"], load(case.value("system")), Control(effort, seconds),
                        [k.split()[-1] for k in design["kept"]])
        return dict(met=course.met, why=course.why, steps=work.done, effort=control.spent,
                    answer=case.value("answer"), question=case.value("question"))

    def operate(self, id, live, aims, effort=2000, seconds=120.0, watch=0):
        """Carry a finished design out in the live system it was made for, until the aims hold there.

        Every step needs a grant from the owner: `eic.outside.grant(id, owner, "move", move name, seconds, uses)`.
        """
        case = self.record.open(id)
        if case.status("answer") != TRUE:
            return dict(met=False, why="there is no finished design to carry out", steps=[], found=[], waiting_for=[])
        system = load(case.value("as_found") or case.value("design")["system"])
        return operate(case, system, live, self.outside, aims, Control(effort, seconds), watch)
