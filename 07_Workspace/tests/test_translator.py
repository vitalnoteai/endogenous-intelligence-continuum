"""Integration and falsification tests for the RC-3.0 offline interpreter."""
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from translator.checks import allocations, circuits, connected, decisions, declarations, perturbations
from translator.finite import synthesize, reserve, apply
from translator.logic import (TRUE,FALSE,UNKNOWN,CONFLICT,case,interpret,paths,negate,both,either,evaluate)
from translator.model import FIXED,example,translate
from translator.operators import probes
from translator.records import registry


class Evidence(unittest.TestCase):
    def test_canonical_registry(self):
        d = registry()
        self.assertEqual([28,880,126,60,18],[len(d[k]) for k in ("modules","classes","relations","axioms","predicates")])
        self.assertTrue(all(len(r["sections"])==25 for r in d["classes"].values()))
        self.assertEqual([k for k,r in d["relations"].items() if not r["links"]],["BCSOR:047","BCSOR:119"])
        self.assertEqual(880,len(probes()))
        self.assertEqual(circuits()["boolean_valuations"],5016)
        self.assertEqual(declarations()["slot_omissions"],7496)
        self.assertEqual(connected()["role_links"],4401)

    def test_evidence_semantics(self):
        for x in (TRUE,FALSE,UNKNOWN,CONFLICT):
            self.assertEqual(negate(negate(x)),x)
            self.assertEqual(both(TRUE,x),x)
            self.assertEqual(either(FALSE,x),x)
            self.assertEqual(evaluate("known(z)",{"z":x}),TRUE if x==TRUE else FALSE)
        self.assertEqual(case({})["contract"],UNKNOWN)
        self.assertEqual(evaluate("x & ~x",dict(x=CONFLICT)),CONFLICT)
        self.assertEqual(evaluate("x | ~x",dict(x=None)),UNKNOWN)
        for gap in (None,"low_confidence","stale","missing","unknown",CONFLICT):
            d = interpret(dict(normalized=True,criteria=gap,consequential_action=True,
                               authorized_safe_exception=gap,authority=gap))
            self.assertEqual(d["predicates"]["P010"],TRUE)
            self.assertEqual(d["predicates"]["P016"],TRUE)
        d=interpret(dict(nonresponse=True,adequate_exposure=True,reassessment_obligation=False))
        self.assertIn("reopen_differential",d["events"])
        self.assertEqual(d["axioms"]["A20"]["state"],FALSE)
        self.assertEqual(interpret(dict(handoff=True))["axioms"]["A24"]["mode"],"should")
        with self.assertRaises(ValueError):
            interpret({"P009":True})

    def test_paths(self):
        links=[dict(source=u,target=v,relation=k,state=s) for u,v,k,s in
               [("a","b","BCSOR:047",TRUE),("b","c","BCSOR:119",TRUE),("b","d","BCSOR:119",UNKNOWN)]]
        self.assertEqual(paths(links,"a",["BCSOR:047","BCSOR:119"]),["c"])
        self.assertEqual(paths(links,"c",["BCSOR:119","BCSOR:047"]),[])
        self.assertEqual(paths(links,"a",["BCSOR:119"]),[])


class Synthesis(unittest.TestCase):
    def test_independent_enumeration(self):
        self.assertEqual(allocations(),1296)
        self.assertEqual(sum(decisions().values()),512)

    def test_lots_and_replenishment(self):
        needs=[dict(id=k,units=1,deadline=i) for i,k in enumerate(["a","b"],1)]
        lots=[dict(id="shared",capacity=1,available=0,routes={"a":1,"b":1})]
        self.assertFalse(reserve(lots,needs,2)["feasible"])
        lots.append(dict(id="refill",capacity=1,available=2,routes={"a":0,"b":1}))
        self.assertFalse(reserve(lots,needs,2)["feasible"])
        lots[1]["routes"]["b"]=0
        self.assertTrue(reserve(lots,needs,2)["feasible"])
        lots[1]["capacity"]=True
        with self.assertRaises(ValueError):
            reserve(lots,needs,2)

    def test_hidden_information_and_support(self):
        self.assertEqual(synthesize([{}]*3,["xy","yz","xz"],{},list("xyz"))["state"],"indistinguishable")
        r=[dict(x=x) for x in (True,1,"1",None)]
        out=synthesize(r,["a","b","c","d"],{"x":0},list("abcd"))
        policy=out["policy"]
        self.assertEqual([apply(policy,v) for v in r],list("abcd"))
        self.assertIsNone(apply(policy,{}))
        self.assertIsNone(apply(policy,{"x":1.0}))
        self.assertIsNone(apply(policy,{"x":"other"}))
        self.assertEqual(synthesize([{}],[[]],{},["a"])["state"],"infeasible")
        self.assertEqual(synthesize(r,["a","b","c","d"],{"x":0},list("abcd"),1)["state"],"unresolved")
        self.assertEqual(synthesize([{},{}],["ab","bc"],{},list("abc"))["policy"],{"choose":"b"})

    def test_application(self):
        self.assertEqual(len(perturbations()),28)
        s=example()
        out=translate(s)
        self.assertEqual(out["measurements"],["queue"])
        self.assertEqual(out["cost"],2)
        self.assertEqual(len(out["modules"]),28)
        trial=out["trials"][0][0]
        self.assertEqual(trial["predicates"]["P002"],TRUE)
        self.assertEqual(trial["predicates"]["P009"],UNKNOWN)
        self.assertEqual(trial["predicates"]["P010"],TRUE)
        self.assertIn("recovery_unconfirmed",trial["events"])
        s["base"]["new_evidence"]=True
        blocked=translate(s)
        self.assertEqual(blocked["state"],"infeasible")
        self.assertIn("reopen_differential",blocked["trials"][0][0]["events"])
        s["base"]["new_evidence"]=False
        self.assertEqual(translate(dict(s,forbid=["P009"]))["state"],"infeasible")
        s["costs"]={"total":0}
        self.assertEqual(translate(s)["state"],"indistinguishable")
        s["actions"][0]["lots"][0]["routes"]["verify"]=1
        self.assertEqual(translate(s)["measurements"],[])
        s["base"]["authority"]=True
        del s["facts"]["authority"]
        self.assertEqual(translate(s)["state"],"infeasible")

    def test_no_answer_channels_or_python(self):
        for expression in ("a.b", "__import__('os')", "missing", "1/0", "True+1", "0**2", "1==True",
                           "0 if True else missing", "[1]", {"a":"requested"}):
            s=example()
            s["laws"][0][2]=expression
            with self.assertRaises(ValueError):
                translate(s)
        for modification in (dict(allowed=["a"]),dict(goals=[]),dict(worlds=[]),
                             dict(facts={"resources":"has_origin"}),dict(costs={"drive":2})):
            with self.assertRaises(ValueError):
                translate(dict(example(),**modification))

    def test_bound_evidence_really_constrains_choice(self):
        s=example()
        row=registry()["classes"]["BCSO:0087"]
        facts={k:dict(source="test",revision=row["sha256"],status=True) for k in row["clauses"]}
        s["records"]=[dict(type=row["id"],context=s["context"],origin="test",time="t",id="fault",
                           fields={k:[] if k.endswith("[]") else "x" for k in row["slots"]},evidence=facts)]
        s["laws"].append(["no_fault","BCSO:0087","~latent"])
        # Class-bound obligations remain unresolved until every applicability is bound.
        from translator.logic import inputs
        for key in row["axioms"]:
            for k in inputs(registry()["axioms"][key]["when"]):
                if k not in s["facts"] and k not in FIXED:
                    s["facts"][k]="fault"
        self.assertEqual(translate(s)["state"],"realized")
        ev=next(iter(facts.values()))
        ev.pop("status")
        ev["port"]="latent"
        self.assertEqual(translate(s)["state"],"infeasible")
        ev["port"]="no_fault"
        self.assertEqual(translate(s)["state"],"realized")
        ev["revision"]="wrong"
        self.assertEqual(translate(s)["state"],"infeasible")

    def test_project_replay(self):
        from bridge.registry import execute
        def run(**kwargs):
            return execute("eic.translate",kwargs)["result"]["data"]
        with TemporaryDirectory() as f, patch.dict(os.environ,EIC_STATE_DIR=f):
            for key in ["BCSO:0880","P009","BCSOR:119","A60"]:
                self.assertEqual(run(source=key)["detail"]["row"]["id"],key)
            study=run(source="P8")["study"]
            self.assertEqual(study["matched_jobs"],34560)
            for c in study["campaigns"]:
                self.assertEqual(c["methods"]["child"]["short_by_one_fails"],128)
            record=run()
            saved=record["run"]
            self.assertEqual(record,execute("eic.memory",dict(run=saved))["result"]["data"]["result"])
            self.assertEqual(run(saved=saved,request='{"queue":"verify"}')["choice"],"second route")
            self.assertEqual(run(saved=saved,request='{"queue":"new"}')["state"],"withheld")
            self.assertEqual(run(saved=saved)["state"],"withheld")
            for kwargs in [dict(saved=saved,project="other"),dict(saved=saved,request='{"id":0}'),
                           dict(request='{"a":2,"a":3}'),dict(source="A65")]:
                with self.assertRaises(ValueError):
                    run(**kwargs)
