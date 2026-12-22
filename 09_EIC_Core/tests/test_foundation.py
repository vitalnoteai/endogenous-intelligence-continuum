"""The foundation joined together: a request in, a missing distinction found, an ability made, kept, built on, undone."""
import json
import random
import unittest

from eic.foundation import EIC, Control
from eic.foundation.explore import Engine, passes
from eic.foundation.growth import Design, Growth, trim, works
from eic.foundation.search import search
from eic.foundation.meaning import meanings
from eic.foundation.record import Record, Stale
from eic.foundation.recheck import recheck
from eic.foundation.rules import CONFLICT, FALSE, TRUE, UNKNOWN
from eic.foundation.systems import Unfit, dump, load
from eic.foundation.work import Ability, Work


def shared(thing, who, record, start, stop, more=()):
    """Members who cannot always reach each other share something only one may use at a time."""
    use = lambda name: dict(name=name, params=dict(t=thing, a=who), by=["a"], needs=[f"not {record}[t,a]"],
                            sets={f"{record}[t,a]": "True"})
    return dict(name=f"shared {thing}s", kinds={thing: 2, who: 2},
                stores=[dict(name=record, index=[thing, who], value="bool", held=1)],
                moves=[use(start), *map(use, more), dict(name=stop, params=dict(t=thing, a=who), by=["a"],
                                                         needs=[f"{record}[t,a]"], sets={f"{record}[t,a]": "False"})],
                limits=[dict(name="one at a time", params=dict(t=thing, a=who, b=who),
                             holds=f"a == b or not {record}[t,a] or not {record}[t,b]")],
                purposes=[dict(name="someone can start with no connection", each={"t": thing}, some={"a": who},
                               reach=f"{record}[t,a]", alone=["a"]),
                          dict(name="everyone can come to use everything", each={"t": thing, "a": who},
                               reach=f"{record}[t,a]")])


def board(copying=False):
    moves = [dict(name="confirm", params=dict(d="device", c="crew", j="job"), by=["d"], needs=["booked[d,c] == None"],
                  sets={"booked[d,c]": "j"})]
    if copying:
        moves.append(dict(name="restored from another", params=dict(a="device", b="device"), copies=["a", "b"], open=False))
    return dict(name="dispatch board", kinds=dict(device=2, crew=2, job=2),
                stores=[dict(name="booked", index=["device", "crew"], value="job", held=0)], moves=moves,
                limits=[dict(name="a crew is never booked twice", params=dict(d="device", e="device", c="crew"),
                             holds="d == e or booked[d,c] == None or booked[e,c] == None or booked[d,c] == booked[e,c]")],
                purposes=[dict(name="any job with no connection", each=dict(c="crew", j="job"), some=dict(d="device"),
                               reach="booked[d,c] == j", alone=["d"]),
                          dict(name="any device can come to do it", each=dict(d="device", c="crew", j="job"),
                               reach="booked[d,c] == j")])


class Joined(unittest.TestCase):
    """One EIC, asked for one thing after another."""

    @classmethod
    def setUpClass(cls):
        cls.eic = EIC()
        cls.asked = [shared("telescope", "site", "observing", "point", "finish"), board(),
                     shared("document", "editor", "editing", "open", "close", ["resume"])]
        cls.got = []
        for i, d in enumerate(cls.asked):
            cls.eic.ask(f"case {i}", d, words=f"request {i}")
            cls.got.append(cls.eic.pursue(f"case {i}"))

    def test_each_request_ends_in_work_that_holds_by_two_separate_routes(self):
        for i, r in enumerate(self.got):
            self.assertTrue(r["met"], r["why"])
            case = self.eic.record.open(f"case {i}")
            system = load(case.value("design")["system"])
            self.assertIsNone(Engine(system).breach())
            self.assertEqual(recheck(system)["broken"], [])
            self.assertEqual(case.value("trial")["broken"], 0)
            self.assertGreater(case.value("trial")["made"], 50)

    def test_each_was_broken_before(self):
        for d in self.asked:
            self.assertTrue(recheck(load(d))["broken"])

    def test_every_part_that_was_added_is_needed(self):
        for d in self.asked[:1]:
            edits = trim(search(load(d), None, Control(200000, 60)).course.state, Control()).edits
            self.assertTrue(works(load(d), edits))
            for e in edits:
                self.assertFalse(works(load(d), [x for x in edits if x is not e]), str(e))

    def test_a_kept_method_serves_a_subject_it_never_saw_for_far_less(self):
        self.assertLess(self.got[1]["effort"] * 5, self.got[0]["effort"])
        self.assertTrue(self.eic.record.open("case 1").value("design")["kept"])

    def test_a_later_method_is_built_on_an_earlier_one(self):
        methods = [c.value for c in self.eic.own.claims() if c.name.startswith("kept:")]
        self.assertEqual(len(methods), 2)
        self.assertFalse(methods[0]["built_on"])
        self.assertTrue(methods[1]["built_on"])

    def test_nothing_is_shared_without_the_owner(self):
        for c in self.eic.own.claims():
            if c.name.startswith("kept:"):
                self.assertEqual(c.value["scope"], "this project")
                self.assertIn("governance", c.value["before_sharing"])

    def test_bcso_names_the_new_parts_by_what_they_do_and_raises_what_was_not_asked(self):
        answer = self.got[0]["answer"]
        self.assertEqual([v[0]["label"] for v in answer["meanings"].values()], ["Permission gate", "Handoff"])
        self.assertTrue(any("copied" in x for x in answer["holds_only_if"]))

    def test_a_new_fact_reopens_a_finished_answer_and_the_conflict_goes_to_the_owner(self):
        eic = EIC()
        case = eic.ask("board", board())
        for c in self.eic.own.claims():                     # what the other one learned
            eic.own.learn(c.name, c.value, c.kind, c.source)
        self.assertTrue(eic.pursue("board", learn=False)["met"])
        eic.ask("board", board(copying=True))
        self.assertEqual(case.status("answer"), UNKNOWN)
        r = eic.pursue("board", seconds=90)
        self.assertFalse(r["met"])
        self.assertIsNone(r["answer"])
        self.assertEqual([x["purpose"] for x in r["question"]["possible_without"]], ["any job with no connection"])


def forks():
    """Two workers who each need both tools, and take them one at a time."""
    return dict(name="two tools each", kinds=dict(worker=2, tool=2),
                stores=[dict(name="has", index=["worker", "tool"], value="bool", held=0),
                        dict(name="out", index=["tool"], value="bool", held=0),
                        dict(name="done", index=["worker"], value="bool", held=0)],
                moves=[dict(name="take", params=dict(a="worker", t="tool"), by=["a", "t"], needs=["not out[t]", "not done[a]"],
                            sets={"out[t]": "True", "has[a,t]": "True"}),
                       dict(name="finish", params=dict(a="worker", t="tool", u="tool"), by=["a", "t", "u"],
                            needs=["has[a,t]", "has[a,u]"], sets={"has[a,t]": "False", "has[a,u]": "False",
                                                                  "out[t]": "False", "out[u]": "False", "done[a]": "True"})],
                limits=[], purposes=[dict(name="everyone can finish", each=dict(a="worker"), reach="done[a]", always=True)])


def tank():
    """Water that nobody sees rises after a pump is switched on."""
    return dict(name="tank", kinds=dict(tank=1, pump=2), exact=["pump"],
                stores=[dict(name="level", index=["tank"], value="0..4", held="nobody", start=1),
                        dict(name="on", index=["pump", "tank"], value="bool", held=0)],
                moves=[dict(name="fill", params=dict(p="pump", k="tank"), by=["p"], needs=["not on[p,k]"],
                            sets={"on[p,k]": "True"}),
                       dict(name="rises", params=dict(p="pump", k="tank"), by=[], sure=True, needs=["on[p,k]"],
                            sets={"level[k]": "level[k] + 1", "on[p,k]": "False"})],
                limits=[dict(name="never full", params=dict(k="tank"), holds="level[k] < 4")],
                purposes=[dict(name="can reach two", each=dict(k="tank"), reach="level[k] >= 2")])


class Beyond(unittest.TestCase):
    """Trouble that is not about sharing one thing. These were written by the engineer, so they show the code works
    and nothing about what EIC can do by itself."""

    def test_a_standstill_and_an_amount_nobody_sees(self):
        for d in (forks(), tank()):
            self.assertTrue(recheck(load(d))["broken"] or recheck(load(d))["lost"])
            eic = EIC()
            eic.ask("x", d)
            r = eic.pursue("x", learn=False)
            self.assertTrue(r["met"], (d["name"], r["question"]))

    def test_a_request_that_contradicts_itself_is_shown_to_and_not_searched_for(self):
        d = dict(name="two keys", kinds=dict(guard=2), exact=["guard"],
                 stores=[dict(name="opened", index=["guard"], value="bool", held=0)],
                 moves=[dict(name="open", params=dict(g="guard"), by=["g"], sets={"opened[g]": "True"})],
                 limits=[dict(name="not both", params=dict(a="guard", b="guard"),
                              holds="a == b or not opened[a] or not opened[b]")],
                 purposes=[dict(name="each alone", each=dict(g="guard"), reach="opened[g]", alone=["g"])])
        eic = EIC()
        eic.ask("x", d)
        r = eic.pursue("x")
        self.assertTrue(r["question"]["proven"])
        self.assertLess(r["effort"], 50)

    def test_both_checks_agree_on_systems_drawn_at_random(self):
        """The two checkers share no search code. Wherever they differ, one of them is wrong."""
        rng, seen = random.Random(5), set()
        for _ in range(150):
            d = rng.choice([forks, tank, board, lambda: board(True), lambda: shared("t", "w", "r", "go", "end")])()
            m = rng.choice([m for m in d["moves"] if m.get("by")])
            if rng.random() < 0.5 and m.get("needs"):
                m["needs"].remove(rng.choice(m["needs"]))
            elif len(m["sets"]) > 1:
                m["sets"].pop(rng.choice(list(m["sets"])))
            p = rng.choice(d["purposes"])
            p["always"] = rng.random() < 0.5 and "alone" not in p
            system = load(d)
            e, other = Engine(system), recheck(system)
            b = e.breach()
            limit, dead = b and not b.dead, b and b.dead
            seen.add((bool(limit), bool(dead)))
            self.assertEqual(bool(limit), bool(other["broken"]))
            if not limit:
                self.assertEqual(bool(dead or e.lost()), bool(other["lost"]), d)
        self.assertEqual(len(seen), 3)

    def test_a_quick_replay_agrees_with_the_engine(self):
        rng = random.Random(9)
        for d in (forks(), tank(), board(), shared("t", "w", "r", "go", "end")):
            system = load(d)
            e = Engine(system)
            for _ in range(200):
                steps = tuple((m.name, tuple(a.items())) for m, a in rng.choices(e.calls, k=rng.randint(1, 4)))
                s, ok = e.start, True
                for name, a in steps:
                    s = next((t for i, t in e.after(s) if (e.calls[i][0].name, tuple(e.calls[i][1].items())) == (name, a)), None)
                    if s is None:
                        ok = False
                        break
                self.assertEqual(passes(system, steps), ok)


class Parts(unittest.TestCase):
    def test_nobody_may_use_what_they_cannot_see_or_change_what_they_do_not_hold(self):
        for change in (dict(needs=["booked[e,c] == None"]), dict(sets={"booked[e,c]": "j"})):
            d = board()
            d["moves"][0]["params"]["e"] = "device"
            d["moves"][0].update(change)
            with self.assertRaises(Unfit):
                load(d)

    def test_the_language_takes_nothing_but_its_own_words(self):
        for text in ("__import__('os')", "booked.x", "len(c)", "booked[d,c] + 1", "booked[d,c] < 2", "(lambda: 1)()", "booked[d,0] == None"):
            d = board()
            d["moves"][0]["needs"] = [text]
            with self.assertRaises(Unfit):
                load(d)

    def test_a_system_with_nothing_wrong_is_left_alone(self):
        d = board()
        d["kinds"]["device"] = 1
        d["limits"][0]["holds"] = "d == d"
        eic = EIC()
        eic.ask("fine", d)
        r = eic.pursue("fine")
        self.assertTrue(r["met"])
        self.assertEqual(r["answer"]["changes"], [])

    def test_what_the_actor_could_not_have_known_is_found(self):
        g, design = Growth(), Design(load(board()))
        self.assertTrue(g.problem(design, g.picture(design, Control())).blind)

    def test_saved_and_read_back_the_same(self):
        self.assertEqual(load(json.loads(json.dumps(dump(load(board(True)))))), load(board(True)))

    def test_a_claim_falls_with_what_it_rests_on(self):
        c = Record().open("x")
        c.learn("a", 1, "measured", "s")
        c.learn("b", 2, "inferred", "EIC", ["a"])
        c.learn("c", 3, "inferred", "EIC", ["b"])
        c.learn("a", 5, "measured", "s")
        self.assertEqual([c.status(n) for n in "abc"], [TRUE, UNKNOWN, UNKNOWN])

    def test_disputes_stay_visible_and_a_proposal_is_not_knowledge(self):
        c = Record().open("x")
        c.learn("p", True, "proposed", "LLM")
        self.assertEqual(c.status("p"), UNKNOWN)
        c.learn("p", False, "measured", "meter")
        self.assertEqual(c.status("p"), FALSE)
        c.learn("p", True, "measured", "other meter")
        self.assertEqual(c.status("p"), CONFLICT)

    def test_a_write_on_an_old_reading_is_refused_whole(self):
        c = Record().open("x")
        c.learn("a", 1, "measured", "s")
        old = c.rev
        c.learn("a", 2, "measured", "s")
        with self.assertRaises(Stale):
            c.learn("a", 3, "measured", "s", seen=old)
        self.assertEqual(c.value("a"), 2)

    def test_stop_and_limits_are_obeyed(self):
        eic = EIC()
        eic.ask("b", board()).set("stopped")
        r = eic.pursue("b")
        self.assertEqual((r["met"], r["why"], r["steps"]), (False, "stopped by the owner", []))
        eic.ask("c", board())
        self.assertFalse(eic.pursue("c", effort=50)["met"])

    def test_an_outside_step_waits_for_permission(self):
        done, may = [], {}
        c = Record().open("x")
        a = Ability("send", "12", ("sent",), {}, lambda case, k: (done.append(1), case.learn("sent", True, "measured", "receipt")),
                    outside=True, grounds=lambda case: dict(safety=True, preconditions=True, resources=True,
                                                            hard_contraindication=False, **may))
        self.assertFalse(Work([a], ["sent"]).go(c, Control()).met)
        self.assertEqual((done, c.value("waiting")["needs"]), ([], ["authority"]))
        may["authority"] = True
        self.assertTrue(Work([a], ["sent"]).go(c, Control()).met)
        self.assertEqual(done, [1])


if __name__ == "__main__":
    unittest.main()
