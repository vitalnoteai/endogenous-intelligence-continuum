"""Behavioral checks for the separate learner, immutable research evidence and evaluation gates."""
import json
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from verification.p11.evaluation import bounds,assess,decisions,K
from verification.p11.sessions import settings,parse
from bridge.continuum.self_repair.language import run,validate
from bridge.continuum.repair_skill import FOLDER,investigate

try:
    import numpy as np
except ImportError:
    np=None


class Thresholds(unittest.TestCase):
    def test_one_lineage_cannot_qualify_even_on_perfect_result(self):
        self.assertEqual(bounds([1],True),[-1,1])
        self.assertEqual(K,224)
        empty=decisions([])
        self.assertFalse(empty["qualified"])
        self.assertEqual(len(empty["comparisons"]),224)
        self.assertTrue(all(r["difference"] is None for r in empty["comparisons"]))
        self.assertEqual(sum(r["competitor"]=="expert_team" for r in empty["comparisons"]),56)

    def test_no_false_replication_and_missing_costs(self):
        pair=dict(lineage="unit",candidate=True,rival=False)
        with self.assertRaises(ValueError):
            assess([pair,pair])
        with self.assertRaises(ValueError):
            assess([{**pair,"rival":None}])
        cases=[dict(pair,lineage=str(i)) for i in range(2000)]
        info=dict(eligible=True,independent=True,margin_approved=True)
        self.assertFalse(assess(cases,**info)["passes"])
        self.assertTrue(assess(cases,**info,resources_checked=True)["passes"])
        cases[0].update(candidate=False,rival=True)
        self.assertFalse(assess(cases,**info,resources_checked=True)["passes"])

    def test_subscription_boundary_and_invalid_answers(self):
        self.assertFalse(any("KEY" in k or "TOKEN" in k for k in settings()))
        for raw in ('{"v":null,"v":1}','{"v":NaN}','{"v":1e3000}','[]','{"k":true}'):
            self.assertEqual(parse(raw,["v"]),{})
        self.assertEqual(parse('{"v":7}',["v"]),{"v":7})

    def test_integer_program_limits_and_eager_evaluation(self):
        self.assertEqual(run(["//",-3,2],[]),-2)
        self.assertEqual(run(["%",-3,2],[]),1)
        with self.assertRaises(ZeroDivisionError):
            run(["if",1,3,["//",2,0]],[])
        for expr in (["exec",0],True,2.,5,"x-1",["*",4,"x0"],["abs",2,1]):
            with self.assertRaises(ValueError):
                run(expr,[99999999])
        deep=1
        for _ in range(24):
            deep=["abs",deep]
        with self.assertRaises(ValueError):
            run(deep,[])

    def test_cannot_supply_labels_in_query(self):
        with self.assertRaises(ValueError):
            validate(dict(train=[[1,1],[2,2],[3,3],[4,4]],test=[[5,5]]))
        with self.assertRaises(ValueError):
            validate(dict(train=[[1,1],[2,2],[3,3],[4,4]],test=[[5]],area=1))

    def test_score_matrix_includes_both_vetoes_and_empty_cells(self):
        from verification.p11.report import dashboard,read
        results=read("scores.json")
        self.assertEqual(dashboard()["state"],"open")
        self.assertFalse(results["qualified"])
        self.assertEqual(results["passed"],dict(eic=28,first=28,second=28,panel=28,draft=27,
                                                local_parent=2,local_learned=2))
        observed=[c for c in results["comparisons"] if c["lineages"]]
        self.assertEqual(len(observed),84)
        self.assertTrue(all(c["difference"]==0 and c["regime"]=="time" for c in observed))
        self.assertTrue(all(c["simultaneous95"]==[-1.,1.] for c in results["comparisons"]))
        self.assertEqual([r["id"] for r in results["projects"] if r["changed"]],["B03"])
        self.assertFalse(any(r["program_changed"] for r in results["projects"]))
        self.assertFalse(read("transfer_scores.json")["recommend"])


@unittest.skipUnless(np is not None,"Use the research environment")
class LocalStudy(unittest.TestCase):
    def test_disagreement_or_grade_omission_blocks_reconciliation(self):
        from verification.p11.score import reconcile
        left={"opaque":{"p":{"pass":True}}}
        for right in ({},{"opaque":{}},{"opaque":{"p":{"pass":False}}},{"opaque":{"p":{"pass":1}}}):
            with self.assertRaises(ValueError):
                reconcile({"opaque":"model"},["p"],left,right,["model"])

    def test_consensus_fails_closed_on_ties_and_duplicate_programs(self):
        from bridge.continuum.self_repair.consensus import choose
        a=dict(program="x0",predictions=[4,3])
        b=dict(program=["+","x0",0],predictions=[4,3])
        c=dict(program=4,predictions=[4,4])
        self.assertEqual(choose([a,b,c],2,2)[0],a)
        for attempts in ([a,c],[a,a],[None,None],[a,None]):
            self.assertIsNone(choose(attempts,2,2)[0])
        self.assertIsNone(choose([a,c],1,1)[0])

    def test_priorities_are_learned_and_do_not_read_goal_or_query_targets(self):
        from verification.p11.report import read
        from bridge.continuum.self_repair.subgoals import infer,BRANCH_LIMIT
        p=read("subgoals.json")
        self.assertGreater(p["kept"],p["previous"])
        self.assertTrue(p["lost"])
        data=dict(train=[[k,j,k*j+2] for k in range(-3,4) for j in (1,2,4)],test=[[7,8]])
        a,first=infer(data,p["active"])
        b,second=infer(dict(data,test=[[-2,3]]),p["active"])
        self.assertEqual(first,second)
        self.assertEqual(a["program"],b["program"])
        self.assertEqual(a["predictions"],[58])
        self.assertEqual(b["predictions"],[-4])
        self.assertLessEqual(first["branches"],BRANCH_LIMIT)

    def test_guard_rejection_does_not_install_a_failed_policy(self):
        from verification.p11.report import read
        from bridge.continuum.self_repair.guard import guarded
        result=read("guard_result.json")
        self.assertEqual(result["active"],result["rollback"])
        self.assertFalse(result["retained"])
        data=dict(train=[[v,v+2] for v in range(-5,6)],test=[[22]])
        answer,trace=guarded(data,read("guard_proposal.json")["schedule"])
        self.assertEqual(answer["predictions"],[24])
        self.assertEqual(len(trace),1)

    def test_active_policy_replays_a_held_out_recovery_in_workspace(self):
        from verification.p11.report import read
        from bridge.continuum.self_repair.practice import stream,episode
        result=read("agreement_result.json")
        self.assertTrue(result["retained"])
        a,b=result["initial"],result["consensus"]
        self.assertEqual(b["visits"],result["plurality"]["visits"])
        self.assertTrue(all(i<=j for i,j in zip(a["cases"],b["cases"],strict=True)))
        self.assertEqual(b["new_errors"],0)
        self.assertEqual(len(b["cases"])-b["solved"]-b["withheld"],48)
        rng=stream(result["seed"],"independent agreement test")
        for old,new in zip(a["cases"],b["cases"],strict=True):
            data,target=episode(rng)
            if new>old:
                trial=investigate(json.dumps(data),"consensus")
                self.assertEqual(trial["answer"]["predictions"],target)
                self.assertEqual(len(trial["search"]),3)
                self.assertEqual(trial["witness"]["local_agreement"]["support"],2)
                break
        else:
            self.fail("Missing recovery")

    def test_reopen_and_switch_search_without_provider(self):
        from bridge.registry import execute
        data=dict(train=[[x,abs(x)] for x in range(-4,5)],test=[[-6],[10]])
        with TemporaryDirectory() as folder,patch.dict(os.environ,EIC_STATE_DIR=folder):
            for strategy in ("original","single","recovery","wide","breadth","portfolio","consensus"):
                result=execute("eic.repair",dict(observations=json.dumps(data),strategy=strategy))["result"]["data"]
                self.assertEqual(result["answer"]["predictions"],[6,10])
                stored=execute("eic.memory",dict(run=result["run"]))["result"]["data"]
                self.assertEqual(result,stored["result"])

    def test_subscription_free_program_repair_is_reproducible(self):
        data=dict(train=[[x,x*x-1] for x in range(-6,6)],test=[[7],[9]])
        data["draft"]=dict(program=["+",["*","x0","x0"],1],predictions=[50,82])
        result=investigate(json.dumps(data),"recovery")
        self.assertEqual(result["answer"]["predictions"],[48,80])
        self.assertTrue(result["witness"]["changed"])
        self.assertTrue(result["witness"]["audit"][0]["edits"])
        self.assertEqual(result["witness"]["audit"][0]["diagnosis"]["failures"],12)
        self.assertLessEqual(sum(step["visits"] for step in result["search"]),23000)

    def test_abstention_on_contradictory_labels(self):
        d=dict(train=[[1,1],[1,0],[2,1],[2,0]],test=[[7]])
        self.assertIsNone(investigate(json.dumps(d),"recovery")["answer"])

    def test_policy_rollback_and_replay_unseen(self):
        from bridge.continuum.self_repair.practice import stream,episode
        from bridge.continuum.self_repair.fallback import apply
        old=json.loads((FOLDER/"policy.json").read_bytes())
        second=json.loads((FOLDER/"recovery.json").read_bytes())
        self.assertEqual(second["rollback"],[old["active"]])
        rng=stream(second["seed"],"replication")
        for i in range(16):
            data,truth=episode(rng)
            for arm,measure in (("active","composed"),("rollback","single")):
                answer,passes=apply(data,second[arm])
                correct=int(answer is not None and answer["predictions"]==truth)
                self.assertEqual(correct,second[measure]["cases"][i])
                self.assertLessEqual(sum(row["visits"] for row in passes),second["limit"])
