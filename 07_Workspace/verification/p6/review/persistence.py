"""P6 independent persistence, authority and restart challenges on temporary local ledgers."""
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import read, encode
from natural import digest


def exercise(workspace, folder, step):
    sys.path.insert(0, str(workspace.resolve()))
    from bridge.continuum.repair_log import Repairs
    db = Repairs(folder/"session.db")
    checks = {}
    state = folder/"state.json"
    ids = read(state) if state.exists() else {}
    version = db.version
    def alive(k):
        return db.get(ids[k],True)["active"] is True
    def dead(k):
        if alive(k):
            return False
        try:
            return db.get(ids[k]) is None
        except ValueError:
            return True
    def reject(name, operation):
        v = version()
        try:
            operation()
        except ValueError:
            checks[name] = v == version()
        else:
            checks[name] = False
    def commit(k,kind,body,parents):
        ids[k], _ = db.commit(version(),kind,body,[ids[j] for j in parents])
    def install(method="method", **changes):
        proposal = dict(status="repair",predicted=1)
        proof = dict(proposal=digest(proposal),before=ids[method],after=1,siblings=2,
                     reversed=True,untouched=True,independent=True)
        proof.update(changes)
        return db.install(version(),ids[method],proposal,proof)
    payload = dict(reading=7,unit="min")
    try:
        if step==0:
            begin = version()
            ids["obs"] = db.receive(begin,"measure_A",payload)
            current = version()
            a = db.receive(current,"measure_A",payload)
            checks["idempotent"] = a==ids["obs"] and version()==current
            reject("duplicate_conflict", lambda:db.receive(version(),"measure_A",dict(payload,reading=4)))
            reject("stale_inbox", lambda:db.receive(begin,"new",payload))
            ids["other"] = db.receive(version(),"measure_B",dict(reading=3,unit="min"))
            commit("method","method",{},["obs"])
            commit("a","prediction",dict(answer=0),["method"])
            commit("b","prediction",dict(answer=1),["a"])
            commit("protected","prediction",dict(answer=0),["other"])
            ids["latest"] = version()
        elif step==1:
            checks["restart_consistent"] = version()==ids["latest"] and alive("a") and alive("b")
            checks["duplicate_persists"] = db.receive(version(),"measure_A",payload)==ids["obs"]
            for name, changes in (
                ("wrong_outcome",dict(after=0)), ("small_sibling_count",dict(siblings=1)),
                ("no_independence",dict(independent=False)), ("no_reversal",dict(reversed=False)),
                ("protected_damage",dict(untouched=False)), ("changed_proposal",dict(proposal="0"*64)),
                ("wrong_history",dict(before=ids["other"])), ("foreign_proof_key",dict(extra=True))):
                reject(name,lambda:install(**changes))
            ids["patch"], invalid = install()
            checks["exact_invalidations"] = set(invalid)=={ids[k] for k in ("method","a","b")}
            checks["closure"] = all(dead(k) for k in ("method","a","b")) and alive("patch")
            checks["unrelated_unchanged"] = alive("other") and alive("protected")
            reject("stale_after_install", lambda:db.commit(ids["latest"],"prediction",{},[ids["obs"]]))
            reject("use_dead_method", lambda:db.commit(version(),"prediction",{},[ids["method"]]))
        elif step==2:
            checks["dead_after_restart"] = dead("method") and dead("a") and dead("b")
            commit("a2","replay",dict(supersedes=ids["a"],valid=True),["patch"])
            commit("b2","replay",dict(supersedes=ids["b"],valid=True),["patch"])
            evidence = {ids["a"]:ids["a2"],ids["b"]:ids["b2"]}
            reject("missing_descendant", lambda:db.close_obligations(version(),ids["patch"],{ids["a"]:ids["a2"]}))
            reject("foreign_descendant",lambda:db.close_obligations(
                version(),ids["patch"],{**evidence,ids["protected"]:ids["protected"]}))
            reject("wrong_correspondence", lambda:db.close_obligations(
                version(),ids["patch"],{ids["a"]:ids["b2"],ids["b"]:ids["a2"]}))
            db.close_obligations(version(),ids["patch"],evidence)
            checks["replacement_live"] = alive("a2") and alive("b2") and dead("a") and dead("b")
            reject("stale_rollback", lambda:db.rollback(ids["latest"],ids["patch"]))
            ids["back"], invalid = db.rollback(version(),ids["patch"])
            checks["rollback_fresh"] = (ids["back"] != ids["method"] and alive("back") and dead("method"))
            checks["rollback_descendants"] = all(dead(k) for k in ("patch","a2","b2"))
        elif step==3:
            checks["rollback_persists"] = alive("back") and dead("patch") and dead("a2")
            reject("second_rollback",lambda:db.rollback(version(),ids["patch"]))
            commit("c","prediction",dict(answer=0),["back"])
            ids["repair2"], _ = install("back")
            commit("c2","replay",dict(supersedes=ids["c"],valid=True),["repair2"])
            ids["prior"] = version()
            ids["late"] = db.receive(version(),"measure_A2",dict(payload,reading=9),supersedes=ids["obs"])
            checks["late_supersession"] = all(dead(k) for k in ("obs","back","repair2","c2")) and alive("late")
            checks["independent_chain_survives"] = alive("other") and alive("protected")
            reject("revoked_parent_rollback",lambda:db.rollback(version(),ids["repair2"]))
        elif step==4:
            checks["revoked_after_restart"] = dead("obs") and dead("repair2") and alive("late")
            reject("late_stale_worker",lambda:db.commit(ids["prior"],"prediction",{},[ids["late"]]))
            reject("revoked_ancestor",lambda:db.commit(version(),"method",{},[ids["obs"]]))
            reject("roll_back_revoked",lambda:db.rollback(version(),ids["repair2"]))
            try:
                db.receive(version(),"measure_A",payload)
            except ValueError:
                pass
            checks["duplicate_no_resurrection"] = dead("obs") and dead("c2") and alive("late")
            commit("method3","method",{},["late"])
            ids["patch3"], _ = install("method3")
            db.commit(version(),"withdrawal",{},withdraw=[ids["late"]],reason="independent review")
            reject("withdrawn_source_rollback",lambda:db.rollback(version(),ids["patch3"]))
            checks["revocation_closure"] = dead("late") and dead("patch3") and alive("protected")
        elif step==5:
            checks["durable_revocation"] = dead("late") and dead("patch3") and alive("protected")
            reject("withdrawn_parent_restart",lambda:db.commit(version(),"method",{},[ids["late"]]))
        state.write_bytes(encode(ids))
        (folder/f"step-{step}.json").write_bytes(encode(checks))
    finally:
        db.close()


def run(workspace, output):
    all_checks = {}
    with TemporaryDirectory() as tmp:
        for step in range(6):
            subprocess.run([sys.executable,"-I","-B",str(Path(__file__).resolve()),
                            str(workspace.resolve()),tmp,str(step)],check=True)
            all_checks.update(read(Path(tmp)/f"step-{step}.json"))
    failed = [k for k,v in all_checks.items() if not v]
    output.write_bytes(encode(dict(processes=6,checks=all_checks,failed=failed)))
    print(len(all_checks),"tests failed",failed)
    if failed:
        raise SystemExit(1)


if __name__=="__main__":
    if len(sys.argv)==4:
        exercise(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
