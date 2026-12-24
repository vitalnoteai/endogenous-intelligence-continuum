"""Whether a plan is really held against the request, and whether what a program takes over is what stands there."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bridge.eic import plans as L

HELD = {"1": "The heat pump moves `Q=c*(Tw-Ta)` with `c=1.2*flow`.", "2": "Its power is `W=Q/cop`, with `cop=eta*Tw/(Tw-Ta)`.", "3": "The wall settles at `Tw=Ta+W/loss`.", "4": "Never let the flow fall below its smallest value.", "5": "At night `idle=0.1*flow` is needed."}
NAMES = {"Ta": {"what": "", "comes": "files", "same": "t_air_K"}, "eta": {"what": "", "comes": "files", "same": "eta"}, "g": {"what": "standard gravity, `scipy.constants.g`", "comes": "constant", "same": "none"}}
COLUMNS = ["t_air_K", "flow", "eta", "loss"]


def part(call, rules, gives="", takes="", does=""):
    return {"name": call.split("(")[0], "call": call, "rules": rules, "gives": gives, "takes": takes, "does": does}


def held(*parts, names=NAMES, statements=HELD):
    return L.Plan([*parts, part("main()", [])], statements, names, COLUMNS)


class Holes(unittest.TestCase):
    def test_what_does_not_reach_a_function_cannot_be_followed_by_it(self):
        plan = held(part("moved(c, Tw)", [1], "Q in W", "c: number; Tw: number"))
        told = "\n".join(plan.holes())
        self.assertIn("`Q=c*(Tw-Ta)`: `moved` was to follow it, but `Ta` does not reach it", told)
        self.assertIn("`c=1.2*flow`: `moved` was to follow it, but `flow` does not reach it", told)
        self.assertIn("`W=Q/cop`: no function follows it", told)

    def test_a_column_is_known_by_the_name_that_the_formulas_give_it(self):
        for name in ("Ta", "t_air_K"):
            self.assertNotIn("`Q=", "\n".join(held(part(f"moved(c, Tw, {name})", [1], "Q in W")).holes()))

    def test_what_comes_in_a_row_or_a_table_cannot_be_seen_and_is_believed(self):
        one = part("day(row, params)", [1, 2, 3, 5], "all of it", "row: one row of the forcing; params: dict of parameters")
        self.assertEqual(held(one).holes(), [])
        self.assertIn("no function follows it", held(part("day(row, params)", [1], "", "row: one row; params: dict")).holes()[0])
        self.assertTrue(held(part("moved(c, steps)", [1], "Q", "c: number; steps: number of steps")).holes())             # a number holds nothing else

    def test_one_that_goes_through_many_cases_calls_what_works_for_one(self):
        many, one = part("season(forcing, params)", [1, 2, 3, 4, 5], "a table", "forcing: DataFrame with one row per hour; params: dict"), part("day(row, params)", [1, 2, 3], "all of it", "row: one row of the forcing table; params: dict")
        self.assertEqual([held(one, many).whole(p) for p in (one, many)], [False, True])
        for told, is_many in (("a list of dicts", True), ("pandas Series, a row of the table", False), ("params.json as dict, table", False), ("table of all rows", True), ("number", False)):
            self.assertEqual(held().whole(part("f(x)", [], "", f"x: {told}")), is_many, told)
        self.assertFalse(held().whole(part("solve(forcing_row, leaf_params, tol)", [], "", "forcing_row: one row of forcing.csv, table; leaf_params: leaf_params.json, table; tol: number")))
        self.assertFalse(held().whole(part("solve(case, forcing)", [], "", "case: dict; forcing: DataFrame")))
        self.assertEqual([n for n in many["rules"] if held(one, many).elsewhere(many, n)], [1, 2, 3])               # the fourth is no formula, and the fifth has nobody else
        self.assertEqual([n for n in one["rules"] if held(one, many).elsewhere(one, n)], [])

    def test_two_formulas_for_the_same_become_two_functions_that_say_for_what(self):
        """Like an entry for adults and one for children. Whoever calls them has to choose, and nobody has to write them down again."""
        both = held(statements={"1": "For ducks use `lift=0.1*flow` and `drag=2*flow*loss`.", "2": "For geese use `lift=0.2*flow` and `drag=3*flow`."})
        self.assertEqual([(p["call"], p["does"][-10:].strip()) for p in both.added()], [("work_out_lift_drag_ducks(flow, loss)", "for ducks."), ("work_out_lift_drag_geese(flow)", "for geese.")])
        space = {}
        exec("\n".join(both.straight(p) for p in both.added()), space)
        self.assertEqual([space["work_out_lift_drag_ducks"](10.0, 0.5), space["work_out_lift_drag_geese"](10.0)], [(1.0, 10.0), (2.0, 30.0)])

    def test_a_function_called_like_a_formula_is_there_for_it(self):
        plan = held()
        for p in (part("work_out_cop(eta, Tw, Ta)", [], "cop"), part("work_out_cop(eta, Tw, Ta, flow)", [2], "cop"), part("work_out_cop(eta, Tw, Ta)", [2, 3], "cop")):            # no statement, too much, and one of another
            self.assertEqual((plan.plain(p)["call"], plan.plain(p)["rules"]), ("work_out_cop(eta, Tw, Ta)", [2]))
            self.assertTrue(plan.straight(plan.plain(p)))
        for p in (part("work_out_cop(eta, Tw, Ta)", [2, 4], "cop"), part("power(eta, Tw, Ta)", [2], "W"), part("work_out_cop(eta, Tw)", [2], "cop")):            # with a rule in words, with another name, and with too little
            self.assertIs(plan.plain(p), p)

    def test_a_formula_gets_a_function_of_its_own_even_if_somebody_with_a_whole_row_was_to_follow_it(self):
        one = part("day(row, params)", [1, 2, 3, 5], "all of it", "row: one row of the forcing; params: dict of parameters")
        self.assertEqual([p["call"] for p in held(one).added()], ["work_out_q_c(Tw, Ta, flow)", "work_out_w_cop(Q, eta, Tw, Ta)", "work_out_tw(Ta, W, loss)"])
        self.assertEqual([p["call"] for p in held(one, part("wall(Ta, W, loss)", [3], "Tw")).added()], ["work_out_q_c(Tw, Ta, flow)", "work_out_w_cop(Q, eta, Tw, Ta)"])
        self.assertEqual(held(part("fit(t)", [1], "k", "t: a table"), statements={"1": "The law is `force=k*x`."}).added(), [])              # whoever has one formula to follow writes it down themselves

    def test_what_a_function_is_to_be_given_has_to_come_from_somewhere(self):
        rule, names = {"1": "Take the humidity as `max(1-vpd/top, 0.25)`.", "2": "The flow is `gs=slope*hum`."}, {"hum": {"what": "", "comes": "unclear", "same": "none"}, "slope": {"what": "the slope", "comes": "formula", "same": "none"}}
        plan = lambda *parts: L.Plan([*parts, part("main()", [])], rule, names, ["vpd"])
        told = "`flow` is to be given `hum`, but no other function works out `hum`"
        self.assertIn(told, "\n".join(plan(part("flow(slope, hum, vpd, top)", [1, 2], "gs")).holes()))
        self.assertEqual(plan(part("humidity(vpd, top)", [1], "the humidity"), part("flow(slope, hum)", [2], "gs")).holes(), [])
        self.assertEqual(L.Plan([part("flow(slope, hum)", [2], "gs"), part("main()", [1])], rule, names, ["vpd"]).orphans(), [])            # main works it out

    def test_a_function_is_no_parameter(self):
        p = L.unhanded(part("solve(row, moved, wall, tol)", [1], "", "row: one row of the forcing; moved: function; wall: a callable; tol: number"))
        self.assertEqual((p["call"], p["takes"]), ("solve(row, tol)", "row: one row of the forcing; tol: number"))
        same = part("fit(flow, t)", [1], "", "flow: an array, as a function of time; t: number")
        self.assertIs(L.unhanded(same), same)

    def test_whoever_writes_a_function_is_told_what_is_there_already(self):
        first, last = part("moved(flow, Tw, Ta)", [1], "Q"), part("day(row, params)", [1, 2, 3, 4], "all of it", "row: one row; params: dict")
        self.assertEqual(held(first, last).there(last), {"1": ["moved"]})
        self.assertEqual(held(part("q(c, Tw, Ta)", [1], "Q"), last).there(last), {})                # only half of that statement
        self.assertEqual(held(part("q(c, Tw, Ta)", [1], "Q"), part("c(flow)", [1], "c"), last).there(last), {"1": ["q", "c"]})
        self.assertEqual(held(last, first).there(last), {})

    def test_what_earlier_functions_work_out_is_at_hand(self):
        first = part("conductance(flow)", [1], "c")
        self.assertIn("`Q=", "\n".join(held(first).holes()))
        self.assertNotIn("`Q=", "\n".join(held(first, part("moved(flow, Tw, Ta)", [1], "Q")).holes()))
        self.assertIn("`W=Q/cop`", "\n".join(held(part("power(flow, Tw)", [2], "W"), part("moved(flow, Tw, Ta)", [1], "Q")).holes()))          # but not what comes later

    def test_a_circle_needs_somebody_who_goes_round_it(self):
        chain = [part("moved(c, Tw, Ta)", [1], "Q"), part("conductance(flow)", [1], "c"), part("power(Q, Tw, Ta, eta)", [2], "W"), part("wall(Ta, W, loss)", [3], "Tw"), part("idle(flow)", [5], "idle")]
        self.assertEqual([x.split(" depend")[0] for x in held(*chain).holes()], ["- `Q`, `W`, `cop`, `Tw`"])
        self.assertEqual(held(*chain, part("settle(flow, Ta, eta, loss)", [], "Tw")).holes(), [])
        self.assertEqual(held(*chain, part("settle(row)", [3], "Tw", "row: a row of the table")).holes(), [])
        self.assertTrue(held(*chain, part("settle(flow, Ta, loss)", [], "Tw")).holes())           # eta is missing, so it does not come back to where it started

    def test_a_slip_in_the_number_of_a_statement_is_put_right(self):
        plan = held(part("cop(eta, Tw, Ta)", [3], "cop, a number"), part("wall(Ta, W, loss)", [2], "Tw in K"))
        self.assertEqual(plan.moved(), {"2": "cop", "3": "wall"})
        self.assertEqual([plan.follows(p, "3") for p in plan.parts], [False, True])


    def test_formulas_that_nobody_follows_get_functions_of_their_own(self):
        plan = held(part("cop(eta, Tw, Ta)", [2], "cop"))
        self.assertEqual([(p["call"], p["rules"]) for p in plan.added()], [("work_out_q_c(Tw, Ta, flow)", [1]), ("work_out_w(Q, cop)", [2]), ("work_out_tw(Ta, W, loss)", [3])])            # not at night, since that is a condition in words
        for p in plan.added():
            self.assertTrue(plan.straight(p))
        apart = held(statements={"1": "There is `a=2*x` and `b=3*y`."})
        self.assertEqual([p["call"] for p in apart.added()], ["work_out_a(x)", "work_out_b(y)"])

    def test_the_same_under_another_name_is_enough(self):
        rule = {"1": "There is `J=loss*flow`.", "2": "For the other kind `Wj=loss*flow`."}
        self.assertEqual(held(part("J(loss, flow)", [1], "J"), part("limit(J)", [2], "Wj"), statements=rule).holes(), [])
        self.assertTrue(held(part("J(loss, flow)", [1], "J"), part("limit(k)", [2], "Wj", "k: number"), statements=rule).holes())

    def test_what_a_formula_gives_without_a_name_needs_somebody_as_well(self):
        rule = {"1": "The humidity is `max(1-vpd/esat(T), 0.25)`."}
        self.assertIn("`max(1-vpd/esat(T), 0.25)`: no function follows it", held(statements=rule).holes()[0])


class Straight(unittest.TestCase):
    def made(self, one, *others, call=None, **more):
        source = held(one, *others, **more).straight(one)
        self.assertIsNotNone(source)
        space = {}
        exec(source, space)
        return space[one["name"]](*call), source

    def test_a_function_that_is_only_a_formula_is_taken_over_as_it_stands(self):
        value, source = self.made(part("conductance(flow)", [1], "c in W/K"), call=(np.array([1.0, 2.0]),))
        self.assertTrue(np.allclose(value, [1.2, 2.4]))
        self.assertIn("return c", source)

    def test_a_chain_of_formulas_comes_out_in_the_order_that_the_plan_names(self):
        value, _ = self.made(part("moved(flow, Tw, Ta)", [1], "Q in W and c in W/K"), call=(2.0, 300.0, 290.0))
        self.assertTrue(np.allclose(value, (24.0, 2.4)))

    def test_a_column_in_another_unit_is_turned_first(self):
        names = {"Tc": {"what": "", "comes": "files", "same": "t_air_K", "turned": "Tc=t_air_K-273.15"}}
        rule = {"1": "The rate is `k(T)=2.0^((Tc-25)/10)`."}
        self.assertAlmostEqual(self.made(part("rate(t_air_K)", [1], "k, a number"), call=(308.15,), names=names, statements=rule)[0], 2.0)
        self.assertAlmostEqual(self.made(part("rate(Tc)", [1], "k, a number"), call=(35.0,), names=names, statements=rule)[0], 2.0)

    def test_the_smallest_of_several_and_a_constant_of_nature(self):
        rule = {"1": "Take `w=min(a,b,c)*g`."}
        self.assertAlmostEqual(self.made(part("w(a, b, c)", [1], "the weight"), call=(3.0, 2.0, 5.0), statements=rule)[0], 2 * 9.80665)

    def test_where_there_is_something_to_decide_nobody_takes_it_over(self):
        for one, why in ((part("idle(flow)", [5], "idle in W"), "it holds at night only, and that stands there in words"),
                         (part("conductance(flow)", [1, 4], "c"), "a rule in words goes with it"),
                         (part("conductance(flow, share)", [1], "c"), "it is given more than the formula needs"),
                         (part("conductance(flow)", [1], "c", does="Works out c, but never below zero if the flow is small"), "the plan wants more than the formula"),
                         (part("moved(c, Tw)", [1], "Q"), "something does not reach it"),
                         (part("anything(flow)", [1], "a table"), "nobody says which of the formulas it is there for")):
            self.assertIsNone(held(one).straight(one), why)
        two = {"1": "For one kind `r=0.1*v`, for the other `r=0.2*v`."}
        self.assertIsNone(held(part("r(v)", [1], "r"), statements=two).straight(part("r(v)", [1], "r")))

    def test_who_chooses_between_two_versions_is_told_what_decides(self):
        """Two writers who are both not told the age of the patient make the same mistake, and checking one against the other finds nothing."""
        held = {"1": "For adults: `dose=5*w`.", "2": "For children: `dose=0.1*w*k`.", "3": "Then `rate=dose/t`."}
        parts = [part("dosing(w, k)", [1], "dose: number", "w: weight, number; k: factor, number", "Works out the dose for adults and for children."), part("work_out_rate(dose, t)", [3], "rate: number", "dose: number; t: time, number"), part("main()", [], "the files")]
        seen = L.Plan(parts, held, {}, ["w", "k", "t", "patients"], {"patients": "children"})
        now = seen.choosing(seen.plain(parts[0]))
        self.assertEqual((now["call"], now["rules"]), ("dosing(w, k, patients)", [1, 2]))
        self.assertIn("patients: says which of the formulas holds, `adults` or `children`", now["takes"])
        self.assertEqual([p["name"] for p in L.Plan([now, *parts[1:]], held, {}, ["w", "k", "t", "patients"], {"patients": "children"}).added()], ["work_out_dose_adults", "work_out_dose_children"])
        self.assertEqual(seen.choosing(parts[1]), parts[1])
        self.assertEqual(L.Plan(parts, held, {}, ["w", "k", "t"], {}).choosing(parts[0]), parts[0])         # nothing in the files says it

    def test_a_function_is_never_called_like_a_name_in_the_formulas(self):
        one = L.renamed(part("cop(eta, Tw, Ta)", [2], "cop, a number"), held().used)
        self.assertEqual((one["name"], one["call"]), ("work_out_cop", "work_out_cop(eta, Tw, Ta)"))
        self.assertAlmostEqual(self.made(one, call=(0.5, 300.0, 290.0))[0], 15.0)
        self.assertEqual(L.renamed(part("heat(c, Tw, Ta)", [1], "Q"), held().used)["name"], "heat")

    def test_a_word_is_not_taken_for_a_name(self):
        rule = {"1": "Use `A=b*2`, and `s=b*3`."}
        one = part("both(b)", [1], "A table with s in it")
        self.assertIn("return s", held(one, statements=rule).straight(one) or "return s")
        self.assertNotIn("return A", held(one, statements=rule).straight(one) or "")


if __name__ == "__main__":
    unittest.main()
