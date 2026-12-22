"""Letting a result go, or holding it.

A result goes to one person at one place, as one outside effect: with leave, once, read back, and with a duty to hear
how it did. Before that everything it depends on is looked at again, in UBSRL's four states, and only `true` lets it
go. What is held says why and what would lift it. The text that was held is not kept a second time.

What is delivered is a file that works by itself: the module, with what a user of it must know written above it.
"""
import ast
from dataclasses import dataclass
import hashlib
import re

from ..foundation import rules  # noqa: F401  (puts 07_Workspace on the import path)
from translator.logic import TRUE, evaluate
from .steps import steps, told

RULE = "live & finished & ~forbidden & receiver_may_see & place_fits & sources_may_go & opens"
WHY = dict(live="the case is paused, stopped or closed", finished="it is not finished", forbidden="it comes close to something you told EIC never to do",
           receiver_may_see="the receiver has no access to this case", place_fits="the privacy you set, or left open, does not allow that place",
           sources_may_go="it rests on a source this person may not see, or nobody said who may", opens="the file cannot be opened as what it is meant to be")
STATES = {"not started": "nothing was made yet", "changed": "your answers changed after it was made", "stopped": "the work was stopped before the end",
          "impossible": "it was shown that it cannot be done", "not found": "no result was found", "fails in use": "it does not stand what happens in real use",
          "unchecked": "the separate check has not run", "fails the check": "the separate check says it does not hold", "turned down": "you turned it down",
          "waiting": "you have not said yes to it yet"}


@dataclass(frozen=True)
class Place:
    """Where results can go. `readers`: everyone who can read there, or None for anybody at all."""
    port: object                  # see foundation/effects.py
    readers: tuple = None
    local: bool = False           # it stays on this computer


def fits(place, private, to, allowed):
    """Whether a place agrees with how private the case is: true, false, or None when the person has not said."""
    if place.readers is not None and to not in place.readers:
        return False
    if private == "open":
        return True
    if place.readers is None or not set(place.readers) <= set(allowed):
        return False                                   # somebody could read it there who may not see it
    return True if place.local or private == "inside" else False if private == "closed" else None


def may_go(claims, to, owner):
    """Whether every source something rests on may be shown to this person. One that nobody spoke about is unknown."""
    if to == owner:
        return True
    found = True
    for c in claims:
        if isinstance(c.value, dict) and "rights" in c.value:
            rights = [x.strip() for x in (c.value["rights"] or "").split(",") if x.strip()]
            if rights and "anyone" not in rights and to not in rights:
                return False
            found = found if rights else None
    return found


def judged(facts, state):
    """(may it go, the reasons why not)."""
    if evaluate(RULE, facts) == TRUE:
        return True, []
    out = []
    for name, says in WHY.items():
        if evaluate(f"~{name}" if name == "forbidden" else name, facts) != TRUE:
            out.append(STATES.get(state, says) if name == "finished" else says)
    return False, out


def comment(text=""):
    """Text as lines a program never runs, whatever characters it holds."""
    return "\n".join(("# " + re.sub(r"[^\S ]|[\x00-\x1f\x7f]", " ", line)).rstrip() for line in str(text).splitlines() or [""])


def package(design, report, conditions, sources):
    """(the mark this result goes by, the file as it is delivered). It names no words of the request, which may be private."""
    checked = "; ".join(", ".join(f"{n} {k}" for k, n in c["sizes"].items()) for c in report.get("checked") or ())
    parts = [f"{design['name']}, made and checked by EIC.", "", *told(design)]
    parts += ["", "It holds only if:", *(f"- {x}" for x in steps(design, report["only_if"])["only_if"])] if report.get("only_if") else []
    parts += ["", "Given up to get here:", *(f"- {x}" for x in [*(report.get("lost") or ()), *report["gone"]])] if report.get("lost") or report.get("gone") else []
    parts += ["", "Checked in every situation with " + checked + ". Larger ones are not proven."] if checked else []
    parts += ["You said there will be more than was checked: " + ", ".join(f"{n:,} {k}" for k, n in report["beyond"].items())] if report.get("beyond") else []
    parts += ["", "When it has been used, tell EIC whether it worked and whether any of this happened:", *(f"- {x}" for x in conditions)]
    parts += ["", "Rests on: " + ", ".join(sources)]
    body = report["module"]
    mark = hashlib.sha256("\n".join([*parts, body]).encode()).hexdigest()[:10]
    return mark, "\n".join(comment(p) for p in [f"Result {mark}", *parts]) + "\n\n" + body


def opens(text):
    try:
        return bool(ast.parse(text).body)
    except (SyntaxError, ValueError):
        return False
