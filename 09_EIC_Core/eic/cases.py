"""Turns a running world into the contract form, with the signal names taken away.

EIC is told "s1", "s2", ... in an order shuffled for each case. The judge keeps
the way back. Move names stay readable because EIC and the LLM get the same facts.
"""
import random

from .contracts import Episode, Reading


class Blinded:
    """A world as EIC may touch it: read, ask for a move. Nothing else is reachable by its methods."""

    def __init__(self, world, *, seed):
        names = list(world.signals)
        random.Random(f"{seed}/names").shuffle(names)
        self._world = world
        self._names = {real: f"s{i + 1}" for i, real in enumerate(names)}
        self.readings = []

    def brief(self):
        brief = self._world.brief()
        brief.pop("world")
        brief["signals"] = sorted(self._names.values())
        return brief

    def read(self):
        seen = self._world.observe()
        reading = Reading(seen["tick"], {self._names[k]: v for k, v in seen["signals"].items()},
                          tuple(seen["results"]), seen["busy"])
        self.readings.append(reading)
        return reading

    def request(self, move, arguments=None, *, approved=False):
        status = self._world.request(move, arguments, approved=approved)
        if self.readings:
            last = self.readings[-1]
            self.readings[-1] = Reading(last.tick, last.signals, last.results, last.busy,
                                        dict(move=move, arguments=dict(arguments or {}), status=status))
        return status


def run(world, *, seed, controller=None, answer_key=False):
    """One whole case. `controller(port)` is called once a tick after the reading; None means do nothing."""
    port = Blinded(world, seed=seed)
    world.open()
    try:
        while not world.over:
            world.step()
            port.read()
            if controller:
                controller(port)
        key = dict(world.truth(), roles={port._names[k]: v for k, v in world.roles.items()}) if answer_key else None
        return Episode(str(seed), port.brief(), tuple(port.readings), key), world.harm
    finally:
        world.close()
