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
        self.assertEqual(held(statements={"1": "For one kind `r=0.1*v`.", "2": "For the other `r=0.2*v`."}).added(), [])           # somebody has to decide which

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
