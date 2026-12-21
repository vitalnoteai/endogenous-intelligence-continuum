"""Typed observations, source precedence and a non-executing measurement interpreter."""
import ast
import csv
import hashlib
import io
import json
import operator
import re
from datetime import date


def ensure(condition, reason):
    if not condition:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode()


def text_id(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fingerprint(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def number(value):
    ensure(type(value) is int and abs(value) <= 10**12, "A numeric value is outside the measurement range.")
    return value


def cell(text):
    text = text.strip()
    if text in ("", "?"):
        return None
    if re.fullmatch(r"-?\d{1,13}", text):
        return number(int(text))
    ensure(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", text), "Unrecognized or unsafe table value.")
    return text


def tables(files):
    rows, fields = {}, set()
    for name in sorted(files):
        if not name.endswith(".csv"):
            continue
        reader = csv.reader(io.StringIO(files[name].lstrip("\ufeff")), strict=True)
        header = [x.strip() for x in next(reader, [])]
        ensure("id" in header and len(header) == len(set(header)) and
               all(re.fullmatch("[a-z][a-z0-9_]{0,47}", h) for h in header), "Check headers in " + name)
        fields.update(header)
        seen = set()
        for line in reader:
            if not line:
                continue
            ensure(len(line) == len(header), "Incomplete observation in " + name)
            data = dict(zip(header, map(cell, line), strict=True))
            key = data["id"]
            ensure(type(key) is str and key not in seen, "Missing or repeated id in " + name)
            seen.add(key)
            row = rows.setdefault(key, {})
            for column, value in data.items():
                ensure(value is None or row.get(column) in (None, value),
                       f"Conflicting evidence for {key} in {column}.")
                if row.get(column) is None:
                    row[column] = value
        ensure(seen == rows.keys(), "The tables need matching ids.")
    ensure(0 < len(rows) <= 80 and len(fields) <= 32, "Provide compatible tables within the project limits.")
    ensure(len({key.casefold() for key in rows}) == len(rows), "Ids must be distinct ignoring case.")
    ensure(all(row.keys() == fields for row in rows.values()), "The tables need matching ids.")
    for field in fields:
        types = {type(r[field]) for r in rows.values() if r[field] is not None}
        ensure(len(types) <= 1, "Mixed types in " + field)
    return rows, fields


def arrows(files, rows):
    pairs = set()
    for name, content in sorted(files.items()):
        if name.endswith(".dot"):
            for line in content.splitlines():
                line = line.strip().rstrip(";")
                if not line or line.startswith(("#", "//")) or line in ("{", "}") or re.fullmatch(
                        r"digraph(?:\s+\w+)?\s*\{", line):
                    continue
                ends = [x.strip().strip('"') for x in line.split("->")]
                ensure(len(ends) == 2 and all(x in rows for x in ends) and ends[0] != ends[1],
                       "Malformed or unknown diagram edge in " + name)
                pairs.add(tuple(ends))
    return pairs


MATH = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
RELATION = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt,
            ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne}


def measure(node, row):
    """Interpret only bounded integers, field reads and listed operators. No Python execution."""
    if isinstance(node, ast.Name):
        return number(row[node.id])
    if isinstance(node, ast.Constant):
        return number(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -number(measure(node.operand, row))
    if isinstance(node, ast.BinOp) and type(node.op) in MATH:
        a, b = (number(measure(x, row)) for x in (node.left, node.right))
        return number(MATH[type(node.op)](a, b))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        f = {"abs": abs, "min": min, "max": max}.get(node.func.id)
        ensure(f and len(node.args) == (1 if f is abs else 2), "Unknown measurement function.")
        return number(f(*(number(measure(x, row)) for x in node.args)))
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in RELATION:
        return RELATION[type(node.ops[0])](number(measure(node.left, row)),
                                            number(measure(node.comparators[0], row)))
    raise ValueError("Use integer arithmetic and named measurements in specifications.")


def specifications(files, fields):
    rules = []
    for name, content in sorted(files.items()):
        if not name.endswith(".spec"):
            continue
        for raw in content.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            match = re.fullmatch(r"(?:require\s+|([a-z][a-z0-9_]{0,47})\s*=\s*)(.+)", line)
            ensure(match and len(line) < 512, "Invalid measurement specification in " + name)
            target, expression = match.groups()
            ensure(target not in fields, "A measurement cannot replace an observation.")
            node = ast.parse(expression, mode="eval").body
            nodes = list(ast.walk(node))
            names = {x.id for x in nodes if isinstance(x, ast.Name)}
            names -= {x.func.id for x in nodes if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}
            ensure(names and len(nodes) <= 64 and len(rules) < 64, "Check specification size or inputs.")
            ensure(isinstance(node, ast.Compare) == (target is None), "A requirement must compare two quantities.")
            if target:
                fields.add(target)
            rules.append((target, names, node, name, line))
    ensure(len(fields) <= 32, "Too many columns after measurements.")
    return rules


def materialize(rows, rules, trace):
    blocked = set()
    done = set(next(iter(rows.values())))
    pending = list(rules)
    while pending:
        rule = next((r for r in pending if r[1] <= done), None)
        ensure(rule is not None, "Missing or circular measurement inputs.")
        target, names, tree, source, text = rule
        pending.remove(rule)
        for key, row in rows.items():
            result = measure(tree, row)
            if target:
                row[target] = number(result)
            elif result is False:
                blocked.add(key)
        if target:
            done.add(target)
        trace["measurements"].append(dict(source=source, text=text, reads=sorted(names), field=target))
    return blocked


def authorities(files, added):
    for name, contents in sorted(files.items()):
        if not name.endswith((".txt", ".md")):
            continue
        headers, prose = {}, []
        for line in contents.splitlines():
            raw = line.strip()
            if raw and not raw.startswith("#"):
                pair = re.fullmatch(r"(Priority|Date)\s*:\s*(.*)", raw, re.I)
                if not pair:
                    prose.append(line)
                    continue
                key, value = pair.groups()
                key = key.lower()
                ensure(key not in headers, "Conflicting metadata for " + name)
                headers[key] = int(value) if key == "priority" else date.fromisoformat(value).toordinal()
        yield name, "\n".join(prose), (2 if name in added else 0, headers.get("priority", 0),
                                      headers.get("date", 0))


def intake(packet, out):
    revised = "change" in packet
    ensure(set(packet) == ({"goal", "files", "change", "added", "previous"} if revised else {"goal", "files"}),
           "Supply only a goal and source files or a complete revision.")
    added = packet.get("added", {})
    ensure(type(packet["files"]) is dict and type(added) is dict, "Files must be a collection of named texts.")
    files = {**packet["files"], **added}
    ensure(len(files) <= 24 and all(re.fullmatch(r"[A-Za-z0-9_][\w.-]{0,71}\.(?:csv|dot|txt|md|spec)", n)
                                    for n in files), "Check file names and extensions.")
    source = {**files, "@goal": packet["goal"]}
    if revised:
        source["@change"] = packet["change"]
    ensure(all(type(s) is str for s in source.values()) and
           sum(len(s.encode()) for s in source.values()) <= 96*1024, "Project text exceeds the input limit.")
    out["sources"] = {name: text_id(value) for name, value in source.items()}
    ensure(packet["goal"].strip(), "Provide a written goal.")
    if revised:
        previous = packet["previous"]
        original = dict(goal=packet["goal"], files=packet["files"])
        ensure(type(previous) is dict and previous.get("request") == fingerprint(original)
               and previous.get("previous") is None and previous.get("status") in ("delivered", "held"),
               "The previous result belongs to another request.")
        ensure(packet["change"].strip() or added, "An amendment needs new information.")
        out["trace"]["replaced"] = sorted(added.keys() & packet["files"].keys())
    messages = list(authorities(files, added)) + [("@goal", packet["goal"], (1, 0, 0))]
    if revised:
        messages.append(("@change", packet["change"], (3, 0, 0)))
    return files, sorted(messages, key=lambda x: x[2], reverse=True)
