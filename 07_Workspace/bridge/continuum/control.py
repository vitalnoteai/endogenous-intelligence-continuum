"""Local request controls. No background scheduler or unbounded worker."""
from contextlib import contextmanager
from contextvars import ContextVar
import re
from threading import Lock

_active = {}
_lock = Lock()
_current = ContextVar("practice", default=None)


class Stopped(ValueError):
    pass


@contextmanager
def session(key):
    if not key:
        yield
        return
    if not re.fullmatch(r"[a-f0-9]{32}", key):
        raise ValueError("Invalid practice key.")
    with _lock:
        if key in _active:
            raise ValueError("This request is already running.")
        _active[key] = dict(stage="Opening project", stop=False, completed=0)
    token = _current.set(key)
    try:
        yield
    finally:
        _current.reset(token)
        with _lock:
            del _active[key]


def status(key, stop=False):
    with _lock:
        if key not in _active:
            return {"active": False}
        if stop:
            _active[key]["stop"] = True
        return dict(active=True, **_active[key])


def checkpoint(stage, *, committed=False):
    key = _current.get()
    if not key:
        return
    with _lock:
        state = _active[key]
        if committed:
            state["completed"] += 1
        elif state["stop"]:
            raise Stopped("Stopped before the next commit. Earlier project records remain available.")
        state["stage"] = stage
