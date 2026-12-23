"""Goal-directed discovery: many tactics compete for effort on a growing tree of goals.

No order of tactics is written down. Each has a probability of helping, learned from experience and
mixed with a fixed share of plain chance, and receives effort in proportion. Any tactic may answer a
goal, or restate it as smaller goals that every tactic can work on in turn.
"""
from collections import OrderedDict
from time import monotonic

from .constrain import obeys
from .language import FAULTS, attempt, free
from .search import Bank, Goal, Solution, agree

FLOOR = 0.25            # share of effort that ignores what has been learned
TACTICS = {}


class Tactic:
    __slots__ = ("name", "applies", "run", "text")

    def __init__(self, name, applies, run, text):
        self.name, self.applies, self.run, self.text = name, applies, run, text


def tactic(name, applies=lambda goal: True, text=""):
    def add(run):
        TACTICS[name] = Tactic(name, applies, run, text or (run.__doc__ or name).strip().split("\n")[0])
        return run
    return add


class Node:
    """Work done so far on one goal."""

    def __init__(self, goal):
        self.goal, self.bank = goal, None
        self.solutions, self.spent, self.rounds, self.closed = [], {}, {}, set()
        self.guesses, self.last, self.partial, self.time, self.memory, self.done = [], {}, 0.0, 0.0, {}, False

    def best(self):
        return min(self.solutions, key=lambda s: s.bits) if self.solutions else None


def shares(solver, items, deadline, first=0.03, goal=lambda item: item[-1]):
    """Visit restated goals again and again with growing slices, likelier ones first, until none is open."""
    items, piece = list(items), first
    while items and monotonic() < deadline:
        for rank, item in enumerate(items):
            left = deadline - monotonic()
            if left <= 0.002:
                return
            yield item, min(left, piece / (1 + 0.25 * rank))
        items = [t for t in items if goal(t) is None or not solver.node(goal(t)).done]
        piece *= 2.5


class Stopped(Exception):
    pass


class Solver:
    """One bounded investigation. Everything it learns about the goals it met is kept in `log`."""

    def __init__(self, policy=None, library=None, signatures=None, words=(), floor=FLOOR, only=None, stop=None):
        self.policy, self.library, self.signatures = policy, library or {}, signatures or {}
        self.words, self.floor, self.only, self.stop = tuple(words), floor, only, stop
        self.nodes, self.banks, self.log, self.faults = {}, OrderedDict(), [], []
        self.depth = 0

    # -------------------------------------------------- shared services for tactics

    def node(self, goal):
        node = self.nodes.get(goal.digest)
        if node is None:
            node = self.nodes[goal.digest] = Node(goal)
        return node

    def prices(self, goal):
        return self.policy.prices(features(goal), self.words) if self.policy else {}

    def bank(self, node, deadline, top=13):
        """The goal's bank, grown at least to a modest depth."""
        if node.bank is None:
            node.bank = Bank(node.goal, self.prices(node.goal), self.library)
            node.bank._signatures = self.signatures
            self.banks[node.goal.digest] = node
            while len(self.banks) > 40 or len(self.banks) > 4 and sum(n.bank.mass for n in self.banks.values() if n.bank) > 24_000_000:
                _, old = self.banks.popitem(last=False)
                old.bank = None
        else:
            self.banks.move_to_end(node.goal.digest, last=True) if node.goal.digest in self.banks else None
        if node.bank.level < top:
            node.bank.grow(deadline, top)
        return node.bank

    def check(self):
        if self.stop and self.stop():
            raise Stopped

    # -------------------------------------------------- the search

    def solve(self, goal, seconds, want=1):
        """Work on a goal for at most this long. Repeated calls continue where the last one ended."""
        self.check()
        node = self.node(goal)
        if len(node.solutions) >= want or self.depth > 5:
            return node.solutions
        start = monotonic()
        end = start + seconds
        node.memory["until"] = end + 4
        self.depth += 1
        try:
            while monotonic() < end and len(node.solutions) < want:
                choice = self.choose(node)
                if choice is None:
                    node.done = True
                    break
                name, portion = choice
                before = monotonic()
                limit = min(end, before + portion)
                found = 0
                try:
                    for solution in TACTICS[name].run(self, node, limit) or ():
                        found += self.accept(node, solution, name)
                        if len(node.solutions) >= want or monotonic() > limit:
                            break
                except FAULTS as error:            # a broken tactic is withdrawn here and reported, never hidden
                    node.closed.add(name)
                    self.faults.append((name, f"{type(error).__name__}: {error}"[:300]))
                used = monotonic() - before
                node.spent[name] = node.spent.get(name, 0.0) + max(used, 0.002)
                node.rounds[name] = node.rounds.get(name, 0) + 1
                node.last[name] = used
                if not found and node.rounds[name] >= (4 if used < 0.001 else 30 if used < 0.03 else 99):
                    node.closed.add(name)          # deeper passes cost nothing, so there is nothing left to try
                self.log.append((goal.digest, name, used, bool(found)))
        finally:
            self.depth -= 1
            node.time += monotonic() - start
        return node.solutions

    def choose(self, node):
        """The tactic furthest behind its fair share of effort."""
        goal, open_ = node.goal, []
        if "shares" not in node.memory:
            names = [n for n, t in TACTICS.items() if (self.only is None or n in self.only) and t.applies(goal)]
            learned = self.policy.tactics(features(goal), names, self.words) if self.policy else {}
            size = max(1, len(names))
            total = sum(learned.get(n, 0.0) for n in names) or 1.0
            node.memory["shares"] = {n: (1 - self.floor) * learned.get(n, 1.0 if not learned else 0.0) / (total if learned else size)
                                     + self.floor / size for n in names}
        for name, share in node.memory["shares"].items():
            if name in node.closed:
                continue
            guess = max(0.008, 2.2 * node.last.get(name, 0.0))
            open_.append(((node.spent.get(name, 0.0) + guess) / share, name, max(0.03, 1.5 * guess)))
        if not open_:
            return None
        _, name, portion = min(open_)
        return name, portion

    def accept(self, node, solution, name):
        """Keep a proposal only if it reproduces every known row."""
        goal = node.goal
        if any(s.expr == solution.expr for s in node.solutions):
            return False
        if set(free(solution.expr)) - set(goal.names):
            return False
        if solution.expr[0] == "like_these":
            return self.sample(node, solution, name)
        if solution.expr[0] == "complete":
            return self.lawful(node, solution, name)
        ok, row = goal.holds(solution.expr, self.library)
        if not ok:
            wider = goal.widened(row)
            if wider is not None and name in ("compose", "calculate", "lift"):
                node.goal, node.bank = wider, None
                wider._digest = goal.digest
            return False
        if solution.bits > goal.evidence() + (9 if self.depth > 1 else 0):
            node.guesses.append(solution)           # more program than evidence: a conjecture, not a finding
            return False
        solution.how = (name, *solution.how)
        node.solutions.append(solution)
        return True


    def lawful(self, node, solution, name, size=16):
        """Several finished tables may obey the learned rules. Any of them counts if the known ones do too."""
        goal, other, tried = node.goal, 0, 0
        for r in range(min(size, goal.known)):
            ok, given = attempt(solution.expr[2], goal.env(r), self.library)
            fine, value = attempt(solution.expr, goal.env(r), self.library)
            if not ok or not fine or not obeys(solution.expr[1], given, goal.out[r]):
                return False
            tried += 1
            other += value != goal.out[r]
        solution.how, solution.open = (name,), other / max(1, tried)
        node.solutions.append(solution)
        return True

    def sample(self, node, solution, name, size=8):
        """Methods that learn anew for each case are judged by how often they are right."""
        goal, right = node.goal, 0
        rows = [int(i * goal.known / min(size, goal.known)) for i in range(min(size, goal.known))]
        for n, r in enumerate(rows):
            self.check()
            if monotonic() > node.memory.get("until", 1e18):
                rows = rows[:n]
                break
            ok, value = attempt(solution.expr, goal.env(r), self.library)
            right += ok and agree(value, goal.out[r])
            if n >= 3 and right == 0:
                return False
        solution.how, solution.rate = (name,), right / max(1, len(rows))
        if solution.rate >= 0.5 and len(rows) >= 4:
            node.solutions.append(solution)
            return True
        node.guesses.append(solution)
        return False


def features(goal):
    """What a goal looks like, for learning which tactics and operations help."""
    out = {f"want:{shape(goal.kind)}", f"depth:{min(goal.depth, 3)}"}
    out |= {f"have:{shape(goal.kinds[n])}" for n in goal.names}
    ys = goal.out[:12]
    if not ys:
        return out
    if goal.kind == "int":
        out.add("small" if all(0 <= y <= 9 for y in ys) else "large" if all(abs(y) > 100 for y in ys) else "middling")
    for n in goal.names:
        kind, column = goal.kinds[n], goal.columns[n]
        seq = kind == "str" or isinstance(kind, tuple) and kind[0] == "list"
        if kind == goal.kind:
            if all(x == y for x, y in zip(column, ys)):
                out.add("unchanged")
            if seq:
                if all(len(x) == len(y) for x, y in zip(column, ys)):
                    out.add("same length")
                    if all(sorted(map(repr, x)) == sorted(map(repr, y)) for x, y in zip(column, ys)):
                        out.add("rearranged")
                elif all(len(y) <= len(x) for x, y in zip(column, ys)):
                    out.add("shorter")
                if all(set(y) <= set(x) for x, y in zip(column, ys)):
                    out.add("drawn from input")
        elif seq and kind != "str" and kind[1] == goal.kind and all(y in x for x, y in zip(column, ys)):
            out.add("one of the items")
        elif seq and goal.kind == "int" and all(0 <= y <= len(x) for x, y in zip(column, ys)):
            out.add("within length")
    if len(goal.out) > 3 and len(set(goal.out)) <= 0.34 * len(goal.out):
        out.add("few outcomes")
    return out


def shape(kind):
    if isinstance(kind, tuple):
        return kind[0] + "(" + ",".join(shape(k) for k in kind[1:]) + ")"
    return str(kind)
