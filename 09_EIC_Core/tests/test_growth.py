"""What the search for a design can propose, keep in private, remember and say about where a part came from."""
import unittest

from eic.foundation import EIC, Control
from eic.foundation.growth import Design, Edit, Growth, atoms, build, sort_of, trim
from eic.foundation.loop import pursue
from eic.foundation.shared import fits, generalise
from eic.foundation.systems import Unfit, load


def two(x=1, y=2):
    return load(dict(name="two amounts", kinds=dict(unit=1), stores=[
        dict(name="x", index=["unit"], value="0..4", held=0, start=x), dict(name="y", index=["unit"], value="0..4", held=0, start=y)],
        moves=[dict(name="take", params=dict(u="unit"), by=["u"], sets={"x[u]": "x[u] + 1"}),
               dict(name="raise", params=dict(u="unit"), by=["u"], sets={"y[u]": "y[u] + 1"})],
        limits=[dict(name="never past the other", params=dict(u="unit"), holds="x[u] <= y[u]")],
        purposes=[dict(name="can catch up", each=dict(u="unit"), reach="x[u] == 4"),
                  dict(name="can catch up early", each=dict(u="unit"), reach="x[u] == 2 and y[u] == 2")]))


def gated(gates=2):
    """A finished-looking design whose own conditions shut everyone out: each has to be opened, and one alone does nothing."""
    return load(dict(name="gated", kinds=dict(guard=2), stores=[
        dict(name="opened", index=["guard"], value="bool", held=0),
        *(dict(name=f"mark{i}", index=["guard"], value="bool", held=0) for i in range(gates))],
        moves=[dict(name="open", params=dict(g="guard"), by=["g"], needs=["not opened[g]", *(f"mark{i}[g]" for i in range(gates))],
                    sets={"opened[g]": "True"})],
        limits=[], purposes=[dict(name="can open", each=dict(g="guard"), reach="opened[g]")], made=[f"mark{i}" for i in range(gates)]))


class Growing(unittest.TestCase):
    def solve(self, system, **how):
        return pursue(Growth(**how), Design(system), Control(4000, 20, reserve=0))

    def test_a_condition_that_compares_two_entries_is_proposed_and_found(self):
        s = two()
        self.assertIn("x[u] < y[u]", list(atoms(s, s.moves[0], s.stores[0])))
        got = self.solve(s)
        self.assertTrue(got.met)
        self.assertEqual([str(e) for e in trim(got.state, Control()).edits], ["take needs x[u] < y[u]"])

    def test_every_proposed_condition_can_be_run(self):
        s = two()
        for st in s.stores:
            for f in atoms(s, s.moves[0], st):
                Edit("need", "take", f).apply(s)
        with self.assertRaises(Unfit):
            Edit("need", "take", "x[u] < z[u]").apply(s)

    def test_changes_that_only_work_together_are_found_only_when_unfinished_ones_are_kept(self):
        self.assertFalse(self.solve(gated(), patience=0).met)
        got = self.solve(gated(), patience=2)
        self.assertTrue(got.met)
        self.assertEqual(got.state.owed, 0)
        self.assertTrue(self.solve(gated(1), patience=0).met)

    def test_a_method_with_a_comparison_carries_over_to_other_names(self):
        s = two()
        form = generalise(s, (Edit("need", "take", "x[u] < y[u]"),))
        other = load(dict(name="other", kinds=dict(shop=1), stores=[
            dict(name="sold", index=["shop"], value="0..3", held=0), dict(name="stock_1", index=["shop"], value="0..3", held=0, start=2)],
            moves=[dict(name="sell", params=dict(q="shop"), by=["q"], sets={"sold[q]": "sold[q] + 1"})], limits=[], purposes=[]))
        self.assertIn("sell needs sold[q] < stock_1[q]", {str(e) for edits in fits(form, other) for e in edits})

    def test_what_is_learned_about_searching_carries_no_names(self):
        self.assertEqual(sort_of(Edit("need", "take", "x[u] < y[u]")), sort_of(Edit("need", "sell", "sold[q] < stock_1[q]")))
        self.assertNotEqual(sort_of(Edit("need", "take", "x[u] < 3")), sort_of(Edit("need", "take", "x[u] < y[u]")))


class Sturdy(unittest.TestCase):
    """Faults an independent run on unseen problems exposed, in examples made up for the purpose."""

    def test_a_failure_from_one_design_is_read_rightly_in_another_where_a_member_means_something_else(self):
        s = load(dict(name="lamps", kinds=dict(lamp=2), stores=[dict(name="on", index=["lamp"], value="bool", held=0)],
                      moves=[dict(name="light", params=dict(a="lamp"), by=["a"], needs=[], sets={"on[a]": "True"})],
                      limits=[dict(name="dark", params=dict(a="lamp"), holds="not on[a]")], purposes=[]))
        g = Growth()
        for edits in ((Edit("join", "light", "w", "lamp"),), (Edit("kind", what="kind1"), Edit("join", "light", "w", "kind1"))):
            d = Design(build(s, edits))
            self.assertEqual(g.problem(d, g.picture(d, Control())).kind, "limit")

    def test_a_system_too_large_to_follow_ends_in_an_answer_and_not_in_a_fault(self):
        eic = EIC()
        eic.ask("many", dict(name="many", kinds=dict(switch=17), exact=["switch"], stores=[dict(name="on", index=["switch"], value="bool", held=0)],
                             moves=[dict(name="flip", params=dict(a="switch"), by=["a"], needs=[], sets={"on[a]": "not on[a]"})],
                             limits=[dict(name="one", params=dict(a="switch", b="switch"), holds="a == b or not on[a] or not on[b]")],
                             purposes=[dict(name="some", some=dict(a="switch"), reach="on[a]", alone=["a"])]))
        self.assertFalse(eic.pursue("many", seconds=4)["met"])


class Remembering(unittest.TestCase):
    def test_parts_say_where_they_came_from_and_suggested_links_wait_for_the_owner(self):
        from test_foundation import board, shared
        eic = EIC()
        eic.ask("one", shared("telescope", "site", "observing", "point", "finish"))
        first = eic.pursue("one")["answer"]
        self.assertEqual({x["came_from"] for x in first["made_from"]}, {"built here"})
        eic.ask("two", board())
        self.assertTrue(any(x["came_from"].startswith("kept method") for x in eic.pursue("two")["answer"]["made_from"]))
        self.assertTrue(eic.library.habits())
        links = eic.suggested()
        self.assertTrue(links)
        self.assertEqual(eic.library.links(), [])
        yes, *no = links
        eic.approve(yes, "owner")
        self.assertEqual(["|".join(x) for x in eic.library.links()], [yes])
        if no:
            eic.approve(no[0], "owner", yes=False)
            self.assertNotIn(no[0], eic.suggested())
            self.assertEqual(len(eic.library.links()), 1)


if __name__ == "__main__":
    unittest.main()
