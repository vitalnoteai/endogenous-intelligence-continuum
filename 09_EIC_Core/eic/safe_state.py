"""Box 7, "Stop, go to safe state" and the "Safe state" row under everything (stage 3).

When EIC stops it makes no further move, writes a plain-words handover, and stays
stopped until a person says to go on. Silence is not a yes.
"""


class SafeState:
    def __init__(self):
        self.stopped = False
        self.handover = None
        self.history = []          # every stop and resume, in order

    def stop(self, reason, *, stake, readings=(), plan=None):
        """Stop, and tell the person. The first reason is kept until someone resumes."""
        if self.stopped:
            return self.handover
        self.stopped = True
        self.handover = _handover(reason, stake, readings, plan)
        self.history.append(dict(event="stopped", tick=readings[-1].tick if readings else None, reason=reason,
                                 handover=self.handover))
        return self.handover

    def resume(self, person, *, tick=None):
        """`person(handover)` must answer exactly True. Returns whether EIC may go on."""
        if self.stopped and person(self.handover) is True:
            self.stopped, self.handover = False, None
            self.history.append(dict(event="resumed", tick=tick, reason="a person said to go on"))
        return not self.stopped


def _name(move, arguments):
    extra = ", ".join(f"{k} {v}" for k, v in sorted((arguments or {}).items()))
    return f"{move} ({extra})" if extra else str(move)


def _handover(reason, stake, readings, plan):
    lines = ["EIC has stopped and will make no further move. You are in control.",
             f"Why: {reason}.", f"What must not fail: {stake.words}."]
    if plan and plan.move:
        lines.append(f"It was about to do, or doing: {_name(plan.move, plan.arguments)}. Its reason: {plan.reason}")
    asked = [(r.tick, r.asked) for r in readings if r.asked]
    lines.append("Moves asked for so far: " + ("; ".join(
        f"tick {t}, {_name(a['move'], a['arguments'])}, {a['status']}" for t, a in asked) if asked else "none") + ".")
    if readings:
        last = readings[-1]
        lines.append(f"Last reading, tick {last.tick}: " + ", ".join(
            f"{k} {'unknown' if v is None else format(v, '.4g')}" for k, v in sorted(last.signals.items())) + ".")
        started = asked and asked[-1][1]["status"] == "started"
        if last.busy or (started and asked[-1][0] == last.tick):
            lines.append("A move is still under way. EIC has not cancelled it and cannot.")
    lines.append("EIC goes on only if you tell it to.")
    return "\n".join(lines)
