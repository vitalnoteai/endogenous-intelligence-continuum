"""What one run may read of what EIC has learned, and what it may leave behind.

A run never works on EIC's own record. It works on a private copy taken when the run begins, so nothing another run
learns meanwhile changes what this one sees, and nothing this one tries shows outside it. What it learned goes back in
one step, after the result was checked, and only if its mode allows that:

    clean       nothing learned is read, and nothing is kept: the reference every gain is measured against
    read-only   what EIC knew when the run began is read, and nothing is kept
    candidate   the same is read, and what checked out is kept at the end
    released    only what the owner has released is read, and nothing is kept
"""
from collections import namedtuple
from dataclasses import replace
import hashlib
import json
import uuid

from .journal import copied, written
from .record import Record
from .rules import TRUE

CLEAN, READ_ONLY, CANDIDATE, RELEASED = MODES = ("clean", "read-only", "candidate", "released")
MADE = ("kept:", "skill:", "mechanism:", "link:", "way:", "lesson:")          # what EIC made or suggested, which an owner can release
OUT = "released:"
SETTLED, LAST = "runs settled", 200
Kept = namedtuple("Kept", "learned withdrawn conflicts")
NOTHING = Kept((), (), ())


def digest(own):
    """A mark of everything EIC has learned. Two equal marks mean that nothing was added, changed or taken away."""
    rows = [(c.name, c.value, c.kind, c.source) for c in own.claims()]
    return hashlib.sha256(json.dumps([own.rev, rows], sort_keys=True).encode()).hexdigest()


class Run:
    """One run's private copy of EIC's own case, and the way back."""

    def __init__(self, own, mode=CANDIDATE):
        if mode not in MODES:
            raise ValueError(f"a run is one of {', '.join(MODES)}")
        self.id, self.mode, self.shared = uuid.uuid4().hex, mode, own
        self.own = Record(":memory:").open(own.id)
        self.practice, self.began = [], {}
        if mode != CLEAN:
            self._copy()
        self.last = max(self.began.values(), default=0)

    def _copy(self):
        """The standing claims with their ids and what each rests on."""
        out = {c.name[len(OUT):] for c in self.shared.claims() if c.name.startswith(OUT) and c.value is True}
        self.began = copied(self.shared, self.own, lambda c: self.mode != RELEASED or c.name in out or c.name.startswith("method:") and "kept:" + c.name[7:] in out)

    def finish(self, verified, evidence=False):
        """Give back what may be kept. Only the first call counts, so an ending that is played again earns nothing twice.

        verified: the result passed its check. Without it only the cost of searching is kept, credited to nothing.
        evidence: what was learned stands on its own evidence, whatever became of the aim.
        """
        from .keeping import Library
        if self.mode != CANDIDATE:
            return NOTHING
        with self.shared.record.together():
            done = self.shared.value(SETTLED, [])
            if self.id in done:
                return NOTHING
            for found, edits in self.practice:
                Library(self.shared).practise(found if verified else unrewarded(found), edits if verified else ())
            kept = self._give() if verified or evidence else NOTHING
            if self.practice or kept != NOTHING:
                self.shared.learn(SETTLED, [*done, self.id][-LAST:], "measured", "EIC")
        return kept

    def _give(self):
        conflicts, learned, withdrawn = [], [], []
        now = {(c.name, c.source): c.id for c in self.shared.claims()}
        for c, upon in written(self.own, self.last):
            at = c.name, c.source
            if now.get(at) != self.began.get(at):               # someone else changed it since this run began
                conflicts.append(c.name)
                continue
            self.shared.learn(c.name, c.value, c.kind, c.source, upon)
            learned.append(c.name)
        still = {(c.name, c.source) for c in self.own.claims()}
        for at, id in self.began.items():
            if at not in still and now.get(at) == id and any(c.id == id for c in self.shared.claims(at[0])):
                self.shared.withdraw(at[0], "taken back by a later run")
                withdrawn.append(at[0])
        return Kept(tuple(learned), tuple(withdrawn), tuple(conflicts))


def unrewarded(found):
    """A search whose result did not hold: what it cost stays, and nothing gets credit for it."""
    return replace(found, lore=[dict(x, ways={n: [0.0, effort] for n, (_, effort) in x["ways"].items()}) for x in found.lore])


def release(own, name, owner, yes=True):
    """The owner's word that something EIC made may be used in released runs."""
    if not name.startswith(MADE) or own.status(name) != TRUE:
        raise ValueError("there is nothing kept under that name")
    if not owner or owner == "EIC":
        raise ValueError("only the owner can release it")
    own.learn(OUT + name, yes, "measured", owner, [name])
