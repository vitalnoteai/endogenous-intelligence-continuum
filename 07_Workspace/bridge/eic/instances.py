"""The worked examples that stand in a request, and the case that is left open.

People often do not say a rule, they show it: three names written the other way round, and a fourth to be done in the same way.
Whoever only reads such a request as a question has to guess what the examples prove. So a program looks for the pattern
itself: two labels that take turns, or arrows, with the last answer left empty. What it finds is handed to those parts of EIC
that search for the rule behind examples and test it on every one of them.
"""
import re
from collections import Counter

LABEL = re.compile(r"(?:(?<=\n)|(?<=\n[*>\-•] )|(?<=[ \t]))[*_]{0,2}(?P<name>[A-Za-z][A-Za-z]*(?: [A-Za-z]+){0,2}?) ?#?(?P<n>\d{0,3}|[A-Z]?)[*_]{0,2} ?[:=][*_]{0,2}(?=\s|$)")
ARROW = re.compile(r"[ \t]*(?:-{1,2}>|={1,2}>|→|⇒|↦|⟶)[ \t]*")
OPEN = re.compile(r"[\s?…._*()\[\]_-]*")         # an answer that is left to be given
MOST = 40                                       # examples that are taken over


def cases(text):
    """{"examples": [(what was given, what came out)], "asked": the open case, "said": what else the request says}, or None if a request shows no such pattern."""
    found = [f for f in (labelled(text), pointed(text)) if f]
    return max(found, key=lambda f: len(f["examples"])) if found else None


def controls(shown, turn=0):
    """Some of the examples, whose results are known: (those that whoever answers may see, those that are to be worked out together with the open case). With every turn it is others."""
    pairs = [tuple(pair) for pair in shown["examples"]]
    many = min(3, (len(pairs) + 3) // 4)
    held = {(len(pairs) - 1 - turn * many - i) % len(pairs) for i in range(many)}
    return [p for i, p in enumerate(pairs) if i not in held], [p for i, p in enumerate(pairs) if i in held]


def fits(result, examples):
    """Could this be a result of the same sort as those in the examples? Where every one of them is without letters, or begins or ends with the same sign, that is a part of what is asked for."""
    some, own = [str(out).strip() for _, out in examples], str(result).strip()
    if not own or not some or not all(some):
        return True
    sign = lambda c: c if not c.isalnum() else ""
    edges = all(len(there := {sign(s[at]) for s in some}) > 1 or there == {""} or sign(own[at]) in there for at in (0, -1))
    return edges and (any(re.search(r"[^\W\d_]", s) for s in some) or not re.search(r"[^\W\d_]", own))


def labelled(text):
    """Two labels that take turns, such as Input 1: … Output 1: …, and a last one with nothing behind it. If that one is missing altogether, the request has to speak of what stands behind it, as in "predict the output"."""
    text = "\n" + text
    said = [(m.start(), m.end(), " ".join(m["name"].lower().split())) for m in LABEL.finditer(text)]
    often = Counter(name for _, _, name in said)
    said = [s for s in said if often[s[2]] > 1]
    best = None
    for one in dict.fromkeys(name for _, _, name in said):
        for two in dict.fromkeys(name for _, _, name in said if name != one):
            pairs, open_, at, spans = [], None, None, []          # at: what was given last and has no answer yet
            for (start, end, name), after in zip(said, [*(s[0] for s in said[1:]), len(text)]):
                held = piece(text[end:after])
                if name in (one, two):
                    spans.append((start, text.index(held, end) + len(held) if held and held in text[end:after] else end))
                if name == one:
                    at = held
                elif name == two and at:
                    if held:
                        pairs.append((at, held))
                    else:
                        open_ = at                      # the place for its answer is there, and nothing stands in it. In a conversation the last word is not followed by one
                    at = None
            if at and not open_ and len(pairs) > 1:
                open_ = at if re.search(rf"\b{re.escape(two)}s?\b", around(text, spans), re.I) else None
            if open_ and len(pairs) > 1 and (best is None or len(pairs) > len(best["examples"])):
                best = {"examples": pairs[:MOST], "asked": open_, "said": around(text, spans)}
    return best


def around(text, spans):
    """What a text says outside of its examples."""
    out, at = [], 0
    for start, end in spans:
        out.append(text[at:start])
        at = max(at, end)
    return re.sub(r"\s*\n\s*", "\n", "\n".join([*out, text[at:]])).strip()


def pointed(text):
    """Lines with an arrow in them: what was given on its left, what came out on its right."""
    pairs, open_, said = [], None, []
    for line in text.split("\n"):
        if not ARROW.search(line):
            said.append(line)
        for part in apart(line) if len(ARROW.findall(line)) > 1 else [line]:
            sides = ARROW.split(part.strip(" \t*•`"))
            if len(sides) != 2 or not (left := bare(sides[0])):
                continue
            if OPEN.fullmatch(sides[1]):
                open_ = left
            else:
                pairs.append((left, bare(sides[1])))
    return {"examples": pairs[:MOST], "asked": open_, "said": re.sub(r"\s*\n\s*", "\n", "\n".join(said)).strip()} if open_ and len(pairs) > 1 else None


def piece(text):
    """What stands behind a label: up to the first empty line, or nothing if the line is empty or holds only a sign that something is to be put in."""
    lines = text.split("\n")
    first = lines[0].strip()
    if not first:
        rest = "\n".join(lines[1:]).split("\n\n")[0]        # a table or a grid begins on the next line
        return "" if not lines[1:] or not lines[1].strip() or OPEN.fullmatch(rest) else bare(rest)
    whole = text.split("\n\n")[0]
    return "" if OPEN.fullmatch(whole) else bare(whole)


def bare(text):
    """Without the marks that only surround it."""
    text = "\n".join(line.rstrip() for line in text.strip("\n").split("\n")).strip()
    return text[1:-1] if len(text) > 2 and text[0] == text[-1] and text[0] in "`\"" and text.count(text[0]) == 2 else text


def apart(line):
    """The parts of a line that names several examples one after the other, without cutting through a list in brackets."""
    out, now, depth = [], "", 0
    for c in line:
        depth += (c in "([{") - (c in ")]}")
        if c in ",;" and depth <= 0 and ARROW.search(now):
            out.append(now)
            now = ""
        else:
            now += c
    return [*out, now]
