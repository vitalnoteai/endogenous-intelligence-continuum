"""Units in ordinary text, and what becomes of a value when a formula needs it in another one."""
import unittest

from bridge.eic import formulas as F
from bridge.eic import units as U

LEAF = """`cf=p_atm/(R*T)` `cs=ca-1.37*rb*A_mol/cf*p_atm` `gs=m*A_mol*h_s/cs*p_atm+b0` `rs=cf/gs` `Ci=cs-1.65*rs*A_mol/cf*p_atm`
          `V=V25*2.4^((Tc-25)/10)/(1+exp((-2.2e5+710*(Tc+273.16))/(R*(Tc+273.16))))`"""
UNITS = {"p_atm": "Pa", "R": "J mol^-1 K^-1", "T": "K", "Tc": "K", "ca": "Pa", "rb": "s m^-1", "b0": "mol m^-2 s^-1", "A_mol": "umol CO2 m^-2 s^-1", "Ci": "Pa"}
trees = lambda text: [(name, tree) for name, _, tree in F.read(text)]


class Units(unittest.TestCase):
    def test_the_same_quantity_in_another_unit(self):
        for have, need, way in (("K", "°C", (1, -273.15)), ("Kelvin", "Celsius", (1, -273.15)), ("degrees Celsius", "K", (1, 273.15)), ("umol CO2 m^-2 s^-1", "mol m-2 s-1", (1e-6, 0)), ("µmol/(m² s)", "mol m⁻² s⁻¹", (1e-6, 0)), ("kPa", "Pa", (1000, 0)), ("mbar", "hPa", (1, 0)),
                                ("m", "cm", (100, 0)), ("mg/L", "g m^-3", (1, 0)), ("mL/h", "mL/min", (1 / 60, 0)), ("mmHg", "Pa", (133.322, 0)), ("deg", "rad", (0.0174532925199, 0)), ("W/m^2", "W m-2", (1, 0)), ("mM", "mol/m3", (1, 0)), ("g", "kg", (1e-3, 0)), ("J/(mol K)", "kJ mol^-1 K^-1", (1e-3, 0)), ("g N m-2", "kg m-2", (1e-3, 0)), ("gC/m2/s", "mg C m^-2 s^-1", (1000, 0))):
            got = U.turned(have, need)
            self.assertIsNotNone(got, (have, need))
            self.assertAlmostEqual(got[0], way[0], 9, (have, need))
            self.assertAlmostEqual(got[1], way[1], 9, (have, need))

    def test_what_does_not_measure_the_same_cannot_be_turned_into_each_other(self):
        for have, need in (("mol m^-2 s^-1", "W/(m·K)"), ("Pa", "dimensionless (or mass/m"), ("s m^-1", "kg/(m^2*s) or Pa*s/m^2 ("), ("Pa", "same as esat(T) (e.g., k"), ("K", "K/s"), ("", "Pa"), ("1", "%"), ("beats", "Hz"), ("umol", "mol/s")):
            self.assertIsNone(U.turned(have, need), (have, need))

    def test_what_has_to_be_turned_is_worked_out_by_cancelling(self):
        """As before a dose is drawn up: everything that is not in the unit of the answer has to cancel."""
        right = {"Tc": (1.0, -273.15), "A_mol": (1e-6, 0.0), "ca": (1.0, 0.0)}
        for name, known in (("all known", UNITS), ("without the result", {k: u for k, u in UNITS.items() if k != "Ci"}), ("one unit wrong", {**UNITS, "m": "mol m^-2 s^-1"}), ("one unreadable", {**UNITS, "rs": "slow"})):
            got = U.turning(trees(LEAF), known, ["Tc", "ca", "A_mol", "b0", "m"])
            self.assertEqual({n: got.get(n) for n in right}, right, name)
            self.assertIn(got.get("b0"), (None, (1.0, 0.0)), name)
        pump = {"dose": "ug/kg/min", "weight": "kg", "rate": "mL/h", "conc": "mg/mL"}
        self.assertEqual(U.turning(trees("`rate=dose*weight*60/conc`"), pump, ["dose", "weight", "conc"]), {"conc": (1000.0, 0.0), "dose": (1.0, 0.0), "weight": (1.0, 0.0)})
        self.assertEqual(U.turning(trees("`k=B*exp(-Ea/(R*T))`"), {"k": "s^-1", "B": "s^-1", "Ea": "kJ/mol", "T": "K", "R": "J mol^-1 K^-1"}, ["B", "Ea", "T"]), {"Ea": (1000.0, 0.0), "B": (1.0, 0.0), "T": (1.0, 0.0)})

    def test_what_cancelling_leaves_open_stays_open(self):
        """Two readings that lead to different results are no result, and neither is a number that carries a unit of its own."""
        self.assertEqual(U.turning(trees("`SVR=80*(MAP-CVP)/CO`"), {"MAP": "mmHg", "CVP": "cmH2O", "CO": "L/min"}, ["MAP", "CVP", "CO"]), {})
        self.assertEqual(U.turning(trees("`E=0.408*(Rn-G)`"), {"Rn": "W m^-2", "G": "W m^-2", "E": "mm/d"}, ["Rn", "G"]), {"Rn": (1.0, 0.0), "G": (1.0, 0.0)})
        self.assertEqual(U.turning(trees("`E=0.6*x`"), {"x": "", "E": ""}, ["x"]), {})

    def test_constants_of_nature_come_from_the_tables(self):
        self.assertEqual(U.constant("R"), ("molar gas constant", 8.31446261815324, "J mol^-1 K^-1"))
        self.assertEqual([U.constant(x) for x in ("e", "esat", "pi", "physical_constants")], [None] * 4)               # one number under two units is not one constant

    def test_it_is_said_as_a_formula(self):
        self.assertEqual(U.formula("Tc", "t_air_K", U.turned("K", "°C")), "Tc=t_air_K-273.15")
        self.assertEqual(U.formula("A_mol", "A", U.turned("umol m-2 s-1", "mol m-2 s-1")), "A_mol=A*1e-06")


if __name__ == "__main__":
    unittest.main()
