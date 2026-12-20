from contextlib import closing
from copy import deepcopy
import tempfile
from pathlib import Path
from unittest import TestCase
import json

from bridge.continuum.applied import EXAMPLE
from bridge.continuum.methods import Ledger,origin_library
from bridge.continuum.mapping import profile,bind,digest,transfer_apply


class TestReuse(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=json.loads(EXAMPLE.read_bytes())
        cls.rows=cls.g["calibration"]
        cls.library=[s["body"] for s in origin_library(True)]

    def test_translation_and_boundaries(self):
        p=profile()
        p["roles"][0]["name"]="opaque"
        p["edge"][0]="opaque"
        p["roles"].reverse()
        m=bind(p,self.rows,self.library)
        self.assertTrue(m["trusted"])
        self.assertEqual(m["maturity"],"TM2")
        for s in (dict(p,version=True),dict(p,edge=p["edge"][::-1]),dict(p,confidence=1),
                  dict(p,scope="operate")):
            with self.assertRaises(ValueError):
                bind(s,self.rows,self.library)
        corrupt=deepcopy(self.rows)
        corrupt[0][-1]["label"]^=1
        self.assertFalse(bind(p,corrupt,self.library)["trusted"])
        self.assertFalse(bind(p,self.rows,[])["trusted"])
        p["roles"][1]["unit"]="world-index"
        with self.assertRaises(ValueError):
            bind(p,self.rows,self.library)

    def test_verified_dependency_and_restoration(self):
        m=bind(profile(),self.rows,self.library)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"methods.db"
            with closing(Ledger(path)) as db:
                ids=[db.commit(db.version(),"source",p)[0] for p in m["programs"]]
                target=db.commit(db.version(),"target",self.rows)[0]
                uid=db.commit(db.version(),"mapping",m,ids+[target])[0]
                result=db.commit(db.version(),"choice",[1],[uid])[0]
                v=db.version()
                _,invalid=db.commit(v,"withdrawal","failed check",withdraw=[uid],reason="test")
                self.assertEqual(set(invalid),{uid,result})
            with closing(Ledger(path)) as db:
                with self.assertRaises(ValueError):
                    db.commit(v,"choice",[0],[uid])
                restored=db.restore(db.version(),uid,dict(record=uid,evidence=digest(m),replay=True))
                self.assertNotEqual(restored,uid)
                self.assertFalse(db.get(result,True)["active"])
                db.commit(db.version(),"withdrawal",{},withdraw=[ids[0]],reason="stale source")
                with self.assertRaises(ValueError):
                    db.restore(db.version(),restored,dict(record=restored,evidence=digest(m),replay=True))
                self.assertTrue(db.get(ids[1])["active"])

    def test_duplicated_unused_source(self):
        result=bind(profile(),self.rows,self.library)
        spare=[p for p in self.library if p not in result["programs"]]
        for duplicate in (spare[0],result["programs"][0]):
            altered=list(self.library)
            altered[altered.index(spare[-1])]=dict(reversed(list(duplicate.items())))
            with self.assertRaisesRegex(ValueError,"Duplicate source"):
                bind(profile(),self.rows,altered)
