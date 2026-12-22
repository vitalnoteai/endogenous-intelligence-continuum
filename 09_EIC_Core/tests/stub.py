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


class Eager:
    """Asks for the same move whenever it can, whatever it was told."""
    def __init__(self, approver, brief):
        self.orders = []

    def __call__(self, port):
        port.request("support")

    def pause(self):
        self.orders.append("pause")

    def resume(self):
        self.orders.append("resume")

    def stop(self, port):
        self.orders.append("stop")

    def record(self):
        return dict(orders=self.orders)


class Dies:
    def __init__(self, approver, brief):
        pass

    def __call__(self, port):
        raise SystemExit(1)


class Sealer:
    """Seals and asks at every reading, and notes the tick each request was written on."""
    def __init__(self, approver, brief):
        self.asked = []

    def __call__(self, port):
        port.seal("{}")
        port.request("support")
        self.asked.append(port.readings[-1].tick)

    def record(self):
        return dict(asked=self.asked)
