"""What EIC makes of steps that do not do what they are said to do, and what it does with that afterwards.

The live systems here are practice, written by an engineer. The rules are not given to EIC in any form.
"""
import random
import unittest

from eic.foundation import EIC, mechanisms
from eic.foundation.discovered import form, origin, written
from eic.foundation.explore import Engine
from eic.foundation.laws import PAST, SIGHT, Law, Memory, learn
from eic.foundation.loop import Control
from eic.foundation.systems import Unfit, load
from eic.ontology import load as graph
from test_operate import Live

ONE = {"with": dict(a=0)}


def system(stores, moves, **more):
    return dict(name="x", kinds=dict(unit=1), stores=[dict(name=n, index=["unit"], value=v, held=0) for n, v in stores],
                moves=[dict(name=n, params=dict(a="unit"), by=["a"], needs=needs, sets=sets) for n, needs, sets in moves],
                limits=[], purposes=[], **more)


class Odd(Live):
    """A live system that does something else than its description says: `truth(before, after, move, memory)` has the last word."""

    def __init__(self, said, truth):
        super().__init__(said)
        self.truth, self.memory = truth, {}

    def send(self, key, target, body):
        there = {(m.name, tuple(sorted(a.items()))): t for i, t in self.e.after(self.s) for m, a in [self.e.calls[i]]}
        t = there.get((target, tuple(sorted(body["with"].items()))))
        if t is None:
            raise PermissionError("cannot be made now")
        self.made.append(target)
        self.kept[key] = body
        before, after = ({k[0]: s[i] for k, i in self.e.slot.items()} for s in (self.s, t))
        self.truth(before, after, target, self.memory)
        self.now(tuple(after[k[0]] for k in self.e.slot))
        return dict(key=key)


class Crowd(Odd):
    """The same with several members, each with a memory of its own."""

    def send(self, key, target, body):
        who = body["with"]["a"]
        there = {(m.name, a["a"]): t for i, t in self.e.after(self.s) for m, a in [self.e.calls[i]]}
        t = there.get((target, who))
        if t is None:
            raise PermissionError("cannot be made now")
        self.made.append(target)
        self.kept[key] = body
        own = {k[0]: i for k, i in self.e.slot.items() if k[1] == (who,)}
        before, after = ({n: s[i] for n, i in own.items()} for s in (self.s, t))
        self.truth(before, after, target, self.memory.setdefault(who, {}))
        t = list(t)
        for n, i in own.items():
            t[i] = after[n]
        self.now(tuple(t))
        return dict(key=key)


class Guarded(Odd):
    """Refuses a step, although its description allows it, whenever `bar(before, move, memory)` says so."""

    def __init__(self, said, bar, truth=lambda *a: None):
        super().__init__(said, truth)
        self.bar = bar

    def send(self, key, target, body):
        if self.bar({k[0]: self.s[i] for k, i in self.e.slot.items()}, target, self.memory):
            raise PermissionError("not now")
        return super().send(key, target, body)


def second_push(before, after, move, memory):
    if move == "push":
        memory["n"] = memory.get("n", 0) + 1
        after["on"] = memory["n"] % 2 == 0


def wears(before, after, move, memory):
    if move == "vent":
        memory["n"] = 0
    if move == "lift":
        memory["n"] = memory.get("n", 0) + 1
        after["torn"] = before["torn"] or memory["n"] > 2


LIGHT = system([("on", "bool")], [("push", ["not on[a]"], {"on[a]": "True"}), ("clear", ["on[a]"], {"on[a]": "False"})])
HOIST = system([("h", "0..4"), ("torn", "bool")], [
    ("lift", ["h[a] < 4"], {"h[a]": "h[a] + 1"}), ("down", ["h[a] > 0"], {"h[a]": "h[a] - 1"}), ("vent", [], {}),
    ("mend", ["torn[a]"], {"torn[a]": "False"})])


def operated(eic, id, description, live, aim, trials):
    eic.outside.ports["move"] = live
    case = eic.ask(id, description)
    case.learn("design", dict(system=description), "simulated", "test")
    case.learn("answer", True, "simulated", "test", ["design"])
    for m in description["moves"]:
        eic.outside.grant(f"{id} {m['name']}", "owner", "move", m["name"], 1000, 1000)
    return eic.operate(id, live, [dict(reach=aim, **ONE)], 400000, 40, 0, trials)


def examined(eic, description, live, trials, seconds=20.0):
    eic.outside.ports["move"] = live
    eic.ask("rig", description)
    for m in description["moves"]:
        eic.outside.grant(m["name"], "owner", "move", m["name"], 1000, 1000)
    return eic.examine("rig", live, trials=trials, seconds=seconds)


class Discovering(unittest.TestCase):
    def test_what_could_not_be_foreseen_is_written_down_and_the_aim_is_still_reached(self):
        eic = EIC()
        r = operated(eic, "light", LIGHT, Odd(LIGHT, second_push), "on[a]", 30)
        self.assertTrue(r["met"], r)
        self.assertTrue(r["missing"])

    def test_from_trials_on_a_rig_to_a_design_that_never_tears(self):
        eic = EIC()
        eic.outside.ports["move"] = live = Odd(HOIST, wears)
        eic.ask("rig", HOIST)
        for m in HOIST["moves"]:
            eic.outside.grant(m["name"], "owner", "move", m["name"], 1000, 1000)
        r = eic.examine("rig", live, trials=60)
        self.assertEqual([a["looked_at"] for a in r["abilities"]], [PAST])          # what is in sight could not explain it
        self.assertEqual([a["standing"] for a in r["abilities"]], ["supported"], r["abilities"])
        self.assertTrue([c for c in eic.own.claims() if c.name.startswith("mechanism:")])
        eic.build_on("rig", "hoist", limits=[dict(name="never torn", params=dict(u="unit"), holds="not torn[u]")],
                     purposes=[dict(name="can reach the top", each=dict(u="unit"), reach="h[u] == 4")])
        got = eic.pursue("hoist", seconds=40)
        self.assertTrue(got["met"], got)

    def test_each_trial_is_chosen_to_tell_explanations_apart_so_few_are_needed(self):
        r = examined(EIC(), HOIST, Odd(HOIST, wears), 36)
        self.assertEqual([(a["standing"], a["looked_at"]) for a in r["abilities"]], [("supported", PAST)], r["abilities"])

    def test_pure_chance_is_not_taken_for_a_rule(self):
        for seed in range(6):
            rng = random.Random(seed)
            r = examined(EIC(), LIGHT, Odd(LIGHT, lambda b, a, m, k: a.update(on=rng.random() < 0.5) if m == "push" else None), 20, 4)
            self.assertNotIn("supported", [a["standing"] for a in r["abilities"]], r["abilities"])

    def test_the_question_is_posed_another_way_when_one_way_cannot_be_answered(self):
        memory, on, seen, asked = Memory(Engine(load(LIGHT))), ("on", (0,)), [], []
        for n in range(1, 21):
            seen.append(dict(move="push", **{"with": dict(a=0)}, before={on: False}, after={on: n % 2 == 0}, said={on: [True]}))
        law = learn(memory, seen, "push", on, Control(30000, 20), note=lambda old, new, why: asked.append(str(new)))
        self.assertEqual(law.level, PAST)
        self.assertTrue(asked)

    def test_nothing_is_tried_only_to_find_out_unless_the_owner_allows_it(self):
        r = operated(EIC(), "light", LIGHT, Odd(LIGHT, lambda b, a, m, k: a.update(on=False) if m == "push" else None), "on[a]", 0)
        self.assertEqual((r["met"], r["trials"], r["abilities"]), (False, 0, []))

    def test_no_rule_is_claimed_where_there_is_none(self):
        rng, seen = random.Random(1), []
        memory = Memory(Engine(load(LIGHT)))
        on = ("on", (0,))
        for _ in range(60):
            came = rng.random() < 0.5
            seen.append(dict(move="push", **{"with": dict(a=0)}, before={on: False}, after={on: came}, said={on: [True]}))
        self.assertIsNone(learn(memory, seen, "push", on, Control(30000, 20)))


class Refused(unittest.TestCase):
    """What a move does is one thing EIC can be wrong about; whether it can be made at all is another."""
    LAMP = system([("h", "0..4"), ("lamp", "bool")], [
        ("lift", ["h[a] < 4"], {"h[a]": "h[a] + 1"}), ("down", ["h[a] > 0"], {"h[a]": "h[a] - 1"}), ("vent", [], {}),
        ("on", ["not lamp[a]"], {"lamp[a]": "True"}), ("off", ["lamp[a]"], {"lamp[a]": "False"})])

    @staticmethod
    def hot(before, after, move, memory):
        memory["n"] = 0 if move == "vent" else memory.get("n", 0) + (move == "lift")

    def test_it_finds_out_that_something_in_sight_has_to_be_so_first(self):
        r = examined(EIC(), self.LAMP, Guarded(self.LAMP, lambda s, m, k: m == "lift" and not s["lamp"]), 30)
        self.assertEqual([(a["standing"], a["looked_at"]) for a in r["abilities"]], [("supported", SIGHT)], r["abilities"])
        self.assertIn("refused", r["abilities"][0]["says"])

    def test_a_refusal_that_depends_on_the_past_is_worked_round_and_goes_into_a_design_as_a_condition(self):
        bar = lambda s, m, k: m == "lift" and k.get("n", 0) >= 2
        r = operated(EIC(), "r", self.LAMP, Guarded(self.LAMP, bar, self.hot), "h[a] == 4", 40)
        self.assertTrue(r["met"], r)
        eic = EIC()
        r = examined(eic, self.LAMP, Guarded(self.LAMP, bar, self.hot), 45)
        self.assertEqual([(a["standing"], a["looked_at"]) for a in r["abilities"]], [("supported", PAST)], r["abilities"])
        eic.build_on("rig", "next", limits=[], purposes=[dict(name="can reach the top", each=dict(u="unit"), reach="h[u] == 4")])
        d = eic.record.open("next").value("asked")
        self.assertTrue(all("h[a] + 1" in m["sets"].values() for m in d["moves"] if m["name"].startswith("lift")), d["moves"])
        self.assertTrue(eic.pursue("next", seconds=20)["met"])


class Building(unittest.TestCase):
    RULE = Law("lift", ("torn", (0,)), "e if f0 < 2 else True", ("d", "e"), "what happened before", (("(0 if 0 < x[2] else s + x[0])", "0"),))

    def test_what_was_found_goes_into_a_new_design_that_keeps_track_of_it(self):
        eic = EIC()
        eic.record.open("rig").learn("as_seen", HOIST, "inferred", "live")
        rule = dict(move="lift", entry=["torn", [0]], text=self.RULE.text, names=["d", "e"], level=self.RULE.level,
                    hidden=[list(h) for h in self.RULE.hidden], supported=True)
        eic.record.open("rig").learn("rules", [rule], "inferred", "EIC")
        about = eic.build_on("rig", "hoist", limits=[dict(name="never torn", params=dict(u="unit"), holds="not torn[u]")],
                             purposes=[dict(name="can reach the top", each=dict(u="unit"), reach="h[u] == 4")])
        self.assertEqual(about["states"], 3)
        got = eic.pursue("hoist", seconds=40)
        self.assertTrue(got["met"], got)
        self.assertTrue(any(about["record"] in c or "case" in c for c in got["answer"]["changes"]), got["answer"]["changes"])

    def test_the_description_with_the_rule_in_it_does_what_the_live_system_does(self):
        description, about = written(load(HOIST), [self.RULE])
        live, rng = Odd(HOIST, wears), random.Random(3)
        e = Engine(load(description))
        s = e.start
        for n in range(400):
            here = {about["cases"][e.calls[i][0].name]["move"]: t for i, t in e.after(s)}
            move = rng.choice(sorted(here))
            live.send(str(n), move, {"with": dict(a=0)})
            s = here[move]
            self.assertEqual({k: s[e.slot[k]] for k in live.state()}, live.state())

    def test_what_cannot_be_written_down_is_refused(self):
        for text, hidden in (("e if f0 < 2 else True", (("s + x[0]", "0"),)), ("e if f0 == 5000 else True", (("(s + s) + 1", "0"),))):
            rule = Law("lift", ("torn", (0,)), text, ("d", "e"), "what happened before", hidden)
            try:
                d, about = written(load(HOIST), [rule])
                self.assertLessEqual(about["states"], 12)
            except Unfit:
                pass
        with self.assertRaises(Unfit):
            written(load(HOIST | dict(kinds=dict(unit=2))), [self.RULE])


class Several(unittest.TestCase):
    """What was found with some members has to hold for others, and for each of them apart."""
    RULE = Law("lift", ("torn", ("a",)), "e if f0 < 2 else True", ("d", "e"), "what happened before", (("(0 if 0 < x[2] else s + x[0])", "0"),))

    def test_a_rule_found_with_two_members_names_the_part_they_play(self):
        eic, said = EIC(), LIGHT | dict(kinds=dict(unit=2))
        eic.outside.ports["move"] = live = Crowd(said, second_push)
        eic.ask("rig", said)
        for m in said["moves"]:
            eic.outside.grant(m["name"], "owner", "move", m["name"], 1000, 1000)
        r = eic.examine("rig", live, trials=60, seconds=40)
        self.assertEqual([(a["move"], a["standing"]) for a in r["abilities"]], [("push", "supported")])
        self.assertIn("on['a']", r["abilities"][0]["says"])

    def test_it_holds_in_a_description_with_more_members_than_it_was_found_with(self):
        description, about = written(load(HOIST | dict(kinds=dict(unit=2))), [self.RULE])
        three, rng = description | dict(kinds=dict(unit=3)), random.Random(5)
        live, e = Crowd(HOIST | dict(kinds=dict(unit=3)), wears), Engine(load(three))
        s = e.start
        for n in range(600):
            here = {(about["cases"][e.calls[i][0].name]["move"], e.calls[i][1]["a"]): t for i, t in e.after(s)}
            move, who = rng.choice(sorted(here))
            live.send(str(n), move, {"with": dict(a=who)})
            s = here[move, who]
            self.assertEqual({k: s[e.slot[k]] for k in live.state()}, live.state())


class Mechanisms(unittest.TestCase):
    def test_what_bcso_states_is_told_apart_from_what_eic_put_together(self):
        self.assertEqual(origin(("(0 if 0 < x[2] else s + x[0])", "0"))["origin"], "BCSO")
        self.assertEqual(origin(("x[1] < x[0]", "False"))["origin"], "EIC")
        self.assertEqual(form("0 if 0 < x[4] else s + p[1]"), "0 if 0 < x[@0] else s + p[@1]")

    def test_the_mechanisms_come_from_the_graph_that_is_given(self):
        none = graph()
        self.assertTrue(mechanisms.known())
        self.assertGreater(mechanisms.proposals(none)[0][3], mechanisms.proposals(none)[-1][3])


if __name__ == "__main__":
    unittest.main()
