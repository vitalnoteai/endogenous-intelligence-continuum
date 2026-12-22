"""Three uses EIC makes of BCSO, each with a switch of its own, so that each can be measured alone.

    search      what is said to go with a problem, as advice on which change to try next (mechanics.py)
    proposals   which unseen mechanisms may be behind a surprise, and which are likelier (mechanisms.py, rivals.py)
    checks      what belongs to a new part and nobody has looked at yet (meaning.py, probe.py)

A setting says which links a use reads and how it reads them:

    links   "as it is", "off" for none, {"targets": seed} for links whose targets are dealt out again within each relation,
            or {"scrambled": seed} for links whose sources and targets are both dealt out again
    by      "pool", over all classes at once and blind to which part is meant; "parts", through what each part of this system may be
            (binding.py); for checks also "all": every question there is, whatever BCSO says, which is what BCSO has to beat

The settings hold for the whole process and are made before anything is read. Without any, everything is as below.
"""
from functools import lru_cache

from .. import ontology
from .matching import shuffled

SEARCH, PROPOSALS, CHECKS = USES = ("search", "proposals", "checks")
WAYS = {SEARCH: ("pool", "parts"), PROPOSALS: ("pool", "parts"), CHECKS: ("pool", "parts", "all")}
AS_IT_IS, OFF = "as it is", "off"
_cards = None
_set = {u: dict(links=AS_IT_IS, by="pool") for u in USES}
_set[CHECKS]["by"] = "all"        # measured on 38 finished designs: it found all 14 real risks with 22 tries, "pool" 4 with 5


def switch(**settings):
    """Set one or more uses: switch(search="off", proposals=dict(links={"targets": 3}, by="parts")). Returns all settings before the change."""
    before, new = {u: dict(v) for u, v in _set.items()}, {}
    for use, how in settings.items():
        if use not in USES:
            raise ValueError(f"the uses are {', '.join(USES)}")
        how = dict(how) if isinstance(how, dict) and set(how) <= {"links", "by"} else dict(links=how)
        links = how.get("links", _set[use]["links"])
        if links not in (AS_IT_IS, OFF) and not (isinstance(links, dict) and len(links) == 1 and set(links) <= {"targets", "scrambled"}):
            raise ValueError(f"no such links: {links}")
        if how.get("by", "pool") not in WAYS[use]:
            raise ValueError(f"{use} goes by {', '.join(WAYS[use])}")
        new[use] = dict(_set[use], **how)
    _set.update(new)
    return before


def switch_cards(how=None):
    """What the records state about a class (cards.py), on top of the links and only where those are read by parts. Off unless switched on.

    how: None for off, else dict(deal=, seed=, relied=) as Stated in forecasts.py takes them. Returns the setting before."""
    global _cards
    before, _cards = _cards, dict(how) if how else None
    return before


def cards():
    return dict(_cards) if _cards else None


def by(use):
    return _set[use]["by"]


def graph(use):
    """The links this use may read. With the use off there are classes and no links."""
    links = _set[use]["links"]
    if isinstance(links, dict):
        (how, seed), = links.items()
        return _other(ontology.load(), how, seed)
    return ontology.load() if links == AS_IT_IS else _other(ontology.load(), OFF, 0)


@lru_cache(maxsize=32)
def _other(whole, how, seed):
    return ontology.Ontology(whole.labels, ()) if how == OFF else shuffled(whole, seed) if how == "targets" else whole.scrambled(seed)
