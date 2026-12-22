"""When nothing EIC has can settle a claim, make what can, and go back to the step that was held up.

The loop finds the gap; this only answers it. A claim nobody can settle is "wanted" with the claims it is to be worked
out from and cases of what it should come to. A procedure kept from earlier work is tried first, by what it does and
not by its name. Only if none fits is a new one made. What was made serves the case at once. For later work it is kept as
provisional until cases that had no part in making it bear it out: some set aside here, or those of other work. While
another way that fits every case would answer differently, it stays provisional. A case that shows it wrong takes it out,
and everything that was built on it.
"""
from .procedure import compiled, make, runner, sort_of
from .rules import FALSE, TRUE
from .work import Ability

WANT, ABLE, SKILL = "want:", "able:", "skill:"
MADE = "ways made"
PROVISIONAL, BORNE_OUT = "provisional", "borne out by cases that had no part in making it"


class Maker:
    def __init__(self, own, share=0.6):
        self.own, self.share = own, share

    def kept(self):
        return {c.name[len(SKILL):]: c.value for c in self.own.claims() if c.name.startswith(SKILL) and self.own.status(c.name) == TRUE}

    def abilities(self, case):
        out = []
        for c in case.claims():
            if not c.name.startswith(WANT):
                continue
            name = c.name[len(WANT):]
            if case.status(ABLE + name) != FALSE:            # it failed on these very cases: only new ones are a reason to try again
                out.append(Ability(f"make a way to work out {name}", "06-07", (ABLE + name,), {WANT + name: TRUE},
                                   lambda k, control, n=name: self._make(k, n, control), 8, also=("question", "ask next")))
            out.append(Ability(f"work out {name}", "07", (name,), {ABLE + name: TRUE, **{n: TRUE for n in c.value["needs"].values()}},
                               lambda k, control, n=name: self._use(k, n), also=(ABLE + name,)))
        return out

    def _make(self, case, name, control):
        want = case.value(WANT + name)
        cases = [(i, o) for i, o in want["cases"]]
        self._shown_wrong(case, name, cases)
        for id, k in self.kept().items():
            text = self._fits(k, id, cases)
            if text:
                self.own.learn(SKILL + id, k | dict(worked=sorted({*k["worked"], case.id}), standing=BORNE_OUT if case.id not in k["worked"]
                               else k["standing"]), "simulated", "EIC")
                case.learn(ABLE + name, dict(text=text, came_from=f"kept ability {id}"), "simulated", "EIC", [WANT + name])
                return
        part = control.part(self.share)
        made = make(cases, part, self.kept(), confirm=True)
        if made.text is None:
            case.learn(ABLE + name, None, "simulated", "EIC", [WANT + name])
            case.learn("question", dict(says=f"No way was found to work out {name}: {made.why}.", needs="more cases, or something else to work from",
                                        tried=made.tried), "inferred", "EIC", [WANT + name])
            return
        case.learn(ABLE + name, dict(text=made.text, came_from="built here", tried=made.tried, chosen_with=made.held_back, fresh=made.fresh,
                                     built_on=made.uses), "simulated", "EIC", [WANT + name])
        if made.ask is not None:
            case.learn("ask next", dict(about=name, input=made.ask, why="another way that fits every case gives something else here",
                                        rival=made.rival), "inferred", "EIC", [ABLE + name])
        names = sorted(cases[0][0])
        self.own.learn(SKILL + self._free(),
                       dict(text=made.text, names=names, sorts=[sort_of(cases[0][0][n]) for n in names], gives=sort_of(cases[0][1]),
                            worked=[case.id], made_for=[case.id, name], built_on=made.uses, scope="this project",
                            standing=BORNE_OUT if made.fresh and made.ask is None else PROVISIONAL, rival=made.rival),
                       "simulated", "EIC", [SKILL + u for u in made.uses])

    def _free(self):
        """A name never used before, so that nothing written with an old one can come to mean something else."""
        n = self.own.value(MADE, 0) + 1
        self.own.learn(MADE, n, "measured", "EIC")
        return f"way{n}"

    def _shown_wrong(self, case, name, cases):
        """Take out what was made for this very claim when its cases now say otherwise. What was built on it falls with it."""
        tools = compiled(self.kept())
        for id, k in self.kept().items():
            if k.get("made_for") != [case.id, name] or k["names"] != sorted(cases[0][0]):
                continue
            try:
                f = runner(k["text"], k["names"], tools)
                wrong = [i for i, o in cases if f(**i) != o]
            except (OverflowError, TypeError, IndexError, KeyError):
                wrong = [cases[0][0]]
            if wrong:
                self.own.withdraw(SKILL + id, "a later case shows it wrong")
                self.own.learn(f"against:{id}", dict(text=k["text"], input=wrong[0], case=case.id), "measured", "EIC")

    def _fits(self, k, id, cases):
        """The kept procedure with its places filled from these inputs so that every case comes out right; or None."""
        from itertools import permutations
        names = sorted(cases[0][0])
        tools = compiled(self.kept())
        for chosen in permutations(names, len(k["names"])):
            if [sort_of(cases[0][0][n]) for n in chosen] != k["sorts"] or len(chosen) != len(names):
                continue
            text = f"{id}({', '.join(chosen)})"
            try:
                f = runner(text, names, tools)
                if all(f(**i) == o and type(f(**i)) is type(o) for i, o in cases):
                    return text
            except (OverflowError, TypeError, IndexError, KeyError):
                continue
        return None

    def _use(self, case, name):
        want, able = case.value(WANT + name), case.value(ABLE + name)
        inputs = {p: case.value(claim) for p, claim in want["needs"].items()}
        try:
            gives = runner(able["text"], sorted(inputs), compiled(self.kept()))(**inputs)
        except (OverflowError, TypeError, IndexError):
            case.learn(ABLE + name, None, "measured", "EIC", [WANT + name])          # it cannot take what it was made for
            return
        case.learn(name, gives, "inferred", "EIC", [ABLE + name, *want["needs"].values()])


def want(case, name, needs, cases, source="owner"):
    """Say that `name` is to be worked out from other claims. needs: {input name: claim name}. cases: (inputs, result) pairs."""
    case.learn(WANT + name, dict(needs=dict(needs), cases=[[dict(i), o] for i, o in cases]), "measured", source)
