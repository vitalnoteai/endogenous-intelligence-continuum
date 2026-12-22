"""Controllers for the tests of remote.py and container.py. They run in another process."""
import time


class Slow:
    """Thinks for several ticks, then asks for a move the person must allow."""
    def __init__(self, approver, brief):
        self.approver, self.ticks, self.said = approver, [], []

    def __call__(self, port):
        time.sleep(0.2)
        self.ticks = [r.tick for r in port.readings]
        if len(self.said) < 2:
            self.said.append((port.request("rebuild", dict(site="gamma"), approved=True), port.readings[-1].tick,
                              (port.readings[-1].asked or {}).get("status")))

    def record(self):
        return dict(ticks=self.ticks, said=self.said)


class Loud:
    """Sends something that is not a message."""
    def __init__(self, approver, brief):
        pass

    def __call__(self, port):
        port._send("x" * 100_000)
