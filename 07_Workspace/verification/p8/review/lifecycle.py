"""Separate disposable restart and withdrawal challenges for a frozen candidate."""
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import sys
import subprocess

sys.path.insert(0,str(Path(__file__).resolve().parent))
import laws
from score import load, write

BATCH = [{"task":n} for n in range(4)]


def origin():
    return {"contract":"independent queue challenge","version":1}


def make_v(i):
    return {"generation":i, "state": [i,i+2,i+4]}


def ballot(i):
    return dict(version=laws.sha(make_v(i)), parent=laws.sha(make_v(i-1)) if i else None,
                custody=True, review=True)


def issue(stage, jobs, entries):
    results = [{"amount":2*t["task"]} for t in jobs]
    entries.append({"stage":stage,"response":laws.sha(results)})
    return results


def never(*args):
    raise AssertionError("duplicated delivery")


def run(workspace, mode, dest):
    sys.path.insert(0,str(workspace))
    from bridge.continuum.campaign_store import Versions, ResearchQueue
    from bridge.continuum import campaigns as c
    checks=[]
    def good(test,name):
        laws.check(test,name)
        checks.append(name)
    def reject(name,callback):
        try:
            callback()
        except (ValueError,sqlite3.IntegrityError,FileExistsError):
            checks.append(name)
        else:
            raise AssertionError(name)
    db = dest/"history.sqlite"
    queue = dest/"queue"
    if mode=="install":
        q = ResearchQueue(queue,origin())
        first = q.call("sample",BATCH,issue)
        write(dest/"checkpoint.json",dict(head=q.checkpoint(),data=first))
        with closing(Versions(db)) as store:
            for i in range(3):
                v = ballot(i)
                if store.publish(v["parent"],make_v(i),v)!=v["version"]:
                    raise ValueError("version identity")
        return
    with TemporaryDirectory() as private:
        dest = Path(private)
        subprocess.run([sys.executable,"-I","-B",str(Path(__file__).resolve()),str(workspace),
                        str(dest),"install"],check=True)
        db = dest/"history.sqlite"
        queue = dest/"queue"
        def again():
            return ResearchQueue(queue,origin(),resume=True)
        q = again()
        reject("premature checkpoint",q.checkpoint)
        first = q.call("sample",BATCH,never)
        good(load(dest/"checkpoint.json")==dict(head=q.checkpoint(),data=first),"fresh process resumes")
        reject("changed payload",lambda:again().call("sample",BATCH[::-1],never))
        reject("changed stage",lambda:again().call("unknown",BATCH,never))
        reject("changed history",lambda:ResearchQueue(queue,{},resume=True).call("sample",BATCH,never))
        reject("duplicate writer",lambda:ResearchQueue(queue,origin()))
        calls=[]
        def once(*args):
            calls.append(1)
            return issue(*args)
        q.call("finish",BATCH,once)
        good(len(calls)==1 and q.checkpoint()["committed"]==2,"new item exactly once")
        q2 = again()
        for stage in ("sample","finish"):
            q2.call(stage,BATCH,never)
        good(q.checkpoint()==q2.checkpoint(),"restart twice")
        old = load(queue/"0000.json.gz")
        old["data"][0]["amount"] = 222
        write(queue/"0000.json.gz",old)
        reject("changed stored data",lambda:again().call("sample",BATCH,never))
        queue2 = dest/"interrupted"
        try:
            ResearchQueue(queue2,origin()).call("interrupted",BATCH,never)
        except AssertionError:
            pass
        reject("unacknowledged invocation",lambda:ResearchQueue(queue2,origin(),resume=True))
        def bad_meter(stage,jobs,ledger):
            return [{"charge":0} for _ in jobs]
        reject("unmetered invocation",lambda:ResearchQueue(dest/"unmetered",{}).call("x",BATCH,bad_meter))
        a,b,d = [ballot(i)["version"] for i in range(3)]
        with closing(Versions(db)) as v:
            good(v.current()==d and v.restore(a)==make_v(0),"previous history preserved")
            reject("stale rollback",lambda:v.rollback(a))
            reject("unapproved review",lambda:v.publish(d,make_v(3),dict(ballot(3),review=1)))
            reject("unapproved custody",lambda:v.publish(d,make_v(3),dict(ballot(3),custody=False)))
            reject("false parent",lambda:v.publish(d,make_v(3),dict(ballot(3),parent=b)))
            reject("approval for different version",lambda:v.publish(d,make_v(4),ballot(3)))
            good(v.rollback(d)==b and v.rollback(b)==a,"double rollback")
            reject("skip generation",lambda:v.reinstate(a,d))
        with closing(Versions(db)) as v:
            good(v.current()==a and v.restore(d)==make_v(2),"rolled back on reopen")
            good(v.reinstate(a,b)==b and v.reinstate(b,d)==d,"exact restoration")
            reject("stale restoration",lambda:v.reinstate(b,d))
            good(v.db.execute("select count(*) from events").fetchone()==(7,),"immutable event count")
            good(v.db.execute("select count(*) from versions").fetchone()==(3,),"all retained")
        profile = c.universal({})["program"]
        replies = [[[x,1] for _ in range(6)] for x in profile["probes"]]
        # Infeasibility is a service failure and never an improvement credit.
        for row in replies:
            for val in row:
                val[0] %= 4
        packet = dict(program=profile,answers=replies)
        good(c.submit(packet)["setting"] is None,"infeasibility explicit")
        for key in ("expected","request","family","future","wiring","exam"):
            reject("undeclared "+key,lambda:c.submit(dict(packet,**{key:{}})))
        reject("unknown program operation",lambda:c.check_program(dict(profile,upgrade=True)))
        reject("ambiguous universal design",lambda:c.check_program(dict(features=None,probes=list(range(10)))))
        reject("ambiguous projection",lambda:c.check_program(dict(features=[7]*6,probes=list(range(7)))))
        reject("missing paid response",lambda:c.submit(dict(packet,answers=replies[:-1])))
        altered = deepcopy(replies)
        altered[0][0][1]=False
        reject("boolean status",lambda:c.submit(dict(packet,answers=altered)))
        reject("duplicate paid setting",lambda:c.check_program(dict(profile,probes=profile["probes"]*2)))
        reject("unsupported request",lambda:c.induce(dict(tables=[])))
    write(Path(sys.argv[2]),dict(count=len(checks),checks=checks))
    print("Candidate lifecycle controls passed",len(checks))


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),sys.argv[3] if len(sys.argv)>3 else "check",Path(sys.argv[2]).resolve())

