"""Whether a program does what the formulas of a request say.

Whoever writes a program from a formula can leave out a term, take the wrong one, or turn a sign round, and whoever wrote it reads
over that afterwards. So a program holds the two against each other, as an order is read back before it is carried out. It gives the
names in the formula different values, one draw after the other, and looks for a line that gives the same every time. A line may use
other names, split the formula into steps, convert a unit, or multiply by something else. Only when a line has the name of what the
formula works out and most of the names in it, and still never gives the same, and no other line does either, are the two shown to
the writer side by side. It is better to miss a slip here than to call something wrong that is right: an alarm that is often wrong
is heeded by nobody.
"""
import ast
import math
import random
import re
from itertools import permutations

WORKS = {"exp": math.exp, "log": math.log, "ln": math.log, "log10": math.log10, "log2": math.log2, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "tanh": math.tanh, "sinh": math.sinh, "cosh": math.cosh, "arctan": math.atan, "atan": math.atan,
         "arcsin": math.asin, "asin": math.asin, "arccos": math.acos, "acos": math.acos, "abs": abs, "fabs": abs, "absolute": abs, "min": min, "max": max, "minimum": min, "maximum": max, "amin": min, "amax": max, "power": pow, "pow": pow, "square": lambda x: x * x,
         "clip": lambda x, low, high: min(max(x, low), high), "expm1": math.expm1, "log1p": math.log1p}
SAME = {"float", "int", "asarray", "array", "float64", "float32", "atleast_1d", "to_numpy", "astype", "copy", "ravel", "squeeze"}          # they leave a value as it is
SCALES = (1.0, 1e6, 1e3, 1e2, 1e9, 60.0, 3600.0, 86400.0, 180 / math.pi)       # what one unit becomes in another, or the other way round
ZERO = (273.15, 273.16)
KNOWN = {"pi": math.pi}
MANY = 300                          # ways of matching names that are tried for one line


def unit(x):
    """Is this number only what one unit becomes in another?"""
    return x is not None and any(abs(x / k - 1) < 1e-9 or abs(x * k - 1) < 1e-9 for k in SCALES)


class Unclear(Exception):
    """This cannot be worked out with numbers alone."""


def snippets(text):
    return dict.fromkeys(x.strip() for pair in re.findall(r"`([^`\n]+)`|\$([^$\n]+)\$", text) for x in pair if x and not re.fullmatch(r"[\w./\\-]+\.\w{1,5}", x.strip()))


def read(text):
    """The formulas in a text that can be worked out: [(what it works out or None, as it stands there, its expression)]."""
    out = []
    for x in snippets(text):
        *left, last = re.split(r"(?<![<>=!:])=(?!=)", x)
        name = re.search(r"([A-Za-z_]\w*)\s*(?:\([^()]*\)|\[[^\[\]]*\])?\s*$", left[-1]) if left else None
        try:
            tree = clean(ast.parse(last.strip().replace("^", "**").replace("×", "*").replace("·", "*").replace("−", "-"), mode="eval").body)
        except (SyntaxError, ValueError, Unclear):
            continue
        if (name or not left) and names(tree) and (left or len(names(tree)) > 1):
            out.append((name[1] if name else None, x, tree))
    return out


def names_in(text):
    """Every name that stands in the formulas of a text, also in those that cannot be worked out."""
    return {n for x in snippets(text) if "=" in x for n in re.findall(r"[A-Za-z_]\w*", x)}


def names(tree):
    return list(dict.fromkeys(n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and not n.id.startswith("f__")))


def called(n):
    """The name under which something is used: x, x[i], row["x"], t.x, or what a function of its own gives."""
    if isinstance(n, ast.Name):
        return n.id
    if isinstance(n, ast.Subscript):
        return n.slice.value if isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str) else called(n.value)
    if isinstance(n, ast.Attribute):
        return n.attr
    if isinstance(n, ast.Call):
        return str(n.args[0].value) if isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args and isinstance(n.args[0], ast.Constant) else called(n.func)
    return None


def clean(n):
    """An expression with nothing in it but numbers, names, the ordinary ways of calculating and the functions above."""
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
        return ast.Constant(float(n.value))
    if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
        return ast.BinOp(clean(n.left), n.op, clean(n.right))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
        return ast.UnaryOp(n.op, clean(n.operand)) if isinstance(n.op, ast.USub) else clean(n.operand)
    if isinstance(n, ast.Call) and (name := called(n.func)) in SAME:
        return clean(n.func.value if isinstance(n.func, ast.Attribute) and not isinstance(n.func.value, ast.Name) or not n.args else n.args[0])
    if isinstance(n, ast.Call) and (name := called(n.func)) in WORKS:
        args = [x for a in n.args for x in (a.elts if isinstance(a, (ast.List, ast.Tuple)) else [a])]
        if len(args) == 1 and WORKS[name] in (min, max):                # the smallest of something that is kept under one name
            return clean(args[0])
        if args:
            return ast.Call(ast.Name(f"f__{name}", ast.Load()), [clean(a) for a in args], [])
    name = called(n) if isinstance(n, (ast.Name, ast.Subscript, ast.Attribute, ast.Call)) else None
    if name and name.isidentifier():
        return ast.Constant(KNOWN[name]) if name in KNOWN else ast.Name(name, ast.Load())
    raise Unclear()


class Change(ast.NodeTransformer):
    """What stands for the same is written the same: units are left out, names are put in place of what they were set to."""
    def __init__(self, units=False, held=None, keep=(), fold=False):
        self.units, self.held, self.keep, self.fold, self.deep = units, held or {}, keep, fold, 0

    def visit_Name(self, n):
        if n.id in self.held and n.id not in self.keep and self.deep < 8:
            self.deep += 1
            out = self.visit(self.held[n.id])
            self.deep -= 1
            return out
        return n

    def visit_Call(self, n):
        n = ast.Call(n.func, [self.visit(a) for a in n.args], [])
        return ast.Name("smallest", ast.Load()) if self.fold and n.func.id in ("f__min", "f__max") and all(isinstance(a, ast.Name) for a in n.args) else n

    def visit_BinOp(self, n):
        n = ast.BinOp(self.visit(n.left), n.op, self.visit(n.right))
        if self.units:
            number = lambda x: x.value if isinstance(x, ast.Constant) else None
            if isinstance(n.op, (ast.Mult, ast.Div)) and unit(number(n.right)) or isinstance(n.op, (ast.Add, ast.Sub)) and number(n.right) in ZERO:
                return n.left
            if isinstance(n.op, ast.Mult) and unit(number(n.left)) or isinstance(n.op, ast.Add) and number(n.left) in ZERO:
                return n.right
        return n


def numbers(tree):
    return {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)}


def special(tree):
    """The numbers by which a formula can be told from others."""
    return {x for x in numbers(tree) if x not in (0.0, 0.25, 0.5, 2.0, 3.0, 4.0) and not unit(x)}


def ready(tree):
    return compile(ast.fix_missing_locations(ast.Expression(tree)), "formula", "eval")


def value(code, at):
    out = eval(code, {"__builtins__": {}, **{f"f__{k}": f for k, f in WORKS.items()}}, at)              # nothing can stand in there but what clean() lets through
    if isinstance(out, complex) or not math.isfinite(out):
        raise ValueError
    return out


class Formula:
    """One formula of a request, in each way of writing it, with what it gives for a few values of its names."""
    def __init__(self, tree, alias, told):
        dice = random.Random(7)
        self.tree, self.alias, self.told, self.own = tree, {k.lower(): v for k, v in (alias or {}).items()}, told, numbers(tree)
        self.ways = []
        for way, change in (("plain", Change()), ("units", Change(units=True)), ("fold", Change(fold=True))):
            t = change.visit(tree)
            if way == "plain" or ast.dump(t) != ast.dump(tree) or way == "units":
                draws = [{n: dice.uniform(0.6, 1.9) for n in names(t)} for _ in range(3)]
                try:
                    self.ways.append((way, names(t), draws, ready(t), [value(ready(t), d) for d in draws]))
                except (ArithmeticError, ValueError, TypeError):
                    pass

    def stands(self, name, wanted):
        """Which name of the formula this one certainly is, whatever the program calls it."""
        low = {n.lower(): n for n in wanted}
        if n := name if name in wanted else low.get(name.lower()) or (self.alias.get(name.lower()) if self.alias.get(name.lower()) in wanted else None):
            return n
        if name in self.told:                       # the request uses it for something of its own
            return None
        return next((n for k, n in sorted(low.items(), key=lambda i: -len(i[0])) if name.lower().startswith(k + "_") or k.startswith(name.lower() + "_")), None)          # Ci_new is a Ci, and gamma a Gamma_star

    def near(self, line):
        """How many of the names of the formula stand in a line."""
        wanted = names(self.tree)
        return len({self.stands(n, wanted) for n in names(line)} - {None}) / len(wanted)

    def given_by(self, line, held):
        """Does a line of a program give the same? It is tried as it stands, then with its names replaced by what they were set to, and each time with the units left out as well."""
        there = names(line)
        for way, wanted, draws, code, gives in self.ways:
            keep = [n for n in there if self.stands(n, wanted)] + wanted
            for change in dict.fromkeys((False, any(n in held and n not in keep for n in there))):
                own = Change(units=way == "units", held=held if change else None, keep=keep).visit(line)
                if self.fits(own, wanted, draws, code, gives):
                    return True
        return False

    def fits(self, line, wanted, draws, code, gives):
        there, own = names(line), special(self.tree)
        sure = {n: s for n in there if (s := self.stands(n, wanted))}
        more, free = [n for n in there if n not in sure], [n for n in wanted if n not in sure.values()]
        could = [n for n in more if n not in self.told]                 # a name that the request uses for something else is not this one
        besides = own <= numbers(line) if own else not free             # it may multiply by something besides, if it is clear that this is the formula
        loose = sorted(special(line) - self.own) if len(free) > len(more) or free and len(more) < 7 else []                  # a constant that the line writes as a number
        if len(more) > 8 or len(free) > len(more) + bool(loose) or len(free) > 4 or not there:
            return False
        line, tried = ready(line), 0
        for left in [None, *(free if loose else [])]:
            open_ = [n for n in free if n != left]
            if len(open_) > len(could) or len(more) > len(open_) and not besides:
                continue
            for order in permutations(could, len(open_)):
                tried += 1
                if tried > MANY:
                    return False
                pair = {**sure, **dict(zip(order, open_))}
                rest = {n: 0.7 + 0.13 * i for i, n in enumerate(more) if n not in pair}
                for x in loose if left else [None]:
                    ratio = None
                    for d, g in zip(draws, gives):
                        try:
                            g = value(code, {**d, left: x}) if left else g
                            now = value(line, {**{n: d[w] if w != left else x for n, w in pair.items()}, **rest}) / g
                        except (ArithmeticError, ValueError, TypeError, OverflowError):
                            break
                        if not now or ratio is not None and abs(now - ratio) > 1e-9 * abs(ratio):
                            break
                        ratio = now
                    else:
                        if rest or unit(ratio):
                            return True
        return False


def lines(source):
    """What a program works out: ([(name or None, expression)], every part of an expression, what each name is set to if that happens only once)."""
    tree, out, held, many = ast.parse(source), [], {}, set()

    def put(name, x):
        try:
            out.append((name, clean(x)))
        except Unclear:
            pass
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            several = isinstance(n.targets[0], ast.Tuple) and isinstance(n.value, ast.Tuple) and len(n.targets[0].elts) == len(n.value.elts)
            for target, x in zip(n.targets[0].elts, n.value.elts) if several else [(n.targets[0], n.value)]:
                put(called(target), x)
                if isinstance(target, ast.Name):
                    many |= {target.id} & held.keys()
                    held[target.id] = x
                elif isinstance(target, ast.Tuple):
                    many |= {t.id for t in target.elts if isinstance(t, ast.Name)}
        elif isinstance(n, (ast.AugAssign, ast.For, ast.comprehension)):
            many |= {t.id for t in ast.walk(n.target) if isinstance(t, ast.Name)}
        elif isinstance(n, ast.Dict):
            for k, x in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, str):
                    put(k.value, x)
    many |= {a.arg for a in ast.walk(tree) if isinstance(a, ast.arg)}
    once = {}
    for k, x in held.items():
        if k not in many:
            try:
                once[k] = clean(x)
            except Unclear:
                pass
    parts = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.BinOp, ast.Call)):
            try:
                c = clean(n)
            except Unclear:
                continue
            if not isinstance(c, (ast.Name, ast.Constant)):
                parts.setdefault(ast.dump(c), c)
    return out, list(parts.values()), once


def compared(told, source, alias=None):
    """Hold the formulas in a text against a program: ([(formula, the line that has its name and gives something else)], [formulas that no line of the program works out]).
    alias: what other names in the program stand for."""
    try:
        out, parts, held = lines(source)
    except (SyntaxError, ValueError):
        return [], []
    own, absent, seen = names_in(told), [], []
    for name, words, tree in read(told):
        whole = [x for n, x in out if n and name and n.lower() == name.lower() and any(isinstance(m, ast.BinOp) for m in ast.walk(x))]
        if isinstance(tree, ast.Name):              # one name is only set to another
            continue
        formula = Formula(tree, alias, own)
        right = [formula.given_by(x, held) for x in whole]
        if not any(right) and not any(formula.given_by(x, held) for x in parts):
            absent.append(words)
        seen += [(words, name, x, good, formula.near(x)) for x, good in zip(whole, right)]
    differ = {}
    for words, name, x, _, near in sorted(seen, key=lambda s: -s[4]):              # a line that has the name, most of what goes into it, and gives none of the formulas for it
        line = f"{name} = {written(x)}"
        if near >= 0.5 and not any(good for _, n, y, good, _ in seen if n.lower() == name.lower() and y is x):
            differ.setdefault(line, (words, line))
    return list(differ.values()), absent


def twice(told, first, second, alias=None):
    """The formulas in a text that one program works out and another one as well, each under the names of the formula: nobody has to write them again."""
    there = []
    for source in (first, second):
        try:
            out, parts, held = lines(source)
        except (SyntaxError, ValueError):
            return []
        there.append(([*(x for _, x in out), *parts], held))
    own, both = names_in(told), []
    for _, words, tree in read(told):
        if not isinstance(tree, ast.Name) and len(names(tree)) > 1:
            formula = Formula(tree, alias, own)
            if all(any((formula.near(x) >= 0.5 or special(tree)) and formula.given_by(x, held) for x in some) for some, held in there):
                both.append(words)
    return both


def passed(arguments, line):
    """What a function was called with: {argument: what was given for it, without what only turns one unit into another}. Numbers and words are not among them."""
    try:
        call = next(n for n in ast.walk(ast.parse(line.strip())) if isinstance(n, ast.Call))
    except (SyntaxError, ValueError, StopIteration):
        return {}
    out = {}
    for name, x in [*zip(arguments, call.args), *((k.arg, k.value) for k in call.keywords)]:
        try:
            x = Change(units=True).visit(clean(x))
        except Unclear:
            continue
        if name in arguments and names(x):
            out[name] = written(x)
    return out


def instead(words, given):
    """What a formula looks like with other names in it, or "" if it cannot be read."""
    try:
        held = {n: clean(ast.parse(x, mode="eval").body) for n, x in given.items()}
        return written(Change(held=held).visit(Change(units=True).visit(clean(ast.parse(re.split(r"(?<![<>=!:])=(?!=)", words)[-1].strip().replace("^", "**"), mode="eval").body))))
    except (SyntaxError, ValueError, Unclear):
        return ""


def stands_for(column, name):
    """Does a formula mean this column by a name, because it has the same name or begins with it?"""
    return column.lower() == name.lower() or len(name) > 1 and column.lower().startswith(name.lower() + "_")


def rests(words):
    """The names that the right side of a formula needs, in the order in which they stand there."""
    return [n for n in dict.fromkeys(re.findall(r"(?<![\w.])[A-Za-z_]\w*", re.split(r"(?<![<>=!:])=(?!=)", words)[-1])) if n not in WORKS and n not in KNOWN]


def works(told):
    """The formulas of a text that work something out, and not only say in which field of a file it stands."""
    return [(name, words) for name, words, tree in read(told) if not (isinstance(tree, ast.Name) and "[" in words)]


def order(told, alias=None):
    """What has to be worked out before what, as the formulas in a text have it: [(names, do they depend on each other in a circle?)], the first ones first.
    alias: under which other name something goes into a formula."""
    needs, stands = {}, alias or {}
    for name, words in works(told):
        if name:
            needs.setdefault(name, set()).update(rests(words))
    after = {n: {m for x in on for m in (x, stands.get(x)) if m in needs and (m != n or x == n)} for n, on in needs.items()}

    def reach(n):
        seen, open_ = set(), [n]
        while open_:
            for m in after[open_.pop()] - seen:
                seen.add(m)
                open_.append(m)
        return seen
    far, out, done = {n: reach(n) for n in needs}, [], set()
    while len(done) < len(needs):
        for n in needs:
            ring = {m for m in far[n] if n in far[m]} | {n}
            if n not in done and far[n] - ring <= done:
                out.append(([m for m in needs if m in ring], n in far[n]))
                done |= ring
                break
    return out


def written(tree):
    return re.sub(r"\bf__(\w+)", r"\1", ast.unparse(ast.fix_missing_locations(tree)))
