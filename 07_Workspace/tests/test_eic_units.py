"""Units in ordinary text, and what becomes of a value when a formula needs it in another one."""
import unittest

from bridge.eic import units as U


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

    def test_it_is_said_as_a_formula(self):
        self.assertEqual(U.formula("Tc", "t_air_K", U.turned("K", "°C")), "Tc=t_air_K-273.15")
        self.assertEqual(U.formula("A_mol", "A", U.turned("umol m-2 s-1", "mol m-2 s-1")), "A_mol=A*1e-06")


if __name__ == "__main__":
    unittest.main()
