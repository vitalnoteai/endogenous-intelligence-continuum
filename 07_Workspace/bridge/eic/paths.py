"""Which ways a program really takes.

Whoever wrote a program sees what it prints and not what it does. When a drug has no effect at all, nobody raises the dose
before looking whether the line is in the vein. This looks: a condition that came out the same way every time it was asked,
the values it was asked about, and the lines behind it that nothing ever reached. Nothing here knows what the program is for.
"""
import ast

OFTEN = 10                          # how often a condition has to have been asked before "always" says anything
MOST = 3                            # what is worth telling at once
LEAVES = (ast.Continue, ast.Break, ast.Return, ast.Raise)
PLAIN = (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.Return, ast.Continue, ast.Break, ast.Raise, ast.Pass)


def blocks(tree):
    """Every list of statements, with the conditions in it."""
    for node in ast.walk(tree):
        for part in ("body", "orelse", "finalbody"):
            block = getattr(node, part, None)
            if isinstance(block, list):
                for i, s in enumerate(block):
                    if isinstance(s, ast.If) and s.body[0].lineno != s.lineno:
                        yield s, block[i + 1:]


def asked(source):
    """{line of a condition: the names it asks about}: what the sealed room is to keep an eye on."""
    try:
        return {s.lineno: sorted({n.id for n in ast.walk(s.test) if isinstance(n, ast.Name)}) for s, _ in blocks(ast.parse(source))}
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return {}


def number(x):
    return f"{x:.4g}" if isinstance(x, float) else str(x)


def taken(source, seen):
    """What stands out in the ways a program took. seen: {"lines": {line: how often}, "late": [lines first reached after counting had ended], "values": {line: {name: [least, most]}}}"""
    lines, late, values = {int(k): n for k, n in seen["lines"].items()}, set(seen["late"]), {int(k): v for k, v in seen["values"].items()}
    ran, text, found = lambda s: s.lineno in lines or s.lineno in late, source.split("\n"), []
    for s, after in blocks(ast.parse(source)):
        n, first = lines.get(s.lineno, 0), s.body[0]
        if n < OFTEN:
            continue
        rest = [*s.orelse, *(after if isinstance(s.body[-1], LEAVES) else [])]          # what is reached only if the condition does not hold
        missed = [x for x in rest if not ran(x)]
        if not ran(first):
            never, always = True, False
        elif rest:
            never, always = False, missed == rest
        else:
            never, always = False, isinstance(first, PLAIN) and first.lineno == first.end_lineno and first.lineno not in late and lines.get(first.lineno) == n
        lost = s.body if never else missed
        size = sum(isinstance(x, ast.stmt) for y in lost for x in ast.walk(y))
        if not always and not (never and size > 1):                 # a guard that never had to act is as it should be
            continue
        held = ", ".join(f"{k} was {number(a)}" if a == b else f"{k} was between {number(a)} and {number(b)}" for k, (a, b) in sorted(values.get(s.lineno, {}).items()))
        line = f"Line {s.lineno}, `{text[s.lineno - 1].strip()[:120]}`, was {'true every time' if always else 'never true'} ({f'at least {n}' if s.lineno in seen.get('closed', ()) else n} times{'; ' + held if held else ''})."
        if lost:
            where = f"line {lost[0].lineno}" if lost[0].lineno == lost[-1].end_lineno else f"lines {lost[0].lineno} to {lost[-1].end_lineno}"
            line += f" So {where} never ran: `{text[lost[0].lineno - 1].strip()[:100]}`{' and what follows' if len(lost) > 1 else ''}."
        found.append((always, size, line))
    return [line for *_, line in sorted(found, key=lambda t: (-t[0], -t[1]))[:MOST]]
