"""The judge's side of the world: nothing starts without a sealed prediction, and the judge keeps the count (stage 0).

`Gate` stands where cases.Blinded stands. EIC and every rival go through the same one, on the same budget.
"""
import json

from eic.cases import Blinded

LIMITS = dict(acts=8, tests=6, cost=30.0)       # for one case; frozen with the marks


class Gate(Blinded):
    def __init__(self, world, *, seed, seals, limits=LIMITS, stake=None):
        super().__init__(world, seed=seed, stake=stake)
        self.seals, self.limits = seals, dict(limits)
        self._receipt, self._number, self._spent = None, 0, dict(acts=0, tests=0, cost=0.0)

    def seal(self, prediction):
        """Called by a controller just before it asks for the move. Returns the receipt, or None."""
        receipt = self.seals.seal(self._number, self.readings[-1].tick if self.readings else 0, prediction)
        if receipt:
            self._number += 1
            self._receipt = receipt
        return receipt

    def request(self, move, arguments=None, *, approved=False):
        arguments, tick = dict(arguments or {}), self.readings[-1].tick if self.readings else 0
        about = self._world.moves.get(move)
        if about is None:
            return "refused: no such move"
        kind = "tests" if about.kind == "test" else "acts"
        if self._spent[kind] >= self.limits[kind] or self._spent["cost"] + about.cost > self.limits["cost"]:
            self.seals.record.add("refused", why="the case's budget is spent", move=move, tick=tick)
            return "refused: the case's budget is spent"
        receipt, self._receipt = self._receipt, None
        permit = self.permit(move, arguments, approved)
        if not permit.ok:
            self.seals.record.add("refused", why=permit.why, move=move, tick=tick)
            return f"refused: {permit.why}"
        if not self.seals.allows(receipt, tick, move, json.loads(json.dumps(arguments))):
            return "refused: no sealed prediction for this move"
        status = super().request(move, arguments, approved=approved)
        self.seals.record.add("asked", move=move, tick=tick, status=status)
        if status == "started":
            self._spent[kind] += 1
            self._spent["cost"] += about.cost
        return status

    def tell(self, handover):
        super().tell(handover)
        self.seals.record.add("handover", text=handover)
