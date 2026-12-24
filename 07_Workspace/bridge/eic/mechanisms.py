"""Putting the project's other skills to work through the one request entry.

A skill is described by its own title, description, capabilities and input fields. Nothing here names
a particular skill. A request fits a skill when its data satisfies the skill's own input rules, or
when its wording matches the skill's description well enough and its fields can be filled.
"""
import json
import re
from collections import Counter

from pydantic import ValidationError

from .understand import words


def catalog():
    from .. import registry
    return {n: s for n, s in registry.SKILLS.items() if not s.run.__module__.startswith(__package__)}


def attached(text, need):
    """A JSON object supplied with the request, either separately or written inside it."""
    if isinstance(need.get("data"), dict):
        return need["data"]
    for m in re.finditer(r"\{", text):
        try:
            value, _ = json.JSONDecoder().raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(value, dict) and value:
            return value
    return None


def profile(skill):
    return set(words(" ".join([skill.name.replace(".", " ").replace("_", " "), skill.title, skill.description, *skill.capabilities])))


def spread_of(every):
    """In how many skills each word occurs. A word that few skills use says more."""
    return Counter(w for s in every.values() for w in profile(s))


def near(text, need):
    """The skill whose title a request echoes, with what it still lacks: (name, title, [field: problem]), or None.

    This only ever becomes a suggestion to the person, so a loose match does no harm.
    """
    every, asked = catalog(), set(words(text))
    spread, best = spread_of(every), None
    for name, skill in every.items():
        head, both = asked & set(words(f"{skill.title} {name.replace('.', ' ').replace('_', ' ')}")), asked & profile(skill)
        score = sum(1 / spread[w] for w in both) + sum(1 / spread[w] for w in head)
        if head and score >= 1 and len(both) >= 0.15 * len(asked) and (best is None or score > best[0]):
            best = (score, name, skill)
    if best is None:
        return None
    _, name, skill = best
    try:
        skill.inputs.model_validate(attached(text, need) or {})
        lacking = []
    except ValidationError as error:
        lacking = [".".join(map(str, e["loc"])) + ("" if e["type"] == "missing" else f" ({e['msg']})") for e in error.errors(include_input=False, include_url=False)]
    if skill.destination and not need.get("public"):
        lacking.append(f"permission to contact {skill.destination}")
    return name, skill.title, [x for x in lacking if x and x != "project"]


def record(state, name):
    return state.memo(f"skill:{name}") or {"right": 0, "wrong": 0, "words": {}}


def remember(state, name, text, good):
    r = record(state, name)
    r["right" if good else "wrong"] += 1
    for w in set(words(text)):
        r["words"][w] = r["words"].get(w, 0) + (1 if good else -1)
    state.memo(f"skill:{name}", r)


def offers(text, need, state):
    """[(skill, arguments, chance)] for skills whose inputs this request can supply, best first."""
    data, asked, out = attached(text, need), set(words(text)), []
    if data is None:
        return []
    every = catalog()
    spread = spread_of(every)
    for name, skill in every.items():
        if skill.destination and not need.get("public"):
            continue
        fields = skill.inputs.model_fields
        if not set(data) <= set(fields):
            continue
        arguments = dict(data)
        if "project" in fields and "project" not in arguments:
            arguments["project"] = state.project
        try:
            skill.inputs.model_validate(arguments)
        except ValidationError:
            continue
        own, past = profile(skill), record(state, name)
        match = sum(1 / spread[w] for w in asked & own) + 0.3 * sum(max(-1, min(3, past["words"].get(w, 0))) for w in asked) / max(1, len(asked))
        cover = len(set(data)) / max(1, len(fields))
        trust = (past["right"] + 2) / (past["right"] + past["wrong"] + 2.5)
        out.append((name, arguments, match, cover, trust))
    out.sort(key=lambda t: (-(t[2] + t[3]) * t[4], t[0]))
    return [(n, a, min(0.95, 0.4 + 0.5 * t)) for n, a, m, c, t in out]


def suited(text, need, most=3):
    """[(name, what it does and needs)]: skills whose description comes nearest to a request, for whoever plans how to go about it."""
    every, asked = catalog(), set(words(text))
    spread, out = spread_of(every), []
    for name, skill in every.items():
        both = asked & profile(skill)
        score = sum(1 / spread[w] for w in both)
        named = set(words(skill.title))
        if len(both) >= 2 and score >= 0.7 and named and named <= both and (not skill.destination or need.get("public")):      # everything its name says has to be in the request
            fields = [f"{k}{'' if f.is_required() else ' (optional)'}" for k, f in skill.inputs.model_fields.items() if k != "project"]
            out.append((score, name, f"{skill.description} Needs: {', '.join(fields)}"))
    return [(name, about) for _, name, about in sorted(out, reverse=True)[:most]]
