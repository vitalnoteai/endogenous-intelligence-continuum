"""Goal-directed discovery: many tactics compete for effort on a growing tree of goals.

No order of tactics is written down. Each has a probability of helping, learned from experience and
mixed with a fixed share of plain chance, and receives effort in proportion. Any tactic may answer a
goal, or restate it as smaller goals that every tactic can work on in turn.
"""
from collections import Counter
from time import monotonic

from .constrain import core, lawful
from .language import FAULTS, OPS, _wording, attempt, bits, free
from .search import Bank, Shelf, Solution, _bulk, agree, past, trimmed

TACTICS = {}
BESIDE = 6                  # bits for mentioning a neighbour of the thing in focus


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
        self.solutions, self.spent, self.rounds, self.idle, self.closed = [], {}, {}, {}, set()
        self.guesses, self.last, self.partial, self.time, self.memory, self.done, self.refused = [], {}, 0.0, 0.0, {}, False, frozenset()

    def best(self):
        return min(self.solutions, key=lambda s: s.bits) if self.solutions else None


def shares(solver, items, deadline, first=0.012, goal=lambda item: item[-1]):
    """Visit restated goals again and again with growing slices, likelier ones first, until none is open."""
    items, piece = list(items), first
    while items and not past(deadline):
        for rank, item in enumerate(items):
            left = deadline - monotonic()
            if left <= 0.002:
                return
            yield item, min(left, piece / (1 + 0.25 * rank))
        items = [t for t in items if goal(t) is None or not solver.node(goal(t)).done]
        piece *= 2.5


def fresh(goal, *stems):
    """Names not yet used in this goal."""
    level = 0
    while any(f"{s}{level or ''}" in goal.names for s in stems):
        level += 1
    return tuple(f"{s}{level or ''}" for s in stems)


def resume(node, name, start, deadline):
    """Carry on with work that a time limit interrupted, so nothing is left out or done twice.

    `start` makes a generator that gives solutions, or None wherever it may pause.
    """
    work = node.memory.get(name)
    if work is None:
        work = node.memory[name] = start()
    for made in work:
        if made is not None:
            yield made
        if past(deadline):
            return
    node.closed.add(name)


def _next(inner, whole, held, places, at):
    for op, step in (("sub", -1), ("add", 1)):
        spot = (op, at, ("const", 1))
        if not all(0 <= a + step < len(v) for v, a in zip(held, places)):
            spot = ("rem", spot, ("count", ("var", whole)))
        yield inner, tuple(v[(a + step) % len(v)] for v, a in zip(held, places)), ("at", ("var", whole), spot)


def surroundings(goal, rows):
    """What lies beside the thing in focus: (kind, values, expression).

    Where a goal is about one item of a list or one cell of a table, its neighbours are a natural thing to
    mention. Spelled out they are as long as any three unrelated quantities, and would be thought of far too late.
    Where one of them lies beyond the end for some, the list may be one that starts again.
    """
    names, column = goal.names, {n: [goal.columns[n][r] for r in rows] for n in goal.names}
    places = [n for n in names if goal.kinds[n] == "int"]
    for whole in (n for n in names if isinstance(goal.kinds[n], tuple) and goal.kinds[n][0] == "list"):
        inner, held = goal.kinds[whole][1], column[whole]
        for x in names:
            if goal.kinds[x] == inner and all(a in v for v, a in zip(held, column[x])):
                at = ("where", ("var", whole), ("var", x))
                yield from _next(inner, whole, held, [v.index(a) for v, a in zip(held, column[x])], at)
        for i in places:
            if not all(0 <= a < len(v) for v, a in zip(held, column[i])):
                continue
            picked = [v[a] for v, a in zip(held, column[i])]
            if any(goal.kinds[x] == inner and column[x] == picked for x in names):
                yield from _next(inner, whole, held, column[i], ("var", i))
            if isinstance(inner, tuple) and inner[0] == "list":
                for j in places:
                    if j != i and all(0 <= b < len(row) for row, b in zip(picked, column[j])):
                        cells = [row[b] for row, b in zip(picked, column[j])]
                        if any(goal.kinds[x] == inner[1] and column[x] == cells for x in names):
                            for op in ("around", "around_edge", "beside4"):
                                yield inner, tuple(OPS[op].run(v, a, b) for v, a, b in zip(held, column[i], column[j])), (op, ("var", whole), ("var", i), ("var", j))


JOINT = 5.0             # bits: putting a part to use in a larger rule costs at least this much


class Solver:
    """One bounded investigation. What it finds out about the goals it met stays in their nodes."""

    def __init__(self, policy=None, library=None, signatures=None, words=(), only=None, precedents=(), own=()):
        self.policy, self.library, self.signatures = policy, library or {}, signatures or {}
        self.words, self.only = tuple(words), only
        self.nodes, self.shelf, self.faults = {}, Shelf(), []
        self.precedents, self.proved = tuple(precedents), []       # rules from earlier kinds of request, and those found in this one
        self.own = tuple(own)                                      # (kind of result, rule) that came close for this very kind of request
        self.depth, self.roof = 0, float("inf")                    # roof: the length of the shortest rule for the whole so far

    def close(self):
        """Let go of everything at once. Paused work and what it works on hold on to each other, and would linger."""
        for node in self.nodes.values():
            node.memory.clear()
            node.bank = None
        self.nodes.clear()
        self.shelf.clear()

    # -------------------------------------------------- shared services for tactics

    def node(self, goal):
        node = self.nodes.get(goal.digest)
        if node is None:
            node = self.nodes[goal.digest] = Node(goal)
        return node

    def refuse(self, goal, rules):
        """Rules for this goal that failed when they were tested. Found again, they would only keep others from being found."""
        node = self.node(goal)
        node.refused = frozenset(rules)
        node.solutions = [s for s in node.solutions if s.expr not in node.refused]

    def prices(self, goal):
        return self.policy.prices(looks(goal), self.words) if self.policy else {}

    def bank(self, node, deadline, top=13):
        """The goal's bank, grown at least to a modest depth."""
        if node.bank is None:
            node.bank = self.explore(node.goal, node.goal)
            for kind, values, expr in surroundings(node.goal, node.bank.rows):
                node.bank.add(kind, BESIDE, values, expr)
        if node.bank.level < top:
            node.bank.grow(deadline, top)
        return node.bank

    def explore(self, goal, judged, cap=250000):
        """What can be made from a goal's quantities, priced by how `judged` looks. Work already done on the same quantities is reused."""
        return Bank(goal, self.prices(judged), self.library, cap, self.signatures, self.shelf)

    # -------------------------------------------------- the search

    def solve(self, goal, seconds, want=1):
        """Work on a goal for at most this long. Repeated calls continue where the last one ended.

        A part of the problem is only solved by what is shorter than any rule for the whole. The rule for the whole explains every
        part as well, and as long as it passed for an answer to them, nothing shorter was ever put together from parts.
        """
        node, whole = self.node(goal), self.depth == 0
        if whole:
            self.roof = min((s.bits for s in node.solutions), default=float("inf"))
        found_so_far = lambda: node.solutions if whole else [s for s in node.solutions if s.bits < self.roof - JOINT]
        if len(found_so_far()) >= want or self.depth > 5:
            return found_so_far()
        start = monotonic()
        end = start + seconds
        node.memory["until"] = end + 4
        self.depth += 1
        try:
            while not past(end) and len(found_so_far()) < want:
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
                        if len(found_so_far()) >= want or past(limit):
                            break
                except FAULTS as error:            # a broken tactic is withdrawn here and reported, never hidden
                    node.closed.add(name)
                    self.faults.append((name, f"{type(error).__name__}: {error}"[:300]))
                used = monotonic() - before
                node.spent[name] = node.spent.get(name, 0.0) + max(used, 0.002)
                if not found and self.depth > 1 and "always" not in node.memory and len(set(goal.out)) == 1:
                    node.memory["always"] = True                        # nothing short gives it, and as part of a larger rule it may simply be the same every time
                    fixed = ("const", goal.out[0])
                    self.accept(node, Solution(fixed, bits(fixed), ()), "always")
                if found or not past(limit) or limit < end:             # a turn cut short by the end of the slice was no turn, and shows nothing
                    node.rounds[name] = node.rounds.get(name, 0) + 1
                    node.last[name] = used
                if found or limit - before >= 0.01:
                    node.idle[name] = 0 if found or past(limit) else node.idle.get(name, 0) + 1
                    if node.idle[name] >= (4 if used < 0.001 else 30 if used < 0.03 else 99):
                        node.closed.add(name)      # it had time and stopped by itself again and again, so there is nothing left to try
        finally:
            self.depth -= 1
            node.time += monotonic() - start
        return found_so_far()

    def choose(self, node):
        """The tactic furthest behind its fair share of effort."""
        goal, open_ = node.goal, []
        if "shares" not in node.memory:
            names = [n for n, t in TACTICS.items() if (self.only is None or n in self.only) and t.applies(goal)]
            node.memory["shares"] = self.policy.tactics(looks(goal), names) if self.policy else {n: 1 / len(names) for n in names}
        if not node.spent and "compose" in node.memory["shares"]:
            return "compose", 0.03                 # one quick look for something short, whatever judgement says
        if "adapt" not in node.spent and "adapt" in node.memory["shares"] and (self.proved or self.precedents or self.own):
            return "adapt", 0.05                   # and one at whether something already known nearly fits
        for name, share in node.memory["shares"].items():
            if name in node.closed:
                continue
            guess = max(0.008, 2.2 * node.last.get(name, 0.0))
            open_.append(((node.spent.get(name, 0.0) + guess) / share, name, max(0.012, 1.5 * guess)))
        if not open_:
            return None
        _, name, portion = min(open_)
        return name, portion

    def lead(self, node, share):
        """Some rule already explains this share of the cases: part of what the goal looks like from now on."""
        mark = "mostly explained" if share >= 0.7 else "half explained" if share >= 0.45 else None
        if mark and mark not in looks(node.goal):
            node.goal.looks = {x for x in looks(node.goal) if x != "half explained"} | {mark}
            node.memory.pop("shares", None)
        node.closed -= {"adapt", "repair"}

    def accept(self, node, solution, name):
        """Keep a proposal only if it reproduces every known row, and says nothing that is known to be wrong."""
        goal = node.goal
        if solution.expr in node.refused:
            return False
        if self.known(node, solution, name):
            return False
        if set(free(solution.expr)) - set(goal.names):
            return False
        if solution.expr[0] == "like_these":
            return self.sample(node, solution, name)
        if core(solution.expr):
            return self.lawful(node, solution, name)
        ok, row = goal.holds(solution.expr, self.library)
        if not ok:
            wider = goal.widened(row)
            if wider is not None and name in ("compose", "calculate", "lift", "graded", "of_those"):
                node.goal, node.bank = wider, None
                wider._digest = goal.digest
            return False
        if not goal.answers(solution.expr, self.library):
            return False
        if self.depth <= 1 and solution.bits > 24 and node.memory.get("trimming", 0.0) < 0.5 + 0.1 * node.time:
            began, short = monotonic(), trimmed(goal, solution.expr, self.library)
            node.memory["trimming"] = node.memory.get("trimming", 0.0) + monotonic() - began
            # It costs what is left of its price. A price far below what the rule takes to write says how little is known of its constants, and nothing about its parts.
            size = max(solution.bits * bits(short) / bits(solution.expr), min(solution.bits, 0.85 * bits(short)))
            solution = Solution(short, size, solution.how, solution.rate, solution.also)
            if self.known(node, solution, name):
                return False
        if solution.bits > goal.evidence() + (14 if self.depth > 1 else 0):
            node.guesses.append(solution)           # more program than evidence: a conjecture, not a finding
            return False
        if self.depth > 1 and solution.bits >= self.roof - JOINT:
            return False
        solution.how = (name, *solution.how)
        node.solutions.append(solution)
        if self.depth <= 1:
            self.roof = min(self.roof, solution.bits)
        self.beside(node, solution, name)
        if len(solution.expr) > 1 and solution.expr[0] not in ("var", "const"):
            self.proved.append((goal.kind, solution.expr))
        return True

    def known(self, node, solution, name):
        """Is this rule there already? Then the cheaper of the two ways to it sets its price."""
        same = next((s for s in node.solutions if s.expr == solution.expr), None)
        if same and solution.bits < same.bits:
            same.bits = solution.bits
            self.beside(node, solution, name)
        return same is not None

    def beside(self, node, solution, name):
        """The same rule with other constants, for as long as the examples leave a range for them."""
        for other in solution.also if self.depth <= 1 else ():
            self.accept(node, other, name)

    def lawful(self, node, solution, name, size=16):
        """Several finished tables may follow the learned laws. The method stands if the known ones all do."""
        goal = node.goal
        for r in range(min(size, goal.known)):
            env = goal.env(r)
            if not attempt(solution.expr, env, self.library)[0] or not lawful(solution.expr, env, goal.out[r], self.library):
                return False
        if not goal.answers(solution.expr, self.library):
            return False
        solution.how = (name,)
        node.solutions.append(solution)
        return True

    def sample(self, node, solution, name, size=8):
        """Methods that learn anew for each case are judged by how often they are right. What one turn leaves open, the next takes up."""
        goal, held = node.goal, node.memory.setdefault("sampled", {}).setdefault(solution.expr, [])
        rows, before = [int(i * goal.known / min(size, goal.known)) for i in range(min(size, goal.known))], len(held)
        for r in rows[before:]:
            if past(node.memory.get("until", 1e18)) or len(held) >= 4 and not any(held):
                break
            ok, value = attempt(solution.expr, goal.env(r), self.library)
            right = bool(ok and agree(value, goal.out[r]))
            if right or not past(1e18):                 # whoever is called off in the middle has not failed
                held.append(right)
        if len(held) == before:
            return False
        solution.how, solution.rate = (name,), sum(held) / len(held)
        if solution.rate >= 0.5 and len(held) >= 4:
            node.solutions.append(solution)
            return True
        node.guesses[:] = [g for g in node.guesses if g.expr != solution.expr] + [solution] * any(held)
        return False


def looks(goal):
    """The goal's features, worked out once."""
    held = goal.__dict__.get("looks")
    if held is None:
        held = goal.looks = features(goal)
    return held


def features(goal, rows=12):
    """What a goal looks like, for learning which tactics and operations help: kinds of quantity, and how the result relates to each."""
    want = shape(goal.kind)
    out = {f"want:{want}", f"depth:{min(goal.depth, 3)}"}
    for have in {shape(goal.kinds[n]) for n in goal.names}:
        out |= {f"have:{have}", f"{want} from {have}"}
    if goal.depth == 0 and instructed(goal):
        out.add("instructions")
    ys = goal.out[:rows]
    if not ys:
        return out
    out |= of_result(goal, ys)
    for n in goal.names:
        out |= relation(goal.kinds[n], goal.columns[n][:len(ys)], goal.kind, ys)
        out |= situations(goal, n)
    return out


def is_grid(kind):
    return isinstance(kind, tuple) and kind[0] == "list" and isinstance(kind[1], tuple) and kind[1][0] == "list"


def is_items(kind):
    return kind == "str" or isinstance(kind, tuple) and kind[0] == "list"


def of_result(goal, ys):
    """What the results look like on their own."""
    out, kind = set(), goal.kind
    if kind in ("int", "dec"):
        out.add("small" if all(0 <= y <= 9 for y in ys) else "large" if all(abs(y) > 100 for y in ys) else "middling")
        if any(y < 0 for y in ys):
            out.add("goes below zero")
    elif kind == "bool":
        share = goal.out.count(True) / len(goal.out)
        out.add("rarely true" if share < 0.2 else "mostly true" if share > 0.8 else "true and false")
    elif is_items(kind):
        if len({len(y) for y in ys}) == 1:
            out.add("fixed length")
        if any(not len(y) for y in ys):
            out.add("can be empty")
        if kind == "str":
            if all(y.lstrip("-").isdigit() for y in ys):
                out.add("digits")
        elif kind[1] in ("int", "dec", "str"):
            if all(list(y) == sorted(y) for y in ys):
                out.add("rising")
            if all(len(set(y)) == len(y) for y in ys):
                out.add("all different")
            if kind[1] == "int" and all(y == tuple(range(y[0], y[0] + len(y))) for y in ys if y):
                out.add("counting")
        elif is_grid(kind) and all(len({len(r) for r in y}) <= 1 for y in ys):
            out.add("even rows")
    if len(goal.out) > 3 and len(set(goal.out)) <= 0.34 * len(goal.out):
        out.add("few outcomes")
    return out


def relation(kind, column, want, ys):
    """How the results relate to one quantity."""
    out, pairs = set(), list(zip(column, ys))
    if kind == want and all(x == y for x, y in pairs):
        out.add("unchanged")
    elif kind == want and sum(x == y for x, y in pairs) >= 0.3 * len(pairs):
        out.add("sometimes unchanged")
    if kind in ("int", "dec") and want in ("int", "dec"):
        out.add("at least it" if all(y >= x for x, y in pairs) else "at most it" if all(y <= x for x, y in pairs) else "either side of it")
        if kind == want == "int" and all(x and y for x, y in pairs):
            if all(y % x == 0 for x, y in pairs):
                out.add("multiple of it")
            if all(x % y == 0 for x, y in pairs):
                out.add("divides it")
    if not is_items(kind):
        return out
    if kind == want:
        if all(len(x) == len(y) for x, y in pairs):
            out.add("same length")
            if all(sorted(map(repr, x)) == sorted(map(repr, y)) for x, y in pairs):
                out.add("rearranged")
            if sum(a == b for x, y in pairs for a, b in zip(x, y)) >= 0.5 * sum(len(x) for x, _ in pairs):
                out.add("most items stay")
        elif all(len(y) <= len(x) for x, y in pairs):
            out.add("shorter")
        elif all(len(y) >= len(x) for x, y in pairs):
            out.add("longer")
        if all(set(y) <= set(x) for x, y in pairs):
            out.add("drawn from input")
        if all(len(y) and len(x) and x[0] == y[0] for x, y in pairs):
            out.add("same start")
        if all(len(y) and len(x) and x[-1] == y[-1] for x, y in pairs):
            out.add("same end")
        if kind == "str" and all(y in x for x, y in pairs):
            out.add("a stretch of it")
        if kind == "str" and all(x in y for x, y in pairs):
            out.add("holds it")
    if is_grid(kind) and is_grid(want):
        size = lambda g: (len(g), len(g[0]) if g else 0)
        sizes = [(size(x), size(y)) for x, y in pairs]
        out.add("same shape" if all(a == b for a, b in sizes) else "turned shape" if all(a == b[::-1] for a, b in sizes)
                else "smaller grid" if all(b[0] <= a[0] and b[1] <= a[1] for a, b in sizes) else "other shape")
        flat = lambda g: [v for r in g for v in r]
        if kind == want and all(set(flat(y)) <= set(flat(x)) for x, y in pairs):
            out.add("same cells")
    if kind != "str" and kind[1] == want and all(y in x for x, y in pairs):
        out.add("one of the items")
    if kind != "str" and isinstance(kind[1], tuple) and kind[1][0] in ("list", "tup") and all(any(y in v for v in x) for x, y in pairs):
        out.add("inside an item")
    if want == "int":
        if all(0 <= y <= len(x) for x, y in pairs):
            out.add("within length")
        if kind[1:] in (("int",), ("dec",)) and all(x and min(x) <= y <= max(x) for x, y in pairs):
            out.add("within range")
    if is_items(want) and all(len(x) == len(y) for x, y in pairs):
        out.add("one each")
    if sum(_bulk(x) for x in column) > 80 * len(column):
        out.add("big input")
    return out


def situations(goal, name):
    """Does a quantity name a few recurring situations, and does it settle the result by itself?"""
    kind, column = goal.kinds[name], goal.columns[name][:goal.known]
    if kind not in ("str", "int", "bool") or goal.known < 6:
        return set()
    told, clash = {}, False
    for x, y in zip(column, goal.out):
        clash = clash or told.setdefault(x, y) != y
    if len(told) == 1 or len(told) > 0.5 * len(column):
        return set()
    out = {f"few {kind}"} if len(told) <= 5 else {f"some {kind}"}
    return out if clash else out | {"settled by one quantity"}


def instructed(goal, rows=8):
    """Does some quantity look like a list of instructions: lines in words, with wordings that come back in other cases?"""
    for n in goal.names:
        kind, column = goal.kinds[n], goal.columns[n][:rows]
        lines = [v.split("\n") for v in column] if kind == "str" else column if kind == ("list", "str") else ()
        if sum(map(len, lines)) < 1.5 * max(1, len(lines)):
            continue
        seen = Counter(w for items in lines for w in {_wording(x) for x in items if any(map(str.isalpha, x))})
        if seen and sum(c for c in seen.values() if c > 1) >= 0.6 * sum(seen.values()) and len(seen) > 1:
            return True
    return False


def shape(kind):
    if isinstance(kind, tuple):
        return kind[0] + "(" + ",".join(shape(k) for k in kind[1:]) + ")"
    return str(kind)
