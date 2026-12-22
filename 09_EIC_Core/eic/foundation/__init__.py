"""The foundation of EIC: one record, one loop, and the means to make abilities it does not have yet."""
from .keeping import Library, reflect
from .loop import Control
from .making import abilities
from .record import Record
from .systems import load
from .work import Work

OWN = "EIC itself"


class EIC:
    """What everything outside the foundation talks to."""

    def __init__(self, path=":memory:"):
        self.record = Record(path)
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
