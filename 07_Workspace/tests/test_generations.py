import random
import json
import os
from unittest.mock import patch
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from bridge.continuum.generations import (ancestor, validate, revise, digest, challenge,
    develop, prior, readout, panel, schedule)
from bridge.continuum.adaptation import experiment, practice, STAGES
from bridge.registry import execute
from verification.p7.trial import start, write, file_hash, stripped, propose, alternatives, wire, score_case


def specimen(n,seed=1987):
    rng=random.Random(seed)
    rows=[]
    for i in range(n//4):
        base=[rng.randrange(256) for _ in range(10)]
        for t in range(4):
            rows.append((base+[t%2,t//2],rng.randrange(1,50),i%2))
    rng.shuffle(rows)
    return dict(rows=[r for r,w,y in rows],regret=[w for r,w,y in rows],winners=[y for r,w,y in rows])


def sample():
    return [dict(specimen(256,25+i),family=f,group=i%2)
            for i,f in enumerate(["D21","D21","D28","D28","D06","D06"])]


def local(stage,job):
    return {"develop":develop,"challenge":challenge}[stage](job)


class GenerationTests(TestCase):
    def test_recorded_lineage_and_new_observations_are_separate(self):
        with TemporaryDirectory() as root,patch.dict(os.environ,EIC_STATE_DIR=root):
            previous=ancestor()
            for attempt in range(1,4):
                packet=dict(rows=[[0]*12,[1]*12],observations=[[0,1]])
                opt=dict(attempt=attempt,observations=json.dumps(packet))
                view=execute("eic.generations",opt)["result"]["data"]
                self.assertEqual(view["recorded"]["streak"],attempt)
                self.assertEqual(view["parent"],previous)
                self.assertEqual(view["practice"]["answers"],[1,None])
                self.assertEqual(len(view["recorded"]["curves"]),3)
                for line in view["recorded"]["curves"]:
                    self.assertEqual(len(line["lines"]["child"]["loss"]),129)
                previous=view["child"]
            with self.assertRaises(ValueError):
                execute("eic.generations",dict(attempt=4))

    def test_fresh_application_rejects_unrequested_answers(self):
        rows=[[1]*12,[0]*12,[1]*12]
        a=ancestor()
        first=practice(a,dict(rows=rows,observations=[]))
        self.assertEqual(first["next"],0)
        self.assertEqual(first["answers"],[None]*3)
        after=practice(a,dict(rows=rows,observations=[[0,1]]))
        self.assertEqual(after["answers"],[1,None,1])
        self.assertEqual(after["next"],1)
        for history in [[[1,1]],[[0,True]],[[0,0],[0,1]],[[0,0],[1,1],[2,1]]]:
            with self.assertRaises(ValueError):
                practice(a,dict(rows=rows,observations=history))

    def test_custom_history_and_reused_data(self):
        tasks=[stripped(t) for t in sample()]
        packet=dict(parent=ancestor(),**{k:tasks[2*i:2*i+2] for i,k in enumerate(STAGES)})
        with TemporaryDirectory() as root,patch.dict(os.environ,EIC_STATE_DIR=root):
            result=execute("eic.generations",dict(histories=json.dumps(packet)))["result"]["data"]
            self.assertEqual(result["state"],"proposed")
            self.assertNotIn("recorded",result)
            stored=execute("eic.memory",dict(run=result["run"]))["result"]["data"]["result"]
            self.assertEqual(stored,result)
        packet["audit"][1]=deepcopy(tasks[0])
        packet["audit"][1]["rows"].reverse()
        with self.assertRaises(ValueError):
            experiment(packet)

    def test_closed_interface(self):
        a=ancestor()
        for wrong in [dict(a,features=[False]),dict(a,features=[1,0]),dict(a,features=[0,0]),
                      dict(a,effects=["local-cache","external"]),dict(a,version=True),dict(a,meter=0)]:
            with self.assertRaises(ValueError):
                validate(wrong)
        edit=dict(before=digest(a),remove=[9],insert=[],priority="mass")
        b=revise(a,edit)
        self.assertEqual(revise(b,dict(before=digest(b),remove=[],insert=[9],priority="first")),a)
        for wrong in [dict(edit,grader="replace"),dict(edit,insert=[3]),dict(edit,remove=[False]),
                      dict(edit,priority="oracle"),
                      dict(edit,before=digest(b)),dict(edit,remove=[]),dict(edit,remove=list(range(5)))]:
            with self.assertRaises(ValueError):
                revise(a,wrong)
        with self.assertRaises(ValueError):
            develop(dict(rule=a,tasks=sample()[:2]))
        with self.assertRaises(ValueError):
            panel(dict(learners=[],observations="",labels=[0]))

    def test_predicted_dependency_and_protected_prefix(self):
        rows=[[0]*12,[1]+[0]*11,[1]*12]
        a=ancestor()
        b=revise(a,dict(before=digest(a),remove=[0],insert=[],priority="first"))
        x,y=[schedule(dict(rule=r,rows=rows,mode="normal")) for r in [a,b]]
        self.assertEqual(readout(x,[1],[0,0]),[1,0,0])
        self.assertEqual(readout(y,[1],[0,0]),[1,1,0])
        self.assertEqual(readout(y,[],[2,3]),[1,1,1])
        self.assertEqual(readout(y,[],[0,0]),[0,0,0])
        self.assertEqual(prior([3,3]),0)
        with self.assertRaises(ValueError):
            readout(y,[0,1,1],[0,0])
        with self.assertRaises(ValueError):
            schedule(dict(rule=b,rows=rows,mode="normal",grader=None))

    def test_development_controls(self):
        tasks=sample()
        state=start(1,None)
        result=propose(1,state,tasks,local)
        self.assertTrue(result["eligible"])
        self.assertNotEqual(result["child"],state["parent"])
        self.assertEqual(propose(1,state,tasks,local),result)
        corrupted=deepcopy(tasks)
        for task in corrupted[4:]:
            task["winners"]=[sum(r)%2 for r in task["rows"]]
        self.assertFalse(propose(1,state,corrupted,local)["eligible"])
        flat=[stripped(t) for t in tasks[:2]]
        for t in flat:
            t["rows"]=[[(i+j)%256 for j in range(12)] for i in range(256)]
            t["winners"]=[0]*256
        flat[1]["rows"].reverse()
        self.assertIsNone(develop(dict(tasks=flat,rule=ancestor()))["edit"])
        with self.assertRaises(ValueError):
            develop(dict(tasks=[flat[0]]*2,rule=ancestor()))
        with self.assertRaises(ValueError):
            propose(1,state,tasks[::-1],local)

    def test_unseen_labels_do_not_reach_planner(self):
        t=dict(specimen(3072),family="fixture",group=0)
        seal=propose(1,start(1,None),sample(),local)
        learners=alternatives(seal)
        job=wire(t,learners)
        self.assertEqual(wire(dict(t,winners=[1]*3072,regret=[],family="name"),learners),job)
        plans=panel(job)
        r=score_case(t,seal,plans)["arms"]
        self.assertEqual(len(r["child"]["curve"]),129)
        self.assertEqual(len(set(r["child_off"]["curve"])),1)
        self.assertEqual(r["child"],r["child_reset"])
        self.assertEqual(r["child"],r["restored"])
        self.assertLess(r["child"]["curve"][-1],r["parent"]["curve"][-1])
        self.assertEqual(r["child"]["queries"],511-seal["child_fee"])
        altered=deepcopy(plans)
        altered[5]["owner"][0]=-1
        with self.assertRaises(ValueError):
            score_case(t,seal,altered)

    def test_both_reviews_and_restart(self):
        seal=propose(1,start(1,None),sample(),local)
        with TemporaryDirectory() as root:
            d=Path(root)
            write(d/"seal.json",seal)
            decision=dict(generation=1,seal=file_hash(d/"seal.json"),custody=True,review=True,streak=1)
            for patch in [{},{"custody":False,"streak":0},{"review":False,"streak":0}]:
                write(d/"decision.json",dict(decision,**patch))
                state=start(2,d)
                self.assertEqual(state["parent"],seal["parent" if patch else "child"])
                self.assertEqual(state["prior_units"],seal["cumulative"])
                (d/"decision.json").unlink()
            write(d/"decision.json",dict(decision,review=1))
            with self.assertRaises(ValueError):
                start(2,d)
            with self.assertRaises(ValueError):
                start(7,d)
