"""Separate processes that do the heavy thinking.

Each worker holds its own memory ceiling and time limit, so a runaway search costs one attempt and
never the system. Workers keep unfinished investigations and continue them when asked again. They
listen while they work, so they can be told to wrap up and report what they have.
Messages are pickled over private pipes between processes this program starts itself.
"""
import gc
import json
import os
import pickle
import random
import struct
import subprocess
import sys
from collections import OrderedDict
from concurrent.futures import Future
from contextlib import closing
from pathlib import Path
from queue import Queue
from threading import Lock, Thread
from time import monotonic

LEAST = 1_500_000_000       # bytes a worker needs to be of use
HOME = Path(__file__).resolve().parents[2]


def available():
    """Bytes this machine, or the container it runs in, can give to all workers together. The rest is left to everything else."""
    have = []
    try:
        have.append(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"))
    except (AttributeError, ValueError, OSError):
        have.append(8 * 10 ** 9)
    for limit in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            have.append(int(Path(limit).read_text()))
        except (OSError, ValueError):
            pass
    return 0.6 * min(have)


# ---------------------------------------------------------------- inside a worker

KEPT = OrderedDict()        # unfinished investigations by key
JUDGES = OrderedDict()      # judgement by version
HAND = [0]                  # number of the task in hand


def judge(task):
    from . import policy, reflect
    version = task.get("version")
    if version not in JUDGES:
        JUDGES[version] = policy.Policy.load(task.get("policy"))
        while len(JUDGES) > 3:
            JUDGES.popitem(last=False)
    reflect.POLICY[0] = JUDGES[version]
    return JUDGES[version]


def investigate(task):
    """Spend a slice of effort on the possible forms of one goal. Told to wrap up, it reports how far it got."""
    from . import practice, precedent, reflect, search, tactics, understand as U
    from .solve import Solver
    key, explore = task["key"], task.get("explore", False)
    judgement = judge(task)
    solver = KEPT.get(key)
    if solver is None:
        solver = KEPT[key] = Solver(policy=None if explore else judgement, library=task["library"], signatures=task["signatures"],
                                    words=task["words"], precedents=() if explore else task.get("precedents", ()), own=() if explore else task.get("own", ()))
        solver.passes = 0
    KEPT.move_to_end(key)
    for goal in task["goals"]:
        solver.refuse(goal, task.get("refused", ()))
    relieve(6)
    reflect.SECONDS[0] = 1.2
    start, seconds = monotonic(), task["seconds"]
    found, guesses, piece = [], [], max(0.2, seconds / 6)
    goals = task["goals"]
    while not search.past(start + seconds) and not found:
        for i, goal in enumerate(goals):
            left = seconds - (monotonic() - start)
            if left <= 0:
                break
            solutions = solver.solve(goal, min(left, piece / 3 ** i), want=1)
            if solutions:
                extra = solver.solve(goal, min(max(0.0, left), 0.25), want=3)
                found = [(i, s.expr, s.bits, s.how, s.rate) for s in (extra or solutions)]
                break
        if all(solver.node(g).done for g in goals):
            break
        piece *= 2
    cut, search.ENOUGH[0] = search.ENOUGH[0], False         # taking stock needs its time
    for i, goal in enumerate(goals):
        node = solver.node(goal)
        guesses += [(i, s.expr, s.bits, s.how, s.rate) for s in sorted(node.guesses, key=lambda s: (-s.rate, s.bits))[:2]]
    solver.passes += 1
    lead = solver.node(goals[0])
    nearly = [] if found else [(i, expr, size, how, share) for i, goal in enumerate(goals[:2]) for expr, size, how, share in precedent.closest(solver, goal)]
    until = monotonic() + 1.5
    styled = lambda rules: [(*rule, U.freeze(U.fitted(U.thaw(task["forms"][rule[0]]), goals[rule[0]], rule[1], task["answers"], task["library"], until))) for rule in rules]
    return {"found": styled(found), "guesses": styled(guesses), "nearly": styled(nearly), "lessons": practice.lessons(solver) if found else [], "done": all(solver.node(g).done for g in goals),
            "partial": lead.partial, "effort": dict(sorted(lead.spent.items(), key=lambda t: -t[1])[:6]), "faults": solver.faults[-3:],
            "goals": len(solver.nodes), "seconds": min(seconds, monotonic() - start) if cut else seconds, "cut": cut,
            "lacking": next((n.memory["unknown steps"][:12] for n in solver.nodes.values() if n.memory.get("unknown steps")), None)}


def practise(task):
    """Set problems, solve them, and return what was learned about where effort pays."""
    from . import practice, search, tactics
    from .solve import Solver
    judgement, rng = judge(task), random.Random(task["seed"])
    composer = practice.Composer(rng, library=task["library"], signatures=task["signatures"])
    end, out, tried, solved = monotonic() + task["seconds"], [], 0, 0
    out += practice.examples(rng, composer, 10 ** 9, task["memory"], 0.35 * task["seconds"])
    while not search.past(end):
        if rng.random() < 0.2:
            made = practice.varied(rng, composer)
            if made:
                goal, seconds, only = made
                with closing(Solver(policy=judgement, library=task["library"], signatures=task["signatures"], only=only)) as solver:
                    tried, solved = tried + 1, solved + bool(solver.solve(goal, seconds))
                    out += practice.lessons(solver)
            continue
        made = practice.problem(rng, composer, task["memory"])
        if not made:
            continue
        goal, program = made
        program = practice.shortest(goal, program)
        if program[0] == "var" or practice.count_nodes(program) < 4:
            continue
        with closing(Solver(policy=judgement, library=task["library"], signatures=task["signatures"])) as solver:
            tried, solved = tried + 1, solved + bool(solver.solve(goal, 0.5))
            out += practice.lessons(solver)
    return {"lessons": out, "tried": tried, "solved": solved}


def fit(task):
    """A new judgement from what was learned, and freshly set goals to compare it on, which neither side has trained on."""
    from . import practice, tactics
    from .policy import Policy
    from .solve import TACTICS
    lessons = [(json.loads(looks), json.loads(used), tactic, kind) for looks, used, tactic, kind in task["lessons"]]
    held, rng = Policy.load(task.get("policy")), random.Random(task["seed"])
    judgement = Policy().fit(lessons, list(TACTICS), Policy.load(task["prior"]) if task.get("prior") else None)
    composer, goals, end = practice.Composer(rng, library=task["library"], signatures=task["signatures"]), [], monotonic() + 4
    while len(goals) < task["exam"] and monotonic() < end:
        made = practice.problem(rng, composer, task["memory"])
        if made and practice.count_nodes(practice.shortest(*made)) >= 5:
            goals.append((made[0], []))
    return {"policy": judgement.state(), "present": Policy(held.operations, judgement.approaches).state(), "approaches": judgement.report,
            "moved": judgement.approaches.state() != held.approaches.state(), "goals": goals}


def trial(task):
    """Time a judgement on known goals. Both sides of a comparison get the same goals and the same clock. None if it was cut short."""
    from . import search, tactics
    from .solve import Solver
    judgement, out = judge(task), []
    for goal, spoken in task["goals"]:
        with closing(Solver(policy=judgement, library=task["library"], signatures=task["signatures"], words=spoken)) as solver:
            start = monotonic()
            solved = solver.solve(goal, task["seconds"])
            out.append((bool(solved), monotonic() - start))
        if search.ENOUGH[0]:
            return None
    return out


def apply(task):
    """Run programs on cases under both interpreters. For each program and case:
    (worked, value, second route agreed, others possible, known cases that used the same parts of the program).

    A rule that rests on a fact it was never given returns {"lacking": that fact} in place of a value, and
    one that has no result says why. Where the time ran out, `worked` is None. The last is only worked out
    when known cases are given, and None if it cannot be said. Called off before the end, it returns None.
    """
    from . import constrain, cover, reflect, search, second
    from .language import FAULTS, Lacking, evaluate, reason
    judge(task)
    reflect.SECONDS[0] = task.get("inside", 1.5)
    known, library, until, programs = task.get("known"), task["library"], monotonic() + task["seconds"], task["programs"]

    def run(program, env):
        try:
            ok, value = True, evaluate(program, env, library)
        except Lacking as gap:
            ok, value = False, {"lacking": gap.about}
        except FAULTS as error:
            ok, value = False, reason(error)
        try:
            agreed = ok and second.run(program, env, library) == value
        except Exception:       # any failure of the second route is a failure to confirm
            agreed = False
        return ok, value, agreed, ok and constrain.several(program, env, library), cover.support(program, env, known, library) if ok and known else None

    out = [[None] * len(task["cases"]) for _ in programs]
    for shares in (len(programs), 1):           # each has its share of the time first, so a slow one cannot use up that of the others
        for n, program in enumerate(programs):
            end = monotonic() + (until - monotonic()) / max(1, shares - n)
            for i, env in enumerate(task["cases"]):
                if out[n][i] is None and monotonic() < end:
                    out[n][i] = run(program, env)
                    if search.ENOUGH[0]:
                        return None
    return [[row or (None, "it takes too long to work out", False, False, None) for row in rows] for rows in out]


def read(task):
    """Find the structure of a kind of request, and state its goal from the examples.

    The structure of the kind comes from its examples. A waiting request laid out like none of them may
    widen it for the search made on its behalf, as long as nothing that is needed gets lost by that.
    """
    from . import understand as U
    held, shown, waiting = task["reading"], list(task["texts"]), task["waiting"]
    if len(shown) < 4:                          # too few to show a structure by themselves
        shown, waiting = shown + task["asked"], []
    own = U.Meaning.load(held) if held and len(shown) < 2 * held.get("from", 1) else None
    if own is None or any(own.facts(t) is None for t in shown):
        own, held = U.Meaning.learn(shown), {"from": len(shown)}
    used, (known, needs) = own, task["method"] or (None, None)
    known = U.Meaning.load(known) if known else own
    for text in waiting[:3]:
        if own.facts(text) is None:
            wider = U.Meaning.learn(shown + [text])
            if U.widens(wider, known, shown, text, needs):
                used = wider
                break
    goals = U.goals(used, task["examples"], task["others"], task.get("must")) if len(task["examples"]) >= 2 else []
    drafts = [(which, U.carried(program, U.Meaning.load(reading), used, shown)) for which, reading, program in task.get("drafts", ())]
    return {"own": {**own.state(), "from": held.get("from", 1)}, "reading": used.state(), "goals": [(U.freeze(form), goal) for form, goal in goals],
            "drafts": {which: program for which, program in drafts if program}}


def compress(task):
    """Pieces that several proven methods share, each with the kinds of value it takes and gives."""
    from .learning import compress as shorten, settings, signature
    out, library = [], task["library"]
    for part in shorten(task["programs"], library, task["signatures"]):
        names, body = part[1:3]
        form = next((f for f in (signature(names, body, envs, library) for envs in settings(names, body, library)) if f), None)
        out += [(*part, form)] if form else []
    return out


def native(task):
    """Run one of the project's registered skills away from the controller."""
    from .. import registry
    return registry.execute(task["skill"], task["arguments"], allow_public=task.get("public", False))


JOBS = {f.__name__: f for f in (investigate, practise, fit, trial, apply, read, compress, native)}


def relieve(most):
    """Give up the unfinished work that has waited longest while there is too much of it, or while memory is all but gone
    after the shelf has given all it can."""
    from .search import Shelf
    while len(KEPT) > most or len(KEPT) > 1 and Shelf.room <= 0.05 * Shelf.full and Shelf.pressure() == 5:
        KEPT.popitem(last=False)[1].close()


def perform(task):
    """One job and its packed reply. Running out of memory costs the attempt and the unfinished work kept here, never the worker."""
    try:
        try:
            return pickle.dumps(("done", JOBS[task["do"]](task)), protocol=5)
        except MemoryError:
            raise
        except Exception as error:      # reported to the controller, which records it against the attempt
            import traceback
            return pickle.dumps(("failed", f"{type(error).__name__}: {error} | {traceback.format_exc()[-600:]}"), protocol=5)
    except MemoryError:
        pass                            # only once this handler ends is everything the failed work held let go
    while KEPT:
        KEPT.popitem()[1].close()
    gc.collect()
    return pickle.dumps(("failed", "memory ceiling reached"), protocol=5)


def _send(pipe, body):
    pipe.write(struct.pack("<Q", len(body)) + body)
    pipe.flush()


def _receive(pipe):
    head = pipe.read(8)
    if len(head) < 8:
        raise EOFError
    size, = struct.unpack("<Q", head)
    body = pipe.read(size)
    if len(body) < size:
        raise EOFError
    return pickle.loads(body)


def listen(incoming, tasks):
    """Take in what the controller says while the work goes on. When the controller goes, so does this worker."""
    from .search import ENOUGH
    try:
        while True:
            said = _receive(incoming)
            if said["do"] != "wrap up":
                tasks.put(said)
            elif said["number"] == HAND[0]:
                ENOUGH[0] = True
    finally:
        os._exit(0)


def serve(memory):
    from .search import ENOUGH, ITEM, Shelf
    outgoing, incoming = os.fdopen(os.dup(1), "wb"), sys.stdin.buffer
    sys.stdout = sys.stderr
    os.dup2(2, 1)
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
        Shelf.spare = memory // 8
    except (ImportError, ValueError, OSError):
        pass
    Shelf.full = Shelf.room = (memory - LEAST // 2) // ITEM
    sys.setrecursionlimit(3000)
    tasks = Queue()
    Thread(target=listen, args=(incoming, tasks), daemon=True).start()
    while True:
        task = tasks.get()
        ENOUGH[0], HAND[0] = False, task["number"]
        try:
            _send(outgoing, perform(task))
        except OSError:                 # the controller has gone; so must this worker
            os._exit(0)


# ---------------------------------------------------------------- the controller's side

class Worker:
    def __init__(self, index, memory):
        self.index, self.memory, self.queue, self.busy, self.keys, self.restarts = index, memory, Queue(), False, OrderedDict(), 0
        self.process, self.closed = None, False
        self.number, self.hand, self.speaking = 0, None, Lock()         # the task the process is working on, and one speaker at a time
        self.thread = Thread(target=self._run, daemon=True, name=f"eic-worker-{index}")
        self.thread.start()

    def _start(self):
        env = dict(os.environ, PYTHONPATH=str(HOME), OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        self.process = subprocess.Popen([sys.executable, "-B", "-m", "bridge.eic.workers", str(self.memory)], cwd=HOME, env=env,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def _run(self):
        while True:
            item = self.queue.get()
            if item is None:
                return
            task, future, limit = item
            try:
                if self.closed:
                    raise EOFError
                if self.process is None or self.process.poll() is not None:
                    self._start()
                process = self.process
                Thread(target=self._watch, args=(process, future, limit), daemon=True).start()
                with self.speaking:
                    self.number += 1
                    _send(process.stdin, pickle.dumps({**task, "number": self.number}, protocol=5))
                    self.hand = future
                status, value = _receive(process.stdout)
                outcome = value if status == "done" else RuntimeError(value)
            except (EOFError, OSError, ValueError, pickle.UnpicklingError):
                self.restarts += not self.closed
                self._stop()
                outcome = RuntimeError("worker stopped")
            self.hand, self.busy = None, False
            future.set_exception(outcome) if isinstance(outcome, Exception) else future.set_result(outcome)

    def hasten(self, future):
        """Tell the process to wrap up. False if this piece of work has not reached it yet, so it has to be told again."""
        if not self.speaking.acquire(blocking=False):
            return False
        try:
            if self.hand is not future:
                return False
            _send(self.process.stdin, pickle.dumps({"do": "wrap up", "number": self.number}, protocol=5))
        except (AttributeError, OSError, ValueError):
            pass                        # the process is gone, and the work with it
        finally:
            self.speaking.release()
        return True

    def _watch(self, process, future, limit):
        """Stop a worker that ignores its time limit."""
        from concurrent.futures import wait
        if not wait([future], timeout=limit).done and process is self.process:
            process.kill()

    def _stop(self):
        process, self.process = self.process, None
        if process is None:
            return
        try:
            process.kill()
            process.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass
        for pipe in (process.stdin, process.stdout):
            try:
                pipe.close()
            except (OSError, ValueError):
                pass


class Crew:
    """A few workers. Repeated work on one subject returns to the worker that remembers it."""

    def __init__(self, size=None):
        room = available()
        self.size = max(2, size or min(8, os.cpu_count() or 2, int(room // LEAST)))       # one for short work and at least one for the rest
        self.memory = int(min(3 * 10 ** 9, max(LEAST, room / self.size)))
        self.workers, self.lock, self.pressed = [Worker(i, self.memory) for i in range(self.size)], Lock(), {}

    def idle(self, short=False):
        """Free workers. The first is kept for short work, so an answer never queues behind an investigation."""
        return [w for w in (self.workers if short else self.workers[1:]) if not w.busy]

    def press(self, owner, waiting=True):
        """A controller says whether someone is waiting on it. A claim lapses by itself if it is not renewed."""
        if waiting:
            self.pressed[owner] = monotonic()
        else:
            self.pressed.pop(owner, None)

    def wanted(self, owner):
        """Is someone waiting on another controller that shares these workers?"""
        now = monotonic()
        return any(o != owner and now - at < 2 for o, at in list(self.pressed.items()))

    def submit(self, task, key=None, limit=None, short=False):
        """Start a task on a free worker. Returns a future, or None when all are busy."""
        with self.lock:
            free = self.idle(short)
            if not free:
                return None
            worker = next((w for w in free if key is not None and key in w.keys), free[0])
            if key is not None:
                worker.keys[key] = True
                while len(worker.keys) > 6:
                    worker.keys.popitem(last=False)
            worker.busy = True
        future = Future()
        future.worker = worker
        worker.queue.put((task, future, limit or 3 * task.get("seconds", 10) + 30))
        return future

    def hasten(self, future):
        """A piece of work should end now and report what it has. True once its worker has been told."""
        return future.done() or future.worker.hasten(future)

    def restarts(self):
        return sum(w.restarts for w in self.workers)

    def close(self):
        for w in self.workers:
            w.closed = True
            w.queue.put(None)
            w._stop()


if __name__ == "__main__":
    serve(int(sys.argv[1]))
