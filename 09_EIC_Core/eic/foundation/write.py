"""Turn a finished design into something that can be used: a Python module and its rules in words."""
import ast
from dataclasses import replace
import json
import keyword
import re

from .systems import BOOL, FIXED, NOBODY, SIGNS, dump, reference, references, top, tree


WORLD = "world"


def words(name):
    """A name Python can use. One that Python keeps for itself, such as "return", gets a mark behind it."""
    name = re.sub(r"\W+", "_", name.strip()).strip("_").lower()
    return name + "_" if keyword.iskeyword(name) else name


def module(system, titles=None):
    """A module with one class for the state each actor holds. A move is refused, with the reason, unless it may be made."""
    titles = titles or {}
    out = [f'"""{system.name}: the rules, checked by EIC before it was written.', "",
           "Each member keeps its own Records. A move is given the records of everyone who takes part in it.", '"""', "",
           f"DESIGN = {json.dumps(dump(system))!r}", "", "",
           "class Refused(Exception):", '    """The move may not be made now. The message is the condition that failed."""', "", ""]
    kinds = list(dict.fromkeys(s.index[s.held] for s in system.stores if isinstance(s.held, int)))
    fixed = [s for s in system.stores if s.held == FIXED]
    begins = "self.began_as" if any(m.copies for m in system.moves) else "self.me"      # a copy also takes over how the other began
    for s in fixed:
        out += [f"def {s.name}({', '.join('k%d' % i for i in range(len(s.index)))}):", f"    return {_start(s, ['k%d' % i for i in range(len(s.index))])}", "", ""]
    for kind in kinds:
        held = [s for s in system.stores if isinstance(s.held, int) and s.index[s.held] == kind]
        out += [f"class {words(kind).title().replace('_', '')}Records:", f'    """What one {kind} keeps."""',
                "    def __init__(self, me):", "        self.me = me"] + (["        self.began_as = me"] if begins != "self.me" else []) + (["        self.now = 0"] if any(s.runs for s in held) else [])
        out += [f"        self.{s.name} = {{}}" for s in held]
        for s in held:
            rest = [f"k{i}" for i in range(len(s.index)) if i != s.held]
            first = _start(s, [begins if i == s.held else 'k%d' % i for i in range(len(s.index))])
            if s.runs:
                out += ["", f"    def get_{s.name}(self{''.join(', ' + r for r in rest)}):", *_clock(s, "".join(r + ", " for r in rest), first)]
                continue
            out += ["", f"    def get_{s.name}(self{''.join(', ' + r for r in rest)}):",
                    f"        return self.{s.name}.get(({''.join(r + ', ' for r in rest)}), {_start(s, [begins if i == s.held else 'k%d' % i for i in range(len(s.index))])})"]
        out += ["", ""]
    world = [s for s in system.stores if s.held == NOBODY]
    if world:
        out += ["class World:", '    """What no member sees. Every move that changes it is given it."""', "    def __init__(self):"]
        out += [f"        self.{s.name} = {{}}" for s in world] + (["        self.now = 0"] if any(s.runs for s in world) else [])
        for s in world:
            names = [f"k{i}" for i in range(len(s.index))]
            if s.runs:
                out += ["", f"    def get_{s.name}(self, {', '.join(names)}):", *_clock(s, ", ".join(names) + ", ", _start(s, names))]
                continue
            out += ["", f"    def get_{s.name}(self, {', '.join(names)}):",
                    f"        return self.{s.name}.get(({', '.join(names)}, ), {_start(s, names)})"]
        out += ["", ""]
    records, world_too = {}, []
    for m in system.moves:
        if m.ticks or m.mishap:
            continue
        name, m = titles.get(m.name, words(m.name)), holders(system, m)
        records[name] = list(m.by)
        given = [p for p, _ in m.params] + ([WORLD] if touches(system, m) else [])
        world_too += [name] * touches(system, m)
        made_by = system.move(next(x.name for x in system.moves if titles.get(x.name, words(x.name)) == name)).by
        whose = f"{', '.join(m.by)}: records. Others: names." if m.by else "All are names."
        out += [f"def {name}({', '.join(given)}):", f'    """Made by {" and ".join(m.by)}. {whose}"""' if made_by else
                f'    """Nobody makes this: it happens. Call it when it has. {whose}"""']
        for i, a in enumerate(made_by):
            out += [f"    if {a}.me == {b}.me:\n        raise Refused('two different members are needed')"
                    for b in made_by[:i] if m.kinds[a] == m.kinds[b]]
        for f in m.needs:
            out += [f"    if not ({_code(system, m, tree(f))}):", f"        raise Refused({f!r})"]
        for i, (_, f) in enumerate(m.sets):
            out.append(f"    v{i} = {_code(system, m, tree(f))}")
            high = top(system.store(reference(tree(m.sets[i][0]))[0]).value)
            if high is not None:
                out += [f"    if not 0 <= v{i} <= {high}:", f"        raise Refused({m.sets[i][0] + ' has no room for that'!r})"]
        if m.copies:
            source, taker = m.copies
            out += [f"    {taker}.{a} = {source}.{a}" for a in ("began_as", "now") if a != "now" or any(s.runs for s in _held(system, m.kinds[source]))]
            out += [f"    {taker}.{s.name} = dict({source}.{s.name})" for s in _held(system, m.kinds[source])]
        for i, (target, _) in enumerate(m.sets):
            name, where = reference(tree(target))
            s = system.store(name)
            rest = "".join(_who(m, w) + ", " for j, w in enumerate(where) if j != s.held)
            keeper = WORLD if s.held == NOBODY else where[s.held]
            out.append(f"    {keeper}.{name}[({rest})] = " + (f"(v{i}, {keeper}.now)" if s.runs else f"v{i}"))
        out += ["", ""]
    out += [f"RECORDS = {records!r}          # whose records each of these is given; the rest are names", f"WORLD_TOO = {world_too!r}          # these are given the World as well, last", "", ""]
    if any(s.runs for s in system.stores):
        out += [f"AT_ONCE = {[titles.get(m.name, words(m.name)) for m in system.urgent]!r}", "", "", "def time_passes(*keepers):",
                '    """Call this once for each unit of time, with everyone\'s records' + (" and the World" if world else "")
                + ', after carrying out whatever in AT_ONCE can be carried out."""',
                "    for k in keepers:", "        if hasattr(k, 'now'):", "            k.now += 1", "", ""]
    return "\n".join(out).rstrip() + "\n"


def _clock(s, key, first):
    """A clock is kept as what it stood at and when that was."""
    return [f"        v, at = self.{s.name}.get(({key}), ({first}, 0))",
            f"        return " + (f"min(v + self.now - at, {top(s.value)})" if s.runs == "up" else "max(v - self.now + at, 0)")]


def _start(s, holder):
    return _first(s, holder)


def _first(s, names):
    if top(s.value) is not None:
        return str(s.start if type(s.start) is int else 0)
    if str(s.start).startswith("at:"):
        return f"{names[int(s.start[3:])]} == 0"
    return {"empty": "False" if s.value == BOOL else "None", "all": "True", "first": "0"}[s.start]


def holders(system, m):
    """The move with everyone whose records it reads or changes. For what nobody makes, that is whoever keeps them."""
    if m.by:
        return m
    used = [reference(tree(t)) for t, _ in m.sets] + [r for f in (*m.needs, *(f for _, f in m.sets)) for r in references(tree(f))]
    keep = {where[s.held] for name, where in used if isinstance((s := system.store(name)).held, int)} | set(m.copies)
    return replace(m, by=tuple(p for p, _ in m.params if p in keep))


def touches(system, m):
    """Whether a move changes or reads anything out in the world."""
    used = [reference(tree(t)) for t, _ in m.sets] + [r for f in (*m.needs, *(f for _, f in m.sets)) for r in references(tree(f))]
    return any(system.store(name).held == NOBODY for name, _ in used)


def _held(system, kind):
    return [s for s in system.stores if isinstance(s.held, int) and s.index[s.held] == kind]


def _who(m, name):
    return f"{name}.me" if name in m.by else name


def _code(system, m, node):
    if isinstance(node, ast.Constant):
        return repr(node.value)
    if isinstance(node, ast.Name):
        return _who(m, node.id)
    if isinstance(node, ast.Subscript):
        name, where = reference(node)
        s = system.store(name)
        if s.held == NOBODY:
            return f"{WORLD}.get_{name}({', '.join(_who(m, w) for w in where)})"
        if s.held == FIXED:
            return f"{name}({', '.join(_who(m, w) for w in where)})"
        return f"{where[s.held]}.get_{name}({', '.join(_who(m, w) for i, w in enumerate(where) if i != s.held)})"
    if isinstance(node, ast.UnaryOp):
        return f"(not {_code(system, m, node.operand)})"
    if isinstance(node, ast.BoolOp):
        return "(" + (" and " if isinstance(node.op, ast.And) else " or ").join(_code(system, m, v) for v in node.values) + ")"
    if isinstance(node, ast.BinOp):
        return f"({_code(system, m, node.left)} {'+' if isinstance(node.op, ast.Add) else '-'} {_code(system, m, node.right)})"
    return f"({_code(system, m, node.left)} {SIGNS[type(node.ops[0])]} {_code(system, m, node.comparators[0])})"
