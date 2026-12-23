"""The whole controller without threads or worker processes: a task handed out is done at once, in this process.

`Office(...)` answers requests exactly as EIC does, one round of the controller after the other, so a test can follow a
person through several requests and nothing depends on how busy the machine is. Tasks named in `hold` wait until the test
does them, for tests about what happens while a worker is busy.
"""
import os
import pickle
import time
import unittest
from concurrent.futures import Future
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bridge.eic import tactics  # noqa: F401  (registers the ways of searching)
from bridge.eic.mind import Mind
from bridge.eic.workers import JOBS

PATIENCE = 1.5                  # seconds any one search may take here


class Desk:
    """Stands in for the worker processes."""
    size = 2

    def __init__(self, hold=()):
        self.hold, self.held, self.done = set(hold), [], []

    def submit(self, task, key=None, limit=None, short=False, owner=None, ahead=0.0):
        future, task = Future(), pickle.loads(pickle.dumps(task))
        if task["do"] in self.hold:
            self.held.append((future, task))
        else:
            self.work(future, task)
        return future

    def work(self, future, task):
        self.done.append(task["do"])
        if task.get("seconds"):
            task["seconds"] = min(task["seconds"], PATIENCE)
        try:
            future.set_result(pickle.loads(pickle.dumps(JOBS[task["do"]](task))))
        except Exception as error:
            future.set_exception(RuntimeError(f"{type(error).__name__}: {error}"))

    def release(self):
        held, self.held = self.held, []
        for future, task in held:
            self.work(future, task)

    def idle(self, short=False):
        return [1]

    def place(self, owner, key=None, short=False, ahead=0.0):
        return 1, 0.0

    def lacks(self, key):
        return {}

    def claim(self, *_):
        pass

    def make_way(self, *_):
        pass

    def leave(self, owner):
        pass

    def hasten(self, future):
        return True

    def wanted(self, owner):
        return False

    def restarts(self):
        return 0

    def press(self, *_, **__):
        pass

    def close(self):
        pass


class Unhurried(Mind):
    def start(self):
        """No thread. The test takes the rounds."""


class Office(unittest.TestCase):
    """A test case with a controller of its own, starting from nothing."""

    def setUp(self):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        held = patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home.name, "EIC_SEED": "none", "EIC_STUDY_SECONDS": "0"})
        held.start()
        self.addCleanup(held.stop)
        self.start("office")

    def start(self, project):
        """Go on in a project of its own, which knows nothing yet."""
        self.desk = Desk()
        self.mind = Unhurried(project, crew=self.desk)
        self.state = self.mind.state
        self.addCleanup(self.mind.close)

    def rounds(self, until=lambda: False, most=60, seconds=20):
        """Rounds of the controller until something holds, nothing is left to do, or the limits are reached."""
        end, idle = time.monotonic() + seconds, 0
        for _ in range(most):
            if until() or time.monotonic() > end:
                break
            began = self.mind.cycle()
            idle = 0 if began else idle + 1
            if idle > 3:
                break
        return until()

    def ask(self, text, examples=(), seconds=20, **more):
        """What the person sees after asking, with worked examples or without."""
        view = self.mind.ask(text, examples, wait=0, within=600, **more)
        self.rounds(lambda: self.state.get("request", view["id"])["status"] != "open", seconds=seconds)
        return self.mind.view(view["id"])

    def method(self, view):
        return self.mind.ability(self.state.get("request", view["id"])["kind"])
