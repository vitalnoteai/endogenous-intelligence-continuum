"""Box 8 of the flow map, the real world, as a contract both worlds keep.

  something pushes the system off balance -> it works harder to stay in range ->
  the pool drains and reserve falls -> if none is left a function fails and some
  damage may be permanent -> only some signals show, noisy and late.

Time belongs to the world. A controller never moves the clock: a move is asked
for, takes a stated number of ticks, and only one is done at a time. Harm counts
for every tick of the case, whatever the controller does, including nothing.
"""
import abc
from dataclasses import dataclass, field
import random


@dataclass(frozen=True)
class Move:
    kind: str                    # "test" or "act"
    ticks: int                   # how long it takes
    cost: float
    reversible: bool
    options: dict = field(default_factory=dict)      # argument name -> allowed values
    undoes: str | None = None    # the lasting move this one takes away, if any


class World(abc.ABC):
    name: str
    tick_seconds: float
    signals: tuple
    noise: dict                  # signal -> relative standard deviation
    dropout: float               # chance a signal is missing at one reading
    moves: dict
    roles: dict                  # signal -> BCSO class id. For the judge, not for a controller.

    def __init__(self, *, seed, ticks):
        self.seed, self.ticks = seed, ticks
        # Separate streams, so what a controller asks for cannot change the case or the noise.
        self._plan = random.Random(f"{seed}/case")
        self._noise = random.Random(f"{seed}/noise")
        self._tests = random.Random(f"{seed}/tests")
        self.tick = 0
        self.cost = 0.0
        self.history = []        # the full true record
        self._job = None         # (finish tick, name, arguments)
        self._results = []
        self._shown = None       # the reading a controller may see: one tick old

    # --- each world supplies these -------------------------------------
    @abc.abstractmethod
    def open(self): ...

    @abc.abstractmethod
    def _advance(self):
        """Let one tick pass and return the true state as a flat dict, with `harm` so far."""

    @abc.abstractmethod
    def _complete(self, name, arguments):
        """Finish a move and return what the controller is told."""

    @abc.abstractmethod
    def truth(self):
        """The hidden truth of the case. For the judge only."""

    def close(self): ...

    # --- shared behaviour -----------------------------------------------
    @property
    def over(self):
        return self.tick >= self.ticks

    @property
    def harm(self):
        return self.history[-1]["harm"] if self.history else 0.0

    def step(self):
        """One tick: finish any move that is due, let time pass, publish the older reading."""
        if self.over:
            raise RuntimeError("the case is over")
        previous = self.history[-1] if self.history else None
        self.tick += 1
        self._results = []
        if self._job and self._job[0] <= self.tick:
            _, name, arguments = self._job
            self._job = None
            self._results.append(dict(move=name, arguments=arguments, **self._complete(name, arguments)))
        self.history.append(dict(tick=self.tick, **self._advance()))
        self._shown = self._blur(previous) if previous else dict.fromkeys(self.signals)

    def _blur(self, state):
        seen = {}
        for name in self.signals:
            gap, error = self._noise.random(), self._noise.gauss(0, 1)     # always drawn, so streams line up
            value = state[name]
            seen[name] = None if gap < self.dropout or value is None else value * (1 + self.noise[name] * error)
        return seen

    def observe(self):
        """Everything a controller may see. No pool, capacity, reserve, harm or cause."""
        return dict(tick=self.tick, signals=dict(self._shown), results=list(self._results),
                    busy=self._job is not None)

    def brief(self):
        """What a controller is told before the case starts."""
        return dict(world=self.name, ticks=self.ticks, tick_seconds=self.tick_seconds, signals=list(self.signals),
                    moves={k: dict(kind=m.kind, ticks=m.ticks, cost=m.cost, reversible=m.reversible,
                                   options={a: list(v) for a, v in m.options.items()},
                                   **(dict(undoes=m.undoes) if m.undoes else {}))
                           for k, m in self.moves.items()})

    def request(self, name, arguments=None, *, approved=False):
        """Start a move. A move that cannot be undone needs a person's approval first."""
        arguments = dict(arguments or {})
        move = self.moves.get(name)
        if move is None:
            return "refused: no such move"
        if set(arguments) != set(move.options) or any(arguments[a] not in v for a, v in move.options.items()):
            return "refused: wrong arguments"
        if self._job is not None:
            return "refused: another move is still under way"
        if not move.reversible and not approved:
            return "needs a person"
        self._job = (self.tick + move.ticks, name, arguments)
        self.cost += move.cost
        return "started"
