"""Exercise the numeric learner, the measurement boundary, and persistent fresh predictions."""
import csv
import io
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bridge.registry import execute

try:
    import numpy as np
    import scipy
except ImportError:
    np = None


class Discovery(TestCase):
    def setUp(self):
        if np is None:
            self.skipTest("Install requirements-native.txt for the numerical lab")
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patcher = patch.dict(os.environ,EIC_STATE_DIR=folder.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_graph_is_costed_and_non_executable(self):
        from bridge.continuum.discovery.graph import X, power, evaluate, serialize, eligible, cost
        graph = serialize(power(X,8))
        self.assertEqual(cost(graph)["ops"],3)
        self.assertFalse(eligible(graph,{"ops":2}))
        self.assertEqual(evaluate(graph,2.),256.)
        for invalid in ([],[["x"],["*",0,1]],[["exec",0]],[["c",math.inf]],
                        [["x"],["+",True,0]], [["c",1],["sqrt",-1]]):
            with self.assertRaises(ValueError):
                evaluate(invalid,2.)

    def test_invalid_observations(self):
        from bridge.continuum.discovery.search import arrays
        for x in ([1,2,3,np.inf],[1,2,3,3],[],[1,2,3,np.nan]):
            with self.assertRaises(ValueError):
                arrays(dict(x=x,y=[0]*len(x),w=[1]*len(x)))
        for content in ("x,y\n1,nan","x,y,w\n1,2,0","x,y,w\n1,2,infinity",
                        "x,y\n"+"1,2\n"*80,"x,y\n1,2,3","wrong,y\n1,2"):
            with self.assertRaises(ValueError):
                execute("eic.discover",{"csv_text":content})

    def test_untouched_rows_can_falsify_the_same_hypothesis(self):
        def predict(amend):
            stream = io.StringIO()
            writer = csv.writer(stream)
            writer.writerow(["x","y","w"])
            for i in range(96):
                x=(i+1)/96
                writer.writerow([x,(1+x)**.25+int(amend and i==16),1])
            record = execute("eic.discover",dict(project="future",csv_text=stream.getvalue()))["result"]["data"]
            stored = execute("eic.memory",dict(project="future",run=record["run"]))["result"]["data"]
            self.assertEqual(record,stored["result"])
            return record["studies"][0]
        original,adverse = predict(False),predict(True)
        self.assertEqual(original["hypothesis"],adverse["hypothesis"])
        self.assertEqual(original["status"],"prediction held")
        self.assertEqual(adverse["status"],"prediction missed")
        self.assertNotEqual(original["source"],adverse["source"])
        self.assertEqual(adverse["test_count"],16)
        self.assertEqual(adverse["witness"]["input"],17/96)
        self.assertGreater(adverse["witness"]["error"],.99)

    def test_structural_extension_infers_powers_from_data(self):
        from bridge.continuum.discovery.balances import leading
        from fractions import Fraction
        x=np.geomspace(.001,.2,40)
        for exponent in (.25,.5,1.,1.5,2.):
            self.assertEqual(leading(x,4*x**exponent),(Fraction(exponent),4.))
        self.assertIsNone(leading(x,np.exp(5*x)))

    def test_learner_has_no_field_or_examiner_dependencies(self):
        from bridge.continuum import discovery
        import ast
        sources=Path(discovery.__file__).parent.glob("*.py")
        allowed={"numpy","scipy","dataclasses","hashlib","itertools","operator","json","fractions"}
        for source in sources:
            for n in ast.walk(ast.parse(source.read_text(encoding="utf8"))):
                if isinstance(n,ast.Import):
                    self.assertTrue(all(a.name.split(".")[0] in allowed for a in n.names))
                if isinstance(n,ast.ImportFrom):
                    self.assertTrue(n.level==1 or n.module.split(".")[0] in allowed)
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
                    self.assertNotIn(n.func.id,{"open","eval","exec","__import__"})
