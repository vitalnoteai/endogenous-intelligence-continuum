"""Whether a plan covers what a request asks for, and which of its functions need nobody to write them.

A plan names functions and says which statements of the request each of them has to follow. Whoever makes it overlooks something now
and then, and what no function follows is missing in the end, however carefully every function is written: a drug that was never
charted is never given. So a program holds the plan against the formulas of the request before anybody starts. And a function that is
nothing but such a formula is not written by hand. A program takes it over as it stands, and it cannot leave out a term or turn a
sign round.
"""
import ast
import re
from collections import namedtuple

from . import formulas as F

Row = namedtuple("Row", "statement name words needs same")            # one formula of the request. name: what it works out, or None. same: its right side, by which it is recognised under another name

HOLDS = re.compile(r"(?i)\b(?:tables?|dict\w*|rows?|records?|frames?|dataframes?|objects?|mappings?|lists?|series|json|parameters|constants)\b")          # what holds more than one thing
SINGLE = re.compile(r"(?i)\b(?:numbers?|scalars?|floats?|integers?|int|arrays?|booleans?|bool|strings?|str|text)\b")
DEPENDS = re.compile(r"(?i)\b(?:if|when|whenever|unless|except|otherwise|while|during|until|above|below|bounded|clip\w*|capped?|limit(?:ed)? to|at (?:least|most|night)|only|non-?negative)\b")         # a condition in words, which no formula shows


def given(p):
    """The parameters of a function."""
    inside = re.search(r"\((.*)", re.sub(r"\)[^()]*$", "", p["call"].strip()), re.S)
    return [m[1] for x in (inside[1] if inside else "").split(",") if (m := re.match(r"\s*\**([A-Za-z_]\w*)", x))]


def renamed(p, used):
    """A function that is called like a name in the formulas gets a name of its own. Whoever writes `J = J(q, light)` has lost the function."""
    return {**p, "name": f"work_out_{p['name']}".lower(), "call": f"work_out_{p['call'].strip(' `')}".replace(p["name"], p["name"].lower(), 1)} if p["name"].lower() in {n.lower() for n in used} else p


class Plan:
    """The functions of a plan, and what of the formulas of the request reaches each of them.

    parts: the functions in their order. held: {number: statement}. names: what the names in the formulas stand for. columns: what stands in the files."""
    def __init__(self, parts, held, names=None, columns=()):
        self.parts, self.held, self.names, self.columns = [p for p in parts if p["name"] != "main"], held, names or {}, list(columns)
        self.alias = {n: x["same"] for n, x in self.names.items() if x["same"] != "none"}
        self.rules = {str(n): [Row(str(n), name, words, [m for m in F.rests(words) if m != name], ast.dump(tree)) for name, words, tree in F.read(x) if not (isinstance(tree, ast.Name) and "[" in words)] for n, x in held.items()}
        self.rows = [row for rows in self.rules.values() for row in rows]
        self.results = list(dict.fromkeys(row.name for row in self.rows if row.name))
        self.used = {m for row in self.rows for m in row.needs} | set(self.results)
        self.known = {}
        for p in self.parts:                        # what those before it can do is at hand in each of them
            self.known[p["name"]] = self.reaches(p)

    def one(self, n):
        """The one name of a thing, whatever it is called: that of a column, that of a formula, or its own."""
        n = self.alias.get(n, n)
        return next((c for c in self.columns if F.stands_for(c, n)), None) or next((x for x in self.results if x == n), None) or next((x for x in self.results if x.lower() == n.lower() and len(n) > 1), n)

    def taken(self, p):
        """({what its parameters are}, does one of them hold more than one thing?). Whatever comes in a row or a table cannot be seen here."""
        out, more = set(), False
        for g in given(p):
            n = g if g in self.used or g in self.alias or any(c.lower() == g.lower() for c in self.columns) else next((n for n in sorted(self.used, key=len, reverse=True) if len(n) > 1 and F.stands_for(g, n)), None)
            if n:
                out.add(self.one(n))
                continue
            told = m[1] if (m := re.search(rf"(?<!\w){re.escape(g)}(?!\w)\s*[:=,(-]?\s*([^;]*)", p.get("takes") or "")) else ""
            more |= bool(HOLDS.search(told)) or not SINGLE.search(told)
        return out, more

    def free(self, n):
        """Nobody has to hand this over, because neither the files nor a formula give it: a constant, or something the request takes for granted."""
        return self.one(n) not in self.results and self.one(n) not in self.columns

    def lacks(self, row, have):
        """What a formula needs that is not there. Nothing, if the same is there under another name."""
        out = [n for n in row.needs if not self.free(n) and self.one(n) not in have]
        return [] if out and any(x.same == row.same and x.name and self.one(x.name) in have for x in self.rows if x.name != row.name) else out

    def reaches(self, p, start=()):
        """({what is at hand in this function}, {what it works out itself or has worked out by those before it}, does a parameter hold more than one thing?)"""
        have, more = self.taken(p)
        have, made, own = have | set(start), set(), [row for n in p["rules"] for row in self.rules.get(str(n), ())]
        before = [q for q in self.parts[:next(i for i, q in enumerate(self.parts) if q["name"] == p["name"])] if q["name"] in self.known]
        while True:
            new = {self.one(row.name) for row in own if row.name and (more or not self.lacks(row, have))}
            for q in before:
                if more or all(self.free(g) or self.one(g) in have for g in given(q)):
                    new |= self.known[q["name"]][1]
            if new <= made:
                return have, made, more
            made |= new
            have |= new

    def moved(self):
        """Statements that were given to the wrong function, by a slip in their number: {statement: the function that is there for what its formula works out, and has what it takes}."""
        out = {}
        for row, _, _ in self.short():
            for p in self.parts if row.name else ():
                there = re.search(rf"(?i)(?<![a-z0-9]){re.escape(row.name)}(?![a-z0-9])", f"{p['name']} {p['gives']}") if len(row.name) > 1 else p["name"] == row.name
                if there and row.statement not in map(str, p["rules"]) and not self.lacks(row, self.known[p["name"]][0]):
                    out.setdefault(row.statement, p["name"])
        return out

    def added(self):
        """Functions for formulas that no function can work out, as far as they are nothing but these formulas: one for each chain of a statement. Nobody has to write them, so nobody has to be asked for them either."""
        out, chains = [], []
        for row, _, _ in self.short():
            if row.name and len({x.same for x in self.rows if x.name == row.name}) == 1:              # where two formulas are there for the same, somebody has to decide
                linked = [c for c in chains if c[0].statement == row.statement and any(row.name in x.needs or x.name in row.needs for x in c)]
                chains = [c for c in chains if c not in linked] + [[*(x for c in linked for x in c), row]]
        for chain in chains:
            some, n = {row.name: row for row in chain}, chain[0].statement
            needs = [m for m in dict.fromkeys(m for row in some.values() for m in row.needs) if m not in some and "`scipy.constants." not in self.names.get(m, {}).get("what", "")]
            told = "; ".join(f"{m}: {x['same'] if x['same'] != 'none' else x['what']}" for m in needs if (x := self.names.get(m)) and (x["same"] != "none" or x["what"]))
            p = {"name": f"work_out_{'_'.join(some)}".lower(), "takes": told, "gives": ", ".join(some), "does": f"Works out {', '.join(f'`{row.words}`' for row in some.values())}.", "rules": [int(n)]}
            p["call"] = f"{p['name']}({', '.join(needs)})"
            if self.straight(p):
                out.append(p)
        return out

    def follows(self, p, n):
        """Can this function work out anything of a statement?"""
        have, _, more = self.known[p["name"]]
        return more or any(not self.lacks(row, have) for row in self.rules.get(n, ()))

    def holes(self):
        """What no function does yet, in words. Empty if there is nothing."""
        out = [f"- [{row.statement}] `{row.words}`: " + (f"`{who}` was to follow it, but {', '.join(f'`{x}`' for x in lacks)} {'do' if len(lacks) > 1 else 'does'} not reach it" if who else "no function follows it") for row, who, lacks in self.short()]
        for ring in self.rings():
            if not any(self.solves(p, ring) for p in self.parts):
                out.append(f"- {', '.join(f'`{x}`' for x in ring)} depend on each other in a circle, and no function works them out together, over and over until they no longer change")
        return out

    def short(self):
        """The formulas that no function can work out: [(formula, the function that was to follow it, what does not reach that)]."""
        done, near = set(), {}
        for p in self.parts:
            have, _, more = self.known[p["name"]]
            for row in (row for n in p["rules"] for row in self.rules.get(str(n), ())):
                at, lacks = (row.statement, row.words), [] if more else self.lacks(row, have)
                if not lacks:
                    done.add(at)
                elif at not in near or len(lacks) < len(near[at][1]):
                    near[at] = p["name"], lacks
        return [(row, *near.get((row.statement, row.words), (None, ()))) for row in self.rows if (row.statement, row.words) not in done]

    def rings(self):
        """What has to be solved together, because each of it depends on the others."""
        return [some for some, circle in F.order("\n".join(self.held.values()), self.alias) if circle and len(some) > 1]

    def solves(self, p, ring):
        """Can this function close a circle? It starts from a guess for one of the names and has to come back to it."""
        want = {self.one(x) for x in ring}
        if self.known[p["name"]][2]:
            return any(row.name and self.one(row.name) in want for n in p["rules"] for row in self.rules.get(str(n), ()))
        return any(want <= self.reaches(p, {x})[1] for x in want)

    def straight(self, p):
        """The source of a function that is nothing but formulas of the request, or None if whoever writes it has something to decide."""
        params, rows, by = given(p), [(str(n), *row) for n in p["rules"] for row in F.read(self.held.get(str(n), ""))], {}
        for n, name, words, tree in rows:
            by.setdefault(name, {})[ast.dump(tree)] = (n, tree)
        ends = lambda x: rf"(?<!\w){re.escape(x)}(?!\w)" + (r"(?=\s*(?:in\b|and\b|[(,:;=.]|$))" if len(x) == 1 else "")         # `A` is also a word
        wanted = [x for x in by if x and x.lower() == p["name"].lower().removeprefix("work_out_")] or sorted((x for x in by if x and re.search(ends(x), p["gives"])), key=lambda x: re.search(ends(x), p["gives"]).start())
        if not wanted or not params:
            return None
        used, seen, lines, done, big = set(), set(), [], set(), []

        def work(name, above=()):
            if len(by[name]) > 1 or name in above:
                raise F.Unclear()                   # two formulas for the same, or a circle
            (n, tree), = by[name].values()
            for m in F.names(tree):
                if m in done:
                    continue
                other = next((g for g in params if g != m and self.one(g) == self.one(m)), None)
                if m in params:
                    used.add(m)
                elif other and m not in by:
                    turned = re.split(r"(?<![<>=!])=(?!=)", self.names[m]["turned"], maxsplit=1)[-1] if self.names.get(m, {}).get("turned") else other
                    if other not in F.names_in(f"`x={turned}`"):
                        raise F.Unclear()           # it is turned from something that this function does not get
                    lines.append(f"{m} = {turned}")
                    used.add(other)
                elif m in by:
                    work(m, (*above, name))
                elif constant := re.search(r"`scipy\.constants\.(\w+)`", self.names.get(m, {}).get("what", "")):
                    lines.append(f"{m} = scipy.constants.{constant[1]}")
                    big.append("import scipy.constants")
                else:
                    raise F.Unclear()
                done.add(m)
            seen.add(n)
            lines.append(f"{name} = {code(tree)}")
            done.add(name)
        try:
            for name in wanted:
                if name not in done:
                    work(name)
        except F.Unclear:
            return None
        if used != set(params) or seen != set(map(str, p["rules"])) or any(DEPENDS.search(re.sub(r"`[^`]*`", " ", x)) for x in (p["does"], p["gives"], *(self.held[n] for n in seen))):
            return None                             # it is given more than the formulas need, or has to follow more than formulas
        text = "\n".join(lines)
        head = "\n".join(dict.fromkeys([*big, *(["import numpy as np"] if "np." in text else [])]))
        told = " ".join(x.strip().rstrip(".") + "." for x in (p["does"], f"Takes {p['takes']}" if p.get("takes") else "", f"Gives {', '.join(wanted)}: {p['gives']}") if x).replace("\\", "/").replace('"""', "'")
        body = "\n".join(f"    {x}" for x in lines)
        return f"{head}\n\n\ndef {p['name']}({', '.join(params)}):\n    \"\"\"{told}\"\"\"\n{body}\n    return {', '.join(wanted)}\n".lstrip()


def code(tree):
    """A formula as a line of a program that takes numbers and arrays alike."""
    class Own(ast.NodeTransformer):
        def visit_Call(self, n):
            name, args = n.func.id[3:], [self.visit(a) for a in n.args]
            name = {"ln": "log", "atan": "arctan", "asin": "arcsin", "acos": "arccos", "min": "minimum", "max": "maximum", "amin": "minimum", "amax": "maximum", "pow": "power", "fabs": "abs"}.get(name, name)
            put = lambda *a: ast.Call(ast.Attribute(ast.Name("np", ast.Load()), name, ast.Load()), list(a), [])
            if name in ("minimum", "maximum"):
                out = args[0]
                for a in args[1:]:
                    out = put(out, a)
                return out
            return put(*args)
    return ast.unparse(ast.fix_missing_locations(Own().visit(ast.parse(ast.unparse(ast.fix_missing_locations(tree)), mode="eval").body)))
