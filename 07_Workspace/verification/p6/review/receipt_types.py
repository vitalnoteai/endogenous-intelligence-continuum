"""Supplementary noncanonical field challenge on locally generated examiner receipts."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from conventional import encode
from natural import digest


def run(workspace,output):
    sys.path.insert(0,str(workspace.resolve()))
    from bridge.continuum.repair_log import Repairs
    checks = {}
    with TemporaryDirectory() as tmp:
        for name, prediction, after, should in (
            ("zero",0,0,True),("one",1,1,True),("float_prediction",1.0,1,False),
            ("boolean_after",1,True,False),("boolean_prediction",False,0,False),
            ("string_prediction","1","1",False),("outside_range",2,2,False),
            ("wrong_bit",0,1,False),("array_prediction",[1],[1],False)):
            db=Repairs(Path(tmp)/(name+".db"))
            try:
                obs=db.receive(db.version(),"measurement",{"x":3})
                method,_=db.commit(db.version(),"method",{},[obs])
                proposal=dict(status="repair",predicted=prediction)
                proof=dict(proposal=digest(proposal),before=method,after=after,siblings=2,
                           reversed=True,untouched=True,independent=True)
                old=db.version()
                try:
                    db.install(old,method,proposal,proof)
                    accepted=True
                except ValueError:
                    accepted=False
                checks[name]=accepted==should and (accepted or db.version()==old)
            finally:
                db.close()
    result=dict(checks=checks,failures=[k for k,v in checks.items() if not v])
    output.write_bytes(encode(result))
    print(result)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
