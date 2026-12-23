"""Inferring integer programs from examples and mending drafts of them."""
import json
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from bridge.continuum.self_repair.language import run,validate
from bridge.continuum.repair_skill import LEARNED,investigate

try:
    import numpy as np
except ImportError:
    np=None


class Language(unittest.TestCase):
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

@unittest.skipUnless(np is not None,"Use the research environment")
class LocalStudy(unittest.TestCase):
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
        from bridge.continuum.self_repair.subgoals import infer,BRANCH_LIMIT
        p=json.loads(LEARNED.read_bytes())["portfolio"]
        data=dict(train=[[k,j,k*j+2] for k in range(-3,4) for j in (1,2,4)],test=[[7,8]])
        a,first=infer(data,p)
        b,second=infer(dict(data,test=[[-2,3]]),p)
        self.assertEqual(first,second)
        self.assertEqual(a["program"],b["program"])
        self.assertEqual(a["predictions"],[58])
        self.assertEqual(b["predictions"],[-4])
        self.assertLessEqual(first["branches"],BRANCH_LIMIT)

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

    def test_learned_schedule_beats_a_single_pass_on_unseen_programs(self):
        """What practice taught has to show on exercises neither schedule has seen."""
        from bridge.continuum.self_repair.practice import stream,episode
        from bridge.continuum.self_repair.fallback import apply
        learnt,right=json.loads(LEARNED.read_bytes()),dict(recovery=0,single=0)
        rng=stream("unseen","rerun")
        for _ in range(48):
            data,truth=episode(rng)
            for arm in right:
                answer,_=apply(data,learnt[arm])
                right[arm]+=answer is not None and answer["predictions"]==truth
        self.assertGreater(right["recovery"],right["single"])

    def test_a_blank_request_mends_the_sample(self):
        from bridge.registry import execute
        with TemporaryDirectory() as folder,patch.dict(os.environ,EIC_STATE_DIR=folder):
            result=execute("eic.repair",{})["result"]["data"]
        self.assertEqual(result["answer"]["predictions"],[48,80])
        self.assertTrue(result["witness"]["changed"])
