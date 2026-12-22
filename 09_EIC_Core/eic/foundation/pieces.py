"""Taking a problem apart: work on less than the whole, put the answers together, and look at the whole again.

  whole     everything at once
  parts     what has nothing to do with each other is worked on by itself
  stages    parts, and in each part one limit after another, each stage starting from what the last one came to

None of these is trusted. A design put together from pieces is a proposal like any other: it is followed through every
situation of the whole system, and when something is wrong with it the work on the whole goes on from there. So a bad way
of taking a problem apart costs time and never a wrong answer. Which way pays is for EIC to find out (see advance.py).
"""
from dataclasses import fields, is_dataclass, replace
import re

from .growth import Design, Growth, build, careful
from .split import pieces
from .systems import Unfit

WHOLE, PARTS, STAGES = FRAMES = ("whole", "parts", "stages")
SHARE = 0.5               # of the means goes into the pieces at most; the rest is for the whole


def _renamed(x, new):
    """An edit with some names changed, wherever they stand in it."""
    if isinstance(x, str):
        return re.sub(r"[A-Za-z_]\w*", lambda m: new.get(m[0], m[0]), x)
    if isinstance(x, tuple):
        return tuple(_renamed(y, new) for y in x)
    if is_dataclass(x):
        return replace(x, **{f.name: _renamed(getattr(x, f.name), new) for f in fields(x)})
    return x


def joined(system, answers):
    """The changes of several pieces as changes to the whole. What two of them made under one name gets two names."""
    out, taken = [], set()
    for piece, edits in answers:
        made, new = build(piece, edits).made, {}
        for name in made:
            if name in taken:
                stem = re.sub(r"\d+$", "", name)
                n = next(i for i in range(1, 1000) if f"{stem}{i}" not in taken and f"{stem}{i}" not in made and f"{stem}{i}" not in new.values())
                new[name] = f"{stem}{n}"
        out += [_renamed(e, new) for e in edits]
        taken |= {new.get(n, n) for n in made}
    return tuple(out)


def fine(system, control):
    g, d = Growth(), Design(system)
    return g.problem(d, g.picture(d, control)) is None


def begun(system, frame, find, control):
    """What working on the pieces came to: the changes to begin the whole with, and whether every piece was done.

    find(aims, start, control) looks for a design for one piece and returns a Found; start: changes to begin with.
    """
    answers, done, all_ = [], True, []
    whole = pieces(system)
    if len(whole) == 1 and (frame == PARTS or len(system.limits) < 2):
        return (), False, []
    todo = [p for p in whole if not fine(p, control)]
    for n, piece in enumerate(todo):
        edits, ordered = (), [replace(piece, limits=piece.limits[:k]) for k in range(1, len(piece.limits))] if frame == STAGES else []
        for m, stage in enumerate([*ordered, piece]):
            if stage is not piece and edits == () and fine(stage, control):
                continue
            wide = careful(stage)
            part = control.part(SHARE / (len(todo) - n) / (len(ordered) + 1 - m))
            got = find([wide, stage] if wide != stage else [stage], edits, part)
            control.spend(part.spent)
            all_.append(got)
            if not got.course.met:
                break
            edits = got.course.state.edits
        else:
            answers.append((piece, edits))
            continue
        done = False
    try:
        edits = joined(system, answers)
        build(system, edits)
    except Unfit:
        return (), False, all_
    return edits, done, all_
