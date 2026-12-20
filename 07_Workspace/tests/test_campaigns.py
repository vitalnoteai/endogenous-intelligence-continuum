from copy import deepcopy
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import random

from bridge.continuum.campaigns import (SETTINGS, best_setting, induce, universal, examine,
    check_program, reconstruct, submit, digest)
from bridge.continuum.campaign_store import ResearchQueue, Versions


def tables(seed=0,amount=4):
    r=random.Random(seed)
    inputs=[r.sample(range(6),1+k%3) for k in range(6)]
    return [[[[sum(((x>>j)&1)*w for j,w in zip(cols,weights)),int(all(x>>j&1 for j in cols))]
                for cols,weights in zip(inputs,prices)] for x in SETTINGS]
            for prices in [[[r.randint(1,100) for _ in cols] for cols in inputs] for _ in range(amount)]]


def pretend(stage,jobs,ledger):
    ledger.append(dict(stage=stage,response=digest(jobs)))
    return jobs


class CampaignTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cold=universal({})["program"]

    def test_every_pair_of_control_subsets_distinguished(self):
        shots=self.cold["probes"]
        self.assertLess(len(shots),64)
        # Directly compare all Boolean tables of up to three arguments.
        seen={}
        for cols in combinations(range(6),3):
            levels=[sum((x>>j&1)<<i for i,j in enumerate(cols)) for x in SETTINGS]
            for values in range(256):
                complete=tuple(values>>j&1 for j in levels)
                visible=tuple(complete[x] for x in shots)
                self.assertEqual(seen.setdefault(visible,complete),complete)

    def test_induction_on_different_installations(self):
        for s in range(16):
            source=tables(s)
            proposal=induce({"tables":source[:2]})
            program=proposal["program"]
            self.assertLess(len(program["probes"]),len(self.cold["probes"]))
            self.assertTrue(examine(dict(tables=source[2:],program=program))["passed"])
            for p in [self.cold,program]:
                t=source[-1]
                shots=[t[i] for i in p["probes"]]
                self.assertEqual(reconstruct(p,shots),t)
                self.assertEqual(submit(dict(program=p,answers=shots))["setting"],best_setting(t))
            self.assertFalse(examine(dict(tables=tables(100+s)[:2],program=program))["passed"])

    def test_protected_fields_shortcuts_and_service(self):
        source=tables()
        with self.assertRaises(ValueError):
            induce(dict(tables=source[:2],family="D18"))
        for invalid in [dict(self.cold,score="always"),dict(self.cold,probes=[0,0]),
                        dict(self.cold,probes=[False]),dict(self.cold,probes=[0,1]),
                        dict(features=[64]*6,probes=[1]),dict(features=[7]*6,probes=[0])]:
            with self.assertRaises(ValueError):
                check_program(invalid)
        altered=deepcopy(source)
        altered[0][0][0][1]=False
        with self.assertRaises(ValueError):
            induce(dict(tables=altered[:2]))
        with self.assertRaises(ValueError):
            reconstruct(self.cold,source[0])
        invalid=[[[0,1]]*6 for _ in SETTINGS]
        self.assertIsNone(best_setting(invalid))
        invalid[45]=[[5,0]]*6
        self.assertEqual(best_setting(invalid),45)

    def test_restart_and_corruption(self):
        with TemporaryDirectory() as root:
            spot=Path(root)/"queue"
            q=ResearchQueue(spot,{"version":1})
            q.call("one",[1],pretend)
            saved=q.checkpoint()
            q=ResearchQueue(spot,{"version":1},resume=True)
            with self.assertRaises(ValueError):
                q.call("one",[2],pretend)
            self.assertEqual(q.call("one",[1],None),[1])
            self.assertEqual(q.checkpoint(),saved)
            self.assertEqual(q.call("two",[2],pretend),[2])
            receipt=spot/"0000.json.gz"
            receipt.write_bytes((spot/"0001.json.gz").read_bytes())
            with self.assertRaises(ValueError):
                ResearchQueue(spot,{"version":1},resume=True).call("one",[1],None)

    def test_uncertain_operation_is_never_repeated(self):
        with TemporaryDirectory() as root:
            spot=Path(root)/"queue"
            q=ResearchQueue(spot,{"version":1})
            def stopped(*args):
                raise TimeoutError
            with self.assertRaises(TimeoutError):
                q.call("stage",[1],stopped)
            with self.assertRaises(ValueError):
                ResearchQueue(spot,{"version":1},resume=True)

    def test_reversal_preserves_all_evidence(self):
        with TemporaryDirectory() as root:
            path=Path(root)/"release.sqlite"
            versions=Versions(path)
            def proof(item,parent):
                return dict(review=True,custody=True,version=digest(item),parent=parent)
            first,second={"plan":self.cold},{"plan":induce({"tables":tables()[:2]})["program"]}
            a=versions.publish(None,first,proof(first,None))
            for field in ["review","custody"]:
                with self.assertRaises(ValueError):
                    versions.publish(a,second,dict(proof(second,a),**{field:1}))
            b=versions.publish(a,second,proof(second,a))
            versions.close()
            versions=Versions(path)
            with self.assertRaises(ValueError):
                versions.rollback(a)
            self.assertEqual(versions.rollback(b),a)
            self.assertEqual(versions.restore(a),first)
            self.assertEqual(versions.restore(b),second)
            self.assertEqual(versions.reinstate(a,b),b)
            self.assertEqual(versions.current(),b)
            versions.close()
