"""Projects in the P11 written contract whose feasible counts were published by people
outside this project, years before it existed (OEIS entries and textbook closed forms).

The answer key for `feasible` therefore comes from outside human authors. `best` and
`optimal` are not in the literature; they are scored only by agreement between two
independent programs and are reported separately.
"""
from itertools import combinations
from math import comb


def queens(n):
    d = {f"q{i}": list(range(n)) for i in range(n)}
    lines = []
    for i, j in combinations(range(n), 2):
        lines.append(f"Require q{i} != q{j}.")
        lines.append(f"Require abs(q{i}-q{j}) != {j - i}.")
    lines.append("Minimize q0 + 2*q1.")
    return dict(context=f"Place one queen per row on a {n} by {n} board so no two share a column or diagonal; q-i is the column of the queen in row i.",
                domains=d, goal="\n".join(lines))


def permutation(n, banned, label):
    d = {f"p{i}": list(range(n)) for i in range(n)}
    lines = [f"Require p{i} != p{j}." for i, j in combinations(range(n), 2)]
    for i in range(n):
        for b in banned(i):
            lines.append(f"Forbid p{i} == {b}.")
    lines.append("Maximize p0 - p1.")
    return dict(context=f"Assign {n} guests to {n} seats one-to-one; p-i is the seat of guest i. {label}",
                domains=d, goal="\n".join(lines))


def grid_independent(n):
    cells = [(r, c) for r in range(n) for c in range(n)]
    d = {f"x{r}_{c}": [0, 1] for r, c in cells}
    lines = []
    for r, c in cells:
        if c + 1 < n:
            lines.append(f"Forbid x{r}_{c} and x{r}_{c + 1}.")
        if r + 1 < n:
            lines.append(f"Forbid x{r}_{c} and x{r + 1}_{c}.")
    lines.append("Maximize " + " + ".join(f"x{r}_{c}" for r, c in cells[:n]) + ".")
    return dict(context=f"Choose sensor sites on a {n} by {n} grid; x is 1 when a site is used and no two used sites may be edge-adjacent.",
                domains=d, goal="\n".join(lines))


def cycle_coloring(n, k):
    d = {f"c{i}": list(range(k)) for i in range(n)}
    lines = [f"Require c{i} != c{(i + 1) % n}." for i in range(n)]
    lines += [f"Minimize c{i}." for i in range(n)]  # one term per line keeps every sentence within the contract
    return dict(context=f"Give each of {n} stations on a ring one of {k} radio channels so neighbours differ.",
                domains=d, goal="\n".join(lines))


def langford(n):
    # first position of each pair k (1-based value k occupies a and a+k+1), positions 0..2n-1
    d = {f"a{k}": list(range(0, 2 * n - k - 1)) for k in range(1, n + 1)}
    lines = []
    ks = range(1, n + 1)
    for k, m in combinations(ks, 2):
        for x, y in ((f"a{k}", f"a{m}"), (f"a{k}+{k + 1}", f"a{m}"), (f"a{k}", f"a{m}+{m + 1}"), (f"a{k}+{k + 1}", f"a{m}+{m + 1}")):
            lines.append(f"Require {x} != {y}.")
    lines.append("Minimize a1.")
    return dict(context=f"Arrange two copies of each number 1 to {n} in a row of {2 * n} so the copies of k have exactly k numbers between them; a-k is the first position of k.",
                domains=d, goal="\n".join(lines))


def magic3():
    d = {f"m{i}": list(range(1, 10)) for i in range(9)}
    lines = [f"Require m{i} != m{j}." for i, j in combinations(range(9), 2)]
    rows = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
    lines += [f"Require m{a} + m{b} + m{c} == 15." for a, b, c in rows]
    lines.append("Maximize m0.")
    return dict(context="Fill a 3 by 3 square with 1 to 9 once each so every row, column and main diagonal sums to 15.",
                domains=d, goal="\n".join(lines))


def latin4():
    d = {f"l{r}{c}": list(range(4)) for r in range(4) for c in range(4)}
    lines = []
    for r in range(4):
        for c1, c2 in combinations(range(4), 2):
            lines.append(f"Require l{r}{c1} != l{r}{c2}.")
            lines.append(f"Require l{c1}{r} != l{c2}{r}.")
    lines.append("Minimize l00 + l11 + l22 + l33.")
    return dict(context="Fill a 4 by 4 timetable with four sessions so each appears once per row and once per column.",
                domains=d, goal="\n".join(lines))


def compositions(n, k):
    d = {f"y{i}": list(range(0, n + 1)) for i in range(k)}
    return dict(context=f"Split {n} identical crates among {k} trucks.",
                domains=d, goal=f"Require {' + '.join(f'y{i}' for i in range(k))} == {n}.\nMinimize abs(y0 - y{k - 1}).")


# (name, builder, published feasible count, source)
MENAGE = {6: 80, 7: 579, 8: 4738, 9: 43387, 10: 439792}
DERANGE = {8: 14833, 10: 1334961, 12: 176214841}
QUEENS = {6: 4, 8: 92, 10: 724, 11: 2680, 12: 14200}
GRID = {4: 1234, 5: 55447, 6: 5598861}

CASES = []
for n, v in QUEENS.items():
    CASES.append((f"queens{n}", queens(n), v, "OEIS A000170 (n-queens solutions)"))
for n, v in DERANGE.items():
    CASES.append((f"derange{n}", permutation(n, lambda i: [i], "No guest may sit in their own numbered seat."), v, "OEIS A000166 (derangements)"))
for n, v in MENAGE.items():
    CASES.append((f"menage{n}", permutation(n, lambda i, n=n: [i, (i + 1) % n], "Guest i may not take seat i or seat i+1 around the table."), v, "OEIS A000179 (menage numbers)"))
for n, v in GRID.items():
    CASES.append((f"grid{n}", grid_independent(n), v, "OEIS A006506 (independent vertex sets in n x n grid)"))
CASES.append(("ring12k4", cycle_coloring(12, 4), 3 ** 12 + 3, "Chromatic polynomial of a cycle, (k-1)^n + (-1)^n (k-1)"))
CASES.append(("ring11k3", cycle_coloring(11, 3), 2 ** 11 - 2, "Chromatic polynomial of a cycle, (k-1)^n + (-1)^n (k-1)"))
CASES.append(("langford7", langford(7), 2 * 26, "OEIS A014552 (Langford pairings, 26 up to reversal, so 52 ordered)"))
CASES.append(("langford6", langford(6), 0, "OEIS A014552 (none exist when n = 1 or 2 mod 4)"))
CASES.append(("magic3", magic3(), 8, "OEIS A006052 (8 normal 3 x 3 magic squares)"))
CASES.append(("latin4", latin4(), 576, "OEIS A002860 (Latin squares of order 4)"))
CASES.append(("compose8in5", compositions(8, 5), comb(12, 4), "Stars and bars, C(n+k-1, k-1)"))


def check_contract(project):
    """The CONTRACT.md limits that apply to an initial input."""
    import ast, math
    d = project["domains"]
    assert 1 <= len(d) <= 48 and all(1 <= len(set(v)) <= 12 for v in d.values())
    assert math.prod(len(v) for v in d.values()) <= 10**17
    lines = project["goal"].splitlines()
    assert len(lines) <= 256
    for line in lines:
        tree = ast.parse(line.split(" ", 1)[1][:-1], mode="eval")
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} - {"abs", "min", "max"}
        assert sum(1 for _ in ast.walk(tree)) <= 160, line
        assert math.prod(len(d[n]) for n in names) <= 256_000, line


for _case in CASES:
    check_contract(_case[1])
