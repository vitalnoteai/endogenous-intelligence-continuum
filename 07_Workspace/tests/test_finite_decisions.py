"""Exact small-case oracle and adversarial checks independent of reviewer assignments."""
from itertools import product
import json
import os
import random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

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
        from bridge.continuum.finite.language import parse
        from bridge.continuum.finite.sparse import recover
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
                sparse,_=recover(parse(project,arg))
                for name in ("feasible","best","optimal"):
                    self.assertEqual(answer[name],sparse[name])
                if sparse["choice"] is not None:
                    self.assertEqual(results[tuple(sparse["choice"][k] for k in names)],best)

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

    def test_decision_requires_independent_coverage_and_no_critical_loss(self):
        from verification.p11.decisions.decision import qualify,K,theoretical_minimum
        self.assertEqual(K,112)
        n=theoretical_minimum(1.)
        evidence=[(str(i),True,False) for i in range(n)]
        flags=dict(eligible=True,resources=True,random_sample=True,approved_margin=True)
        self.assertEqual(qualify(evidence[:1],**flags)["simultaneous95"],[-1.,1.])
        self.assertFalse(qualify(evidence[:-1],**flags)["qualifies"])
        self.assertTrue(qualify(evidence,**flags)["qualifies"])
        for k in flags:
            self.assertFalse(qualify(evidence,**dict(flags,**{k:False}))["qualifies"])
        self.assertFalse(qualify(evidence,**flags,absent=["missing human"])["qualifies"])
        more=[(str(i),True,False) for i in range(100)]
        more.append(("critical",False,True))
        self.assertFalse(qualify(more,**flags)["qualifies"])
        with self.assertRaises(ValueError):
            qualify(evidence+evidence,**flags)

    def test_disputed_and_late_scores_cannot_pass(self):
        from verification.p11.decisions.decision import grade_matrix,ARMS,PHASES
        slots={str(i):k for i,k in enumerate(ARMS)}
        ids=[f"A{i:02d}" for i in range(1,8)]
        grade=lambda:{s:{k:{"initial":True,"change":True,"pass":True} for k in ids} for s in slots}
        records={s:dict(outputs={a:dict(end=1,delivery={k:{} for k in ids}) for a in ARMS}) for s in PHASES}
        right=grade()
        self.assertEqual(len(grade_matrix("A",slots,records,grade(),right)),7)
        right["2"]["A01"]["change"]=False
        with self.assertRaises(ValueError):
            grade_matrix("A",slots,records,grade(),right)
        records["change"]["outputs"]["reuse"]["end"]=361
        with self.assertRaises(ValueError):
            grade_matrix("A",slots,records,grade(),grade())

    def test_reopen_and_revise_original_only(self):
        from verification.p11.decisions.report import SAMPLE
        from bridge.registry import execute
        with TemporaryDirectory() as f,patch.dict(os.environ,EIC_STATE_DIR=f):
            first=execute("eic.decide",dict(request=json.dumps(SAMPLE)))["result"]["data"]
            update=dict(initial=first["run"],request=json.dumps(dict(context="More",goal="Require mosaics >= 2.")))
            result=execute("eic.decide",update)["result"]["data"]
            self.assertEqual(first["answer"],result["previous"])
            self.assertLess(result["answer"]["best"],first["answer"]["best"])
            reopened=execute("eic.memory",dict(run=result["run"]))["result"]["data"]
            self.assertEqual(reopened["result"],result)
            self.assertEqual(reopened["dependencies"],[first["run"]])
            with self.assertRaises(ValueError):
                execute("eic.decide",dict(update,initial=result["run"]))
            with self.assertRaises(ValueError):
                execute("eic.decide",dict(update,project="unrelated"))
            with self.assertRaises(ValueError):
                execute("eic.decide",dict(request='{"domains":{},"domains":{}}'))

    def test_exact_presentation_above_javascript_safe_range(self):
        from bridge.continuum.finite_skill import readable
        self.assertEqual(readable(dict(feasible=10**17-1))["feasible"],"99999999999999999")

    def test_capacity_release_needs_fresh_success_and_no_regression(self):
        from verification.p11.decisions.recovery_audit import review
        cases=[dict(id=f"{tag}{i:02d}",suite=tag,errors=[],used=[],passes=dict(dense=True,adaptive=True))
               for tag in "ABCD" for i in range(1,8 if tag in "AB" else 9)]
        cases[0]["passes"]["dense"]=False
        self.assertFalse(review(cases)["retained"])
        cases[-1]["passes"]["dense"]=False
        self.assertTrue(review(cases)["retained"])
        cases[1]["passes"]["adaptive"]=False
        self.assertFalse(review(cases)["retained"])
        cases[1]["passes"]["adaptive"]=True
        cases[-1]["errors"]=[["adaptive","change"]]
        cases[-1]["used"]=["change"]
        self.assertFalse(review(cases)["retained"])
        with self.assertRaises(ValueError):
            review(cases[:-1])

    def test_workspace_replays_refusal_and_verified_recovery(self):
        from bridge.continuum.finite_skill import decide
        from bridge.continuum.finite.solver import CapacityError
        from verification.p11.decisions.common import HERE,read
        root=HERE/"runs"/"retryA"
        saved=read(root/"results.json")["adaptive"]
        initial=json.dumps(read(root/"initial.json")[5])
        change=json.dumps(read(root/"change.json")[5])
        with self.assertRaises(CapacityError):
            decide(initial,None,"dense")
        recovered=decide(initial,None)
        self.assertEqual(recovered["trace"]["strategy"],"sparse")
        self.assertEqual(recovered["answer"],saved["initial"]["A06"]["answer"])
        revised=decide(change,dict(recovered,run="1"*32),"dense")
        self.assertEqual(revised["answer"],saved["change"]["A06"]["answer"])
        self.assertEqual(revised["method"],"adaptive")
        with patch("bridge.continuum.finite_skill.REVIEWED_RECOVERY","f"*64):
            with self.assertRaisesRegex(ValueError,"review changed"):
                decide(initial,None)

    def test_sparse_capacity_recovery_and_unrestricted_decline(self):
        from bridge.continuum.finite.sparse import Adaptive
        from bridge.continuum.finite.solver import CapacityError
        d={f"x{i}":[0,1] for i in range(24)}
        hard=[f"Require x0 != x{i}." for i in range(1,24)]
        p=dict(context="trial",domains=d,goal="Minimize 1.\n"+"\n".join(hard))
        solver=Adaptive([None])
        r,trace=solver.solve(p)
        self.assertEqual(trace["strategy"],"sparse")
        self.assertEqual((r["feasible"],r["best"],r["optimal"]),(2,1,2))
        changed,_=solver.solve(p,dict(context="pin",goal="Require x17 == 0."))
        self.assertEqual(changed["feasible"],1)
        with self.assertRaises(CapacityError):
            solver.solve(dict(p,goal="\n".join(f"Minimize x0+x{i}." for i in range(1,24))))
        with self.assertRaisesRegex(ValueError,"division"):
            solver.solve(dict(p,goal=p["goal"]+"\nMinimize 1//x0."))

    def test_streaming_ties_are_counted_across_chunk_boundaries(self):
        from bridge.continuum.finite.language import parse
        from bridge.continuum.finite.sparse import recover
        p=dict(context="trial",domains={v:[0,1,2] for v in "pqrs"},
               goal="Require p!=q.\nForbid r==s.\nMinimize abs(p-r).")
        with patch("bridge.continuum.finite.sparse.MAX_BUCKET",4):
            r,_=recover(parse(p))
        self.assertEqual((r["feasible"],r["optimal"],r["best"]),(36,12,0))
        for extra in ("Require 0.","Forbid 1."):
            empty,_=recover(parse(dict(p,goal=p["goal"]+"\n"+extra)))
            self.assertEqual(empty,dict(feasible=0,best=None,optimal=0,choice=None))
