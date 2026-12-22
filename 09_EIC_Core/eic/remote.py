"""Runs a controller in its own process beside a world that keeps real time. See serve.py for the other side.

The world never waits for thought: a controller that is still thinking misses ticks and sees them all when it is
free. A request, a seal and a question for the person are answered at the next tick boundary, and what the controller
says at once, after a reading or an answer, is heard at the same boundary: a seal must not cost it a tick. Messages from the
controller are checked data. One that is too long or not in the form ends its turn, and the case runs on without it.

The person's orders hold here, whatever the controller does: while paused or stopped no move of its reaches the world.
If its process ends during the case, the message to the person is written on this side.
"""
from dataclasses import asdict
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

from .cases import Blinded
from .contracts import Plan
from .safe_state import SafeState

ROOT = Path(__file__).resolve().parents[1]
COMMAND = (sys.executable, "-B", "-m", "eic.serve")
MAX_MESSAGE = 64 * 1024                 # one message during the case
MAX_RECORD = 256 * 1024 * 1024          # the run record at the end
START_S, CLOSE_S = 600, 20
FOLLOW_S = 0.05                         # longest wait in one tick for what the controller says at once
FORMS = dict(ready={}, done={}, record=dict(record=(list, dict, type(None))), request=dict(move=str, arguments=dict),
             seal=dict(prediction=str), person=dict(plan=dict), handover=dict(text=str))


def _checked(line, limit):
    """A message in one of the forms, or None."""
    if len(line) > limit or not line.endswith("\n"):
        return None
    try:
        said = json.loads(line)
        form = FORMS[said["kind"]]
        good = set(said) == {"kind", *form} and all(isinstance(said[k], t) for k, t in form.items())
        if said["kind"] == "person":
            said["plan"] = Plan(**said["plan"])
        return said if good else None
    except (ValueError, KeyError, TypeError, RecursionError):
        return None


class _Child:
    def __init__(self, command, start):
        self._process = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self._lines, self.limit, self.alive = queue.Queue(), MAX_MESSAGE, True
        threading.Thread(target=self._read, daemon=True).start()
        self.send(start)

    def _read(self):
        while True:
            line = self._process.stdout.readline(MAX_RECORD + 1)
            self._lines.put(line)
            if not line.endswith("\n"):
                return

    def send(self, message):
        try:
            self._process.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
            self._process.stdin.flush()
        except OSError:
            self.alive = False

    def next(self, wait=0.0):
        """The next message, or None if there is none yet or the controller is out."""
        try:
            line = self._lines.get(timeout=wait) if wait else self._lines.get_nowait()
        except queue.Empty:
            return None
        said = _checked(line, self.limit)
        self.alive = self.alive and said is not None
        return said

    def close(self):
        self._process.kill()
        self._process.wait()
        for pipe in (self._process.stdin, self._process.stdout):
            try:
                pipe.close()
            except OSError:
                pass


def run(world, *, seed, build, args=(), path=(), approver, port=None, command=COMMAND, stake=None, orders=None):
    """One case in real time. `build` is "module:function", looked up in `path`; it is built before the case opens.
    Returns (readings, harm, record). `approver(plan)` stays on this side. `port` is the judge's gate, if there is one.
    `stake`: the person's own copy of the rules, checked on this side too. `orders(port)`, asked once a tick, gives
    None, "pause", "resume", "stop", "go on" or ("go on", new stake). Messages for the person end up in port.handovers."""
    port = port or Blinded(world, seed=seed, stake=stake)
    child = _Child(command, dict(brief=port.brief(), build=build, args=list(args), path=[str(p) for p in path]))
    allowed, sent, free, record, still, waiting = [], 0, True, None, False, []

    def answer(said):
        nonlocal sent, free
        if said["kind"] == "done":
            free = True
        elif said["kind"] == "person":
            yes = approver(said["plan"])
            if yes is True and said["plan"].kind != "wait":
                allowed.append((said["plan"].move, said["plan"].arguments))
            child.send(yes)
        elif said["kind"] == "handover":
            port.tell(said["text"])
        elif said["kind"] == "seal":
            child.send(port.seal(said["prediction"]) if hasattr(port, "seal") else None)
        elif said["kind"] == "request":
            wanted = said["move"], said["arguments"]
            if world.over or still:
                status = "refused: the case is over" if world.over else "refused: the person has halted EIC"
            else:
                status = port.request(*wanted, approved=wanted in allowed)
            if status == "started" and wanted in allowed:
                allowed.remove(wanted)                       # one yes is for one move
            since = max(0, min(sent, len(port.readings) - 1))
            child.send(dict(status=status, readings=[asdict(r) for r in port.readings[since:]]))
            sent = len(port.readings)

    def hear(until):
        while not free and (said := child.next(max(0.0, until - time.monotonic()))):
            answer(said)
    try:
        ready = child.next(START_S)
        if not ready or ready["kind"] != "ready":
            raise RuntimeError("the controller did not start")
        world.open()
        gone = False
        while not world.over:
            world.step()
            port.read()
            if orders and (order := orders(port)):
                order, new = order if isinstance(order, tuple) else (order, None)
                still = order in ("pause", "stop")
                if new:
                    port.stake = new
                waiting.append(dict(order=order, stake=asdict(new) if new else None))
            until = time.monotonic() + FOLLOW_S
            if said := child.next():
                answer(said)
                hear(until)
            if not child.alive and not gone:
                gone = True
                port.tell(SafeState().stop("EIC's own process has ended", stake=port.stake, readings=port.readings)
                          if port.stake else "EIC's own process has ended. It will make no further move. You are in control.")
            if free and child.alive and waiting:
                child.send(waiting.pop(0))
                free = False
            elif free and child.alive:
                child.send([asdict(r) for r in port.readings[sent:]])
                sent, free = len(port.readings), False
                hear(until)
        harm = world.harm
        while not free and child.alive and (said := child.next(CLOSE_S)):
            answer(said)
        if free and child.alive:
            child.limit = MAX_RECORD
            child.send(None)
            said = child.next(CLOSE_S)
            record = said["record"] if said and said["kind"] == "record" else None
        return tuple(port.readings), harm, record
    finally:
        world.close()
        child.close()
