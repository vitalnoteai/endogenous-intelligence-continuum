"""Run one attempt of one arm: one problem, one process, one empty folder, one user account that owns nothing else.

An arm is data. `name`; `maker`, what to build ("module:class"); `constructor` and `pursue`, the arguments, in which "{folder}", "{state}",
"{snapshot}", "{seed}", "{effort}" and "{seconds}" are filled in; `snapshot`, a file of learned state to start from, or None; `frozen`, whether
nothing learned may change; and `bcso`: "as it is", "off" or {"scrambled": seed}, for
all of BCSO, or a setting for each use as eic/foundation/uses.py takes it, {"search": "off"}. A new arm needs no code.
"""
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import random
import resource
import shutil
import signal
import sqlite3
import subprocess
import sys
import time

from .declare import tree_digest

REPO = Path(__file__).resolve().parents[2]
PARTS = ("09_EIC_Core/eic", "08_BCSO_Class_Baseline/graph", "07_Workspace/translator")
CUT_OFF = getattr(os, "CLONE_NEWNET", 0) | getattr(os, "CLONE_NEWIPC", 0)       # no network, and no memory shared by name
MAKER, STATE, MOST = "eic.foundation:EIC", "state.db", 50_000_000
NOTHING = hashlib.sha256(b"[]").hexdigest()               # the mark of a state in which nothing was learned


def ready(name, mode, snapshot=None, bcso="as it is", **pursue):
    """An arm that runs EIC in one of its own modes (eic/foundation/modes.py). Only a candidate may change what was learned."""
    return dict(name=name, constructor=dict(path="{state}"), pursue=dict(mode=mode) | pursue, snapshot=snapshot and str(snapshot), frozen=mode != "candidate", bcso=bcso)


READY = [ready("clean", "clean"), ready("present default", "candidate"), ready("BCSO off", "clean", bcso="off"),
         ready("BCSO scrambled", "clean", bcso=dict(scrambled=1))]


def read_only(snapshot, **pursue):
    return ready("read-only", "read-only", snapshot, **pursue)


def candidate(snapshot, **pursue):
    return ready("candidate", "candidate", snapshot, **pursue)


def released(snapshot, **pursue):
    return ready("released", "released", snapshot, **pursue)


def pinned(folder, repo=REPO):
    """A copy of EIC that no arm can write to, and its mark. The evaluator is not in it."""
    folder = Path(folder)
    for part in PARTS:
        if (Path(repo) / part).exists():
            shutil.copytree(Path(repo) / part, folder / part, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    mark = tree_digest(folder)
    shutil.copy(Path(__file__).with_name("child.py"), folder / "child.py")
    for p in (folder, *folder.rglob("*")):
        p.chmod(0o755 if p.is_dir() else 0o644)
    return mark


def pinned_mark(folder):
    """The mark of a pinned copy as it is now, leaving out the one file that is the evaluator's."""
    folder = Path(folder)
    h = hashlib.sha256()
    for p in sorted(folder.rglob("*")):
        if p.suffix in (".py", ".json", ".tsv", ".md") and p.is_file() and p != folder / "child.py":
            h.update(str(p.relative_to(folder)).encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def learned(path, but=None):
    """The learned state in a file, as one mark: every claim and what it rests on, except those of the case `but`. None when there is no file.

    Times and row numbers are left out, so the same knowledge has the same mark. A table this code does not know is taken whole.
    """
    if not Path(path).exists():
        return None
    db = sqlite3.connect(path)
    try:
        tables = [t for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        out, said = [], {}
        if "claims" in tables:
            rows = db.execute('SELECT id, "case", name, value, kind, source, stands, why FROM claims WHERE "case" IS NOT ? ORDER BY id', (but,)).fetchall()
            said = {r[0]: hashlib.sha256(json.dumps(r[1:]).encode()).hexdigest() for r in rows}
            out += sorted(["claims", *map(repr, r[1:])] for r in rows)
            if "rests" in tables:
                out += sorted(["rests", said[a], said[b]] for a, b in db.execute("SELECT claim, upon FROM rests") if a in said and b in said)
        for t in tables:
            if t in ("claims", "rests"):
                continue
            columns = [c[1] for c in db.execute(f'PRAGMA table_info("{t}")')]
            kept = [c for c in columns if c not in ("at", "seq")]
            who = "id" if t == "cases" else "case" if "case" in columns else None
            where, args = (f' WHERE "{who}" IS NOT ?', (but,)) if who else ("", ())
            if t == "cases":
                where += " AND rev > 0"                      # a case that was only opened holds nothing yet
            picked = ", ".join(f'"{c}"' for c in kept)
            out += sorted([t, *map(repr, r)] for r in db.execute(f'SELECT {picked} FROM "{t}"{where}', args))
        return hashlib.sha256(json.dumps(out).encode()).hexdigest()
    finally:
        db.close()


def apart():
    """How far an arm can be kept apart here: with an account of its own, and without a network."""
    if os.geteuid():
        return dict(account=False, network_cut=False)

    def cut():
        os.unshare(CUT_OFF)
    try:
        return dict(account=True, network_cut=subprocess.run([sys.executable, "-c", ""], preexec_fn=cut).returncode == 0)
    except (OSError, subprocess.SubprocessError, AttributeError):
        return dict(account=True, network_cut=False)


def attempt(arm, asked, seed, limits, copy, work, kept_apart):
    """Run one attempt to its end or to the time limit. Returns what was handed in and what it cost, as measured from outside."""
    folder = Path(work) / f"try{random.SystemRandom().randrange(10 ** 9)}"
    folder.mkdir()
    user = random.SystemRandom().randrange(200_000, 2_000_000_000) if kept_apart["account"] else None
    case, state = f"case{random.Random(json.dumps(asked, sort_keys=True)).randrange(10 ** 6)}", folder / STATE
    snapshot = arm.get("snapshot")
    if snapshot:
        shutil.copy(snapshot, state)
        shutil.copy(snapshot, folder / "snapshot.db")
    before = learned(state) if snapshot else NOTHING
    fill = dict(folder=str(folder), state=str(state), snapshot=str(folder / "snapshot.db"), seed=seed, effort=limits["effort"], seconds=limits["seconds"])
    job = dict(paths=[str(Path(copy) / "09_EIC_Core")], maker=arm.get("maker", MAKER), id=case, asked=asked, bcso=arm.get("bcso", "as it is"),
               constructor=_filled(arm.get("constructor", {}), fill),
               pursue=dict(effort=limits["effort"], seconds=limits["seconds"]) | _filled(arm.get("pursue", {}), fill))
    (folder / "job.json").write_text(json.dumps(job), encoding="utf-8")
    if user:
        for p in (folder, *folder.iterdir()):
            os.chown(p, user, user)
    folder.chmod(0o700)
    ran = _run([sys.executable, "-s", "-P", "-B", "-X", f"cpu_count={limits['cpus']}", str(Path(copy) / "child.py"), "job.json", "out.json"], folder, user, seed, limits, kept_apart)
    out = _handed(folder / "out.json") if ran["ended"] == "finished" else {}
    ended = ran["ended"] if out and "crashed" not in out or ran["ended"] != "finished" else "crashed"
    after, held = _after(state, case), []
    if arm.get("frozen"):
        if after is None or after != before:
            held.append("learned state was changed" if after else "whether learned state changed cannot be told")
        if snapshot and learned(folder / "snapshot.db") != before:
            held.append("the snapshot was changed")
    left = _left_behind(user) if user else []
    if left:
        held.append("something was written outside its own folder")
    wrote = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in sorted(folder.rglob("*")) if p.is_file() and not p.is_symlink() and p.name not in ("job.json", "out.json")}
    shutil.rmtree(folder, ignore_errors=True)
    return dict(ran, ended=ended, handed=out, learned_before=before, learned_after=after, broke_the_rules=held, wrote=wrote, apart=kept_apart)


def _filled(x, fill):
    """Values put in for the names in braces. A value that is only a name keeps its type, so a seed stays a number."""
    if isinstance(x, dict):
        return {k: _filled(v, fill) for k, v in x.items()}
    if isinstance(x, list):
        return [_filled(v, fill) for v in x]
    if isinstance(x, str):
        if x[1:-1] in fill and x[0] + x[-1] == "{}":
            return fill[x[1:-1]]
        for k, v in fill.items():
            x = x.replace("{" + k + "}", str(v))
    return x


def _run(command, folder, user, seed, limits, kept_apart):
    def settle():
        if kept_apart["network_cut"]:
            os.unshare(CUT_OFF)
        if limits["memory_mb"]:
            resource.setrlimit(resource.RLIMIT_AS, (limits["memory_mb"] << 20,) * 2)
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        if user:
            os.setgroups([])
            os.setgid(user)
            os.setuid(user)
    home = str(folder)
    env = dict(HOME=home, TMPDIR=home, PATH="/usr/local/bin:/usr/bin:/bin", LANG="C.UTF-8", PYTHONHASHSEED=str(seed % 2 ** 32))
    with open(folder / "said.txt", "wb") as said:
        began = time.monotonic()
        p = subprocess.Popen(command, cwd=folder, env=env, stdin=subprocess.DEVNULL, stdout=said, stderr=said, start_new_session=True, preexec_fn=settle)
        most, code = limits["seconds"] + limits["grace"], None
        while code is None and time.monotonic() - began < most:
            pid, status, used = os.wait4(p.pid, os.WNOHANG)
            if pid:
                code = os.waitstatus_to_exitcode(status)
            else:
                time.sleep(0.01)
        took = time.monotonic() - began
        try:
            os.killpg(p.pid, signal.SIGKILL)                # what it started goes with it
        except ProcessLookupError:
            pass
        ended = "timed out" if code is None else "finished" if code == 0 else "crashed"
        if code is None:
            _, status, used = os.wait4(p.pid, 0)
            code = os.waitstatus_to_exitcode(status)
        p.returncode = code
        if user:
            _stopped(user)
    return dict(ended=ended, code=code, seconds=round(took, 2), cpu_seconds=round(used.ru_utime + used.ru_stime, 2), peak_mb=used.ru_maxrss >> 10,
                said=(folder / "said.txt").read_bytes()[-500:].decode("utf-8", "replace"))


def _stopped(user):
    """End whatever the arm's account still runs. A process that left the arm's session would otherwise go on beside the next arm."""
    for _ in range(100):
        left = []
        for p in Path("/proc").glob("[0-9]*"):
            try:
                if p.stat().st_uid == user and (p / "stat").read_text().rpartition(")")[2].split()[0] != "Z":
                    left.append(int(p.name))
            except OSError:
                continue
        if not left:
            return
        for pid in left:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        time.sleep(0.01)
    raise RuntimeError("an arm left a process that cannot be stopped")


def _handed(path):
    try:
        if path.is_symlink() or path.stat().st_size > MOST:
            return {}
        out = json.loads(path.read_text(encoding="utf-8"))
        return out if isinstance(out, dict) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def _after(state, case):
    try:
        return None if state.is_symlink() else learned(state, case)
    except (sqlite3.Error, OSError):
        return None


@lru_cache(maxsize=1)
def open_places():
    """Every folder on this machine that any account may write in, looked up once."""
    found = subprocess.run(["find", "/", "(", "-path", "/proc", "-o", "-path", "/sys", ")", "-prune", "-o", "-type", "d", "-perm", "-0002", "-print"],
                           capture_output=True, text=True).stdout.splitlines()
    return tuple({"/tmp", "/var/tmp", "/dev/shm", *found})


def _left_behind(user):
    """What the arm's account put where others could find it. It is taken away, so no later arm can."""
    found = []
    for place in open_places():
        try:
            with os.scandir(place) as entries:
                found += [e.path for e in entries if e.stat(follow_symlinks=False).st_uid == user]
        except OSError:
            continue
    for f in found:
        shutil.rmtree(f, ignore_errors=True) if Path(f).is_dir() and not Path(f).is_symlink() else Path(f).unlink(missing_ok=True)
    return found
