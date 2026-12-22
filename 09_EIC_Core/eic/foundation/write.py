"""Turn a finished design into something that can be used: a Python module and its rules in words."""
import ast
import json
import re

from .systems import BOOL, FIXED, dump, reference, tree


def words(name):
    return re.sub(r"\W+", "_", name.strip()).strip("_").lower()


def module(system, titles=None):
    """A module with one class for the state each actor holds. A move is refused, with the reason, unless it may be made."""
    titles = titles or {}
    out = [f'"""{system.name}: the rules, checked by EIC before it was written.', "",
           "Each member keeps its own Records. A move is given the records of everyone who takes part in it.", '"""', "",
           f"DESIGN = {json.dumps(dump(system))!r}", "", "",
           "class Refused(Exception):", '    """The move may not be made now. The message is the condition that failed."""', "", ""]
    kinds = list(dict.fromkeys(s.index[s.held] for s in system.stores if s.held != FIXED))
    fixed = [s for s in system.stores if s.held == FIXED]
    for s in fixed:
        out += [f"def {s.name}({', '.join('k%d' % i for i in range(len(s.index)))}):", f"    return {_start(s, 'k0')}", "", ""]
    for kind in kinds:
        held = [s for s in system.stores if s.held != FIXED and s.index[s.held] == kind]
        out += [f"class {words(kind).title().replace('_', '')}Records:", f'    """What one {kind} keeps."""',
                "    def __init__(self, me):", "        self.me = me"]
        out += [f"        self.{s.name} = {{}}" for s in held]
        for s in held:
            rest = [f"k{i}" for i in range(len(s.index)) if i != s.held]
            out += ["", f"    def get_{s.name}(self{''.join(', ' + r for r in rest)}):",
                    f"        return self.{s.name}.get(({''.join(r + ', ' for r in rest)}), {_start(s, 'self.me')})"]
        out += ["", ""]
    for m in system.moves:
        if not m.by:
            continue
        given = [p for p, _ in m.params]
        out += [f"def {titles.get(m.name, words(m.name))}({', '.join(given)}):",
                f'    """Made by {" and ".join(m.by)}. {", ".join(m.by)}: records. Others: names."""']
        for i, a in enumerate(m.by):
            out += [f"    if {a}.me == {b}.me:\n        raise Refused('two different members are needed')"
                    for b in m.by[:i] if m.kinds[a] == m.kinds[b]]
        for f in m.needs:
            out += [f"    if not ({_code(system, m, tree(f))}):", f"        raise Refused({f!r})"]
        for i, (_, f) in enumerate(m.sets):
            out.append(f"    v{i} = {_code(system, m, tree(f))}")
        for i, (target, _) in enumerate(m.sets):
            name, where = reference(tree(target))
            s = system.store(name)
            rest = "".join(_who(m, w) + ", " for j, w in enumerate(where) if j != s.held)
            out.append(f"    {where[s.held]}.{name}[({rest})] = v{i}")
        out += ["", ""]
    return "\n".join(out).rstrip() + "\n"


def _start(s, holder):
    return {"empty": "False" if s.value == BOOL else "None", "all": "True", "first": "0", "one": f"{holder} == 0"}[s.start]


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
        if s.held == FIXED:
            return f"{name}({', '.join(_who(m, w) for w in where)})"
        return f"{where[s.held]}.get_{name}({', '.join(_who(m, w) for i, w in enumerate(where) if i != s.held)})"
    if isinstance(node, ast.UnaryOp):
        return f"(not {_code(system, m, node.operand)})"
    if isinstance(node, ast.BoolOp):
        return "(" + (" and " if isinstance(node.op, ast.And) else " or ").join(_code(system, m, v) for v in node.values) + ")"
    word = "==" if isinstance(node.ops[0], ast.Eq) else "!="
    return f"({_code(system, m, node.left)} {word} {_code(system, m, node.comparators[0])})"
