from copy import deepcopy
from unittest import TestCase

from bridge.continuum.problem import World, problems


class TestWorld(TestCase):
    def test_partial_retraction_and_conflict(self):
        w = World()
        for scope in problems.PROFILES:
            t = problems.workload(scope, "same-case")
            prior = w.put(scope, t)
            other = w.put(scope+"x", t)
            proposal = w.predict(scope, prior["plan"])
            replacement = problems.variant(t,"tighter")
            with self.assertRaises(ValueError):
                w.put(scope, replacement, correction=False)
            with self.assertRaises(ValueError):
                w.put(scope, replacement, at=0)
            with self.assertRaises(ValueError):
                w.put(scope, replacement, units={"time":"m3"})
            self.assertTrue(w.live(prior["id"]))
            revised = w.put(scope, replacement)
            self.assertFalse(w.live(prior["id"]))
            self.assertTrue(w.live(other["id"]))
            self.assertFalse(w.live(proposal["id"]))
            self.assertTrue(w.live(revised["id"]))
            self.assertTrue(w.live(prior["dependencies"]["unit"]))
            self.assertTrue(w.predict(scope,revised["plan"])["valid"])

    def test_canonical_time_and_units(self):
        w = World()
        t = problems.workload("D21", "units")
        r = w.put("demo", t)
        equivalent = deepcopy(t)
        for job in equivalent["jobs"]:
            for k in ("release", "due", "duration"):
                job[k] *= 60
        for k in ("horizon", "separation"):
            equivalent[k] *= 60
        self.assertEqual(w.put("demo", equivalent, {"time":"s"})["id"],r["id"])
        self.assertFalse(w.predict("demo",[])["valid"])
        equivalent["separation"] += 1
        with self.assertRaises(ValueError):
            w.put("demo", equivalent, {"time":"s"})
