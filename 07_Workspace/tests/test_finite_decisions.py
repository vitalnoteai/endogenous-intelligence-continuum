"""Exact small-case oracle and adversarial checks independent of reviewer assignments."""
from itertools import product
import random
import unittest

try:
    import numpy
except ImportError:
    numpy = None


@unittest.skipUnless(numpy is not None, "Use the scientific environment")
class FiniteDecisions(unittest.TestCase):
    def setUp(self):
        from bridge.continuum.finite.solver import Reasoner
        self.new = Reasoner
        self.worker = Reasoner(["fill","join"])

    def test_random_products_against_independent_enumeration(self):
        rng=random.Random(134516)
        for trial in range(120):
            n=rng.randint(2,6)
            names="abcdef"[:n]
            domains={k:rng.sample(range(-4,5),rng.randrange(1,5)) for k in names}
            lines=[]
            terms=[]
            for j in range(rng.randint(1,9)):
                x,y=rng.sample(names,2)
                m=rng.randint(-4,3)
                lines.append(f"Require {x} - {y} != {m}.")
                terms.append((x,y,m))
            direction=rng.choice(("Minimize","Maximize"))
            lines.extend(f"{direction} abs({x} - {y}) + {m}*{x} + {y}%3." for x,y,m in terms)
            project=dict(context="Opaque",domains=domains,goal="\n".join(lines))
            change=dict(context="Later",goal=f"Forbid a < b and a != 0.\n{direction} min(a,b).")
            for amended in (False,True):
                results={}
                for values in product(*domains.values()):
                    r=dict(zip(names,values))
                    if any(r[x]-r[y]==m for x,y,m in terms):
                        continue
                    if amended and r["a"]<r["b"] and r["a"]!=0:
                        continue
                    total=sum(abs(r[x]-r[y])+m*r[x]+r[y]%3 for x,y,m in terms)
                    results[values]=total+(min(r["a"],r["b"]) if amended else 0)
                if results:
                    best=(min if direction=="Minimize" else max)(results.values())
                else:
                    best=None
                arg=change if amended else None
                answer,record=self.worker.solve(project,arg)
                cold,_=self.new(["fill","join"]).solve(project,arg)
                self.assertEqual(cold,answer)
                self.assertEqual(answer["feasible"],len(results))
                self.assertEqual(answer["best"],best)
                self.assertEqual(answer["optimal"],sum(v==best for v in results.values()))
                if results:
                    key=tuple(answer["choice"][k] for k in names)
                    self.assertEqual(results[key],best)
                else:
                    self.assertIsNone(answer["choice"])
                self.assertEqual(record["computed"]+record["reused"],record["plan"]["cells"])

    def test_caching_tracks_dependencies_and_values(self):
        p=dict(context="Opaque",domains={k:[0,1,2] for k in "abcd"},
               goal="Maximize a+b.\nMaximize c+d.\nForbid c==d.")
        first,_=self.worker.solve(p)
        amended,trace=self.worker.solve(p,dict(context="revision",goal="Require c < 1."))
        self.assertGreater(trace["reused"],0)
        self.assertGreater(trace["computed"],0)
        self.assertLess(amended["best"],first["best"])
        changed=dict(p,domains=dict(p["domains"],a=[-2,-1]))
        again,fresh=self.worker.solve(changed)
        self.assertEqual(fresh["reused_tables"],0)
        self.assertEqual(again,self.new(["fill"]).solve(changed)[0])
        rebuilt,trace=self.worker.solve(dict(changed,goal="Minimize a+b."))
        self.assertEqual(trace["reused"],0)
        self.assertEqual(rebuilt["best"],-2)

    def test_total_interpreter_and_product_bounds(self):
        p=dict(context="x",domains=dict(x=[0,1]))
        for line in ["Maximize __import__('os').","Maximize x and (3//x).","Require x.",
                     "Maximize True.","Maximize x**2.","Require x == 1.\nMaximize 3//x.",
                     "Maximize 100000000 * 2.","Maximize x.\nMinimize x.","Maximize x + other.",
                     "Maximize (lambda:x)().","Maximize x.__class__.","Maximize x or x[0]."]:
            with self.assertRaises(ValueError,msg=line):
                self.worker.solve(dict(p,goal=line))
        with self.assertRaises(ValueError):
            self.worker.solve(dict(p,domains={"x":[True]},goal="Minimize x."))
        large={f"x{i}":list(range(10)) for i in range(17)}
        result,_=self.worker.solve(dict(p,domains=large,goal="Minimize 0."))
        self.assertEqual(result["feasible"],10**17)
        self.assertEqual(result["optimal"],10**17)
        with self.assertRaises(ValueError):
            self.worker.solve(dict(p,domains=dict(large,x=[0,1]),goal="Minimize 0."))

    def test_different_programs_same_answer_and_abstention(self):
        from bridge.continuum.finite.solver import CapacityError
        from verification.p11.decisions.trial import delivery
        d={f"x{i}":[0,1] for i in range(24)}
        p=dict(domains=d,goal="\n".join([f"Maximize x0*x{i}." for i in range(1,24)]),context="test")
        with self.assertRaises(CapacityError):
            self.new([None]).solve(p)
        answer,log=self.worker.solve(p)
        self.assertEqual((answer["best"],answer["feasible"],answer["optimal"]),(23,2**24,1))
        self.assertLess(log["computed"],100)
        self.assertIsNone(delivery([{"id":"q"}],{"q":answer},360.001)["q"])

    def test_early_stage_unchanged_by_later_evidence(self):
        from verification.p11.decisions.trial import prepare,local
        p=dict(context="A",domains=dict(x=[0,1]),goal="Maximize x.")
        c=dict(context="B",goal="Require x == 0.")
        first=prepare("A",[p]*7,None)
        self.assertTrue(all("change" not in t for t in first))
        cache={}
        for changes,best in ((None,1),([c]*7,0)):
            answers,_=local("reuse",prepare("A",[p]*7,changes),dict(active=["fill"]),cache)
            self.assertTrue(all(r["best"]==best for r in answers.values()))
