"""Where an accepted invention does its work inside a case, and where the Inventor gets fair cases from (box 13 <-> 1-7).

An invention names its inputs by BCSO role, because signal names are shuffled for every case:

  seen(...)     {BCSO class id: this case's readings of it, as shares of its own start, ending now}
  weigh(...)    a tool that names a cause is a new sign, like a clinical sign. It changes each account's odds by
                how often it was right on unseen cases (Bayes), never by more than that record allows
  trial_on(...) the Inventor's trial for "which cause is it, from the signals alone?", on known cases

A tool that gives a number, not a cause, is kept for later inventions and does not enter a case. A tool that cannot
tell, names no account in play, or has no record on unseen cases changes nothing.
"""
from dataclasses import replace

import numpy as np

from . import grounder, inventor
from .compiler import UNKNOWN
from .contracts import Settings
from .problem_finder import BASE


def seen(roles, readings):
    """`roles`: signal -> BCSO class id or None. Signals of one role are averaged; a missing reading stays unknown."""
    found = {}
    for signal, role in sorted(roles.items()):
        values = np.array([np.nan if (v := r.signals.get(signal)) is None else v for r in readings], float)
        start = values[:BASE][~np.isnan(values[:BASE])]
        if role is None or not len(start) or start.mean() == 0:
            continue
        found.setdefault(role, []).append(values / start.mean())
    out = {}
    for role, rows in found.items():
        rows = np.array(rows)
        count = np.sum(~np.isnan(rows), axis=0)
        mean = np.where(count > 0, np.nansum(rows, axis=0) / np.maximum(count, 1), np.nan)
        out[role] = [None if np.isnan(v) else float(v) for v in mean]
    return out


def _record(tool):
    """Chance that this tool is right, from its unseen cases. One right and one wrong are added, so never certain."""
    right, judged = (tool.get("evidence") or {}).get("unseen") or (0, 0)
    return (right + 1) / (judged + 2) if judged else None


def weigh(tools, models, grounding, readings):
    now = seen({s: r.role for s, r in grounding.roles.items()}, readings)
    causes = {m.cause for m in models if m.cause != UNKNOWN}
    odds, heard = {m.cause: m.odds for m in models}, False
    for name, tool in sorted(tools.items()):
        right = _record(tool)
        try:
            said = inventor.run(tool, now) if right else None
        except (ValueError, KeyError, TypeError):
            continue
        if not isinstance(said, str) or said not in causes or len(causes) < 2:
            continue
        heard, wrong = True, (1 - right) / (len(causes) - 1)
        # "Unknown cause" says nothing about what a sign would show, so it takes the average.
        odds = {c: o * (right if c == said else 1 / len(causes) if c == UNKNOWN else wrong) for c, o in odds.items()}
    total = sum(odds.values())
    if not heard or not total > 0:
        return models
    out = []
    for m in models:
        out.append(replace(m, odds=odds[m.cause] / total))
    return tuple(sorted(out, key=lambda m: -m.odds))


def trial_on(draw, ontology, stake, *, after=10, practice=()):
    """`draw(n, seed)` gives n fresh known cases. Each is looked at `after` ticks from its onset, before any repair,
    through the Grounder's eyes: a sign that needs the true roles would be no use in a real case."""
    looked = {}

    def look(n, seed):
        if (n, seed) not in looked:
            rows = []
            for e in draw(n, seed):
                readings = [r for r in e.readings if r.tick <= e.key["onset"] + after]
                roles = grounder.ground(ontology, e.brief, stake, readings, Settings(), practice).roles
                rows.append((seen({s: r.role for s, r in roles.items()}, readings), e.key["cause"]))
            looked[n, seed] = rows
        return looked[n, seed]

    def trial(candidate, n, seed):
        out = []
        for now, cause in look(n, seed):
            got = inventor.run(candidate, now) if candidate is not None else None
            out.append(dict(seen=now, target=cause, got=got, ok=got == cause))
        return out
    return trial
