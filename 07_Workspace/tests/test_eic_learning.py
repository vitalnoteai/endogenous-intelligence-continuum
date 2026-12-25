"""What the learning mechanisms find out, checked on cases they were not shown.

Every problem here is invented by the test. The rule is hidden from the solver, and a found rule only
counts if it is right on new cases and if the second interpreter gives the same results.
"""
import gc
import gzip
import json
import math
import os
import pickle
import random
import time
import tracemalloc
import unittest
import weakref
from contextlib import closing
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bridge.eic import constrain, learning, practice, precedent, search, second, tactics, trust, understand as U, workers
from bridge.eic.language import OPS, attempt, free
from bridge.eic.policy import Policy
from bridge.eic.search import Goal
from bridge.eic.solve import TACTICS, Solver, Tactic
from bridge.eic.state import State
from bridge.eic.values import near


def tidy(value, places=2):
    return D(str(round(value, places)))


class Mechanisms(unittest.TestCase):
    def solve(self, columns, kinds, out, kind, only=None, seconds=8, shown=0.75):
        """Show most cases, then require every unseen case to be right under both interpreters."""
        k = int(len(out) * shown)
        goal = Goal(tuple(columns), kinds, columns, out[:k], kind)
        solver = Solver(only=only)
        found = solver.solve(goal, seconds)
        self.assertEqual(solver.faults, [])
        self.assertTrue(found, "nothing found")
        best = min(found, key=lambda s: s.bits).expr
        for r in range(k, len(out)):
            ok, value = attempt(best, goal.env(r))
            self.assertTrue(ok, value)
            self.assertTrue(near(value, out[r]), (goal.env(r), value, out[r]))
            self.assertTrue(near(second.run(best, goal.env(r)), value))
        return best

    def test_a_measured_dose_with_a_ceiling(self):
        rng = random.Random(1)
        weight = [D(rng.randrange(80, 900)) / 10 for _ in range(28)]
        self.solve({"w": weight}, {"w": "dec"}, [min(D(4), tidy(float(x) * 0.075, 3)) for x in weight], "dec", {"measured_formula"})

    def test_the_item_of_which_something_is_known(self):
        """Who dislikes tea, which size is the first to hold 40 ml, who has the fastest pulse, on whose list is Ada: each took twenty seconds or more by guessing conditions."""
        rng, words = random.Random(8), ("tea", "ice", "rain", "jazz", "snow", "maths")
        names = ("Ada", "Ben", "Cleo", "Dan", "Eve", "Finn", "Gus", "Hana")
        texts, asked, sizes, needed, pulses, lists, sought = [], [], [], [], [], [], []
        for _ in range(28):
            said = [(n, *rng.choice((("likes",), ("cannot", "stand"), ("dreams", "of"))), w) for n, w in zip(rng.sample(names, 6), rng.sample(words, 6))]
            texts.append(tuple(said))
            asked.append(rng.choice(said)[1:])
            volumes = sorted(rng.sample(range(5, 100), 5))
            sizes.append(tuple(zip(rng.sample(names, 5), volumes)))
            needed.append(rng.randrange(1, volumes[-1]))
            pulses.append(tuple(zip(rng.sample(names, 5), rng.sample(range(50, 140), 5))))
            shared = rng.sample(names, 8)
            lists.append(tuple(tuple(shared[i:i + 2]) for i in range(0, 8, 2)))
            sought.append(rng.choice(shared))
        S, pairs = "str", ("list", ("tup", "str", "int"))
        only = {"look_up"}
        self.solve({"t": texts, "q": asked}, {"t": ("list", ("list", S)), "q": ("list", S)}, [next(s[0] for s in t if s[1:] == q) for t, q in zip(texts, asked)], S, only, 2)
        self.solve({"s": sizes, "n": needed}, {"s": pairs, "n": "int"}, [next(name for name, v in s if v > n) for s, n in zip(sizes, needed)], S, only, 2)
        self.solve({"p": pulses}, {"p": pairs}, [max(p, key=lambda t: t[1])[0] for p in pulses], S, only, 2)
        self.solve({"l": lists, "w": sought}, {"l": ("list", ("list", S)), "w": S}, [next(x[-1] for x in xs if w in x) for xs, w in zip(lists, sought)], S, only, 2)

    def test_which_how_many_and_how_much_of_them(self):
        """The result does not say which items counted, so no search could learn it item by item. The limit is in the request or in none."""
        rng, names = random.Random(5), ("Ada", "Ben", "Cleo", "Dan", "Eve", "Finn", "Gus", "Hana")
        sizes = [rng.randrange(4, 8) for _ in range(28)]
        warm = [tuple(D(rng.randrange(360, 405)) / 10 for _ in range(k)) for k in sizes]
        pulse = [tuple(rng.randrange(40, 140) for _ in range(k)) for k in sizes]
        people = [tuple(rng.sample(names, k)) for k in sizes]
        amounts = [tuple(rng.randrange(5, 60) * 10 for _ in range(k)) for k in sizes]
        drinks = [tuple(rng.choice(("tea", "water", "juice")) for _ in range(k)) for k in sizes]
        limit, meant = [rng.randrange(60, 110) for _ in sizes], [rng.choice(d) for d in drinks]
        here = [tuple(rng.sample(p, rng.randrange(1, 4))) for p in people]
        whole, words, only = ("list", "int"), ("list", "str"), {"of_those"}
        fever = self.solve({"t": warm}, {"t": ("list", "dec")}, [sum(x >= 38 for x in t) for t in warm], "int", only, 2)
        self.assertEqual(attempt(fever, {"t": (D("37.4"), D("38.6"), D("39.9"), D("36.2"))}), (True, 2))
        self.solve({"p": pulse}, {"p": whole}, [sum(x < 60 or x > 100 for x in p) for p in pulse], "int", only, 2)                  # out of the ordinary
        rough = [tuple(x // 10 * 10 for x in p) for p in pulse]
        self.solve({"p": rough}, {"p": whole}, [sum(abs(b - a) > 25 for a, b in zip(p, p[1:])) for p in rough], "int", only, 2)      # it jumped
        self.solve({"p": pulse, "n": limit}, {"p": whole, "n": "int"}, [sum(x > n for x in p) for p, n in zip(pulse, limit)], "int", only, 2)
        self.solve({"a": amounts, "d": drinks, "w": meant}, {"a": whole, "d": words, "w": "str"},
                   [sum(x for x, y in zip(a, d) if y == w) for a, d, w in zip(amounts, drinks, meant)], "int", only, 2)
        self.solve({"n": people, "p": pulse, "m": limit}, {"n": words, "p": whole, "m": "int"},
                   [tuple(n for n, x in zip(ns, p) if x > m) for ns, p, m in zip(people, pulse, limit)], words, only, 2)
        self.solve({"n": people, "p": pulse}, {"n": words, "p": whole}, [tuple(n for n, x in zip(ns, p) if x >= 100) for ns, p in zip(people, pulse)], words, only, 2)
        self.solve({"n": people, "h": here}, {"n": words, "h": words}, [tuple(n for n in ns if n not in h) for ns, h in zip(people, here)], words, only, 2)

    def test_a_number_that_no_request_mentions_follows_from_the_examples(self):
        """A flat charge, a ceiling, the hours of a day: found as what is missing between something known and the result. None of them has to be tried."""
        rng = random.Random(3)
        a, b = ([rng.randrange(1, 40) for _ in range(20)] for _ in range(2))
        columns, kinds, only = {"a": a, "b": b}, {"a": "int", "b": "int"}, {"calculate"}
        for rule in (lambda x, y: x * y + 137, lambda x, y: min(x * y, 385), lambda x, y: (5 * x + y) % 23, lambda x, y: (x + y) // 7, lambda x, y: 911 - x * y, lambda x, y: 173 * (x + y)):
            found = self.solve(columns, kinds, [rule(x, y) for x, y in zip(a, b)], "int", only, 3)
            self.assertEqual([attempt(found, {"a": x, "b": y})[1] for x, y in ((3, 31), (38, 39))], [rule(3, 31), rule(38, 39)])
        self.solve(columns, kinds, [x * y - x > 377 for x, y in zip(a, b)], "bool", only, 3)

    def test_a_time_of_day_is_taken_apart(self):
        """When does it end that starts at 21:40 and takes 200 minutes? The minutes come first, and the hour makes use of what they needed."""
        rng = random.Random(6)
        start, minute, takes = [rng.randrange(24) for _ in range(28)], [rng.randrange(60) for _ in range(28)], [15 * rng.randrange(1, 20) for _ in range(28)]
        out = [((h * 60 + m + t) // 60 % 24, (m + t) % 60) for h, m, t in zip(start, minute, takes)]
        found = self.solve({"h": start, "m": minute, "t": takes}, dict.fromkeys("hmt", "int"), out, ("list", "int"), {"part_by_part", "calculate"}, 12)
        self.assertEqual(attempt(found, {"h": 21, "m": 40, "t": 200}), (True, (1, 0)))

    def test_what_lies_beside_the_thing_in_focus_is_soon_thought_of(self):
        """A cell is infected if it was, or if a neighbour was. Three quantities have to come together to say "its neighbours"."""
        rng = random.Random(9)
        tables = [tuple(tuple(int(rng.random() < 0.15) for _ in range(6)) for _ in range(5)) for _ in range(40)]
        rows, places = [rng.randrange(5) for _ in tables], [rng.randrange(6) for _ in tables]
        cells = [t[i][j] for t, i, j in zip(tables, rows, places)]
        beside = [sum(t[r][c] for r in range(max(0, i - 1), min(5, i + 2)) for c in range(max(0, j - 1), min(6, j + 2))) for t, i, j in zip(tables, rows, places)]
        self.solve({"g": tables, "i": rows, "j": places, "x": cells}, {"g": ("list", ("list", "int")), "i": "int", "j": "int", "x": "int"},
                   [int(n > 0) for n in beside], "int", None, 6)

    def test_who_comes_next_in_a_row_that_starts_again(self):
        rng, names = random.Random(12), ("Ada", "Ben", "Cleo", "Dan", "Eve", "Finn", "Gus", "Hana")
        rota = [tuple(rng.sample(names, rng.randrange(3, 8))) for _ in range(28)]
        now = [rng.choice(r) for r in rota]
        after = [r[(r.index(x) + 1) % len(r)] for r, x in zip(rota, now)]
        found = self.solve({"r": rota, "x": now}, {"r": ("list", "str"), "x": "str"}, after, "str", {"compose"}, 2)
        self.assertEqual(attempt(found, {"r": ("Ada", "Ben", "Cleo"), "x": "Cleo"}), (True, "Ada"))

    def test_what_goes_round_and_starts_again(self):
        """The hour on a clock face, and how long a night shift is. In most cases it is a plain difference, and in the others the day has started again."""
        rng = random.Random(13)
        hours = [*range(24), 0, 12, 11, 23]
        rng.shuffle(hours)
        face = self.solve({"h": hours}, {"h": "int"}, [(h + 11) % 12 + 1 for h in hours], "int", {"calculate"}, 2)
        self.assertEqual([attempt(face, {"h": h})[1] for h in (0, 1, 12, 13)], [12, 1, 12, 1])
        start, takes = [rng.randrange(1440) for _ in range(28)], [rng.randrange(30, 1200) for _ in range(28)]
        end = [(s + t) % 1440 for s, t in zip(start, takes)]
        columns = {"a": [s // 60 for s in start], "b": [s % 60 for s in start], "c": [e // 60 for e in end], "d": [e % 60 for e in end]}
        self.solve(columns, dict.fromkeys("abcd", "int"), takes, "int", {"straight_line"}, 3)

    def test_two_things_decide_the_order(self):
        """Seen by urgency, and among equals whoever has waited longest."""
        rng, names = random.Random(14), ("Ada", "Ben", "Cleo", "Dan", "Eve", "Finn", "Gus", "Hana")
        people = [tuple(rng.sample(names, 5)) for _ in range(28)]
        urgent, waited = [tuple(rng.randrange(1, 4) for _ in range(5)) for _ in people], [tuple(rng.sample(range(5, 120), 5)) for _ in people]
        out = [tuple(n for _, _, n in sorted(zip(u, (-w for w in ws), ns))) for ns, u, ws in zip(people, urgent, waited)]
        self.solve({"n": people, "u": urgent, "w": waited}, {"n": ("list", "str"), "u": ("list", "int"), "w": ("list", "int")}, out, ("list", "str"), {"arrange"}, 4)

    def test_added_up_for_each_of_them(self):
        """Orders of the same thing are put together. One search inside another goes through its own items, which must not take the name of the outer one's."""
        rng, things = random.Random(15), ("milk", "bread", "eggs")
        what = [tuple(rng.choice(things) for _ in range(rng.randrange(3, 7))) for _ in range(28)]
        many = [tuple(rng.randrange(1, 9) for _ in w) for w in what]
        out = [tuple((sum(m for m, y in zip(ms, w) if y == x), x) for x in dict.fromkeys(w)) for w, ms in zip(what, many)]
        self.solve({"w": what, "m": many}, {"w": ("list", "str"), "m": ("list", "int")}, out, ("list", ("tup", "int", "str")), {"each", "part_by_part", "compose", "of_those"}, 6)

    def test_a_decay_curve(self):
        hours = [D(x) / 2 for x in range(1, 25, 2)]
        self.solve({"t": hours}, {"t": "dec"}, [tidy(12 * math.exp(-0.3 * float(x))) for x in hours], "dec", {"scalar_law"})

    def test_a_switch_that_remembers(self):
        rng, rows, out = random.Random(2), [], []
        for _ in range(24):
            rows.append("".join(rng.choice("trx") for _ in range(rng.randrange(3, 12))))
            on, line = False, ""
            for c in rows[-1]:
                on = not on if c == "t" else on and c != "r"
                line += "1" if on else "0"
            out.append(line)
        self.solve({"s": rows}, {"s": "str"}, out, "str", {"state_machine"})

    def test_what_a_blocked_network_still_reaches(self):
        rng, links, starts, out = random.Random(3), [], [], []
        for _ in range(30):
            edges = tuple({(rng.choice("abcdefg"), rng.choice("abcdefg")) for _ in range(7)})
            seen, todo = {rng.choice("abcdefg")}, []
            start = next(iter(seen))
            todo.append(start)
            while todo:
                x = todo.pop()
                for a, b in edges:
                    if a == x and b not in seen:
                        seen.add(b)
                        todo.append(b)
            links.append(edges)
            starts.append(start)
            out.append(tuple(sorted(seen)))
        self.solve({"e": links, "s": starts}, {"e": ("list", ("tup", "str", "str")), "s": "str"}, out, ("list", "str"), {"relations"})

    def test_instructions_learned_from_before_and_after(self):
        rng = random.Random(4)
        meaning = {"twist": lambda s, k: tuple(reversed(s)), "raise by": lambda s, k: tuple(x + k for x in s), "drop the first": lambda s, k: s[1:], "rank": lambda s, k: tuple(sorted(s))}
        starts, plans, out = [], [], []
        for _ in range(48):
            state = tuple(rng.randint(0, 20) for _ in range(rng.randint(5, 8)))
            starts.append(state)
            lines = []
            for name in rng.choices(list(meaning), k=rng.randint(1, 4)):
                k = rng.randint(1, 9)
                state = meaning[name](state, k)
                lines.append(f"{name} {k}" if name.endswith("by") else name)
            plans.append("\n".join(lines))
            out.append(state)
        found = self.solve({"s": starts, "p": plans}, {"s": ("list", "int"), "p": "str"}, out, ("list", "int"), {"follow_steps", "compose", "each", "arrange", "lift", "calculate"}, 12)
        self.assertEqual(found[0], "carry_out")
        ok, missing = attempt(found, {"s": (3, 1, 2), "p": "twist\nfold twice"})
        self.assertFalse(ok)
        self.assertIn("fold twice", missing)


    def test_a_step_is_called_unknown_only_where_there_are_steps(self):
        """Any list can be taken for a list of steps. EIC says so only once it has understood at least one of them in several cases."""
        rng, starts, plans, out = random.Random(6), [], [], []
        for n in range(30):
            state = tuple(rng.randint(0, 20) for _ in range(6))
            lines = ["twist"] if n < 8 else ["twist", "muddle"] if n % 2 else ["muddle"]
            starts.append(state)
            plans.append(tuple(lines))
            for name in lines:
                state = tuple(reversed(state)) if name == "twist" else tuple(rng.sample(state, 6))
            out.append(state)
        words = lambda: "".join(rng.choice("abdeinorst") for _ in range(4))
        ladder = [words() for _ in range(30)]
        for columns, wanted, named in (((starts, plans), out, ["muddle"]), ((ladder, [tuple(rng.sample(ladder[:9], rng.randint(1, 3))) for _ in ladder]), [words() for _ in ladder], [])):
            kinds = {"s": "str" if isinstance(columns[0][0], str) else ("list", "int"), "p": ("list", "str")}
            with closing(Solver(only=("follow_steps", "compose", "each", "arrange", "lift"))) as solver:
                goal = Goal(("s", "p"), kinds, dict(zip("sp", map(list, columns))), wanted, kinds["s"])
                self.assertEqual(solver.solve(goal, 1.5), [])
                self.assertEqual(solver.node(goal).memory.get("unknown steps") or [], named)


class Laws(unittest.TestCase):
    """Tables to be finished: what the finished ones have in common is all there is to go by."""

    @classmethod
    def setUpClass(cls):
        def posts(n, placed=()):
            """Every way to post one guard per row and column so that no two stand on one diagonal."""
            if len(placed) == n:
                yield tuple(tuple("G" if c == k else "." for c in range(n)) for k in placed)
            for c in range(n):
                if all(c != k and abs(c - k) != len(placed) - i for i, k in enumerate(placed)):
                    yield from posts(n, (*placed, c))
        cls.posts = list(posts(8))

    def cases(self, rng, count, hide=(1, 6)):
        out = []
        for _ in range(count):
            full, gone = rng.choice(self.posts), set(rng.sample(range(8), rng.randint(*hide)))
            out.append((tuple(tuple("." if r in gone else x for x in row) for r, row in enumerate(full)), full))
        return out

    def test_a_table_is_finished_under_laws_nobody_stated(self):
        rng = random.Random(6)
        def square():
            base, a, b, names = [[(i * 2 + i // 2 + j) % 4 for j in range(4)] for i in range(4)], rng.sample([0, 1], 2), rng.sample([0, 1], 2), rng.sample("1234", 4)
            rows = [2 * x + y for x in a for y in rng.sample([0, 1], 2)]
            columns = [2 * x + y for x in b for y in rng.sample([0, 1], 2)]
            full = tuple(tuple(names[base[r][c]] for c in columns) for r in rows)
            gone = set(rng.sample(range(16), 6))
            return tuple(tuple("_" if 4 * r + c in gone else x for c, x in enumerate(row)) for r, row in enumerate(full)), full
        shown, unseen = [square() for _ in range(10)], [square() for _ in range(20)]
        learned = constrain.learn(*zip(*shown))
        self.assertEqual({law for law in learned[2]}, {(where, "differ") for where in ("row", "column", "block 2 by 2")})
        for given, full in unseen:
            made = constrain.run(learned, (given,))
            self.assertEqual(made, constrain.second(learned, (given,)))
            self.assertTrue(constrain.obeys(learned, given, made))
            if len(constrain.ways(learned, given)) == 1:
                self.assertEqual(made, full)

    def test_where_the_laws_leave_a_choice_what_else_was_common_decides(self):
        """Seven examples do not prove every rule. What always held is still the better guess, and both routes make the same one."""
        rng, right, plain, open_, asked = random.Random(3), 0, 0, 0, 0
        for _ in range(6):
            learned = constrain.learn(*zip(*self.cases(rng, 7)))
            for given, _ in self.cases(rng, 12):
                try:
                    ways = constrain.ways(learned, given)
                except ValueError:
                    continue
                made, asked, open_ = constrain.run(learned, (given,)), asked + 1, open_ + (len(ways) > 1)
                self.assertEqual(made, constrain.second(learned, (given,)))
                right, plain = right + (made in self.posts), plain + (ways[0] in self.posts)
                self.assertEqual(constrain.several(("complete", learned, ("var", "t")), {"t": given}), len(ways) > 1)
        self.assertGreater(open_, 10)
        self.assertGreater(right, plain)
        self.assertGreater(right, 0.85 * asked)

    def test_a_law_that_leaves_a_request_without_any_answer_is_dropped(self):
        rng, cases = random.Random(2), []
        while len(cases) < 14:                      # as it happens, every one of these has a guard in one corner
            given, full = self.cases(rng, 1)[0]
            if full[0][0] == "G":
                cases.append((given, full))
        given, finished = zip(*cases)
        corner = [law for law in constrain.learn(given, finished)[2] if law[0] == "main diagonal" and law[1] == "exactly"]
        self.assertTrue(corner)
        odd = next(g for g, f in self.cases(rng, 200, (1, 1)) if sum(f[i][i] == "G" for i in range(8)) == 0)
        self.assertRaises(ValueError, constrain.run, constrain.learn(given, finished), (odd,))
        learned = constrain.learn(given, finished, [odd])
        self.assertIn(constrain.run(learned, (odd,)), self.posts)

    def test_a_law_already_broken_by_what_was_given_has_no_answer(self):
        learned = constrain.learn(*zip(*self.cases(random.Random(1), 20)))
        twice = tuple(tuple("G" if (r, c) in ((0, 0), (0, 5)) else "." for c in range(8)) for r in range(8))
        self.assertRaises(ValueError, constrain.run, learned, (twice,))
        self.assertRaises(ValueError, constrain.second, learned, (twice,))


class Precedent(unittest.TestCase):
    """Rules that worked elsewhere are drafts: useful when right, harmless when wrong."""

    def goal(self, rule, size=24):
        rng = random.Random(11)
        rows = [("".join(rng.choice("abcdefgh") for _ in range(rng.randint(3, 9))), rng.randint(1, 7)) for _ in range(size)]
        return Goal(("s", "k"), {"s": "str", "k": "int"}, {"s": [a for a, _ in rows], "k": [b for _, b in rows]}, [rule(a, b) for a, b in rows], "str",
                    (("int", 0, 3), ("int", 1, 3), ("int", 2, 4)))

    def test_a_proved_rule_is_adapted_by_changing_one_part(self):
        """Known elsewhere: take the first k and reverse. Needed here: leave out the first k and reverse."""
        proved = ({"v1": "int", "v2": "str"}, "str", ("reverse", ("take", ("var", "v2"), ("var", "v1"))))
        goal = self.goal(lambda s, k: s[k:][::-1])
        found = Solver(only={"adapt"}, precedents=[proved]).solve(goal, 5)
        self.assertTrue(found)
        for r in range(goal.known):
            self.assertEqual(attempt(found[0].expr, goal.env(r)), (True, goal.out[r]))

    def test_a_misleading_precedent_is_never_accepted(self):
        proved = ({"v1": "int", "v2": "str"}, "str", ("reverse", ("take", ("var", "v2"), ("var", "v1"))))
        rng = random.Random(12)
        goal = self.goal(lambda s, k: "".join(rng.choice("xyz") for _ in range(8)))
        self.assertEqual(Solver(only={"adapt", "repair"}, precedents=[proved]).solve(goal, 1.5), [])

    def test_the_faulty_part_is_found_and_what_decides_it_is_learned(self):
        """Repeat s k times, except that form 1 leaves k blank and means 12, and form 2 means 3."""
        rng, rows, out = random.Random(13), {"s": [], "k": [], "f": []}, []
        for _ in range(40):
            s, k, f = "".join(rng.choice("pqrs") for _ in range(rng.randint(2, 5))), rng.randint(1, 9), rng.choice((0, 0, 0, 1, 2))
            for name, value in zip("skf", (s, 0 if f else k, f)):
                rows[name].append(value)
            out.append((s * 12)[:{0: k, 1: 12, 2: 3}[f]])
        goal = Goal(("s", "k", "f"), {"s": "str", "k": "int", "f": "int"}, rows, out, "str", (("int", 0, 3), ("int", 1, 3), ("int", 2, 4)))
        nearly = ("take", ("repeat", ("var", "s"), ("const", 12)), ("var", "k"))
        solver = Solver(only={"repair", "by_cases", "compose"})
        solver.node(goal).memory["nearly"] = [(0.6, nearly)]
        found = solver.solve(goal, 8)
        self.assertTrue(found, solver.faults)
        self.assertTrue(goal.holds(min(found, key=lambda s: s.bits).expr)[0])

    def test_a_rule_that_came_close_is_put_right_where_it_fails(self):
        """The old rule holds for thirty cases. Six later ones speak against it, too late to be among the few that drafts are tried on."""
        rng = random.Random(14)
        rows = [("".join(rng.choice("abcdefgh") for _ in range(rng.randint(4, 9))), rng.randint(1, 3) if i < 30 else rng.randint(5, 8)) for i in range(36)]
        rule = lambda s, k: s[::-1][:3] + "-" + str(k * (9 if k > 4 else 7))
        goal = Goal(("s", "k"), {"s": "str", "k": "int"}, {"s": [a for a, _ in rows], "k": [b for _, b in rows]}, [rule(a, b) for a, b in rows], "str",
                    (("int", 0, 3), ("int", 1, 3), ("int", 2, 4)))
        amount = ("mul", ("var", "k"), ("const", 7))
        old = ("join", ("join", ("take", ("reverse", ("var", "s")), ("const", 3)), ("const", "-")), ("written", amount))
        self.assertEqual(sum(precedent.marks(goal, old, range(36), {})), 30)
        solver = Solver(own=[("str", old), ("int", amount)])
        node, desk = solver.node(goal), precedent.Desk(goal)
        precedent.gather(solver, node, desk)
        self.assertEqual([d[2] for d in desk.drafts], [old])                                # a rule for another kind of result is no use here
        self.assertEqual((len(desk.rows), sum(r >= 30 for r in desk.rows)), (12, 6))
        self.assertIn("mostly explained", goal.looks)
        found = solver.solve(goal, 20)
        self.assertTrue(found, solver.faults)
        self.assertEqual([attempt(found[0].expr, {"s": s, "k": k}) for s, k in (("hgfedc", 6), ("abcd", 2))], [(True, "cde-54"), (True, "dcb-14")])

    def test_a_rule_that_came_close_has_to_beat_the_commonest_answer(self):
        a, b = list(range(1, 17)), [20 + i for i in range(16)]
        goal = Goal(("a", "b"), {"a": "int", "b": "int"}, {"a": a, "b": b}, [9 if x % 4 else x + y for x, y in zip(a, b)], "int")
        solver, total, product = Solver(), ("add", ("var", "a"), ("var", "b")), ("mul", ("var", "a"), ("var", "b"))
        solver.node(goal).memory["nearly"] = [(4, total), (0, product)]
        self.assertEqual([(rule, how, share) for rule, _, how, share in precedent.closest(solver, goal)],
                         [(("const", 9), ("approximation",), 0.75), (total, ("approximation",), 0.25)])          # a rule that is hardly ever right is not mentioned
        solver, rare = Solver(), Goal(("a", "b"), {"a": "int", "b": "int"}, {"a": a, "b": b}, [x + y for x, y in zip(a, b)], "int")
        self.assertEqual(precedent.closest(solver, rare), [])           # there is no commonest answer

    def test_a_part_of_the_problem_is_only_solved_by_what_is_shorter_than_the_whole(self):
        """The first rule for the whole explains every part as well. While it passed for the answer to them, a shorter one was never put together."""
        rng = random.Random(2)
        rows = [(rng.randint(2, 30), rng.choice(("minutes", "hours"))) for _ in range(16)]
        whole = Goal(("n", "u"), {"n": "int", "u": "str"}, {"n": [n for n, _ in rows], "u": [u for _, u in rows]}, [n * {"minutes": 60, "hours": 3600}[u] for n, u in rows], "int")
        n, letters = ("var", "n"), ("count", ("var", "u"))
        roundabout = ("mul", n, ("sub", ("const", 12450), ("mul", letters, ("const", 1770))))              # what the length of the word happens to give
        self.assertTrue(whole.holds(roundabout)[0])
        solver = Solver()
        solver.node(whole).solutions.append(search.Solution(roundabout, 166.0, ("measured_formula",)))
        found, end = solver.node(whole).solutions, time.monotonic() + 15
        while min(s.bits for s in found) >= 80 and time.monotonic() < end:
            solver.solve(whole, 0.5, want=len(found) + 1)
        self.assertEqual(solver.faults, [])
        self.assertLess(min(s.bits for s in found), 80)
        hours = Goal(("n", "u"), {"n": "int", "u": "str"}, {"n": [2, 5, 9, 11], "u": ["hours"] * 4}, [7200, 18000, 32400, 39600], "int")
        solver.node(hours).solutions.append(search.Solution(roundabout, 166.0, ("adapt",)))
        solver.depth, solver.roof = 1, 100.0
        self.assertEqual({s.bits < 95 for s in solver.solve(hours, 3)}, {True})
        solver.roof = 6.0
        self.assertEqual(solver.solve(hours, 0.3), [])

    def test_a_found_rule_keeps_only_what_the_cases_need(self):
        goal = self.goal(lambda s, k: s[:k] if k > 3 else s[::-1])
        s, k = ("var", "s"), ("var", "k")
        needed = ("choose", ("less", ("const", 3), k), ("take", s, k), ("reverse", s))
        one = ("quot", ("add", k, ("const", 1)), ("add", k, ("const", 1)))                       # always 1
        padded = ("choose", ("both", ("less", ("const", 3), ("mul", k, one)), ("less", ("const", 0), ("count", s))),
                  ("take", ("join", s, ("take", s, ("const", 0))), k), ("reverse", ("reverse", ("reverse", s))))
        self.assertTrue(goal.holds(padded)[0])
        self.assertEqual(search.trimmed(goal, padded, seconds=20), needed)
        self.assertEqual(search.trimmed(goal, needed, seconds=20), needed)
        begun = time.monotonic()
        self.assertTrue(goal.holds(search.trimmed(goal, padded, seconds=0.0))[0])                # out of time, it is still a rule for every case
        self.assertLess(time.monotonic() - begun, 0.5)

    def test_splitting_by_situation_keeps_only_new_cases_that_belong(self):
        """A new case whose amount is blank must not erase rules for cases where it is stated."""
        rows = {"n": [8, 9, 12, 20, 30, 7, 5, 9], "d": [2, 3, 4, 5, 6, 0, 0, 0], "f": [0, 0, 0, 0, 0, 1, 1, 1]}
        goal = Goal(("n", "d", "f"), {n: "int" for n in "ndf"}, rows, [4, 3, 3, 4, 5, 7], "int")
        part = tactics._restricted(goal, tactics.usual(goal))
        self.assertEqual((part.known, part.size), (5, 5))


class Wording(unittest.TestCase):
    """People do not type evenly. One odd example must not cost a whole kind of request its structure."""

    def read(self, change):
        rng = random.Random(4)
        pairs = [(rng.randint(1, 60), rng.randint(1, 60)) for _ in range(12)]
        texts = [change(i, f"Blend {a} parts of brine with {b} parts of syrup and give the reading.") for i, (a, b) in enumerate(pairs)]
        meaning = U.Meaning.learn(texts)
        numbers = [[v for _, k, v, _ in meaning.facts(t) or () if k == "int"][:2] for t in texts]
        return sum(n == [a, b] for n, (a, b) in zip(numbers, pairs))

    def test_uneven_spacing_and_wording_leave_the_facts_readable(self):
        for name, change in (("doubled space", lambda i, t: t.replace(" with", "  with") if i % 4 == 0 else t), ("typing slip", lambda i, t: t.replace("parts of syrup", "part of syrup") if i == 3 else t),
                             ("hard space", lambda i, t: t.replace(" with", "\u00a0with") if i % 4 == 0 else t), ("no full stop", lambda i, t: t[:-1] if i % 4 == 0 else t),
                             ("politeness", lambda i, t: "Please " + t[0].lower() + t[1:] if i % 4 == 0 else t)):
            with self.subTest(name):
                self.assertEqual(self.read(change), 12)

    def test_no_text_can_hold_up_the_reader(self):
        """The controller reads every request itself, so a repetitive or enormous one must not take it more than a moment."""
        meaning = U.Meaning.learn([f"Say '{w}' to {n}, then add {i} and {i * 7} to the list of {n}." for i, (w, n) in enumerate((("ab", "Bo"), ("cde", "Al"), ("f g", "Cy"), ("h", "Di")))])
        size, wording = 60000, "".join(meaning.wording())
        hostile = [wording * (size // len(wording)) + "~", "A" * size, "7" * size, "a" + " " * size + "b", "[" * size, "a1" * (size // 2), "to the list of " * 4000 + "?", ", " * 30000]
        began = time.monotonic()
        for text in hostile:
            meaning.facts(text)
        self.assertLess(time.monotonic() - began, 2)

    def test_items_with_a_place_of_their_own_are_never_dropped(self):
        meaning = U.Meaning.learn([f"Load: {a}, {b}" for a, b in ((3, 4), (15, 6), (27, 81), (9, 10))])
        self.assertIsNotNone(meaning.facts("Load: 5, 6"))
        self.assertIsNone(meaning.facts("Load: 5, 6, 7"))
        self.assertIsNone(meaning.facts("Load: 5"))

    def test_a_structure_gives_way_to_a_new_layout_only_if_nothing_needed_is_lost(self):
        shown = [f"Blend {a} parts of brine with {b} parts of syrup and give the reading." for a, b in ((3, 14), (15, 9), (26, 5), (35, 8), (9, 7), (9, 32))]
        own = U.Meaning.learn(shown)
        first, second = [n for n, k, _ in own.shape if k == "int"]
        def widens(text, used=None):
            return U.widens(U.Meaning.learn(shown + [text]), own, shown, text, used)
        self.assertTrue(widens("Blend 4 parts of brine with 6 parts of syrup and 5 parts of brine, give the reading."))
        self.assertFalse(widens("Blend some parts of brine with 3 parts of syrup and give the reading."))       # the first amount would no longer be a number
        self.assertFalse(widens("Blend 4 parts of brine and give the reading."))
        self.assertTrue(widens("Blend 4 parts of brine and give the reading.", [first]))                        # which is no loss to a method that never uses the second
        self.assertFalse(widens("Blend 4 parts of brine and give the reading.", [second]))

    def test_a_list_has_a_fixed_length_only_if_no_text_says_otherwise(self):
        """The search for a structure looks at a few texts. What it concludes about lengths has to hold for all of them."""
        rng = random.Random(2)
        texts = ["Load: " + ", ".join(str(rng.randint(10, 99)) for _ in range(5 if i == 17 else 2)) for i in range(30)]
        meaning = U.Meaning.learn(texts)
        self.assertEqual([len(next(v for _, k, v, _ in meaning.facts(t) if k == ("list", "int"))) for t in texts], [5 if i == 17 else 2 for i in range(30)])

    def test_lists_are_read_the_way_people_write_them(self):
        """The unit after the last item and the word before the first belong to the list, although they touch the sentence around it."""
        rng = random.Random(4)
        num, some = lambda: rng.randint(1, 99), lambda f, lo=2: [f() for _ in range(rng.randint(lo, 5))]
        pair = lambda: (rng.choice(("Ana", "Ben", "Cleo", "Dan", "Eva", "Finn")), num())
        ending = lambda items, last=" and ": items[0] if len(items) == 1 else " and ".join(items) if len(items) == 2 else ", ".join(items[:-1]) + last + items[-1]
        ways = {
            "a unit after each": (lambda x: f"Doses given: {', '.join(f'{v} mg' for v in x)}. Total?", num, 2),
            "a word before each": (lambda x: f"Respiratory rates. {'; '.join(f'bed {a}: {b}' for a, b in x)}. Who is fastest?", lambda: (num(), num()), 2),
            "a word before and a unit after": (lambda x: f"So far: {', '.join(f'drug {n} {v} mg' for n, v in x)}. Total?", pair, 2),
            "two values each": (lambda x: f"Vitals: {'; '.join(f'HR {a}, RR {b}' for a, b in x)}. Mean?", lambda: (num(), num()), 2),
            "lines": (lambda x: "Patients:\n" + "\n".join(f"- {n}, {v} years" for n, v in x) + "\nWho is the oldest?", pair, 2),
            "a sentence each": (lambda x: " ".join(f"{n} weighs {v} kg." for n, v in x) + " Who is the heaviest?", pair, 2),
            "numbers inside a line": (lambda x: f"Steps: {' '.join(f'{i + 1}) {n} {v}' for i, (n, v) in enumerate(x))}. Who is last?", pair, 2),
            "one word between": (lambda x: f"Wound size {' x '.join(map(str, x))} cm. Longest side?", num, 2),
            "and before the last": (lambda x: f"Readings {ending([str(v) for v in x])}. Highest?", num, 2),
            "one or more": (lambda x: f"Beds {ending([str(v) for v in x])} are free. How many?", num, 1),
            "a comma before and": (lambda x: f"Beds {ending([str(v) for v in x], ', and ')} are free. How many?", num, 1),
        }
        for name, (write, item, fewest) in ways.items():
            with self.subTest(name):
                held = [tuple(some(item, fewest)) for _ in range(40)]
                meaning = U.Meaning.learn([write(x) for x in held[:24]])
                self.assertEqual([x for x in held if x not in [v for _, _, v, _ in meaning.facts(write(x)) or ()]], [])

    def test_numbers_are_read_whole(self):
        for text, parts in (("T:35.9C", "T : 35.9 C"), ("12.50mg", "12.50 mg"), ("1,200.50kg", "1,200.50 kg"), ("-35.9C", "-35.9 C"), ("v1.2.3", "v 1.2 . 3"), ("x-5mg", "x - 5 mg"), ("5-3", "5 - 3"), ("1,2,3", "1 , 2 , 3"), ("12:30", "12 : 30"), ("at 5.", "at 5 ."), ("0x1F", "0x1F")):
            self.assertEqual([t for t in U.R.tokens(text) if t.strip()], parts.split(), text)
        rng = random.Random(4)
        temperatures = [D(rng.randint(350, 409)) / 10 for _ in range(24)]
        meaning = U.Meaning.learn([f"T:{t}C. Fever?" for t in temperatures])
        self.assertEqual([meaning.facts(f"T:{t}C. Fever?")[0][2] for t in temperatures], temperatures)
        shares = [tuple(rng.randint(80, 100) for _ in range(rng.randint(2, 5))) for _ in range(24)]
        write = lambda x: "Sats " + ", ".join(f"{v}%" for v in x) + ". Lowest?"
        meaning = U.Meaning.learn([write(x) for x in shares])
        self.assertEqual([meaning.facts(write(x))[0][2] for x in shares], shares)

    def test_two_things_joined_by_a_word_are_a_pair_and_no_list(self):
        """In "2 into 7, 5 into 16" each number has its own place, and every method that learns from pairs depends on it."""
        rng = random.Random(4)
        held = [tuple((rng.randint(1, 40), rng.randint(1, 900)) for _ in range(rng.choice((4, 5, 6)))) for _ in range(24)]
        for word in ("into", "x", "is"):
            write = lambda x: f"This gauge turns {', '.join(f'{a} {word} {b}' for a, b in x)}. And {x[0][0]}?"
            meaning = U.Meaning.learn([write(x) for x in held])
            facts = [{(repr(kind), v) for _, kind, v, _ in meaning.facts(write(x))} for x in held]
            self.assertTrue(all((repr(("list", ("tup", "int", "int"))), x) in f and (repr(("list", "int")), tuple(b for _, b in x)) in f for x, f in zip(held, facts)), word)

    def test_what_is_no_list_is_not_taken_for_one(self):
        rng = random.Random(3)
        for write, kinds in ((lambda a, b, c: f"Scores (eyes {a}) (verbal {b}) (motor {c}). Total?", (4, 5, 6)), (lambda a, b, c: f"From {a}:{b + 10} to {a + 1}:{c + 20}. How long?", (2, 40, 30)),
                             (lambda a, b, c: f"Bed {a}. Pain is {b}. Dose {c}. Too much?", (3, 9, 50))):
            held = [tuple(rng.randint(1, top) for top in kinds) for _ in range(24)]
            meaning = U.Meaning.learn([write(*x) for x in held])
            numbers = [int(n) for n in U.R.re.findall(r"\d+", write(*held[0]))]
            self.assertEqual([v for _, k, v, _ in meaning.facts(write(*held[0])) if k == "int"], numbers)
        sort = lambda x, by: f"Sort {', '.join(map(str, x))} by {by}. Result?"                              # the 2 in "sort 5, 3, 9 by 2" stays apart as well
        held = [([rng.randint(1, 99) for _ in range(rng.randint(2, 5))], rng.randint(1, 9)) for _ in range(24)]
        facts = [v for _, _, v, _ in U.Meaning.learn([sort(*x) for x in held]).facts(sort((5, 3, 9), 2))]
        self.assertTrue({(5, 3, 9), 2, (5, 3, 9, 2)} <= set(facts))

    def test_answers_are_written_as_lists_the_way_people_write_them(self):
        rng = random.Random(2)
        for last in (" and ", ", and "):
            held = [tuple(rng.randint(1, 40) for _ in range(rng.randint(1, 5))) for _ in range(24)]
            write = lambda x: str(x[0]) if len(x) == 1 else " and ".join(map(str, x)) if len(x) == 2 else ", ".join(map(str, x[:-1])) + last + str(x[-1])
            form = next(f for f in U.R.answers([write(x) for x in held]) if f.kind == ("list", "int"))
            form = U.thaw(json.loads(json.dumps(U.freeze(form))))                                           # as it is after it was stored
            self.assertEqual([form.parse(write(x)) for x in held], held)
            self.assertEqual([U.wording(form, x) for x in ((7,), (7, 12), (7, 12, 3))], [write(x) for x in ((7,), (7, 12), (7, 12, 3))])

    def test_text_that_fits_nothing_is_set_aside(self):
        meaning = U.Meaning.learn(["Blend 3 parts.", "Blend 14 parts.", "Blend 5 parts.", "Blend 60 parts."])
        self.assertEqual([v for _, _, v, _ in meaning.facts("Blend 8 parts.")], [8])
        self.assertIsNone(meaning.facts("Is it raining?"))


WAYS = ["calculate", "compose", "lift", "undo", "by_cases"]


class Judgement(unittest.TestCase):
    def test_learned_judgement_moves_effort_without_ruling_anything_out(self):
        rng = random.Random(5)
        lessons = [(["want:int", "sign"], ["add"], "calculate", f"sum {i}") if rng.random() < 0.9 else (["want:int", "sign"], ["mul"], "undo", f"sum {i}") for i in range(40)]
        lessons += [(["want:int", "other"], ["mul"], "undo", f"product {i}") for i in range(40)]
        policy = Policy().fit(lessons, WAYS)
        self.assertLess(policy.prices(["want:int", "sign"])["add"], policy.prices(["want:int", "other"])["add"])
        shares = policy.tactics(["want:int", "sign"], ["calculate", "undo", "lift"])
        self.assertGreater(shares["calculate"], shares["undo"])
        self.assertGreater(min(shares.values()), 0)
        again = Policy.load(policy.state())
        self.assertAlmostEqual(again.prices(["want:int", "sign"])["add"], policy.prices(["want:int", "sign"])["add"], 2)

    def test_poisoned_judgement_delays_but_does_not_defeat_the_search(self):
        """Judgement trained on lies still leaves a share of effort that ignores it."""
        lies = [([f, "want:int", "depth:0", "have:int", "int from int"], ["spell"], "arrange", f"{f} {i}") for f in ("small", "large", "middling") for i in range(20)]
        lies += [(["want:str"], ["add"], "calculate", f"text {i}") for i in range(20)]
        a, b = [random.Random(6).randint(1, 40) for _ in range(20)], [random.Random(7).randint(1, 40) for _ in range(20)]
        goal = Goal(("a", "b"), {"a": "int", "b": "int"}, {"a": a, "b": b}, [x * y - x for x, y in zip(a, b)], "int", (("int", 1, 3), ("int", 2, 4)))
        judgement = Policy().fit(lies, list(TACTICS))
        self.assertGreater(judgement.tactics(["want:int", "small"], list(TACTICS))["arrange"], 5 / len(TACTICS))
        self.assertTrue(Solver(policy=judgement).solve(goal, 10))

    def test_new_lessons_revise_a_prior_instead_of_replacing_it(self):
        """A large body of earlier experience should survive a few contrary lessons and yield to many."""
        looks, other = ["want:int", "sign"], ["want:int", "other"]
        kinds = lambda looks, used, worked, n: [(looks, [used], worked, f"{looks} {i}") for i in range(n)]
        prior = Policy().fit(kinds(looks, "add", "calculate", 30) + kinds(other, "mul", "undo", 30), WAYS)
        share = lambda p: p.tactics(looks, WAYS)["calculate"]
        few, many, alone = (Policy().fit(kinds(looks, "mul", "undo", n), WAYS, q) for n, q in ((1, prior), (60, prior), (3, None)))
        self.assertGreater(share(prior), 2 / len(WAYS))
        self.assertGreater(share(few), 0.8 * share(prior))
        self.assertLess(share(many), 0.6 * share(prior))
        self.assertLess(few.prices(other)["mul"], few.prices(other)["add"])         # what the new lessons say nothing about is kept
        self.assertIn("other", few.operations.features)
        self.assertNotIn("other", alone.operations.features)

    def test_practice_teaches_what_operations_are_for_and_not_which_approach_to_take(self):
        """How often each approach is needed in problems EIC made up is an accident of how it made them."""
        policy = Policy().fit([(["want:int", "sign"], ["add"], "lift", None), (["want:str", "other"], ["join"], "lift", None)] * 200, WAYS)
        self.assertLess(policy.prices(["want:int", "sign"])["add"], policy.prices(["want:str", "other"])["add"])
        self.assertEqual(set(policy.tactics(["want:int", "sign"], WAYS).values()), {1 / len(WAYS)})

    def test_every_kind_of_request_teaches_as_much_as_any_other(self):
        """One long investigation leaves dozens of lessons, a quick one leaves one."""
        looks = ["want:int", "sign"]
        lessons = [(looks, ["add"], "undo", "a long one")] * 60 + [(looks, ["mul"], "calculate", f"quick {i}") for i in range(6)]
        policy = Policy().fit(lessons, WAYS)
        shares, usual = policy.tactics(looks, WAYS), dict(zip(policy.operations.names, policy.operations.base))
        self.assertGreater(shares["calculate"], 1.5 * shares["undo"])
        self.assertGreater(usual["mul"], 3 * usual["add"])

    def test_a_choice_of_approach_is_trusted_once_it_foresees_kinds_it_was_not_shown(self):
        looks, ways, learned = [["want:int", "sign"], ["want:str", "other"]], list(TACTICS), lambda rows: Policy().fit(rows, list(TACTICS)).report["from"] == "requests solved here"
        lawful = [(looks[i % 2], ["add"], ("calculate", "undo")[i % 2], f"kind {i}") for i in range(12)]
        self.assertEqual([learned(rows) for rows in (lawful, lawful[:1], [])], [True, False, False])
        chance = [[(rng.choice(looks), ["add"], rng.choice(ways), f"kind {i}") for i in range(12)] for rng in map(random.Random, range(12))]
        self.assertLessEqual(sum(map(learned, chance)), 2)

    def test_an_inherited_choice_of_approach_that_misleads_is_dropped(self):
        """What a project starts from is only a claim. Its own requests can refute it, and then it goes."""
        looks = [["want:int", "sign"], ["want:str", "other"]]
        lessons = lambda ways: [(looks[i % 2], ["add"], ways[i % 2], f"kind {i}") for i in range(16)]
        true, false = (Policy().fit(lessons(ways), WAYS) for ways in (("calculate", "undo"), ("lift", "compose")))
        met = lessons(("calculate", "undo"))[:6]
        self.assertEqual(Policy().fit(met, WAYS, false).report["from"], "requests solved here")
        self.assertIn("inherited", Policy().fit(met, WAYS, true).report["from"])

    def test_judgement_kept_by_an_earlier_version_is_still_read(self):
        old = {"features": ["want:int"], "ops": ["add", "mul"], "tactics": ["calculate", "undo"], "seen": 9, "base": [0.5, 0.5], "op_weights": [[2.0, -2.0], [0.0, 0.0]],
               "tactic_weights": [[1.0, -1.0], [0.0, 0.0]]}
        policy = Policy.load(old)
        self.assertLess(policy.prices(["want:int"])["add"], OPS["add"].bits)
        self.assertEqual(set(policy.tactics(["want:int"], WAYS).values()), {1 / len(WAYS)})      # it took its approaches from practice
        self.assertEqual(Policy.load(policy.state()).state(), policy.state())

    def test_a_new_project_inherits_judgement_and_no_requests(self):
        with TemporaryDirectory() as home:
            seed = Path(home) / "seed.json.gz"
            body = Policy().fit([(["want:int"], ["add"], None, None), (["want:str"], ["join"], None, None)] * 20).state()
            seed.write_bytes(gzip.compress(json.dumps({"policy": body, "trust": [-0.5, 0.4, 0.7, -0.8, -0.5], "about": {"lessons": 40}}).encode()))
            with patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_SEED": str(seed)}):
                state = State("inherits")
                self.assertTrue(state.endow())
                self.assertFalse(state.endow())                                     # once only
                self.assertEqual(state.policy()["body"]["operations"]["names"], ["add", "join"])
                self.assertEqual((state.count("request"), state.count("evidence"), state.count("capability")), (0, 0, 0))
                state.close()
            with patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_SEED": "none"}):
                state = State("starts blank")
                self.assertFalse(state.endow())
                self.assertIsNone(state.policy())
                state.close()

    def test_what_a_project_has_learned_itself_is_not_written_over_by_the_seed(self):
        """A project that was begun from nothing and has worked since keeps its own time estimates and its own trust when it is started again where a seed is at hand."""
        own = {"compose|first": [29.0, 29.0, 0.1, 1443.5]}
        with TemporaryDirectory() as home:
            seed = Path(home) / "seed.json.gz"
            seed.write_bytes(gzip.compress(json.dumps({"policy": Policy().fit([(["want:int"], ["add"], None, None)] * 20).state(), "trust": [-0.5, 0.4, 0.7, -0.8, -0.5], "hazard": {"ask|": [1.0, 1.0, 0.0, 0.1]},
                                                       "about": {"lessons": 40}}).encode()))
            with patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_SEED": "none"}):
                for name, lived in (("asked", lambda s: s.add("request", text="What is 2 + 2?", status="open", need={}, deadline=time.time() + 30)), ("worked", lambda s: s.event("understand", "r1", seconds=40.0))):
                    state = State(name)
                    state.memo("hazard", own)
                    lived(state)
                    state.close()
            with patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_SEED": str(seed)}):
                for name in ("asked", "worked"):
                    state = State(name)
                    self.assertFalse(state.endow(), name)
                    self.assertEqual((state.memo("hazard"), state.memo("trust"), state.memo("endowed"), state.policy()), (own, None, None, None), name)
                    state.close()
                new = State("new")
                self.assertTrue(new.endow())                                        # a project that holds nothing is started from the seed as before
                self.assertEqual((new.memo("hazard"), new.memo("trust")), ({"ask|": [1.0, 1.0, 0.0, 0.1]}, [-0.5, 0.4, 0.7, -0.8, -0.5]))
                new.close()

    def test_a_tactic_is_given_up_only_if_it_had_time(self):
        """The last turn of a slice is often cut to nothing. Whoever gets no time shows nothing by coming back empty-handed."""
        goal, double, turns = Goal(("a",), {"a": "int"}, {"a": list(range(1, 9))}, [2 * a for a in range(1, 9)], "int"), ("add", ("var", "a"), ("var", "a")), []

        def patient(solver, node, deadline):
            turns.append(node.rounds.get("patient", 0))
            while not search.past(deadline):
                time.sleep(0.001)
            if turns[-1] == 3:                                          # the fourth time it is given its due
                yield search.Solution(double, 10)

        def brief(solver, node, deadline):
            if deadline - time.monotonic() > 0.01:
                yield search.Solution(double, 10)

        def silent(solver, node, deadline):
            return ()

        with patch.dict(TACTICS, {f.__name__: Tactic(f.__name__, lambda g: True, f, "") for f in (patient, brief, silent)}):
            for name in ("patient", "brief"):
                solver = Solver(only={name})
                for _ in range(20):
                    self.assertEqual(solver.solve(goal, 0.004), [])
                self.assertEqual((solver.node(goal).closed, solver.node(goal).done), (set(), False), name)
                self.assertEqual([s.expr for s in solver.solve(goal, 3)], [double], name)
            self.assertEqual(turns[:21], [0] * 21)                      # and it goes no deeper for turns it never had
            solver, began = Solver(only={"silent"}), time.monotonic()
            self.assertEqual(solver.solve(goal, 5), [])
            self.assertTrue(solver.node(goal).done)                     # it had time and nothing to say
            self.assertLess(time.monotonic() - began, 1)

    def test_every_tactic_can_be_reached(self):
        self.assertGreaterEqual(len(TACTICS), 20)
        for name in ("measured_formula", "scalar_law", "state_machine", "relations", "near_misses", "follow_steps", "own_examples", "adapt", "repair"):
            self.assertIn(name, TACTICS)

    def test_self_set_problems_are_sound(self):
        """Each invented goal is answered by the program it came from, and its inner goals by the inner programs."""
        rng = random.Random(8)
        composer, made = practice.Composer(rng), 0
        composer.bold = 0.6
        while made < 60:
            found = practice.problem(rng, composer)
            if not found:
                continue
            made += 1
            for goal, expr in (found, *practice.parts(*found, {})):
                for r in range(goal.known):
                    ok, value = attempt(expr, goal.env(r))
                    self.assertTrue(ok and near(value, goal.out[r]), (expr, value, goal.out[r]))
        for form in practice.SPECIAL:
            self.assertTrue(any(form(rng, composer) for _ in range(40)), form.__name__)


class Trust(unittest.TestCase):
    def test_outcomes_change_how_much_evidence_is_worth(self):
        thin, thick = trust.facts(30, 32, 3), trust.facts(20, 200, 20)
        self.assertGreater(trust.chance(trust.START, thick), trust.chance(trust.START, thin))
        learned = trust.refit([(thin, 0)] * 30 + [(thick, 1)] * 30)
        self.assertLess(trust.chance(learned, thin), 0.5 * trust.chance(trust.START, thin))
        self.assertGreater(trust.chance(learned, thick), 0.95)

    def test_rival_methods_share_belief(self):
        best, share, everyone = trust.blend([("8", 20, 1.0), ("9", 20, 1.0)])
        self.assertAlmostEqual(share, 0.5)
        self.assertEqual(set(everyone), {"8", "9"})
        self.assertGreater(trust.blend([("8", 20, 1.0), ("9", 44, 1.0)])[1], 0.95)


class Memory(unittest.TestCase):
    """A worker keeps several unfinished investigations. Together they must fit in it."""

    def goal(self, seed, rule):
        rng = random.Random(seed)
        a, b = ([rng.randint(1, 40) for _ in range(20)] for _ in "ab")
        return Goal(("a", "b"), {"a": "int", "b": "int"}, {"a": a, "b": b}, [rule(x, y) for x, y in zip(a, b)], "int", (("int", 1, 3), ("int", 2, 4)))

    def test_unfinished_work_shares_one_allowance_and_goes_on_after_losing_its_place(self):
        with patch.multiple(search.Shelf, full=1, room=1):
            first, rule = Solver(), self.goal(1, lambda x, y: x * y - x + 2)
            first.bank(first.node(rule), 1e18, 6)
            begun = first.node(rule).bank.space
            self.assertGreater(begun.level, 0)
            others = [Solver() for _ in range(5)]
            for i, s in enumerate(others):
                s.bank(s.node(self.goal(i + 2, lambda x, y: x % y)), 1e18, 6)
            self.assertEqual(sum(len(s.shelf.held) for s in (first, *others)), 4)       # the four used last
            self.assertIsNone(first.node(rule).bank.space)
            self.assertTrue(first.solve(rule, 10))                                      # what was dropped is explored again

    def test_dropped_work_is_freed_at_once(self):
        """Half-finished steps point back at what they work on. Left to the garbage collector, they pile up until the worker dies."""
        gc.disable()
        try:
            with patch.multiple(search.Shelf, full=1, room=1):
                solver, spaces = Solver(), []
                for i in range(6):
                    goal = self.goal(i, lambda x, y: x * y - x + 2)
                    solver.bank(solver.node(goal), 0, 9)                                # no time at all: it stops halfway
                    spaces.append(weakref.ref(solver.node(goal).bank.space))
                self.assertEqual(sum(s() is not None for s in spaces), 4)
            solver.solve(self.goal(7, lambda x, y: x * y - x + 2), 0.3)
            nodes = [weakref.ref(n.bank) for n in solver.nodes.values() if n.bank]
            solver.close()
            self.assertEqual([r for r in (*spaces, *nodes) if r() is not None], [])
        finally:
            gc.enable()

    def test_running_programs_leaves_nothing_for_the_garbage_collector(self):
        """Programs run tens of thousands of times a second. A circle left behind by each cost a quarter of every search, and more the longer a worker lived."""
        inner = ("fn", ("x", "i"), ("add", ("mul", ("var", "x"), ("var", "a")), ("var", "i")))
        program = ("choose", ("less", ("const", 2), ("count", ("var", "q"))), ("total", ("map", inner, ("var", "q"))), ("worked_out", ("const", "(1+2)*3")))
        self.assertEqual(attempt(program, {"q": (1, 2, 3), "a": 2}), (True, 15))
        self.assertEqual(attempt(program, {"q": (1,), "a": 2}), (True, 9))
        gc.collect()
        gc.disable()
        try:
            for _ in range(200):
                attempt(program, {"q": (1, 2, 3), "a": 2})
                attempt(program, {"q": (1,), "a": 2})
                attempt(("quot", ("var", "a"), ("const", 0)), {"a": 2})
                free(program)
            self.assertLess(gc.collect(), 20)
        finally:
            gc.enable()

    def test_the_allowance_follows_the_room_there_really_is(self):
        felt = iter([0, 1, 1, 1, 2, 5, 5])
        with patch.multiple(search.Shelf, full=100.0, room=100.0, short=0, pressure=classmethod(lambda cls: next(felt))):
            rooms = []
            for _ in range(7):
                search.Shelf.trim()
                rooms.append(search.Shelf.room)
        self.assertEqual(rooms[0], 100)
        self.assertLess(rooms[1], rooms[0])                 # less than there was: give way
        self.assertGreater(rooms[3], rooms[1])              # no worse than before: grow back
        self.assertLess(rooms[4], rooms[3])
        self.assertLessEqual(rooms[6], rooms[5])            # all but gone: go on giving way
        self.assertGreaterEqual(rooms[6], 5)

    def test_running_out_of_memory_costs_the_attempt_and_not_the_worker(self):
        def greedy(task):
            raise MemoryError
        kept = Solver()
        with patch.dict(workers.JOBS, {"greedy": greedy, "fine": lambda task: task["value"]}), patch.dict(workers.KEPT, {"earlier": kept}):
            kept.solve(self.goal(3, lambda x, y: x + y), 1)
            self.assertEqual(pickle.loads(workers.perform({"do": "greedy"})), ("failed", "memory ceiling reached"))
            self.assertEqual((len(workers.KEPT), len(kept.nodes)), (0, 0))
            self.assertEqual(pickle.loads(workers.perform({"do": "fine", "value": 7})), ("done", 7))
            self.assertIn("KeyError", pickle.loads(workers.perform({"do": "fine"}))[1])

    def test_workers_share_what_the_machine_has(self):
        for total, cores, size in ((8e9, 8, 3), (16e9, 4, 4), (64e9, 16, 8), (2e9, 4, 2)):
            with self.subTest(total=total, cores=cores), patch.object(workers, "available", lambda: 0.6 * total), patch.object(workers.os, "cpu_count", lambda: cores):
                crew = workers.Crew()
                try:
                    self.assertEqual(crew.size, size)
                    self.assertTrue(workers.LEAST <= crew.memory <= 3e9)
                    self.assertTrue(crew.memory == workers.LEAST or crew.size * crew.memory <= 0.6 * total + 1)
                finally:
                    crew.close()

    def test_what_came_before_an_item_is_written_out_only_when_looked_at(self):
        """An answer of some thousand items has millions of items in its beginnings."""
        items = tuple(range(3000))
        tracemalloc.start()
        try:
            goal = Goal(("n",), {"n": "int"}, {"n": list(range(1, 13))}, [items] * 12, ("list", "int"))
            solver = Solver(only=("grow_list",))
            solver.solve(goal, 0.5)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
            solver.close()
        self.assertLess(peak, 150e6)
        self.assertEqual([tactics.Before("abc", 4)[j] for j in range(4)], [("abc"[:j], j) for j in range(4)])


class Library(unittest.TestCase):
    def test_a_part_shared_by_several_methods_becomes_an_operation(self):
        part = lambda v: ("rem", ("mul", ("var", v), ("const", 7)), ("const", 26))
        programs = [("add", part("a"), ("const", 1)), ("sub", part("b"), ("var", "c")), ("mul", ("const", 2), part("d")), ("same", part("e"), ("var", "f"))]
        found = learning.compress(list(enumerate(programs)), {}, {})
        self.assertTrue(found)
        name, names, body, gain, uses = found[0]
        self.assertEqual((len(names), uses), (1, 4))
        self.assertEqual(attempt(body, {names[0]: 9}), (True, 63 % 26))
        ok, value = attempt(("add", (name, ("const", 9)), ("const", 1)), {}, {name: (names, body)})
        self.assertEqual((ok, value), (True, 12))


if __name__ == "__main__":
    unittest.main()
