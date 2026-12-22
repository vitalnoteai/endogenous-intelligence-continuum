"""Clocks, deadlines and things done at once. Two separate checkers have to agree about them."""
import random
import unittest

from eic.foundation import EIC
from eic.foundation.explore import STILL, Engine
from eic.foundation.proof import beyond
from eic.foundation.recheck import recheck
from eic.foundation.systems import Unfit, dump, load

OP, JOB = dict(a="op"), dict(j="job")


def valve():
    """Opened before the heater has been on for three units of time it breaks. How long that is, nobody sees."""
    return dict(
        name="valve", kinds=dict(op=1), exact=["op"],
        stores=[dict(name="heat", index=["op"], value="bool", held=0), dict(name="open", index=["op"], value="bool", held=0),
                dict(name="on_for", index=["op"], value="0..3", held="nobody", runs="up", start=0)],
        moves=[dict(name="switch on", params=OP, by=["a"], needs=["not heat[a]"], sets={"heat[a]": "True", "on_for[a]": "0"}),
               dict(name="switch off", params=OP, by=["a"], needs=["heat[a]", "not open[a]"], sets={"heat[a]": "False"}),
               dict(name="open it", params=OP, by=["a"], needs=["not open[a]"], sets={"open[a]": "True"}),
               dict(name="shut it", params=OP, by=["a"], needs=["open[a]"], sets={"open[a]": "False"})],
        limits=[dict(name="warm first", params=OP, holds="not open[a] or heat[a] and on_for[a] >= 3")],
        purposes=[dict(name="can open", each=OP, reach="open[a]", always=True)])


def served(urgent=True):
    """A request has to be answered before it has waited two units of time."""
    return dict(
        name="served", kinds=dict(job=1), exact=["job"],
        stores=[dict(name="waiting", index=["job"], value="bool", held=0), dict(name="age", index=["job"], value="0..2", held=0, runs="up", start=0)],
        moves=[dict(name="ask", params=JOB, by=["j"], needs=["not waiting[j]"], sets={"waiting[j]": "True", "age[j]": "0"}),
               dict(name="answer", params=JOB, by=["j"], needs=["waiting[j]", "age[j] >= 1"], sets={"waiting[j]": "False"}, urgent=urgent)],
        limits=[dict(name="in time", params=JOB, holds="not waiting[j] or age[j] < 2")],
        purposes=[dict(name="asked", each=JOB, reach="waiting[j]")])


def drawn(seed):
    r = random.Random(seed)
    stores = [dict(name="c", index=["u"], value="0..3", held=r.choice([0, 0, "nobody"]), runs=r.choice(["up", "down"]), start=r.randint(0, 3)),
              dict(name="f", index=["u"], value="bool", held=0), dict(name="g", index=["u"], value="bool", held=0)]

    def said(of, high):
        s = r.choice(of)
        e = s["name"] + "[a]"
        return r.choice([e, "not " + e]) if s["value"] == "bool" else e + r.choice([" < ", " >= "]) + str(r.randint(1, high))

    def change():
        s = r.choice(stores)
        return {s["name"] + "[a]": r.choice(["True", "False"]) if s["value"] == "bool" else str(r.randint(0, 2))}
    seen = [s for s in stores if s["held"] == 0]
    moves = [dict(name=f"m{i}", params=dict(a="u"), by=["a"], needs=sorted({said(seen, 2) for _ in range(r.randint(0, 2))}), sets={**change(), **change()},
                  urgent=r.random() < 0.3) for i in range(r.randint(2, 3))]
    return dict(name="r", kinds=dict(u=r.randint(1, 2)), stores=stores, moves=moves,
                limits=[dict(name="L", params=dict(a="u"), holds=f"{said(stores, 3)} or {said(stores, 3)}")],
                purposes=[dict(name="P", each=dict(a="u"), reach=f"{said(stores, 3)} and {said(stores, 3)}", always=r.random() < 0.5)])


class Time(unittest.TestCase):
    def test_a_description_with_clocks_survives_being_saved(self):
        for d in (valve(), served()):
            self.assertEqual(load(dump(load(d))), load(d))

    def test_a_clock_has_to_be_a_number_that_someone_could_reset(self):
        d = valve()
        d["stores"][0]["runs"] = "up"
        with self.assertRaises(Unfit):
            load(d)

    def test_a_deadline_is_kept_only_by_what_is_done_at_once(self):
        self.assertIsNone(Engine(load(served())).breach())
        self.assertEqual(Engine(load(served(urgent=False))).breach().limit, "in time")

    def test_a_design_cannot_keep_a_deadline_by_holding_the_clock_still(self):
        d = served(urgent=False)
        d["moves"].append(dict(name="fidget", params=JOB, by=["j"], needs=[], sets={"waiting[j]": "waiting[j]"}, urgent=True))
        self.assertEqual(Engine(load(d)).breach().limit, STILL)
        self.assertIn(STILL, recheck(load(d))["broken"])

    def test_two_checkers_agree(self):
        for seed in range(400):
            s = load(drawn(seed))
            e = Engine(s)
            mine, other = e.breach() is None and not e.lost(), recheck(s)
            self.assertEqual(mine, not other["broken"] and not other["lost"], seed)

    def test_eic_makes_itself_a_timer(self):
        self.assertIsNone(beyond(load(valve())))        # anyone can keep a clock, so this is not beyond every design
        eic = EIC()
        eic.ask("valve", valve())
        got = eic.pursue("valve", seconds=60)
        self.assertTrue(got["met"], got["question"])
        self.assertTrue(any("a clock that runs" in c for c in got["answer"]["changes"]), got["answer"]["changes"])
        trial = eic.record.open("valve").value("trial")          # what was written, run on its own with time passing
        self.assertEqual(trial["broken"], 0)


if __name__ == "__main__":
    unittest.main()
