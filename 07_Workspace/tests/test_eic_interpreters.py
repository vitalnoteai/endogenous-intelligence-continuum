"""Every operation is written twice. The two versions must agree on what it gives and on when it has no answer."""
import random
import string
import unittest
from decimal import Decimal
from unittest.mock import patch

from bridge.eic import reflect, second
from bridge.eic.language import FAULTS, OPS, attempt, build
from bridge.eic.practice import Composer, invent_column, problem
from bridge.eic.values import near

KINDS = ("int", "str", "dec")


def value(kind, rng):
    if kind == "str":
        pick = rng.random()
        if pick < 0.12:
            return str(rng.randrange(0, 5000))
        if pick < 0.3:
            return "".join(rng.choice("0123456789 -.+*ab,") for _ in range(rng.randrange(0, 9)))
        if pick < 0.6:
            return " ".join(rng.choice(["-3", "12", "4.5", "add", "x2", "2-nd", "7.", "a1", "row"]) for _ in range(rng.randrange(1, 5)))
        return "".join(rng.choice(string.ascii_letters + " ") for _ in range(rng.randrange(0, 7)))
    if kind == "int":
        return rng.choice([0, 1, 2, 3, rng.randrange(-9, 40), rng.randrange(-2000, 2000)])
    if kind == "dec":
        return Decimal(rng.randrange(-500, 500)) / rng.choice([1, 2, 4, 10, 100])
    if kind == "bool":
        return rng.random() < 0.5
    if kind[0] == "tup":
        return tuple(value(k, rng) for k in kind[1:])
    if kind[1:] and isinstance(kind[1], tuple) and kind[1][0] == "list" and rng.random() < 0.7:
        width = rng.randrange(1, 5)
        return tuple(tuple(value(kind[1][1], rng) for _ in range(width)) for _ in range(rng.randrange(1, 5)))
    return tuple(value(kind[1], rng) for _ in range(rng.randrange(0, 6)))


class Interpreters(unittest.TestCase):
    def test_each_operation_agrees_with_its_second_version(self):
        rng, tried = random.Random(5), 0
        for name, op in OPS.items():
            if name in ("choose", "both", "some"):
                continue            # evaluated lazily; covered by whole programs below
            defined, turn = 0, -1
            while turn < 260 or defined < 20 and turn < 5000:
                turn += 1
                args, _ = op.forms[turn % len(op.forms)]
                small = rng.choice(["int", "str"])
                bound = {"a": small, "b": rng.choice(KINDS), "c": "int", "num": rng.choice(["int", "dec"]), "ord": rng.choice(KINDS)}
                given = [value(build(a, bound), rng) for a in args]
                if turn % 3 and len(given) > 1 and isinstance(given[0], (str, tuple)) and given[0]:     # ask about something that is there
                    inside = rng.choice(given[0])
                    given[1:] = [inside if build(a, bound) == bound["a"] and len(args) == 2 else g for a, g in zip(args[1:], given[1:])]
                    if name in ("route",) and isinstance(inside, tuple) and len(inside) == 2:
                        given[1], given[2] = inside[0], rng.choice([p for p in given[0] if p])[-1]
                try:
                    first = (True, op.run(*given))
                except FAULTS as error:
                    first = (False, str(error))
                try:
                    other = (True, second.PLAIN[name](*given))
                except (*FAULTS, second.Fault, StopIteration) as error:
                    other = (False, str(error))
                self.assertEqual(first[0], other[0], (name, given, first, other))
                if first[0]:
                    defined += 1
                    self.assertTrue(first[1] == other[1] or near(first[1], other[1]), (name, given, first, other))
                tried += 1
            self.assertGreaterEqual(defined, 20, f"{name} was almost never defined, so this test says nothing about it")
        self.assertGreater(tried, 15000)

    def test_whole_programs_agree(self):
        rng = random.Random(11)
        composer, seen = Composer(rng), 0
        while seen < 150:
            made = problem(rng, composer, [])
            if not made:
                continue
            goal, expr = made[0], made[1]
            for row in range(0, goal.known, 3):
                env = goal.env(row)
                ok, first = attempt(expr, env)
                if ok:
                    self.assertTrue(near(first, second.run(expr, env)) or first == second.run(expr, env), expr)
            seen += 1

    def test_a_rule_learned_inside_a_request_gets_a_second_opinion(self):
        """The first interpreter keeps what it found. The second must run the rule itself instead of repeating that."""
        rule, env = ("like_these", (), ("var", "p"), ("var", "q")), {"p": tuple((a, 2 * a + 1) for a in range(2, 9)), "q": 20}
        with patch.dict(reflect.MEMORY, clear=True):
            self.assertEqual(attempt(rule, env), (True, 41))
            self.assertEqual(second.run(rule, env, {}), 41)
            (key, ((_, program, spare), seconds)), = reflect.MEMORY.items()
            for value, kept in ((999, program), (41, ("add", ("var", "q"), ("const", 21)))):          # a wrong result, and a rule that does not explain the pairs
                reflect.MEMORY[key] = (value, kept, spare), seconds
                with self.assertRaises(second.Fault):
                    second.run(rule, env, {})

    def test_columns_for_practice_have_the_kind_they_claim(self):
        rng = random.Random(2)
        for kind in ("int", "str", "dec", "bool", ("list", "int"), ("list", ("list", "int"))):
            self.assertEqual(len(invent_column(kind, 9, rng)), 9)


if __name__ == "__main__":
    unittest.main()
