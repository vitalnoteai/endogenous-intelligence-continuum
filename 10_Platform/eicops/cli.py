"""eic: the operator command line. Every state change is written to the audit chain."""
import argparse
import json
import secrets
import shutil
import sys
import tarfile
import time
from pathlib import Path

from . import PLATFORM_VERSION, batch
from .checker import check_answer
from .home import (OperatorError, atomic_write, audit, check_signature, key_path, lock, read_json, root,
                   save_state, sha, state, verify_audit, versions, write_json)
from .runtime import BUNDLED, files, install, run_job, verify

GOOD_EVAL_SUITES = ("p11", "outside")


def say(obj):
    print(json.dumps(obj, indent=2, default=int) if not isinstance(obj, str) else obj)


def not_frozen(st):
    if st.get("frozen"):
        raise OperatorError(f"Installation is frozen ({st['frozen']['reason']}). See INCIDENTS.md. "
                            "Unfreeze with: eic unfreeze --key <approver key>")


# ---------------------------------------------------------------- install and status
def cmd_init(a):
    home = root()
    if (home / "state.json").exists():
        raise OperatorError(f"{home} is already initialised.")
    for sub in ("runtimes", "projects", "batches", "backups", "keys"):
        (home / sub).mkdir(parents=True, exist_ok=True)
    atomic_write(key_path(), secrets.token_hex(32) + "\n")
    st = dict(created=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), platform=PLATFORM_VERSION,
              runtimes={}, active=None, history=[], frozen=None)
    with lock():
        info = install(BUNDLED / "runtime-v1", "v1", st)
        st["runtimes"]["v1"]["status"] = "active"
        st["active"] = "v1"
        st["history"].append("v1")
        save_state(st)
        audit("init", runtime="v1", digest=info["digest"], label=info["label"])
    say(f"Installed EIC platform {PLATFORM_VERSION} at {home}\nActive runtime: v1 ({info['label']})\n"
        f"Approver key: {key_path()}  (give this to the person who approves upgrades)")


def cmd_status(a):
    st = state()
    n, head = verify_audit()
    say(dict(home=str(root()), versions=versions(st), frozen=st.get("frozen"),
             runtimes={k: dict(status=v["status"], label=v["label"], digest=v["digest"][:16])
                       for k, v in st["runtimes"].items()},
             history=st["history"], audit_entries=n, audit_head=head[:16]))


def cmd_selftest(a):
    st = state()
    rid = st["active"]
    verify(rid, st)
    net = run_job(rid, None, selftest_network=True)
    tiny = dict(context="selftest", domains={"x": [0, 1, 2], "y": [0, 1, 2]},
                goal="Require x != y.\nMinimize x + y.")
    res = run_job(rid, tiny)
    ok, why = check_answer(tiny, None, res.get("answer"))
    checks = dict(runtime_unchanged=True, worker_network_blocked=net.get("status") == "network_blocked",
                  tiny_project=res.get("answer", {}).get("feasible") == 6 and ok,
                  audit_chain=verify_audit()[0] > 0)
    with lock():
        audit("selftest", **checks)
    say(dict(checks=checks, passed=all(checks.values())))
    if not all(checks.values()):
        sys.exit(1)


# ---------------------------------------------------------------- studies and projects
def cmd_reproduce(a):
    if a.study != "p11":
        raise OperatorError("Only the P11 study is bundled: eic reproduce p11")
    st = state()
    not_frozen(st)
    with lock():
        bid = batch.create(st["active"], ["p11"], st, "reproduce p11")
    summ = batch.run(bid, st, workers=a.workers)
    passed = summ["complete"] and summ["matched"] == summ["total"]
    with lock():
        audit("reproduce", study="p11", batch=bid, matched=summ["matched"], total=summ["total"], passed=passed)
    say(dict({k: summ[k] for k in ("id", "runtime", "total", "matched", "declined", "wrong")},
             reproduced=passed))
    if not passed:
        sys.exit(1)


def project_dir(name):
    if not name.replace("-", "").replace("_", "").isalnum():
        raise OperatorError("Project names use letters, digits, '-' and '_'.")
    return root() / "projects" / name


def load_goal(path):
    obj = read_json(path)
    if set(obj) != {"context", "domains", "goal"}:
        raise OperatorError("A project file needs exactly: context, domains, goal. See OPERATOR_GUIDE.md.")
    return obj


def cmd_project_new(a):
    state()
    folder = project_dir(a.name)
    if folder.exists():
        raise OperatorError(f"Project {a.name} exists.")
    folder.mkdir(parents=True)
    write_json(folder / "project.json", load_goal(a.file))
    with lock():
        audit("project_new", project=a.name, file_sha=sha(Path(a.file).read_bytes()))
    say(f"Created project {a.name}")


def run_project(name, st, change=None):
    folder = project_dir(name)
    if not (folder / "project.json").exists():
        raise OperatorError(f"No project {name}.")
    project = read_json(folder / "project.json")
    res = run_job(st["active"], project, change)
    if res["status"] == "answered":
        ok, why = check_answer(project, change, res["answer"])
        res["independent_check"] = dict(passed=ok, detail=why)
    n = len(list(folder.glob("run-*.json")))
    write_json(folder / f"run-{n + 1:03d}.json", dict(runtime=st["active"], change=change, result=res))
    return res


def cmd_project_run(a):
    st = state()
    not_frozen(st)
    res = run_project(a.name, st)
    with lock():
        audit("project_run", project=a.name, status=res["status"],
              check=res.get("independent_check", {}).get("passed"))
    say(res)


def cmd_project_change(a):
    st = state()
    not_frozen(st)
    change = read_json(a.file)
    if set(change) - {"context", "goal"} or "goal" not in change:
        raise OperatorError("A change file needs 'goal' (and optional 'context').")
    change.setdefault("context", "")
    res = run_project(a.name, st, change)
    with lock():
        audit("project_change", project=a.name, status=res["status"],
              check=res.get("independent_check", {}).get("passed"))
    say(res)


# ---------------------------------------------------------------- batches
def cmd_batch_start(a):
    st = state()
    not_frozen(st)
    with lock():
        bid = batch.create(st["active"], a.suites, st, "operator batch")
        audit("batch_start", batch=bid, suites=a.suites)
    say(f"Batch {bid} started")
    say(batch.run(bid, st, workers=a.workers, stop_after=a.stop_after))


def cmd_batch_resume(a):
    st = state()
    not_frozen(st)
    before = batch.summary(a.id)["finished"]
    with lock():
        audit("batch_resume", batch=a.id, already_finished=before)
    summ = batch.run(a.id, st, workers=a.workers)
    with lock():
        audit("batch_complete", batch=a.id, matched=summ["matched"], wrong=summ["wrong"])
    say(dict({k: v for k, v in summ.items() if not k.endswith("_ids")}, resumed_after=before))


def cmd_batch_show(a):
    say({k: v for k, v in batch.summary(a.id).items() if not k.endswith("_ids")})


# ---------------------------------------------------------------- upgrades
def cmd_upgrade_stage(a):
    st = state()
    with lock():
        st = state()
        info = install(Path(a.folder), a.id, st)
        save_state(st)
        audit("upgrade_stage", runtime=a.id, digest=info["digest"], label=info["label"])
    say(dict(staged=a.id, **info))


def evaluation_rule(cand, active):
    """Promotion rule: complete, zero wrong answers, and nothing the active runtime answers is lost."""
    lost = sorted(set(active["matched_ids"]) - set(cand["matched_ids"]))
    reasons = []
    if not cand["complete"]:
        reasons.append("evaluation incomplete")
    if cand["wrong"]:
        reasons.append(f"{cand['wrong']} wrong answers: {', '.join(cand['wrong_ids'][:5])}")
    if lost:
        reasons.append(f"regressed on {len(lost)} items the active runtime answers: {', '.join(lost[:5])}")
    return not reasons, reasons


def evaluate(rid, st, workers):
    out = {}
    for r in (rid, st["active"]):
        if r in out:
            continue
        cached = st["runtimes"][r].get("evaluation")
        if cached and (root() / "batches" / cached).exists() and batch.summary(cached)["complete"]:
            out[r] = batch.summary(cached)
            continue
        bid = st["runtimes"][r].get("evaluation") or batch.create(r, GOOD_EVAL_SUITES, st, f"evaluate {r}")
        st["runtimes"][r]["evaluation"] = bid
        save_state(st)
        out[r] = batch.run(bid, st, workers=workers)
    return out[rid], out[st["active"]]


def cmd_upgrade_evaluate(a):
    st = state()
    if a.id not in st["runtimes"]:
        raise OperatorError(f"Unknown runtime {a.id}.")
    cand, active = evaluate(a.id, st, a.workers)
    ok, reasons = evaluation_rule(cand, active)
    st = state()
    st["runtimes"][a.id]["verdict"] = dict(passed=ok, reasons=reasons, batch=cand["id"])
    if not ok:
        st["runtimes"][a.id]["status"] = "rejected"
    with lock():
        save_state(st)
        audit("upgrade_evaluate", runtime=a.id, passed=ok, reasons=reasons, matched=cand["matched"],
              declined=cand["declined"], wrong=cand["wrong"], active_matched=active["matched"])
    say(dict(runtime=a.id, label=st["runtimes"][a.id]["label"], passed=ok, reasons=reasons,
             candidate=dict(matched=cand["matched"], declined=cand["declined"], wrong=cand["wrong"]),
             active=dict(id=st["active"], matched=active["matched"], declined=active["declined"],
                         wrong=active["wrong"])))
    if not ok:
        sys.exit(2)


def cmd_upgrade_promote(a):
    with lock():
        st = state()
        not_frozen(st)
        rt = st["runtimes"].get(a.id)
        if not rt or not rt.get("verdict", {}).get("passed"):
            raise OperatorError(f"{a.id} has no passing evaluation. Run: eic upgrade evaluate {a.id}")
        verify(a.id, st)
        sig = check_signature(a.key, "promote", a.id, rt["digest"], rt["verdict"]["batch"])
        prev = st["active"]
        st["runtimes"][prev]["status"] = "previous"
        rt["status"] = "active"
        st["active"] = a.id
        st["history"].append(a.id)
        save_state(st)
        audit("upgrade_promote", runtime=a.id, previous=prev, signature=sig, label=rt["label"])
    say(f"Active runtime is now {a.id} (previous: {prev}). Label: {rt['label']}")


def cmd_rollback(a):
    with lock():
        st = state()
        target = a.to
        if not target:
            if len(st["history"]) < 2:
                raise OperatorError("No earlier version to restore.")
            target = st["history"][-2]
        verify(target, st)
        cur = st["active"]
        st["runtimes"][cur]["status"] = "rolled_back"
        st["runtimes"][target]["status"] = "active"
        st["active"] = target
        st["history"].append(target)
        save_state(st)
        audit("rollback", runtime=target, replaced=cur)
    say(f"Restored runtime {target} (replaced {cur}).")


def cmd_candidate_mutate(a):
    """Make a deliberately bad candidate for rehearsal: '<=' silently behaves like '<'."""
    st = state()
    src = root() / "runtimes" / a.source
    verify(a.source, st)
    dest = Path(a.out)
    if dest.exists():
        raise OperatorError(f"{dest} exists.")
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__"))
    lang = dest / "finite" / "language.py"
    text = lang.read_text(encoding="utf-8")
    if '"<=": np.less_equal' not in text:
        raise OperatorError("Mutation site not found.")
    lang.write_text(text.replace('"<=": np.less_equal', '"<=": np.less'), encoding="utf-8")
    meta = read_json(dest / "runtime.json")
    meta.update(id=dest.name, label="REHEARSAL BAD CANDIDATE: '<=' evaluated as '<'")
    write_json(dest / "runtime.json", meta)
    say(f"Wrote deliberately bad candidate to {dest}")


# ---------------------------------------------------------------- backup, audit, incidents
def cmd_backup_create(a):
    state()
    out = Path(a.out) if a.out else root() / "backups" / time.strftime("eic-%Y%m%d-%H%M%S.tar.gz")
    with lock():
        manifest = {p.relative_to(root()).as_posix(): sha(p.read_bytes()) for p in files(root())
                    if p.relative_to(root()).parts[0] not in ("backups", "lock")}
        tmp = root() / "backups" / ".manifest.json"
        write_json(tmp, manifest)
        with tarfile.open(out, "w:gz") as tar:
            for rel in manifest:
                tar.add(root() / rel, arcname=rel)
            tar.add(tmp, arcname="BACKUP_MANIFEST.json")
        tmp.unlink()
        audit("backup_create", file=out.name, files=len(manifest), sha256=sha(out.read_bytes()))
    say(dict(backup=str(out), files=len(manifest), sha256=sha(out.read_bytes())))


def cmd_backup_restore(a):
    dest = Path(a.into).resolve()
    if dest.exists() and any(dest.iterdir()):
        raise OperatorError(f"{dest} is not empty. Restore into a new folder.")
    with tarfile.open(a.file, "r:gz") as tar:
        tar.extractall(dest, filter="data")
    manifest = read_json(dest / "BACKUP_MANIFEST.json")
    bad = [rel for rel, h in manifest.items() if sha((dest / rel).read_bytes()) != h]
    if bad:
        raise OperatorError(f"Backup content does not match its manifest: {bad[:3]}")
    say(dict(restored=str(dest), files=len(manifest), verified=True,
             next=f"Set EIC_HOME={dest} and run: eic status"))


def cmd_audit_verify(a):
    state()
    n, head = verify_audit()
    say(dict(entries=n, head=head, intact=True))


def cmd_audit_export(a):
    state()
    n, head = verify_audit()
    rows = [json.loads(x) for x in (root() / "audit.jsonl").read_text(encoding="utf-8").splitlines()]
    write_json(Path(a.file), dict(exported=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), head=head,
                                  entries=rows, versions=versions()))
    say(f"Exported {n} audit entries to {a.file}")


def cmd_freeze(a):
    with lock():
        st = state()
        st["frozen"] = dict(reason=a.reason, time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        save_state(st)
        audit("freeze", reason=a.reason)
    say("Installation frozen. Runs and promotions are refused until an approver unfreezes it.")


def cmd_unfreeze(a):
    with lock():
        st = state()
        if not st.get("frozen"):
            raise OperatorError("Not frozen.")
        sig = check_signature(a.key, "unfreeze", st["frozen"]["time"])
        st["frozen"] = None
        save_state(st)
        audit("unfreeze", signature=sig)
    say("Installation unfrozen.")


def cmd_versions(a):
    say(versions())


def parser():
    p = argparse.ArgumentParser(prog="eic", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args, **kw):
        s = sub.add_parser(name, **kw)
        s.set_defaults(fn=fn)
        for arg in args:
            s.add_argument(*arg[0], **arg[1])
        return s

    W = (("--workers",), dict(type=int))
    add("init", cmd_init)
    add("status", cmd_status)
    add("versions", cmd_versions)
    add("selftest", cmd_selftest, (("--offline",), dict(action="store_true")))
    add("reproduce", cmd_reproduce, (("study",), {}), W)
    pr = sub.add_parser("project").add_subparsers(dest="sub", required=True)
    for name, fn, extra in (("new", cmd_project_new, True), ("run", cmd_project_run, False),
                            ("change", cmd_project_change, True)):
        s = pr.add_parser(name)
        s.set_defaults(fn=fn)
        s.add_argument("name")
        if extra:
            s.add_argument("--file", required=True)
    bt = sub.add_parser("batch").add_subparsers(dest="sub", required=True)
    s = bt.add_parser("start"); s.set_defaults(fn=cmd_batch_start)
    s.add_argument("suites", nargs="+"); s.add_argument("--workers", type=int)
    s.add_argument("--stop-after", type=int, help="rehearsal: exit abruptly after N results")
    s = bt.add_parser("resume"); s.set_defaults(fn=cmd_batch_resume); s.add_argument("id")
    s.add_argument("--workers", type=int)
    s = bt.add_parser("show"); s.set_defaults(fn=cmd_batch_show); s.add_argument("id")
    up = sub.add_parser("upgrade").add_subparsers(dest="sub", required=True)
    s = up.add_parser("stage"); s.set_defaults(fn=cmd_upgrade_stage); s.add_argument("folder")
    s.add_argument("--id", required=True)
    s = up.add_parser("evaluate"); s.set_defaults(fn=cmd_upgrade_evaluate); s.add_argument("id")
    s.add_argument("--workers", type=int)
    s = up.add_parser("promote"); s.set_defaults(fn=cmd_upgrade_promote); s.add_argument("id")
    s.add_argument("--key", required=True)
    add("rollback", cmd_rollback, (("--to",), dict(default=None)))
    cd = sub.add_parser("candidate").add_subparsers(dest="sub", required=True)
    s = cd.add_parser("mutate"); s.set_defaults(fn=cmd_candidate_mutate)
    s.add_argument("--from", dest="source", required=True); s.add_argument("--out", required=True)
    bk = sub.add_parser("backup").add_subparsers(dest="sub", required=True)
    s = bk.add_parser("create"); s.set_defaults(fn=cmd_backup_create); s.add_argument("--out")
    s = bk.add_parser("restore"); s.set_defaults(fn=cmd_backup_restore); s.add_argument("file")
    s.add_argument("--into", required=True)
    au = sub.add_parser("audit").add_subparsers(dest="sub", required=True)
    s = au.add_parser("verify"); s.set_defaults(fn=cmd_audit_verify)
    s = au.add_parser("export"); s.set_defaults(fn=cmd_audit_export); s.add_argument("file")
    add("freeze", cmd_freeze, (("--reason",), dict(required=True)))
    add("unfreeze", cmd_unfreeze, (("--key",), dict(required=True)))
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        args.fn(args)
    except OperatorError as exc:
        print(f"eic: refused: {exc}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
