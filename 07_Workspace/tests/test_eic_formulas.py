"""Whether a program that holds other programs against the formulas of a request can be relied on: it must not call right what is wrong, and above all not the other way round."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bridge.eic import formulas as F

TOLD = """The uptake follows `U=min(a,b)-r`, with `r=0.013*V` and `V(T)=V25*2.2^((Tc-25)/10)`. With `n=p/(R*T)` the flux
is `g=k*U*h/c*p+g0`, and `c=c0-1.4*w*U/n*p`. Here `V25=30 Pa`. For the other kind take `r=0.02*V`. Write `data/out.csv`."""
RIGHT = """
import math
GAS = 8.314
def flux(row, k, g0):
    tc = row["temp"] - 273.15
    v = row["V25"] * 2.2 ** ((tc - 25.0) / 10.0) * row["share"]
    loss = 0.013 * v
    uptake = min([row["a"], row["b"]]) - loss
    air = row["p"] / (GAS * row["temp"])
    c = row["c0"] - 1.4 * row["w"] * uptake * 1e-6 / air * row["p"]
    g = k * uptake * 1e-6 * row["h"] / c * row["p"] + g0
    return {"g": g, "c": c}
"""


class Read(unittest.TestCase):
    def test_formulas_are_found_with_what_they_work_out(self):
        self.assertEqual([(n, w) for n, w, _ in F.read(TOLD)], [("U", "U=min(a,b)-r"), ("r", "r=0.013*V"), ("V", "V(T)=V25*2.2^((Tc-25)/10)"), ("n", "n=p/(R*T)"), ("g", "g=k*U*h/c*p+g0"), ("c", "c=c0-1.4*w*U/n*p"), ("r", "r=0.02*V")])

    def test_what_cannot_be_worked_out_is_left_alone(self):
        self.assertEqual(F.read("`x=3 Pa`, `y`, `f(x)`, `a.csv`, `if a: b`, `s=[1,2]`, `z=a@b`, `x<=y`, $\\\\frac{a}{b}$"), [])


class Compare(unittest.TestCase):
    def differ(self, a, b):
        self.assertIn(a, RIGHT)
        return F.compared(TOLD, RIGHT.replace(a, b))

    def test_a_right_program_is_right_whatever_its_names_steps_and_units_are(self):
        self.assertEqual(F.compared(TOLD, RIGHT), ([], ["r=0.02*V"]))

    def test_a_term_left_out_a_sign_and_a_wrong_name_are_shown_beside_the_formula(self):
        for a, b in (("* row[\"h\"] / c", "/ c"), ("- 1.4 * row", "+ 1.4 * row"), ("/ c * row[\"p\"] + g0", "/ row[\"c0\"] * row[\"p\"] + g0"), ("+ g0", "- g0")):
            pairs, _ = self.differ(a, b)
            self.assertEqual(len(pairs), 1, (a, b, pairs))
            self.assertIn(pairs[0][0], ("g=k*U*h/c*p+g0", "c=c0-1.4*w*U/n*p"))

    def test_a_wrong_number_leaves_the_formula_unfound(self):
        for a, b, words in (("0.013", "0.13", "r=0.013*V"), ("2.2 **", "2.4 **", "V(T)=V25*2.2^((Tc-25)/10)"), ("/ 10.0)", "/ 20.0)", "V(T)=V25*2.2^((Tc-25)/10)")):
            self.assertIn(words, self.differ(a, b)[1])

    def test_a_first_guess_and_a_special_case_under_the_same_name_are_no_fault(self):
        self.assertEqual(F.compared(TOLD, RIGHT.replace("    return {", "    if uptake < 0:\n        g = g0\n        c = row[\"c0\"] / 2.0\n    return {"))[0], [])

    def test_another_name_that_the_request_uses_itself_is_not_taken_for_the_one_that_is_meant(self):
        self.assertIn("r=0.013*V", F.compared("Take `r=0.013*V` and `V25=30 Pa`.", "r = 0.013 * V25")[1])
        self.assertEqual(F.compared("Take `r=0.013*V` and `V25=30 Pa`.", "r = 0.013 * V_leaf"), ([], []))

    def test_what_two_programs_work_out_is_found_under_the_names_of_the_formula_only(self):
        self.assertEqual(F.twice(TOLD, RIGHT, "def again(V):\n    r = 0.013 * V\n    x = V / 7\n    return r"), [])           # one name is not enough to tell a formula by
        self.assertEqual(F.twice(TOLD, RIGHT, "def again(V25, Tc, a, b):\n    v = V25 * 2.2 ** ((Tc - 25) / 10)\n    other = a / b\n    return v"), ["V(T)=V25*2.2^((Tc-25)/10)"])

    def test_what_is_no_program_says_nothing(self):
        self.assertEqual(F.compared(TOLD, "def (:"), ([], []))


class Order(unittest.TestCase):
    def test_what_a_function_was_called_with_is_read_off_without_what_only_turns_units(self):
        self.assertEqual(F.passed(["C", "V", "k"], "x = work_out(dose_mg, V=volume_l, k=clearance / volume_l)"), {"C": "dose_mg", "V": "volume_l", "k": "clearance / volume_l"})
        self.assertEqual(F.passed(["T", "A", "p"], "f(T=row['t_air_K'] - 273.15, A=uptake * 1e-6, p=params['p_pa'])"), {"T": "t_air_K", "A": "uptake", "p": "p_pa"})
        self.assertEqual(F.passed(["R", "x"], "f(R=8.314, x='all', other=y)"), {})             # a number is nobody's name
        self.assertEqual([F.passed(["a"], x) for x in ("nothing", "f(a=", "f(...)")], [{}] * 3)
        self.assertEqual(F.instead("HR*SV/1000", {"HR": "hr_bpm", "SV": "stroke_ml"}), F.passed(["CO"], "f(CO=hr_bpm*stroke_ml/1000)")["CO"])
        self.assertEqual(F.instead("CO = 2 * open*(1 - closed", {}), "")

    def test_what_depends_on_itself_in_a_circle_is_found_and_comes_after_what_it_rests_on(self):
        self.assertEqual(F.order("Close it with `rs=cf/gs`, `gs=m*A*h/cs+b0`, `cs=ca-rb*A/cf`, `Ci=cs-rs*A/cf`, `A=min(Wc, 0.5*V)-R` and `Wc=V*Ci/(Ci+K)`, where `cf=p/(8.3*T)` and `V=V25*2^T`. Then `total=A*area`."),
                         [(["cf"], False), (["V"], False), (["rs", "gs", "cs", "Ci", "A", "Wc"], True), (["total"], False)])

    def test_something_that_goes_into_a_formula_under_another_name_closes_the_circle_too(self):
        text = "`A=a*C-r`, `C=c0-w*A_mol`"
        self.assertEqual(F.order(text), [(["C"], False), (["A"], False)])
        self.assertEqual(F.order(text, {"A_mol": "A"}), [(["A", "C"], True)])


if __name__ == "__main__":
    unittest.main()
