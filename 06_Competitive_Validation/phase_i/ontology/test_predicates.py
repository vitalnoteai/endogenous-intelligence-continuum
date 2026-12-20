import unittest
from decimal import Decimal

from predicates import (EVIDENCE, RECOVERY, RESERVE, F, T, U, Obligation, apparent_recovery,
                        evidence_sufficient, obligations_resolved, persistent_window, recovered, reserve_adequate)


class PredicateControls(unittest.TestCase):
    def test_reserve_requires_more_than_magnitude(self):
        self.assertEqual(reserve_adequate({"magnitude": T}), U)
        self.assertEqual(reserve_adequate({"magnitude": T, "topology_and_accessibility": F}), F)
        self.assertEqual(reserve_adequate(dict.fromkeys(RESERVE, T)), T)

    def test_evidence_absent_and_failed_are_distinct(self):
        self.assertEqual(evidence_sufficient({"provenance": T}), U)
        self.assertEqual(evidence_sufficient({"integrity": F}), F)
        self.assertEqual(evidence_sufficient(dict.fromkeys(EVIDENCE, T)), T)

    def test_open_world_obligations(self):
        self.assertEqual(obligations_resolved([], U, 10), U)
        self.assertEqual(obligations_resolved([], F, 10), U)
        self.assertEqual(obligations_resolved([], T, 10), T)
        self.assertEqual(obligations_resolved([Obligation(12, "open", None)], U, 10), F)
        self.assertEqual(obligations_resolved([Obligation(12, None, None)], T, 10), U)

    def test_authority_and_preserved_supersession(self):
        self.assertEqual(obligations_resolved([Obligation(12, "cancelled", 9, authority=F)], T, 10), F)
        self.assertEqual(obligations_resolved([Obligation(12, "cancelled", 9, authority=T)], T, 10), T)
        self.assertEqual(obligations_resolved([Obligation(12, "superseded", 9)], T, 10), U)
        self.assertEqual(obligations_resolved([Obligation(12, "superseded", 9, provenance=T)], T, 10), T)

    def test_deadline_escalation_and_observation_time(self):
        self.assertEqual(obligations_resolved([Obligation(8, "completed", 9)], T, 10), U)
        self.assertEqual(obligations_resolved([Obligation(8, "completed", 9, escalation_recorded=F)], T, 10), F)
        self.assertEqual(obligations_resolved([Obligation(8, "completed", 9, escalation_recorded=T)], T, 10), T)
        self.assertEqual(obligations_resolved([Obligation(12, "completed", 11)], T, 10), U)

    def test_no_headline_promotion(self):
        self.assertEqual(recovered({"recovery_criterion": T}), U)
        self.assertEqual(recovered({"recovery_criterion": T, "safety": F}), F)
        self.assertEqual(recovered(dict.fromkeys(RECOVERY, T)), T)
        self.assertEqual(apparent_recovery(T, U), T)
        self.assertEqual(apparent_recovery(T, F), T)
        self.assertEqual(apparent_recovery(T, T), F)
        self.assertEqual(apparent_recovery(U, U), U)
        self.assertEqual(apparent_recovery(F, U), F)

    def test_missing_exposure_and_contradiction(self):
        six = {h: Decimal(".99") for h in range(143,149)}
        self.assertEqual(persistent_window(six), (T, 143, 149))
        six.pop(147)
        self.assertEqual(persistent_window(six), (U, None, None))
        poor = {h: Decimal(".98") for h in range(143,167) if h != 150}
        self.assertEqual(persistent_window(poor), (F, None, None))

    def test_boundary_and_invalid_quantities(self):
        vals = {h: Decimal(".98") for h in range(143,167)}
        vals.update({h: Decimal(".99") for h in range(161,167)})
        self.assertEqual(persistent_window(vals), (T, 161, 167))
        vals[161] = Decimal(".989999")
        vals[167] = Decimal("1")
        self.assertEqual(persistent_window(vals), (F, None, None))
        for val in ("NaN", "1.001", "-.2"):
            with self.assertRaises(ValueError):
                persistent_window({143: Decimal(val)})
        with self.assertRaises(ValueError):
            reserve_adequate({"magnitude": True})
        with self.assertRaises(ValueError):
            recovered({"unregistered_condition": T})


if __name__ == "__main__":
    unittest.main()
