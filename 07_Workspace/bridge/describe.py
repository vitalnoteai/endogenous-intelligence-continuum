"""A situation filled in on the page, written as the description EIC works on (see 09_EIC_Core/eic/foundation/FORMAT.md).

The person names the things, what can be true of them, what people can do, what may never happen and what must stay
possible. Here that is only put into another form. How to get there is EIC's work, and nothing here suggests it.
"""
import keyword
import re

from pydantic import BaseModel, Field

from .understanding import Refused

Name = Field(min_length=1, max_length=60)
MOST = 2                      # members of a kind that EIC starts with; it checks one more by itself, and says when there are more


class Thing(BaseModel):
    name: str = Name
    count: int = Field(ge=1, le=10**9)


class Fact(BaseModel):
    name: str = Name
    of: list[str] = Field(min_length=1, max_length=2)


class Is(BaseModel):
    fact: str = Name
    yes: bool = True


class Action(BaseModel):
    name: str = Name
    by: str = Name
    needs: list[Is] = Field(default_factory=list, max_length=6)
    sets: list[Is] = Field(min_length=1, max_length=6)


class Never(BaseModel):
    fact: str = Name
    other: str = Field("", max_length=60)      # another fact that may not be true at the same time; without it: two at once


class Situation(BaseModel):
    name: str = Name
    things: list[Thing] = Field(min_length=1, max_length=5)
    facts: list[Fact] = Field(min_length=1, max_length=8)
    actions: list[Action] = Field(min_length=1, max_length=12)
    never: list[Never] = Field(min_length=1, max_length=8)
    able: list[str] = Field(min_length=1, max_length=8)


def _names(given, what):
    """{the name as written: the name EIC can compute with}."""
    out = {}
    for name in given:
        name = " ".join(name.split())
        plain = re.sub(r"\W+", "_", name.lower()).strip("_")
        if not plain or plain[0].isdigit():
            raise Refused(f"“{name}” cannot be used as a name. Start it with a letter.")
        if keyword.iskeyword(plain) or plain in ("none", "true", "false"):
            plain += "_it"
        if name in out or plain in out.values():
            raise Refused(f"Two of the {what} are called “{name}”. Give each its own name.")
        out[name] = plain
    return out


def described(s):
    """(the description, how many of each there really are)."""
    things, facts = _names([t.name for t in s.things], "things"), _names([f.name for f in s.facts], "facts")
    actions = _names([a.name for a in s.actions], "actions")
    clean = lambda name: " ".join(name.split())  # noqa: E731

    def of(known, name, what):
        if clean(name) not in known:
            raise Refused(f"There is no {what} called “{name}”.")
        return known[clean(name)]
    about = {facts[clean(f.name)]: [of(things, t, "thing") for t in f.of] for f in s.facts}
    for name, kinds in about.items():
        if len(set(kinds)) != len(kinds):
            raise Refused(f"“{name.replace('_', ' ')}” is about the same thing twice. EIC needs two different things there.")
    entry = lambda f, member=lambda k: k: f"{f}[{','.join(member(k) for k in about[f])}]"  # noqa: E731

    moves = []
    for a in s.actions:
        by, used = of(things, a.by, "thing"), [of(facts, x.fact, "fact") for x in [*a.needs, *a.sets]]
        needs = [("" if x.yes else "not ") + entry(of(facts, x.fact, "fact")) for x in a.needs]
        sets = {entry(of(facts, x.fact, "fact")): str(x.yes) for x in a.sets}
        kinds = list(dict.fromkeys([by, *(k for f in used for k in about[f])]))
        # What is true of somebody is known to that one. Whoever is asked about it or changed by it has to be there.
        moves.append(dict(name=actions[clean(a.name)], params={k: k for k in kinds}, by=list(dict.fromkeys([by, *(about[f][0] for f in used)])), needs=needs, sets=sets))

    limits = []
    for n in s.never:
        f = of(facts, n.fact, "fact")
        if n.other:
            g = of(facts, n.other, "fact")
            limits.append(dict(name=f"never {clean(n.fact)} and {clean(n.other)} at once", params={k: k for k in dict.fromkeys(about[f] + about[g])}, holds=f"not {entry(f)} or not {entry(g)}"))
        else:
            first = about[f][0]
            one, two = (entry(f, lambda k, i=i: f"{k}_{i}" if k == first else k) for i in (1, 2))
            limits.append(dict(name=f"never two {clean(n.fact)} at once", params={f"{first}_1": first, f"{first}_2": first, **{k: k for k in about[f][1:]}},
                               holds=f"{first}_1 == {first}_2 or not {one} or not {two}"))
    able = [of(facts, x, "fact") for x in dict.fromkeys(s.able)]
    counts = {things[clean(t.name)]: t.count for t in s.things}
    return dict(name=clean(s.name), kinds={k: min(n, MOST) for k, n in counts.items()},
                stores=[dict(name=f, index=kinds, value="bool", held=0) for f, kinds in about.items()], moves=moves, limits=limits,
                purposes=[dict(name=f"{f.replace('_', ' ')} stays possible", each={k: k for k in about[f]}, reach=entry(f), always=True) for f in able]), counts
