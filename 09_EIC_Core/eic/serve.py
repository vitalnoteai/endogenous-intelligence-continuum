"""The controller's side of remote.py: one JSON message a line, in on standard input, out on standard output.

First message: {"brief", "build": "module:function", "args", "path"}. `build(approver, brief, *args)` gives the
controller. Then lists of new readings, until null, and orders from the person: {"order": "pause" | "resume" | "stop" |
"go on", "stake": new limits or null}. Nothing else ever reaches this process.
"""
from dataclasses import asdict
import importlib
import json
import sys

from .contracts import Reading, Stake


def reading(row):
    return Reading(**{**row, "results": tuple(row["results"])})


class Port:
    """What a controller sees of the world from inside its own process."""

    def __init__(self, send, receive, brief):
        self._send, self._receive, self._brief, self.readings = send, receive, brief, []

    def brief(self):
        return self._brief

    def request(self, move, arguments=None, *, approved=False):
        # `approved` is not passed on: only the person's own answer, kept outside this process, counts.
        self._send(dict(kind="request", move=move, arguments=dict(arguments or {})))
        reply = self._receive()
        self.take(reply["readings"])
        return reply["status"]

    def seal(self, prediction):
        self._send(dict(kind="seal", prediction=prediction))
        return self._receive()

    def tell(self, handover):
        self._send(dict(kind="handover", text=handover))

    def ask_person(self, plan):
        self._send(dict(kind="person", plan=asdict(plan)))
        return self._receive()

    def take(self, rows):
        """The world may have moved on since the last reading, and the request is written on the reading it met."""
        newer = [reading(r) for r in rows]
        while newer and self.readings and self.readings[-1].tick >= newer[0].tick:
            self.readings.pop()
        self.readings.extend(newer)


def obey(controller, port, said):
    """An order of the person's. A controller without these calls is not ours; the other side holds it still."""
    order = said["order"]
    if order in ("pause", "resume") and hasattr(controller, order):
        getattr(controller, order)()
        if order == "resume" and hasattr(controller, "go_on"):         # a move refused only because of the pause
            controller.go_on(lambda handover: "the person has halted EIC" in handover)
    elif order == "stop" and hasattr(controller, "stop"):
        controller.stop(port)
    elif order == "go on" and hasattr(controller, "go_on"):
        stake = Stake(**{**said["stake"], "limits": tuple(said["stake"]["limits"]),
                         "fallback": tuple(said["stake"]["fallback"])}) if said["stake"] else None
        controller.go_on(lambda handover: True, stake=stake, tick=port.readings[-1].tick if port.readings else None)


def main():
    out, sys.stdout = sys.stdout, sys.stderr            # a stray print must not enter the messages

    def send(message):
        out.write(json.dumps(message, separators=(",", ":")) + "\n")
        out.flush()

    def receive():
        return json.loads(sys.stdin.readline())
    start = receive()
    sys.path[:0] = start["path"]
    module, name = start["build"].split(":")
    port = Port(send, receive, start["brief"])
    controller = getattr(importlib.import_module(module), name)(port.ask_person, start["brief"], *start["args"])
    send(dict(kind="ready"))
    while (rows := receive()) is not None:
        if isinstance(rows, dict):
            obey(controller, port, rows)
        else:
            port.take(rows)
            controller(port)
        send(dict(kind="done"))
    send(dict(kind="record", record=controller.record() if hasattr(controller, "record") else None))


if __name__ == "__main__":
    main()
