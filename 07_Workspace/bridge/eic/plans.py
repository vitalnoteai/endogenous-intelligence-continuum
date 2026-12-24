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
from itertools import combinations

from . import formulas as F

Row = namedtuple("Row", "statement name words needs same")            # one formula of the request. name: what it works out, or None. same: its right side, by which it is recognised under another name

HOLDS = re.compile(r"(?i)\b(?:tables?|dict\w*|rows?|records?|frames?|dataframes?|objects?|mappings?|lists?|series|json|parameters|constants)\b")          # what holds more than one thing
MANY = re.compile(r"(?i)\b(?:tables?|rows|records|\w*frames?|objects|lists?|json)\b")              # what holds many cases,
ONE = re.compile(r"(?i)\b(?:one|single|each|row|record|dict|dictionary|series|mapping|object)\b")          # and what is one of them
CASE = re.compile(r"(?i)\brow\b|\brecord\b|\bseries\b|\b(?:one|single) (?:\w+ )?case\b")              # what this function is about is one case, whatever else it is given
SINGLE = re.compile(r"(?i)\b(?:numbers?|scalars?|floats?|integers?|int|arrays?|booleans?|bool|strings?|str|text)\b")
DEPENDS = re.compile(r"(?i)\b(?:if|when|whenever|unless|except|otherwise|while|during|until|above|below|bounded|clip\w*|capped?|limit(?:ed)? to|at (?:least|most|night)|only|non-?negative)\b")         # a condition in words, which no formula shows


def given(p):
    """The parameters of a function."""
    inside = re.search(r"\((.*)", re.sub(r"\)[^()]*$", "", p["call"].strip()), re.S)
    return [m[1] for x in (inside[1] if inside else "").split(",") if (m := re.match(r"\s*\**([A-Za-z_]\w*)", x))]


def renamed(p, used):
    """A function that is called like a name in the formulas gets a name of its own. Whoever writes `J = J(q, light)` has lost the function."""
    return {**p, "name": f"work_out_{p['name']}".lower(), "call": f"work_out_{p['call'].strip(' `')}".replace(p["name"], p["name"].lower(), 1)} if p["name"].lower() in {n.lower() for n in used} else p


def unhanded(p):
    """A function is called and not handed over, so it is no parameter."""
    says = {g: m[1] for g in given(p) if (m := re.search(rf"(?:^|;)\s*{re.escape(g)}\s*[:=(-]\s*([^;]*)", p.get("takes") or ""))}
    gone = {g for g, x in says.items() if re.search(r"(?i)\b(?:functions?|callables?)\b", x) and not SINGLE.search(x) and not HOLDS.search(x)}
    if not gone:
        return p
    return {**p, "call": f"{p['name']}({', '.join(g for g in given(p) if g not in gone)})", "takes": "; ".join(x.strip() for x in p["takes"].split(";") if (m := re.match(r"\s*(\w+)", x)) is None or m[1] not in gone)}


class Plan:
    """The functions of a plan, and what of the formulas of the request reaches each of them.

    parts: the functions in their order. held: {number: statement}. names: what the names in the formulas stand for. columns: what stands in the files. values: {column: what the files say about it}."""
    def __init__(self, parts, held, names=None, columns=(), values=None):
        self.parts, self.main = [[p for p in parts if (p["name"] == "main") == last] for last in (False, True)]
        self.held, self.names, self.columns, self.values = held, names or {}, list(columns), values or {}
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

    def told(self, p, g):
        """What a plan says of one parameter."""
        return m[1] if (m := re.search(rf"(?<!\w){re.escape(g)}(?!\w)\s*[:=,(-]?\s*([^;]*)", p.get("takes") or "")) else ""

    def whole(self, p):
        """Does this function go through many cases? What it is given is a table, and not one row of it."""
        heads = {g: re.split(r"(?i)\b(?:with|containing|per|returns|writes)\b", self.told(p, g))[0] for g in given(p)}
        return any(MANY.search(x) and not ONE.search(x) and not re.search(r"(?i)param|const|config|setting|option", g) for g, x in heads.items()) and not any(CASE.search(x) or re.search(r"(?i)(?:^|_)(?:row|record|case)$", g) for g, x in heads.items())

    def taken(self, p):
        """({what its parameters are}, does one of them hold more than one thing?). Whatever comes in a row or a table cannot be seen here."""
        out, more = set(), False
        for g in given(p):
            n = g if g in self.used or g in self.alias or any(c.lower() == g.lower() for c in self.columns) else next((n for n in sorted(self.used, key=len, reverse=True) if len(n) > 1 and F.stands_for(g, n)), None)
            if n:
                out.add(self.one(n))
                continue
            told = self.told(p, g)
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

    def plain(self, p):
        """A function that is called like what a formula works out is there for this formula, also where the plan has left out its statement, adds that of another, or hands it more than the formula needs."""
        rows = [row for row in self.rows if row.name and row.name.lower() == p["name"].lower().removeprefix("work_out_")]
        if len({row.same for row in rows}) != 1 or not all(self.rules.get(str(n)) for n in p["rules"]):           # what it has to follow in words, somebody has to put into it
            return p
        full, params = {**p, "rules": [next((n for n in p["rules"] if any(row.statement == str(n) for row in rows)), int(rows[0].statement))]}, given(p)
        for less in range(min(4, len(params))):
            for gone in combinations(params, less):
                q = {**full, "call": f"{p['name']}({', '.join(g for g in params if g not in gone)})"} if gone else full
                if self.straight(q):
                    return q
        return p

    def added(self):
        """Functions for formulas that no function can work out, as far as they are nothing but these formulas: one for each chain of a statement. Nobody has to write them, so nobody has to be asked for them either."""
        out, chains = [], []
        varied = lambda row: any(x.name == row.name and x.statement != row.statement and x.same != row.same for x in self.rows)
        seen = [p for p in self.parts if not self.chosen(p) and (not self.known[p["name"]][2] or sum(len(self.rules.get(str(n), ())) for n in p["rules"]) < 2)]          # who has to choose calls the version that holds
        for row, _, _ in self.short(seen):          # also what is only believed of a function that is given a row or a table and has several formulas to follow
            if row.name and len({x.same for x in self.rows if x.name == row.name and x.statement == row.statement}) == 1:
                linked = [c for c in chains if c[0].statement == row.statement and any(row.name in x.needs or x.name in row.needs or varied(row) and varied(x) for x in c)]
                chains = [c for c in chains if c not in linked] + [[*(x for c in linked for x in c), row]]
        for chain in chains:
            some, n = {row.name: row for row in chain}, chain[0].statement
            needs = [m for m in dict.fromkeys(m for row in some.values() for m in row.needs) if m not in some and "`scipy.constants." not in self.names.get(m, {}).get("what", "")]
            told = "; ".join(f"{m}: {x['same'] if x['same'] != 'none' else x['what']}" for m in needs if (x := self.names.get(m)) and (x["same"] != "none" or x["what"]))
            kind = self.kind(n, some)
            p = {"name": f"work_out_{'_'.join([*some, *kind])}".lower(), "takes": told, "gives": ", ".join(some), "does": f"Works out {', '.join(f'`{row.words}`' for row in some.values())}{' for ' + ' '.join(kind) if kind else ''}.", "rules": [int(n)]}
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
        out += [f"- `{p['name']}` is to be given `{g}`, but no other function works out `{g}`" for p, g in self.orphans()]
        for ring in self.rings():
            if not any(self.solves(p, ring) for p in self.parts):
                out.append(f"- {', '.join(f'`{x}`' for x in ring)} depend on each other in a circle, and no function works them out together for one case, from a first guess until they no longer change")
        return out

    def kind(self, n, some):
        """Where the request has two formulas for the same, one for each kind of case, whoever calls them has to choose. So the words that tell the two statements apart go into the name, like an entry for adults and one for children."""
        lead = lambda m: re.findall(r"[A-Za-z][A-Za-z0-9]*", self.held[m].split("`")[0])
        others = {row.statement for row in self.rows if row.name in some and row.statement != n and row.same != some[row.name].same}
        if not others:
            return []
        return [w for w in dict.fromkeys(lead(n)) if w.lower() not in {x.lower() for m in others for x in lead(m)}][:2] or [f"statement {n}".replace(" ", "_")]

    def chosen(self, p):
        """({statement: the word for the kind of case it holds for}, the column that says which kind this is), if a function has to choose between two versions of a formula. A table of doses for adults and for children is of no use to somebody who is not told the age."""
        said = {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9]*", f"{p['name'].replace('_', ' ')} {p['does']} {p['gives']} {p.get('takes') or ''}")}
        for name in self.results:
            rows = {row.statement: row for row in self.rows if row.name == name}
            if len({row.same for row in rows.values()}) < 2 or not any(str(n) in rows for n in p["rules"]):
                continue
            kinds = {n: next((w for w in self.kind(n, {name: row}) if " " not in w and "_" not in w), None) for n, row in rows.items()}
            if all(n in map(str, p["rules"]) or w and w.lower() in said for n, w in kinds.items()):
                for c, x in self.values.items():
                    if any(w and re.search(rf"(?i)(?<!\w){re.escape(w)}(?!\w)", x) for w in kinds.values()):
                        return kinds, c
        return None

    def choosing(self, p):
        """A function that has to choose between two versions of a formula is also given what decides, and follows both statements."""
        found = self.chosen(p)
        if not found or p["name"] == "main":
            return p
        kinds, column = found
        rules = [*p["rules"], *(int(n) for n in kinds if n not in map(str, p["rules"]))]
        if self.reaches(p)[2] or any(g.lower() == column.lower() for g in given(p)):
            return {**p, "rules": rules}
        told = f"{column}: says which of the formulas holds, {' or '.join(f'`{w}`' for w in kinds.values() if w)}"
        return {**p, "rules": rules, "call": f"{p['name']}({', '.join([*given(p), column])})", "takes": "; ".join(x for x in ((p.get("takes") or "").strip(" ;"), told) if x)}

    def elsewhere(self, p, n):
        """Is every formula of a statement worked out by functions for one case? Then one that goes through many has to call these, and not to do it again."""
        rows = self.rules.get(str(n), ())
        left = {(row.statement, row.words) for row, _, _ in self.short([q for q in self.parts if q is not p and not self.whole(q)])}
        return bool(rows) and self.whole(p) and not any((row.statement, row.words) in left for row in rows)

    def there(self, p):
        """{statement: the functions before this one that work out all of its formulas, so that it only has to call them}."""
        out, before = {}, self.parts[:next((i for i, q in enumerate(self.parts) if q["name"] == p["name"]), len(self.parts))]
        for n in map(str, p["rules"]):
            does = {q["name"]: {row.words for row in self.rules.get(n, ()) if n in map(str, q["rules"])} - {row.words for row, _, _ in self.short([q]) if row.statement == n} for q in before if not self.known[q["name"]][2]}
            if (rows := {row.words for row in self.rules.get(n, ())}) and set().union(*does.values()) == rows:
                out[n] = [name for name, some in does.items() if some]
        return out

    def orphans(self):
        """What a function wants to be given although it comes from nowhere: no file holds it, no formula has its name, and what may be meant by it, a formula whose result has no name, is followed by nobody else: [(function, parameter)]."""
        out, open_ = [], {n for n, x in self.names.items() if x.get("comes") == "unclear" and x["same"] == "none"} if any(row.name is None for row in self.rows) else set()
        for p in self.parts:
            for g in given(p):
                others = [q for q in [*self.parts, *self.main] if q is not p]
                if g in open_ and g in self.used and self.free(g) and not any(re.search(rf"(?<!\w){re.escape(g)}(?!\w)", q["gives"]) or any(row.name is None for n in q["rules"] for row in self.rules.get(str(n), ())) for q in others):
                    out.append((p, g))
        return out

    def short(self, some=None):
        """The formulas that no function can work out, or none of some: [(formula, the function that was to follow it, what does not reach that)]."""
        done, near = set(), {}
        for p in self.parts if some is None else some:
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
