"""The 28 dimensions of a request, as Cody's architecture of 22 December 2026 names them (page 4), and where the picture holds each.

They are places to look and no questionnaire. A dimension is looked at when the request touches it: something is said or found
about it, or a guess about it could still change the result. `inspect` says for each whether it is said, guessed, open or not
touched, so that a missing one is seen and none is claimed to be known. What each setting means is in questions.py.
"""
from .questions import BY_ID
from .shared import FOUND, IMPLIED
from .store import UNSURE

SAID, GUESS, OPEN, REST = "known", "guessed", "open", "not touched"
ROWS = (       # name, what is held, the settings that hold it
    ("Input meaning", "Original input and revision", ("kind",)),
    ("Intent", "Action and evidence", ("want", "outcome")),
    ("Purpose", "Desired change and reason", ("why", "change", "purposes", "ambitions")),
    ("Origin", "Trigger and prior state", ("trigger", "about", "since")),
    ("Underlying problem", "Failure and dependencies", ("wrong", "threat")),
    ("User understanding", "Skills, language, tools", ("level", "language", "expert", "know", "role", "asker", "tools", "learner", "duties", "grasp")),
    ("Current state", "Known facts at the cutoff", ("now", "tried")),
    ("Desired state", "Target and deadline", ("goals", "deadline")),
    ("Unrecognized needs", "Missing prerequisites", ()),
    ("Application", "Next user operation", ("use", "operator")),
    ("Environment", "Place, device, access", ("setting", "access", "where", "workplace", "events", "field")),
    ("Stakeholders", "Who bears the effect", ("receiver", "served", "sides", "fragile")),
    ("Dependencies", "Requirements and conflicts", ("fits", "means", "equipment")),
    ("Constraints", "Limits and preferences", ("rules", "money", "bound", "standards", "keep")),
    ("Time", "Delay, expiry, urgency", ("deadline", "lasts", "review", "effort", "ahead")),
    ("Consequences", "Severity and recovery", ("worst", "undo", "safe")),
    ("Tradeoffs", "Competing priorities", ("clash", "speed", "price", "simple", "options", "risk")),
    ("Authority", "Scope and valid grants", ("act", "steps", "minutes", "forbid", "private", "asking")),
    ("Uncertainty", "Disagreement and gaps", ()),
    ("Interpretations", "Alternate intended uses", ()),
    ("Output suitability", "Format and precision", ("form", "detail", "words", "tone", "present")),
    ("Usability", "Check actual use", ()),
    ("Downstream effects", "Later effects and burdens", ("touches", "scale", "counts")),
    ("Opportunity", "Better feasible routes", ("swap", "new")),
    ("Success criteria", "Required proof", ("done", "proof", "reject", "against", "sure", "accept", "judge")),
    ("Outcome verification", "Observed result and timing", ()),
    ("Adaptive understanding", "Corrections and impact", ()),
    ("Experiential learning", "Reuse and retention", ("memory",)),
)


def _worked_out(name, picture, rehearsal, extra):
    """What the dimensions hold that no setting holds: they come out of the rehearsal, the case or earlier use."""
    case = picture.case
    if name == "Unrecognized needs":
        return [p["part"] for p in rehearsal.parts()]
    if name == "Uncertainty":
        return [BY_ID[c["setting"]].short + " is challenged" for c in rehearsal.challenges] + [BY_ID[k].short + " is read in two ways" for k in picture.held() if k in BY_ID and picture.status(k) == "conflict"]
    if name == "Interpretations":
        return [f"{BY_ID[id].short}: the likely answers lead to different results" for _, id, worst in rehearsal.worth_asking() if worst > extra["part"]
                and ((e := picture.best(id)) is None or e.how in (IMPLIED, FOUND))]
    if name == "Usability":
        r = case.value("review")
        return [f"A draft was rehearsed, {len(r['back'])} things to go back to"] if r else []
    if name == "Opportunity":
        return [o["basis"] for o in picture.offers()]
    if name == "Outcome verification":
        o = case.value("outcome")
        return [dict(yes="It worked", partly="It partly worked", no="It did not work")[o["worked"]]] if o else []
    if name == "Adaptive understanding":
        c = case.value("changed")
        return [f"Last change: {', '.join(BY_ID[k].short for k in c['settings'] if k in BY_ID)}"] if c and any(k in BY_ID for k in c["settings"]) else []
    if name == "Input meaning":
        return [f"{len(case.value('messages') or [])} message(s) kept word for word, revision {case.rev}"]
    if name == "Experiential learning":
        old = sorted({e.basis for e in picture.held().values() if e.by == "earlier requests"})
        return old
    return []


def inspect(picture, rehearsal, part):
    """The 28 dimensions as they stand: number, name, what is held, state, and the entries behind it."""
    held, out = picture.held(), []
    split = {id for _, id, worst in rehearsal.worth_asking() if worst > part}
    for i, (name, holds, settings) in enumerate(ROWS, 1):
        here = [(k, held[k]) for k in settings if k in held and held[k].value != UNSURE]
        worked = _worked_out(name, picture, rehearsal, dict(part=part))
        guesses = [k for k in settings if k not in held and rehearsal.guess(k)[0] is not None]
        sure = [k for k, e in here if e.how not in (IMPLIED, FOUND)]
        state = SAID if sure or worked and name not in ("Uncertainty", "Interpretations", "Unrecognized needs") else GUESS if here or worked and name == "Unrecognized needs" \
            else OPEN if worked or any(k in split for k in guesses) else GUESS if guesses else REST
        if name in ("Uncertainty", "Interpretations"):
            state = OPEN if worked else REST
        out.append(dict(no=i, name=name, holds=holds, state=state, settings=[k for k, _ in here], says=[f"{BY_ID[k].short}: {picture.words(e)}" + (" (a guess)" if e.how in (IMPLIED, FOUND) else "") for k, e in here] + worked, open=[k for k in guesses if k in split]))
    return out
