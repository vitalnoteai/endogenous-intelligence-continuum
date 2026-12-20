from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from copy import deepcopy
import json

from bridge.continuum.applied import EXAMPLE
from bridge.continuum.diagnosis import operation,DEPENDENCIES,investigate_failure,check_repair,digest
from bridge.continuum.methods import origin_library
from bridge.continuum.repair_log import Repairs


class DiagnosisTest(TestCase):
    def test_checked_replay_and_ambiguity(self):
        p=origin_library()[0]["body"]
        records=[]
        for row in json.loads(EXAMPLE.read_bytes())["tests"]:
            g=row["selector"]
            t={}
            for stage in DEPENDENCIES:
                t[stage]=operation(stage,g,p,t)
            if t["execution"] is not None:
                records.append(dict(source=g,trace=t))
        original=deepcopy(records[:4])
        for r in original[:3]:
            r["trace"]["execution"] ^= 1
        diagnosis=investigate_failure(dict(incident=original[0],program=p))
        self.assertEqual(diagnosis["edits"],["execution"])
        request=dict(proposal=diagnosis,samples=original,program=p,seal=digest(diagnosis))
        self.assertEqual(check_repair(request)["repaired"],[r["trace"]["execution"] for r in records[:4]])
        diagnosis["edits"]=[]
        with self.assertRaises(ValueError):
            check_repair(request)
        no_source=dict(original[0],source=None)
        self.assertEqual(investigate_failure(dict(incident=no_source,program=p))["status"],"contain")

    def test_late_and_repeated_events(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"state"
            with closing(Repairs(path)) as db:
                e=db.receive(0,"evt1",2)
                self.assertEqual(db.receive(0,"evt1",2),e)
                with self.assertRaises(ValueError):
                    db.receive(1,"evt1",3)
                original=db.commit(db.version(),"method",{},[e])[0]
                result=db.commit(db.version(),"choice",{},[original])[0]
                prior=db.version()
                proposed=dict(status="repair",predicted=1)
                checks=dict(proposal=digest(proposed),before=original,after=1,siblings=2,reversed=True,
                            untouched=True,independent=True)
                with self.assertRaises(ValueError):
                    db.install(prior,original,proposed,dict(checks,independent=False))
                for x,y in [(True,1),(0,False),(1.0,1),("1","1"),(2,2),([1],[1]),(None,None)]:
                    bad=dict(proposed,predicted=x)
                    with self.assertRaises(ValueError):
                        db.install(prior,original,bad,dict(checks,after=y,proposal=digest(bad)))
                    self.assertEqual(db.version(),prior)
                patch,invalid=db.install(prior,original,proposed,checks)
                self.assertEqual(set(invalid),{original,result})
                with self.assertRaises(ValueError):
                    db.close_obligations(db.version(),patch,{})
                replay=db.commit(db.version(),"replay",dict(valid=True,supersedes=result),[patch])[0]
                closed=db.close_obligations(db.version(),patch,{result:replay})
                old=db.version()
            with closing(Repairs(path)) as db:
                again,stale=db.rollback(old,patch)
                self.assertIn(closed,stale)
                self.assertNotEqual(again,original)
                db.receive(db.version(),"evt2",3,supersedes=e)
                with self.assertRaises(ValueError):
                    db.get(again)
                with self.assertRaises(ValueError):
                    db.receive(db.version(),"evt1",2)
                with self.assertRaises(ValueError):
                    db.commit(old,"choice",{},[patch])
