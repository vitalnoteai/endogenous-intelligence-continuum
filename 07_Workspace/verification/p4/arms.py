"""Registered controls. Install one vocabulary and one observation adapter per clean worker."""
from math import prod
from bridge.kit.engine import digest, need, js
from bridge.continuum.procedures import primitives, SLOTS, abstraction
from bridge.continuum.representations import local_type

ARMS = ("original","old","raw","representation","procedure","disabled","substitute",
        "restored","full","withheld","conventional")


def configure(arm, memory):
    parents = [s["program"] for s in memory["support"]]
    rule = memory["rule"]
    need(arm in ARMS and rule == abstraction(parents), "Altered library or unregistered method.")
    if arm == "original":
        return dict(prior_only=True)
    if arm == "old":
        return dict(distance=[])
    if arm == "representation":
        return dict(distance=[local_type(p) for p in parents])
    prior, template = [], None
    if arm == "procedure":
        prior = parents
    if arm == "disabled":
        # Inline each earlier fixed procedure, with no ability to fill a variable.
        prior = [dict(p) for p in parents]
    if arm == "substitute":
        # Same binding sites and encoded length, different interpretation of one fixed operator.
        pattern = dict(rule["pattern"])
        for key, options in SLOTS.items():
            v = pattern[key]
            if type(v) is not dict:
                alternatives = [x for x in options if len(js(x)) == len(js(v)) and x != v]
                if alternatives:
                    pattern[key] = alternatives[0]
                    break
        template = dict(rule, pattern=pattern)
        need(len(js(template)) == len(js(rule)) and template != rule, "Substitute not matched.")
    if arm in ("full","withheld"):
        template = rule
    if arm == "restored":
        template = abstraction(parents)
    if arm == "conventional":
        # Laplace-smoothed independent frequency model on the same sequence of previous solutions.
        def rank(p):
            likelihood = prod(1+sum(t[k] == p[k] for t in parents) for k in SLOTS)
            return (-likelihood,digest(p))
        prior = sorted(primitives(),key=rank)[:18]
    return dict(priority=prior, production=template, strict=arm in ("full","restored","withheld"))
