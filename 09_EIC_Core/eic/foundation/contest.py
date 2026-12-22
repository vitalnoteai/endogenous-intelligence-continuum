"""Two ways of working, compared from the same state with the same means.

What a decision was worth cannot be seen from what followed it, because nobody knows what the other choice would have
led to. Here both are followed: the process is copied as it stands, each copy goes on in its own way with the same
processor time and memory, and only what came of it is brought back. Which way goes first is drawn. The comparison
itself is work too, and what it used is part of the result.

Nothing is concluded from a difference that chance alone could make. The more ways were tried, the less a lucky one says.
"""
from dataclasses import dataclass, field
import os
import pickle
import random
import select
import signal
import time

try:
    import resource
except ImportError:            # Windows
    resource = None

SURE = 0.05                    # how often a verdict of "better" may come about by chance alone, for everything tried together
DRAWS = 4000


@dataclass
class Came:
    """What one way led to from one state."""
    value: float               # what it was worth in the end, between 0 and 1
    soon: float = 0.0          # what could be seen of it after the first quarter
    used: float = 0.0          # processor seconds
    said: object = None


@dataclass
class Verdict:
    better: bool
    gain: float                # mean difference in value, the first against the second
    chance: float              # how often chance alone gives as much
    states: int
    used: float                # processor seconds, for the comparison itself
    why: str
    soon: float = 0.0          # the same difference as far as it could be seen after a quarter of the means
    differences: list = field(default_factory=list)


def worth(done, share):
    """What the owner is after: that the work is done at all counts half, how little of the means it took the other half."""
    return 0.5 + 0.5 * max(0.0, 1.0 - share) if done else 0.0


def both(ways, seconds, memory=None, rng=random):
    """Follow each way from here in a copy of this process. ways: functions that return a Came. In the order given."""
    order, out = list(range(len(ways))), [None] * len(ways)
    rng.shuffle(order)
    for i in order:
        out[i] = apart(ways[i], seconds, memory)
    return out


def apart(work, seconds, memory=None):
    """What `work()` returns, done in a copy of this process that cannot outlast its time or change anything here.

    Where a process cannot be copied, as on Windows, nothing is compared and so nothing is concluded."""
    if resource is None or not hasattr(os, "fork"):
        return Came(0.0, said="stopped")
    back, there = os.pipe()
    pid = os.fork()
    if pid == 0:
        try:
            os.close(back)
            signal.signal(signal.SIGXCPU, signal.SIG_DFL)
            now = time.process_time()                      # a copy starts at nothing used
            most = int(now + seconds) + 2
            resource.setrlimit(resource.RLIMIT_CPU, (most, most + 1))
            if memory:
                resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
            came = work()
            came.used = time.process_time() - now
            with os.fdopen(there, "wb") as f:
                pickle.dump(came, f)
        finally:
            os._exit(0)
    os.close(there)
    text, until = b"", time.monotonic() + 60 + 20 * seconds           # one that stands still uses no processor time and would never be stopped
    with os.fdopen(back, "rb") as f:
        while select.select([f], [], [], max(0.0, until - time.monotonic()))[0]:
            more = os.read(f.fileno(), 1 << 20)
            if not more:
                break
            text += more
        else:
            os.kill(pid, signal.SIGKILL)
    _, _, used = os.wait4(pid, 0)
    try:
        return pickle.loads(text)
    except Exception:                                      # it was stopped before it could say anything: that is worth nothing
        return Came(0.0, used=used.ru_utime + used.ru_stime, said="stopped")


def verdict(pairs, tried=1, used=0.0, rng=None):
    """pairs: (Came, Came) from the same states. Whether the first way is better than the second."""
    d = [a.value - b.value for a, b in pairs]
    used += sum(a.used + b.used for a, b in pairs)
    soon = sum(a.soon - b.soon for a, b in pairs) / len(pairs) if pairs else 0.0
    if not d:
        return Verdict(False, 0.0, 1.0, 0, used, "there was nothing to compare")
    gain, chance = sum(d) / len(d), by_chance(d, rng or random.Random(0))
    good = gain > 0 and chance * tried <= SURE
    why = "better than chance explains" if good else "not shown: " + ("it was no better" if gain <= 0 else "chance alone could do this")
    return Verdict(good, gain, chance, len(d), used, why, soon, d)


def by_chance(d, rng):
    """How often a sum this large comes about when each difference could as well have gone the other way."""
    d = [x for x in d if x]
    if not d:
        return 1.0
    total = sum(d) - 1e-12
    if len(d) <= 12:                                       # few enough to count them all
        sums = [0.0]
        for x in d:
            sums = [s + v for s in sums for v in (abs(x), -abs(x))]
        return sum(s >= total for s in sums) / len(sums)
    hits = sum(sum(abs(x) if rng.random() < 0.5 else -abs(x) for x in d) >= total for _ in range(DRAWS))
    return (hits + 1) / (DRAWS + 1)


def worth_more(differences, states, cost, ahead):
    """Whether comparing on is worth it: what could still be gained over the work ahead, against what the next states cost.

    ahead: processor seconds of such work still to come. What it could gain at most is taken from the spread seen so far.
    """
    n = len(differences)
    if n < 2:
        return True
    mean = sum(differences) / n
    spread = (sum((x - mean) ** 2 for x in differences) / (n - 1) / n) ** 0.5
    return (mean + 2 * spread) * ahead > cost * states
