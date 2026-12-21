"""All-different frontier repair. Run from 07_Workspace with unittest discovery."""
from itertools import combinations, permutations
from math import comb, factorial
import unittest

from bridge.continuum.finite.frontier import Structured, frontier_solve
from bridge.continuum.finite.language import parse
from bridge.continuum.finite.solver import CapacityError, Reasoner
from bridge.continuum.finite.planning import BASE


def seats(n, banned, objective="Maximize p0 - p1."):
    lines = [f"Require p{i} != p{j}." for i, j in combinations(range(n), 2)]
    lines += [f"Forbid p{i} == {b}." for i in range(n) for b in banned(i)]
    return dict(context="seats", domains={f"p{i}": list(range(n)) for i in range(n)},
                goal="\n".join(lines + [objective]))


class FrontierTests(unittest.TestCase):
    def test_matches_brute_force_on_small_derangements(self):
        for n in range(3, 8):
            project = seats(n, lambda i: [i])
            rows = [p for p in permutations(range(n)) if all(p[i] != i for i in range(n))]
            totals = [p[0] - p[1] for p in rows]
            answer, _ = frontier_solve(parse(project))
            self.assertEqual(answer["feasible"], len(rows))
            self.assertEqual(answer["best"], max(totals))
            self.assertEqual(answer["optimal"], totals.count(max(totals)))

    def test_twelve_seat_derangements_beyond_elimination(self):
        project = seats(12, lambda i: [i])
        with self.assertRaises(CapacityError):
            Reasoner([BASE]).solve(project)
        answer, log = Structured([BASE]).solve(project)
        self.assertEqual(answer["feasible"], 176214841)  # OEIS A000166
        self.assertEqual(answer["best"], 11)
        self.assertEqual(answer["optimal"], sum((-1) ** k * comb(9, k) * factorial(10 - k) for k in range(10)))
        self.assertEqual(log["strategy"], "all-different")

    def test_queens_counts(self):
        for n, known in ((6, 4), (8, 92), (10, 724)):  # OEIS A000170
            lines = []
            for i, j in combinations(range(n), 2):
                lines += [f"Require q{i} != q{j}.", f"Require abs(q{i}-q{j}) != {j - i}."]
            project = dict(context="queens", domains={f"q{i}": list(range(n)) for i in range(n)},
                           goal="\n".join(lines + ["Minimize q0."]))
            self.assertEqual(frontier_solve(parse(project))[0]["feasible"], known)

    def test_infeasible_and_change(self):
        project = seats(4, lambda i: [0])
        self.assertEqual(frontier_solve(parse(project))[0],
                         dict(feasible=0, best=None, optimal=0, choice=None))

    def test_declines_rather_than_guessing(self):
        lines = [f"Require x{i} + x{j} != {i + j}." for i, j in combinations(range(15), 2)]
        project = dict(context="dense", domains={f"x{i}": list(range(12)) for i in range(15)},
                       goal="\n".join(lines + ["Maximize x0."]))
        with self.assertRaises(CapacityError):
            frontier_solve(parse(project))


if __name__ == "__main__":
    unittest.main()
