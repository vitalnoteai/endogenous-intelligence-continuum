"""Box 13 through its entry point. Every needed rule is drawn at random and is not among the starting tools."""
from pathlib import Path
import random
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic import inventor, ontology
from eic.contracts import Problem

STUCK = Problem(True, "level", "missing_tool", 3, 5.0)
BCSO = ontology.load()


def leaf(name, lag=0):
    return ["in", name, lag]


class Practice:
    """An artificial problem. `truth` is hidden: the Inventor meets it only through trial()."""
    names = ("a", "b", "c", "d")
    noise = 0.0
    roles = of = None

    def __init__(self, seed):
        self.seed, self.rng, self.asked = seed, random.Random(f"{type(self).__name__}/{seed}"), 0
        self.draw(self.rng)

    def trial(self, candidate, n, seed):
        rng = random.Random(f"{self.seed}/cases/{seed}")
        out = []
        for _ in range(n):
            self.asked += 1
            seen, right, shown = self.case(rng)
            got = None if candidate is None else inventor.run(candidate, seen)
            row = dict(seen=seen, target=shown, got=got, ok=got is not None and self.good(got, right))
            out.append(row | {k: v for k, v in (("roles", self.roles), ("of", self.of)) if v})
        return out


class Formula(Practice):
    """A quantity that depends on some of four inputs through a random formula."""
    shapes = ("a*b-c", "min(a*b,c)", "a/(b+c)", "a*b*c", "gate", "max(a,b)-c", "min(a,b)*c")

    def draw(self, rng):
        self.scale = {n: rng.uniform(0.5, 20) for n in self.names}
        a, b, c, _ = (["mul", ["const", 1 / self.scale[n]], leaf(n)] for n in rng.sample(self.names, 4))
        self.shape = rng.choice(self.shapes)
        k = ["const", rng.uniform(0.7, 1.3)]
        self.tree = {"a*b-c": ["sub", ["mul", a, b], ["mul", k, c]], "min(a*b,c)": ["min", ["mul", a, b], ["mul", k, c]],
                     "a/(b+c)": ["div", a, ["add", b, c]], "a*b*c": ["mul", ["mul", a, b], c],
                     "gate": ["add", ["gate", ["gt", a, k], b], c], "max(a,b)-c": ["sub", ["max", a, ["mul", k, b]], c],
                     "min(a,b)*c": ["mul", ["min", a, ["mul", k, b]], c]}[self.shape]
        some = [inventor.run(self.tree, self.inputs(rng)) for _ in range(400)]
        self.spread = float(np.std(some))

    def inputs(self, rng):
        return {n: self.scale[n] * rng.uniform(0.3, 1.7) for n in self.names}

    def case(self, rng):
        seen = self.inputs(rng)
        right = inventor.run(self.tree, seen)
        return seen, right, right + 0.02 * self.spread * rng.gauss(0, 1)

    def good(self, got, right):
        return abs(got - right) <= 0.1 * self.spread

    @property
    def tools(self):
        return {**{n: dict(tree=["mul", ["const", 1.0], leaf(n)]) for n in self.names},
                "sum": dict(tree=["add", leaf("a"), ["add", leaf("b"), ["add", leaf("c"), leaf("d")]]]),
                "product": dict(tree=["mul", ["const", 1.0], ["mul", leaf("a"), leaf("b")]])}


class HiddenLink(Practice):
    """Four signals over time. One drives another after a random delay, and nobody has said which."""
    def draw(self, rng):
        self.source, self.of = rng.sample(self.names, 2)
        self.delay, self.keep = rng.randrange(1, 9), rng.uniform(0.3, 0.8)
        self.gain = rng.choice((-1, 1)) * rng.uniform(0.6, 1.5)
        self.sd = 0.1

    def case(self, rng):
        series = {n: [rng.gauss(0, 1)] for n in self.names}
        for t in range(40):
            for n in self.names:
                if n == self.of:
                    push = self.gain * series[self.source][t + 1 - self.delay] if t + 1 >= self.delay else 0.0
                    series[n].append(self.keep * series[n][-1] + push + rng.gauss(0, self.sd))
                else:
                    series[n].append(0.6 * series[n][-1] + rng.gauss(0, 0.8))
        target = series[self.of][-1]
        return {n: v[-16:-1] for n, v in series.items()}, target, target

    def good(self, got, right):
        return abs(got - right) <= 3 * self.sd

    @property
    def tools(self):
        y = self.of
        return {"stays": dict(tree=leaf(y)), "fades": dict(tree=["mul", ["const", 0.9], leaf(y)]),
                "trend": dict(tree=["sub", ["mul", ["const", 2.0], leaf(y)], leaf(y, 1)])}


class HiddenKind(Practice):
    """Cases of two or three unnamed kinds, told apart only by a joint condition on the inputs."""
    def draw(self, rng):
        share = 1.0
        while share > 0.65:                  # otherwise "always say the common one" already works
            self.draw_rule(rng)
            kinds = [self.case(rng)[1] for _ in range(300)]
            share = max(map(kinds.count, kinds)) / 300

    def draw_rule(self, rng):
        a, b, c, _ = rng.sample(self.names, 4)
        self.scale = {n: rng.uniform(0.5, 20) for n in self.names}

        def cond(n, low=0.6, high=1.1):
            sides = [leaf(n), ["const", self.scale[n] * rng.uniform(low, high)]]
            return ["gt", *(sides if rng.random() < 0.5 else sides[::-1])]
        joint = [rng.choice(("and", "or")), cond(a), cond(b)]
        ratio = ["gt", ["div", leaf(a), leaf(b)], ["const", self.scale[a] / self.scale[b] * rng.uniform(0.8, 1.25)]]
        self.shape = rng.choice(("joint", "ratio", "three"))
        last = ["if", cond(c), ["label", "k2"], ["label", "k3"]] if self.shape == "three" else ["label", "k2"]
        self.tree = ["if", ratio if self.shape == "ratio" else joint, ["label", "k1"], last]

    def case(self, rng):
        seen = {n: self.scale[n] * rng.uniform(0.3, 1.7) for n in self.names}
        right = inventor.run(self.tree, seen)
        return seen, right, right if rng.random() > 0.02 else rng.choice(("k1", "k2"))

    def good(self, got, right):
        return got == right

    @property
    def tools(self):
        return {**{f"always {k}": dict(tree=["label", k]) for k in ("k1", "k2")},
                "a is high": dict(tree=["if", ["gt", leaf("a"), ["const", self.scale["a"]]], ["label", "k1"], ["label", "k2"]])}


KINDS = (Formula, HiddenLink, HiddenKind)


def invent(p, bcso=BCSO, problem=STUCK, tools=None):
    return inventor.invent(problem, p.tools if tools is None else tools, bcso, p.trial)


def rate(p, candidate, seed="fresh"):
    rows = p.trial(candidate, 300, seed)
    return sum(r["ok"] for r in rows) / len(rows)


class RoleRule(Practice):
    """Two inputs with BCSO roles. How the first acts on the target follows one real link, which the Inventor's copy of
    BCSO does not have."""
    names = ("driver", "main", "idle")

    def draw(self, rng):
        far = [k for k in BCSO.links if k.relation in inventor.ACTS_AS]
        while True:
            self.link = rng.choice(far)
            others = [k.source for k in BCSO.links if k.target == self.link.target and k.relation != "is_a"
                      and k.source not in (self.link.source, self.link.target)]
            if len(others) > 1:
                break
        self.bcso = ontology.Ontology(BCSO.labels, tuple(
            k for k in BCSO.links if {k.source, k.target} != {self.link.source, self.link.target}))
        first, second = rng.sample(others, 2)
        self.roles = dict(driver=self.link.source, main=first, idle=second, target=self.link.target)
        self.scale = {n: rng.uniform(0.5, 20) for n in self.names}
        x, m = (["mul", ["const", 1 / self.scale[n]], leaf(n)] for n in ("driver", "main"))
        k = rng.uniform(0.8, 1.2)
        self.shape = inventor.ACTS_AS[self.link.relation]
        self.tree = ["gate", ["gt", x, ["const", k]], m] if self.shape == "gate" else [self.shape, m, ["mul", ["const", k], x]]
        self.spread = float(np.std([self.case(rng, 0)[1] for _ in range(400)]))

    def case(self, rng, noise=0.02):
        seen = {n: self.scale[n] * rng.uniform(0.3, 1.7) for n in self.names}
        right = inventor.run(self.tree, seen)
        return seen, right, right + (noise * self.spread * rng.gauss(0, 1) if noise else 0)

    good = Formula.good

    @property
    def tools(self):
        return {n: dict(tree=["mul", ["const", 1.0], leaf(n)]) for n in self.names}


# --- the box, branch by branch -------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_old_tools_fail_the_new_one_works_unseen_and_removal_brings_failure_back(kind):
    p = kind(101)
    claim = invent(p)
    made, proof = claim.statement, claim.statement["evidence"]
    assert made["form"] == dict(Formula="tool", HiddenLink="link", HiddenKind="class")[kind.__name__] or \
        (kind is Formula and made["form"] == "rule")
    assert set(p.tools) <= set(proof["fair_try"]) and {"nothing", *p.tools} <= set(proof["removed"])
    assert rate(p, made) >= 0.8                                       # cases the Inventor never asked for
    assert all(rate(p, t) < 0.8 for t in [None, *p.tools.values()])   # the same cases without it
    assert claim.before is None


def test_the_link_found_is_the_hidden_one():
    p = HiddenLink(102)
    link, = invent(p).statement["record"]["links"]
    assert (link["source"], link["target"], link["delay"], link["falls"]) == (p.source, p.of, p.delay, p.gain < 0)


def test_a_tool_that_already_works_is_returned_for_use():
    p = Formula(103)
    claim = invent(p, tools={**p.tools, "right one": dict(tree=p.tree)})
    assert claim.statement["form"] == "existing" and claim.statement["name"] == "right one" and claim.before == 1.0


def test_a_fair_try_includes_fitting_the_old_tool_to_this_problem():
    p = Formula(103)
    wrong_size = inventor._with(p.tree, iter([t[1] * (1.5 if i % 2 else 0.7) for i, t in enumerate(inventor._parts(p.tree, "const"))]))
    assert rate(p, dict(tree=wrong_size)) < 0.8
    claim = invent(p, tools={"old": dict(tree=wrong_size)})
    assert claim.statement["name"] == "old, refitted" and rate(p, claim.statement["tool"]) >= 0.8


def test_a_tool_that_could_not_be_tried_is_returned_not_replaced():
    p = Formula(103)

    def trial(candidate, n, seed):
        return [dict(r, ok=None, got=None) if candidate == "opaque" else r
                for r in p.trial(None if candidate == "opaque" else candidate, n, seed)]
    claim = inventor.invent(STUCK, {"opaque": "opaque"}, BCSO, trial)
    assert claim.statement["name"] == "opaque" and claim.statement["tried"] == "not settled"


@pytest.mark.parametrize("problem", [Problem(None, None, "missing_tool", None, None), Problem(True, "level", None, 1, 2.0),
                                     Problem(True, "level", "missing_facts", 1, 2.0),
                                     Problem(True, "level", "impossible", 1, 2.0)])
def test_other_problems_are_not_for_the_inventor(problem):
    p = Formula(104)
    assert invent(p, problem=problem) is None and p.asked == 0


# --- honest failure ----------------------------------------------------------------
class Chance(Formula):
    """The target has nothing to do with the inputs, so equal inputs contradict each other."""
    def case(self, rng):
        seen, _, _ = super().case(rng)
        right = rng.gauss(0, self.spread)
        return seen, right, right


class OutOfReach(Formula):
    """A fast wave: no operator can make it."""
    def case(self, rng):
        seen = self.inputs(rng)
        right = self.spread * float(np.sin(40 * seen["a"] / self.scale["a"]))
        return seen, right, right


class Constant(Formula):
    def inputs(self, rng):
        return dict.fromkeys(self.names, 1.0)

    def case(self, rng):
        right = rng.uniform(0, 1)
        return self.inputs(rng), right, right

    def draw(self, rng):
        super().draw(rng)
        self.spread = 0.3


@pytest.mark.parametrize("kind", [Chance, OutOfReach, Constant])
def test_no_claim_when_no_rule_can_be_had(kind):
    assert invent(kind(105)) is None


def test_too_few_cases_give_no_claim():
    p = Formula(106)
    assert inventor.invent(STUCK, {}, BCSO, lambda c, n, seed: p.trial(c, min(n, 20), seed)) is None


def test_a_rule_that_only_repeats_what_it_was_shown_is_not_unseen_evidence():
    p = Formula(107)
    assert inventor.invent(STUCK, {}, BCSO, lambda c, n, seed: p.trial(c, n, "always the same")) is None


def test_unknown_inputs_stay_unknown_and_untrusted_signals_are_not_used():
    p = HiddenLink(108)
    made = invent(p).statement
    seen = p.trial(None, 1, "x")[0]["seen"]
    assert inventor.run(made, seen) is not None
    assert inventor.run(made, {**seen, p.source: None}) is None
    assert inventor.run(made, {**seen, p.source: [float("nan")] * 15}) is None
    distrust = Problem(True, "level", "missing_tool", 3, 5.0, untrusted=(p.source,))
    assert invent(p, problem=distrust) is None


def test_same_seed_same_claim():
    assert invent(HiddenKind(109)) == invent(HiddenKind(109))


# --- the bounded form and the analogy --------------------------------------------------
@pytest.mark.parametrize("tree", [["eval", "x"], ["in", "a"], ["const", float("inf")], "a", [], ["add", ["label", "k"], leaf("a")],
                                  ["in", "a", 99], [["in"], leaf("a"), leaf("a")]])
def test_anything_outside_the_form_is_refused(tree):
    with pytest.raises(ValueError):
        inventor.run(tree, dict(a=1.0))


def test_a_tree_cannot_grow_without_limit():
    tree = leaf("a")
    for _ in range(40):
        tree = ["add", tree, leaf("a")]
    with pytest.raises(ValueError):
        inventor.run(tree, dict(a=1.0))


def recall(bcso, seed, n=120):
    """How often the relation of a real link comes first when only its surroundings are seen."""
    find = inventor.Analogy(bcso)
    links = random.Random(seed).sample(find.links, n)
    return sum(bool(r := find.relations(k.source, k.target)) and r[0][1:3] == (k.relation, False) for k in links) / n


def test_analogy_reads_structure_not_names_and_dies_when_links_are_scrambled():
    unnamed = ontology.Ontology({i: "" for i in BCSO.labels}, BCSO.links)
    k = next(k for k in BCSO.links if k.relation == "BCSOR:018")
    found = inventor.Analogy(BCSO).relations(k.source, k.target)
    assert found and found == inventor.Analogy(unnamed).relations(k.source, k.target)
    home = {inventor._modules()[k.source], inventor._modules()[k.target]}
    assert all(not home & {inventor._modules()[x.source], inventor._modules()[x.target]} for *_, x in found)
    assert recall(BCSO, 7) > 2 * recall(BCSO.scrambled(7), 7)


def test_roles_give_the_claim_its_analogies_and_dependencies():
    p = RoleRule(110)
    claim = invent(p, p.bcso)
    assert claim.statement["like"]["driver"] and claim.statement["evidence"]["hinted"]
    assert p.roles["target"] in claim.depends_on and set(claim.depends_on) <= set(p.roles.values())


if __name__ == "__main__":
    # Development measurement: python3 tests/test_inventor.py FIRST LAST
    import time
    first, last = int(sys.argv[1]), int(sys.argv[2])
    for kind in (*KINDS, RoleRule, Chance, OutOfReach):
        for arm in ("bcso", "scrambled") if kind is RoleRule else ("bcso",):
            worked, reused, false, looked, spent, misses = 0, 0, 0, [], time.time(), []
            for s in range(first, last):
                p = kind(s)
                bcso = getattr(p, "bcso", BCSO)
                claim = invent(p, bcso.scrambled(s) if arm == "scrambled" else bcso)
                if claim and claim.statement["form"] == "existing":
                    reused += 1
                elif claim and rate(p, claim.statement) >= 0.8:
                    worked += 1
                    looked.append(claim.statement["evidence"]["features"])
                    if kind is HiddenLink:
                        found = {(x["source"], x["delay"]) for x in claim.statement["record"]["links"]}
                        false += found != {(p.source, p.delay)}
                elif claim:
                    false += 1
                else:
                    misses.append((s, getattr(p, "shape", "")))
            print(kind.__name__, arm, dict(worked=worked, reused=reused, wrong=false, none=misses, of=last - first,
                  features=float(np.median(looked)) if looked else None, seconds=round((time.time() - spent) / (last - first), 1)),
                  flush=True)
