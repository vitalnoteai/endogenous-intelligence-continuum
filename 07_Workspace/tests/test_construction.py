from copy import deepcopy
from itertools import islice
from unittest import TestCase
from unittest.mock import patch
import json
import tempfile

from bridge.continuum.construct_skill import EXAMPLE
from bridge.continuum.construction import choose
from bridge.continuum.gaps import diagnose
from bridge.continuum.procedures import prepare, interpret, primitives, expand, abstraction, weaken, bindings
from bridge.registry import execute


class ConstructionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch = json.loads(EXAMPLE.read_bytes())
        cls.library = prepare(cls.batch["sources"])
        cls.parents = [s["program"] for s in cls.library["support"]]

    def test_origin_is_data_dependent(self):
        library = self.library
        self.assertEqual(len(list(primitives())),540)
        self.assertEqual(len(list(expand(library["rule"]))),library["rule"]["limit"])
        for earlier in self.parents:
            self.assertIn(earlier,list(expand(library["rule"])))
        later = choose(self.batch["target"],[],library["rule"])
        self.assertEqual(later["status"],"derived")
        self.assertNotEqual(later["method"]["origin"],"primitive")
        self.assertNotIn(later["method"]["program"],self.parents)
        self.assertEqual(later["fit"]["proposals"],18)
        self.assertEqual(choose(self.batch["target"],[],library["rule"],0)["status"],"unresolved")
        for k in ("hop","op","reduce"):
            changed = [dict(p, **{k:next(q[k] for q in primitives() if q[k]!=p[k])}) for p in self.parents]
            self.assertNotEqual(abstraction(changed)["pattern"], library["rule"]["pattern"])

    def test_equality_and_refusal(self):
        p = next(primitives())
        r = abstraction([dict(p,a=i,b=i) for i in range(3)])
        self.assertEqual(r["limit"],3)
        self.assertEqual(weaken(r)["limit"],9)
        with self.assertRaises(ValueError):
            bindings(r,dict(p,b=1))
        with self.assertRaises(ValueError):
            list(expand(dict(r,effects=["write"])))
        with self.assertRaises(ValueError):
            interpret(dict(p,hop=True),self.batch["probe"])
        with self.assertRaises(ValueError):
            interpret(p,self.batch["probe"],0)
        with self.assertRaises(ValueError):
            interpret(dict(p,answer=1),self.batch["probe"])

    def test_relabeling_keeps_semantics(self):
        g = self.batch["probe"]
        n = len(g["values"])
        renamed = dict(values=g["values"][::-1],links=[[n-j-1 for j in v[::-1]] for v in g["links"]])
        for p in islice(primitives(),0,540,7):
            a,b = interpret(p,g),interpret(p,renamed)
            self.assertEqual(a["scores"],b["scores"])
            self.assertEqual(a["terms"],[t[::-1] for t in b["terms"]])
            self.assertEqual(a["steps"],b["steps"])

    def test_null_error_and_known_case(self):
        t = self.batch["target"]
        self.assertEqual(diagnose(t + [t[0]])["status"],"invalid")
        conflict = dict(t[0],label=1-t[0]["label"])
        self.assertEqual(diagnose(t+[conflict])["status"],"unresolved")
        self.assertEqual(diagnose([dict(r,label=0) for r in t])["status"],"ordinary")
        bad = deepcopy(t)
        bad[0]["graph"]["links"][1][1] = -1
        self.assertEqual(diagnose(bad)["status"],"invalid")

    def test_project_round_trip_and_denial(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ", EIC_STATE_DIR=tmp):
            r = execute("eic.construct",{})["result"]["data"]
            memory = execute("eic.memory",dict(run=r["run"]))["result"]["data"]
            self.assertEqual(memory["result"],r)
            events = [e["kind"] for e in memory["events"]]
            self.assertLess(events.index("method-frozen"),events.index("prediction-sealed"))
            self.assertLess(events.index("prediction-sealed"),events.index("calibration"))
            self.assertTrue(all(d["forecast"]["valid"] for d in r["decisions"]))
            denied = execute("eic.construct",dict(deny=True))["result"]["data"]
            self.assertIsNone(denied["calibration"]["orientation"])
            self.assertFalse(any(d["identified"] for d in denied["decisions"]))
            self.assertEqual(denied["state"],"unresolved")
