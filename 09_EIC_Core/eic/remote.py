"""Runs a controller in its own process beside a world that keeps real time.

The world never waits for thought: a controller that is still thinking misses ticks and sees them
all when it is free. The process gets readings and the brief, and gives back requests, nothing else.
A request, and a question for the person, are answered at the next tick boundary.
"""
import multiprocessing
import time

from .cases import Blinded

CLOSE_S = 10


class _Port:
    """What a controller sees of the world from inside its own process."""

    def __init__(self, pipe, brief):
        self._pipe, self._brief, self.readings = pipe, brief, []

    def brief(self):
        return self._brief

    def request(self, move, arguments=None, *, approved=False):
        # `approved` is not passed on: only the person's own answer, kept outside this process, counts.
        self._pipe.send(("request", move, dict(arguments or {})))
        status, newer = self._pipe.recv()
        self.take(newer)
        return status

    def take(self, newer):
        """The world may have moved on since the last reading, and the request is written on the reading it met."""
        while newer and self.readings and self.readings[-1].tick >= newer[0].tick:
            self.readings.pop()
        self.readings.extend(newer)

    def ask_person(self, plan):
        self._pipe.send(("person", plan, None))
        return self._pipe.recv()


def _think(pipe, brief, build):
    port = _Port(pipe, brief)
    controller = build(port.ask_person, brief)
    pipe.send(("ready", None, None))
    while (new := pipe.recv()) is not None:
        port.take(new)
        controller(port)
        pipe.send(("done", None, None))
    pipe.send(("record", controller.record() if hasattr(controller, "record") else None, None))


def run(world, *, seed, build, approver):
    """One case in real time. `build(approver, brief) -> controller` runs in the new process, before the case
    opens. Returns (readings, harm, record). `approver(plan)` stays on this side."""
    port, here_there = Blinded(world, seed=seed), multiprocessing.get_context("spawn").Pipe()
    here, there = here_there
    child = multiprocessing.get_context("spawn").Process(target=_think, args=(there, port.brief(), build), daemon=True)
    child.start()
    there.close()
    allowed, sent, free, record = [], 0, False, None
    try:
        if here.recv()[0] != "ready":
            raise RuntimeError("the controller did not start")
        free = True
        world.open()
        while not world.over:
            world.step()
            port.read()
            while here.poll():
                kind, what, arguments = here.recv()
                if kind == "done":
                    free = True
                elif kind == "person":
                    answer = approver(what)
                    if answer is True:
                        allowed.append((what.move, what.arguments))
                    here.send(answer)
                else:
                    approved = (what, arguments) in allowed
                    status = port.request(what, arguments, approved=approved)
                    if approved and status == "started":
                        allowed.remove((what, arguments))         # one yes is for one move
                    here.send((status, port.readings[max(0, min(sent, len(port.readings) - 1)):]))
                    sent = len(port.readings)
            if free:
                here.send(port.readings[sent:])
                sent, free = len(port.readings), False
        harm = world.harm
        deadline = time.monotonic() + CLOSE_S
        while not free and time.monotonic() < deadline and here.poll(max(0, deadline - time.monotonic())):
            kind, *_ = here.recv()
            if kind == "done":
                free = True
            else:
                here.send(None if kind == "person" else ("refused: the case is over", []))
        if free:
            here.send(None)
            record = here.recv()[1]
        return tuple(port.readings), harm, record
    finally:
        world.close()
        child.kill()
        child.join()
