"""What earlier work leaves behind for later requests.

Four things last. Cases: requests whose right answer is known, recalled for requests like them. Lessons: when an answer turns
out wrong, EIC works out why, and keeps what it should do differently. Tools: a program that solved a request is made general,
works under supervision at first, and stands on its own once it has solved requests it was not made from; and where worked
examples exist, the rule behind them is written down as a program and tried on examples it was not shown. Records: how often each way of going about a kind of work
has led to a right result. All of them keep a score and lose their standing when they fail.
"""
import ast
import json
import re
from collections import Counter
from difflib import SequenceMatcher, unified_diff
from keyword import iskeyword
from math import exp, log
from time import time

from . import backwards as B, instances, program as P, sources as Q, thoughts as T
from .understand import words

TRIES = 4                           # programs written for one state of the evidence before EIC goes on without a rule
PASSES = 2                          # requests it was not made from that a tool has to solve before it stands on its own
SHOWN = 5                           # examples the writer of a rule sees. It is tested on all of them
SLACK = 0.05                        # how far from an answer that a person accepted another number may lie without contradicting it
STORY = 600                         # letters from which on two requests may be alike for the story around them and not for what is asked
WORSE, ALARM = 2.0, 3.0             # early warning: how much larger the odds of a mistake would have become, and how strongly the outcomes have to speak for it, as a logarithm: 3.0 is 20 to 1
NEAR = 0.3                          # share of its rare words that a request must have in common with an earlier one to be reminded of it

RULE = """You are one part of EIC, a system that works things out and checks them.

Your part: find the rule behind worked examples and write it down as a Python function `solve(request)`. It gets the full text of a request and returns the right answer as text, written exactly as in the examples.
It runs without files, network or input. Available: the standard library for computing, numpy, scipy, sympy.
It will be tried on requests you do not see, so take everything from the text of the request and never list the examples in the program. If the request states its own rule or shows its own cases, the program has to work that out from the text.
Think first in two or three sentences about what the rule is, then give the program in one ```python block.
"""

REFLECT = """Your part: the <answer> turned out wrong. Find out where it went wrong, and write down what to do differently next time with requests like it. The lesson has to be general: it must hold for other requests of this kind and must not give away this answer. Reply in JSON:
why: what went wrong, in one sentence
lesson: what to do next time, in one or two sentences. If a program has shown how the right answer comes about, name the formula with its constants, or the rule, word for word
"""


APART = """Your part: find out what decided it. Two programs did the same work, and both were measured in the same way against the same data. 0 would be perfect, and 1 is what a plain guess gets. {both}
Reply with these two parts and nothing else:
WHY: in one sentence, which step goes wrong in the worse one, and what it does there instead of what it should.
LESSON: in one or two sentences, for somebody who has similar work to do with other data: what to do at such a step, and what never to do. No names from these programs.
"""
OTHER = """The <better> one reads {good:.2g}, and the <worse> one {bad:.2g}.
Much is different in them, and most of it does not matter. Take the worse one, go through it step by step with a single case in your mind, and look for the step that makes it fail. Then see what the better one does there."""
SAME = """It is one program before and after a change. Before, it read {bad:.2g}, and now it reads {good:.2g}. <better> is how it stands now. <changed> shows what was changed: lines with a minus went, and lines with a plus came.
Some of these changes make no difference. Take each by itself, think of what it does to a case that went wrong before, and find the one that decided it."""

VALUES = """Your part: say what people use for exactly this, and write down the values that it rests on. The <answer> turned out wrong, so think of other ways as well. Reply in JSON:
knows: which formula, rule or definition people use for exactly what is asked, in one to three short sentences and with its constants. If there are several versions, name them all with their constants
values: the numbers from the request that it rests on, the most important first, and nothing that has nothing to do with it. If people work it out in another way for one group than for others, such as for women, say as well whether this case belongs to that group. One to seven, each with
  name: a short name such as heart_rate
  what: what it is and in which unit, in at most ten words
  value: the number itself. For something that is there or is not there 1 or 0{used}"""

USED = """
Earlier requests of the same kind rested on these. Use the same names and units again wherever they fit, so that a program can lay the requests side by side:
{names}"""

EXPLAIN = """Your part: find out which calculation leads to the right answer. The <answer> turned out wrong, and the right one is {right}. What you know about it: {knows}
The values have these names:
{values}
{found}Reply in JSON:
pick: {pick}
ways: one to five calculations, the likeliest first, that really differ. Each with
  does: what is done and why, in at most fifteen words
  formula: one Python expression with the names of the values, such as "a + 0.5 * (b - 40)". Also there: sqrt, cbrt, log, log10, exp, floor, ceil, min, max, round, pi. If you know the form of a formula but are not sure of a constant in it, write c for that one constant, and the program works out what it has to be
A program works all of them out and sees which ones give {right}."""

SHORT = """A program has looked for short calculations that give {right}. Most of them do so by accident:
{gave}
"""

NONE_OF_THEM = """None of them gives {right}:
{gave}
Which comes nearest, and what accounts for the rest? Reply in the same JSON form with other ways that have not been tried yet."""

LAW = """{asks}: {formula}, with {names}. A program found this by calculating backwards from what turned out to be right, and it gives the right answer in {right} of {n} cases.{but} These had {span}, so be less sure of it where this is different."""
BUT = """ It does not fit where {values} and {right} was right: either a value was read wrongly there, or something else holds for such a case."""


def agrees(got, right):
    """Does a program's answer say what the example says? Written answers are compared as texts, numbers as numbers."""
    if got is None:
        return False
    told, known = str(got).strip(), str(right).strip()
    if told == known:
        return True
    try:
        return abs(float(told) - float(known)) < 1e-9 and "." in told + known
    except ValueError:
        return False


def write_rule(model, rows, held, before, stop, seed=0, said=""):
    """A program for the rule behind examples, mended with the cases it gets wrong. rows and held: [(request, answer)]; it is never told about held. said: what the person who shows them says about them."""
    order = sorted(rows, key=lambda r: len(r[0]))[:SHOWN]
    shown, size = [], 0
    for q, a in order:
        size += len(q) + len(a)
        if shown and size > 3000:
            break
        shown.append((q, a))
    told = "\n\n".join(f"<request>\n{q}\n</request>\nRight answer: {a}" for q, a in shown)
    talk = [{"role": "system", "content": RULE}, {"role": "user", "content": (f"The person who shows these cases says: {said[:1200]}\n\n" if said else "") + told + ("\n\nIdeas that did not work:\n" + "\n".join(f"- {b}" for b in before) if before else "")}]
    best = None
    for attempt in range(3):
        said = model.say(talk, None, 1200, 0.2 if not seed and not attempt else 0.7, stop, 300, seed=seed * 11 + attempt)
        source = T.code_in(said)
        out = P.run(source, "solve", [(q,) for q, _ in rows], seconds=15)
        if not out["ok"]:
            wrong, right = out["error"], 0
        else:
            missed = [(q, a, v if ok else f"error: {v}") for (q, a), (ok, v) in zip(rows, out["values"]) if not (ok and agrees(v, a))]
            right = len(rows) - len(missed)
            wrong = "\n".join(f"<request>\n{q[:1200]}\n</request>\nRight answer: {a}\nYour program gave: {str(v)[:300]}" for q, a, v in missed[:3])
        found = {"program": source, "right": right, "of": len(rows), "idea": said.split("```")[0].strip()[:400]}
        if best is None or found["right"] > best["right"]:
            best = found
        if right == len(rows):
            tried = P.run(source, "solve", [(q,) for q, _ in held], seconds=15) if held else {"ok": True, "values": []}
            best["held right"] = sum(ok and agrees(v, a) for (ok, v), (_, a) in zip(tried.get("values", []), held)) if tried["ok"] else 0
            best["held"] = len(held)
            break
        talk = [*talk[:2], {"role": "assistant", "content": f"```python\n{source}\n```"}, {"role": "user", "content": f"It is right in {right} of {len(rows)} cases. It fails here:\n{wrong}\n\nFind out why, and give the whole corrected program."}]
    return best


def written(model, shown, before, stop, seed=0):
    """The rule behind the examples in a request, written as a program, and what it gives for the open case. Where there are more than two examples, one is kept back. A program that misses any of them says nothing, and neither does one that only lists them."""
    rows = [tuple(pair) for pair in shown["examples"]]
    seen, held = instances.controls(shown, seed) if len(rows) > 2 else (rows, [])
    out = write_rule(model, seen, held, before, stop, seed, shown.get("said") or "")
    ok, value = False, None
    if out["right"] == out["of"] and out.get("held right") == out.get("held") and not listed(out["program"], rows):
        ran = P.run(out["program"], "solve", [(shown["asked"],)], seconds=15)
        ok, value = ran["values"][0] if ran["ok"] else (False, None)
    return {**out, "answer": str(value).strip() if ok and value is not None else None}


def listed(source, rows):
    """Does a program hold the cases themselves in place of a rule?"""
    held = {n.value.strip() for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    return any(given.strip() in held for given, _ in rows if len(given.strip()) > 1)


def as_program(formula, values):
    """A formula as a program of its own, with the values of one request."""
    there = {n.id for n in ast.walk(ast.parse(formula, mode="eval")) if isinstance(n, ast.Name)}
    known = sorted(there & (B.KNOWN.keys() - {"min", "max", "round", "abs"}))
    return "\n".join([*([f"from math import {', '.join(known)}", ""] if known else []), *(f"{n} = {x!r}" for n, x in values.items() if n in there), f"answer = {formula}"])


def as_tool(asks, formula, names):
    """A formula as a function that anybody can call: like a tool that was written by hand, with what each value means."""
    there = {n.id for n in ast.walk(ast.parse(formula, mode="eval")) if isinstance(n, ast.Name)}
    known, mine = sorted(there & (B.KNOWN.keys() - {"min", "max", "round", "abs"})), [n for n in names if n in there]
    name = "_".join(re.findall(r"[a-z][a-z0-9]*", asks.lower())[:7]) or "worked_out"
    head = f"from math import {', '.join(known)}\n\n\n" if known else ""
    source = f"{head}def {name}({', '.join(mine)}):\n    \"\"\"{T.shown(asks, 160)}\n\n" + "".join(f"    {n}: {names[n]}\n" for n in mine) + f"    \"\"\"\n    return {formula}\n"
    made = signature(source.replace("\\", ""))
    return {"name": made[0], "fields": made[1], "about": made[2], "said": made[3], "source": source.replace("\\", "")} if made else None


def fudged(formula, held, values):
    """Was a formula only made to fit? A round number has few digits, and one with many stands in the request or in a source. Whoever writes the numbers of this one case into it in place of their names has explained nothing."""
    parts = list(ast.walk(ast.parse(formula, mode="eval")))
    return not any(isinstance(n, ast.Name) and n.id in values for n in parts) or any(isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and B.digits(n.value) > 3 and f"{n.value:g}" not in held for n in parts)


def standing(passed, failed):
    """What a tool may do. Two passes let it stand on its own. After a failure it has to earn that again with more of them, and one that fails nearly half as often as it passes is given up."""
    return "withdrawn" if failed and passed <= 2 * failed else "qualified" if passed >= PASSES * (1 + 2 * failed) else "in training"


def strained(total, rate, good):
    """One step of the chart by which hospitals notice early that results are getting worse, long before the average shows it (a cumulative sum of the evidence that mistakes have become likelier). It never falls below nothing, so a good past does not hide a bad turn."""
    miss = min(0.95, max(0.02, 1.0 - rate))
    worse = WORSE * miss / (1.0 - miss + WORSE * miss)
    return max(0.0, total + (log((1.0 - worse) / (1.0 - miss)) if good else log(worse / miss)))


def failures(tool):
    return sum(c["passed"] is False for c in tool["body"]["cases"])


def line(most):
    return {"type": "string", "maxLength": most}


def told_wrong(answer, how, source):
    """The answer that was wrong, and how it was come by."""
    return T.tag("answer", T.shown(answer, 600 if source else 2000)), f"It came from this program:\n```python\n{source}\n```" if source and len(source) < 2500 else f"How it was come by:\n{how}"


def laid_out(model, request, answer, how, stop, source="", read="", before=()):
    """The values that a right answer rests on, and what is known about it: {"values", "names", "knows"}. Whoever writes this has only heard that the answer was wrong, so nothing in it is bent to fit the right one.
    source: the program that gave the wrong answer. read: what a reference work says about what was asked. before: [(names, values, right)] of earlier requests of this kind."""
    (wrong, came), used = told_wrong(answer, how, source), {n: f"{what} ({values.get(n):g})" for names, values, _ in before for n, what in names.items() if n in values}
    out = model.say(T.talk(request, VALUES.format(used=USED.format(names="\n".join(f"- {n}: {x}" for n, x in used.items())) if used else ""), read, wrong, came),
                    T.shape(knows=line(420), values={"type": "array", "minItems": 1, "maxItems": 7, "items": T.shape(name={"type": "string", "pattern": "^[A-Za-z][A-Za-z0-9_]{0,29}$"}, what=line(80), value={"type": "number"})}), 560, 0.1, stop)
    given = {v["name"]: v for v in out.get("values") or () if not iskeyword(v["name"]) and v["name"] not in B.KNOWN and v["name"] != "c"}
    return {"values": {n: v["value"] for n, v in given.items()}, "names": {n: " ".join(v["what"].split()) for n, v in given.items()}, "knows": T.shown(out.get("knows") or "", 420)}


def explained(model, request, held, answer, right, how, stop, source="", read="", before=()):
    """How a right answer comes about: {"idea", "program", "value", "formula", "bits"}, or {} if that was not found. held: the values that it rests on.

    First a program calculates backwards from all right answers of this kind that are known. If that proves nothing, the model says what it knows, and the program tries it out. A program decides, since whoever hears a result afterwards always finds a reason for it."""
    values, names, knows = held["values"], held["names"], held.get("knows") or ""
    cases, (wrong, came) = [*((v, r) for _, v, r in before), (values, right)], told_wrong(answer, how, source)
    goal, says = B.written(right), B.named(f"{knows} {read}")           # none of this was written by somebody who knew the right answer
    if not values or goal is None:
        return {}
    short = [(b, f) for b, f in B.best(cases, 12, stop, says) if B.fits(f, *cases[-1])]
    if len(cases) == 1:                             # one outcome proves nothing. What rests on all the values that matter comes first
        short.sort(key=lambda x: -sum(bool(re.search(rf"(?<!\w){n}(?!\w)", x[1])) for n in names))
    made = lambda formula, idea, bits: {"idea": T.shown(f"{idea}: {formula}", 300), "formula": formula, "program": as_program(formula, values), "value": B.worth(formula, cases[-1:])[1], "bits": round(max(bits, -99.0), 1)}
    if len(cases) > 1 and short and short[0][0] >= B.PROVED:
        return made(short[0][1], f"Calculated backwards from {len(cases)} right answer{'s' * (len(cases) > 1)}", short[0][0])
    form = T.shape(pick={"type": "integer", "enum": list(range(len(short) + 1))}, ways={"type": "array", "minItems": 1, "maxItems": 5, "items": T.shape(does=line(120), formula=line(160))})
    told = "\n".join(f"- {n}: {what} ({values[n]:g})" for n, what in names.items())
    gave = SHORT.format(right=right, gave="\n".join(f"{i}. {f}" for i, (_, f) in enumerate(short, 1))) if short else ""
    said, seen, free = T.talk(request, EXPLAIN.format(right=right, knows=knows, values=told, found=gave, pick="the number of the short calculation above that is just what people use for this, or 0 if none of them makes sense" if short else "0"), read, wrong, came), {}, f"{request['text']} {read}"
    for turn in range(2):                           # the next outcome says more than a third guess
        out = model.say(said, form, 600, (0.1, 0.6)[turn], stop, 300, seed=turn)
        if not out.get("ways"):
            break
        ways = [(w["does"], B.solved(w["formula"], cases)) for w in out["ways"]]
        if turn == 0 and 0 < (out.get("pick") or 0) <= len(short):
            ways.append((T.shown(knows, 160), short[out["pick"] - 1][1]))
        for does, formula in ways:
            value = B.worth(formula, cases[-1:])[1]
            if isinstance(value, float) and B.fits(formula, values, right) and not fudged(formula, free, values):
                return made(formula, does, B.worth(formula, cases, says)[0])
            seen[formula] = f"{value:.6g}" if isinstance(value, float) else value
        said = [*said[:2], {"role": "assistant", "content": json.dumps(out, ensure_ascii=False)}, {"role": "user", "content": NONE_OF_THEM.format(right=right, gave="\n".join(f"- {x} gives {value}" for x, value in seen.items()))}]
    return {}


def spanned(cases):
    """Between which values the cases lay from which something was learned. What was found on men alone may not hold for women."""
    known = {n: [v[n] for v in cases if n in v] for n in cases[-1]}
    return ", ".join(f"{n} {min(x):g} to {max(x):g}" if min(x) < max(x) else f"{n} always {x[0]:g}" for n, x in known.items())


def unsaid(lesson, right, options=None):
    """A lesson without the sentences that give away the answer of the request it was learned from: the right answer in its own words, what it says where there were answers to choose from,
    or its letter named as the one to take. What is left may be nothing.

    A debrief changes how the next patient is worked up. Nobody copies the last patient's diagnosis into the protocol. Whoever writes the lesson is told that it must not give the answer away,
    and of ten lessons that had passed their test, all ten held the answer of their own request or what it said, eight of them word for word: "The correct answer is …", "so choose D".
    The test was to answer that very request again with the lesson in hand, so each of them passed, and passing took the mistake out of the record of the way that had made it."""
    if not lesson or not right:
        return lesson
    options, name, plain = options or {}, str(right).strip().casefold(), lambda text: " ".join(re.findall(r"\w+", str(text).casefold()))
    label = name if name in options else next((mark for mark, said in options.items() if said == T.norm(right)), None)          # the letter of a choice, whether the letter was told or what it stands for
    forms = ({plain(right)} if name != label else set()) | ({plain(options[label])} if label else set())
    letter = re.compile(rf"(?<=\S\s)[(\[“\"']?{re.escape(label.upper())}[)\]”\"']?(?![\w’'-])") if label and label.isalpha() else None          # as a word of its own in capitals, and not the one a sentence begins with

    def gives(sentence):
        said = f" {plain(sentence)} "
        return any(f" {form} " in said for form in forms if form) or bool(letter and letter.search(sentence))
    return " ".join(s for s in re.split(r"(?<=[.!?])\s+", lesson.strip()) if not gives(s))


def reflect(model, request, answer, right, how, stop, remark=None):
    return model.say(T.talk(request, REFLECT, T.tag("answer", T.shown(answer, 3000)), f"How it was come by:\n{how}", f"The right answer: {right}" if right else "The right answer is not known, only that this one is wrong.", f"The person says: {T.shown(remark, 1000)}" if remark else ""),
                     T.shape(why={"type": "string", "maxLength": 240}, lesson={"type": "string", "maxLength": 320}), 220, 0.2, stop)


def told_apart(model, request, pair, stop):
    """What made one program better than another, worked out from the two of them. What whoever wrote them says of them mostly fits both. If one was made from the other, a program picks out what was changed."""
    (good, better), (bad, worse) = ((read, P.deeds(source)) for read, source in (pair["better"], pair["worse"]))
    after, before = better.split("\n"), worse.split("\n")
    grown = SequenceMatcher(None, before, after, autojunk=False).ratio() >= 0.6
    second = T.tag("changed", "\n".join(line for line in unified_diff(before, after, n=2, lineterm="") if not line.startswith(("---", "+++", "@@")))) if grown else T.tag("worse", T.shown(worse, 9000))
    said = str(model.say(T.talk({**request, "need": {}}, APART.format(both=(SAME if grown else OTHER).format(good=good, bad=bad)), T.tag("better", T.shown(better, 9000)), second), None, T.THOUGHT + 300, 0.2, stop, think=T.THOUGHT))
    parts = T.headed(said, "WHY", "LESSON")
    if len(parts) < 2 or not all(parts.values()):
        raise ValueError("nothing was named that decided it")
    return {k.lower(): T.brief(" ".join(x.split()), 500) for k, x in parts.items()}


def signature(source):
    """(name, parameters, first line of the docstring, whole docstring) of the function a program defines, or None."""
    try:
        made = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)]
    except (SyntaxError, ValueError):
        return None
    f = made[-1] if made else None
    if f is None or f.args.vararg or f.args.kwarg or not ast.get_docstring(f):
        return None
    said, free = ast.get_docstring(f), len(f.args.args) - len(f.args.defaults)
    return f.name, {a.arg: {"needed": i < free} for i, a in enumerate(f.args.args)} | {a.arg: {"needed": d is None} for a, d in zip(f.args.kwonlyargs, f.args.kw_defaults)}, said.split("\n")[0].strip(), said


def call(source, name, arguments, seconds=10):
    """What a tool returns for one set of arguments: (whether it worked, value or error)."""
    out = P.run(f"{source}\n\ndef eic_call(arguments):\n    return {name}(**arguments)", "eic_call", [(arguments,)], seconds)
    return tuple(out["values"][0]) if out["ok"] else (False, out.get("error"))


def make_tool(model, request, program, value, stop):
    """Make a program general. For the request it was made from it still has to give the same, and where it does not it is mended."""
    drafts, wrong = T.generalize(model, request, program, stop), None
    while True:
        try:
            source, arguments = drafts.send(wrong)
        except StopIteration:
            return {"why": wrong}
        made = signature(source)
        if not made or arguments is None:
            wrong = "There has to be one Python function with a docstring in one block, and one JSON object with its arguments in another."
            continue
        name, fields, about, said = made
        ok, own = call(source, name, arguments)
        if ok and T.same(own, value):
            return {"name": name, "fields": fields, "about": about, "said": said, "source": source}
        wrong = (f"It gives the right result in another form: it returns {str(own)[:300]} where the program printed {str(value)[:300]}. Return exactly what the program printed, the same text line for line."
                 if ok and T.alike(T.brief(own), T.brief(value)) else f"With the arguments {json.dumps(arguments, ensure_ascii=False)[:300]} it gives {str(own)[:300]} and not {str(value)[:300]}.")


def try_real(model, tool, request, right, use, stop):
    """A tool on a request whose right answer is known. Several answers may be right, so a different one is put to a test that was written from the request alone."""
    out = use(model, request, tool, "what the request asks for", stop)
    if out.get("error"):
        return {"passed": False, "result": None, "why": out["error"]}
    mine, passed = T.brief(out["value"]), None
    if T.alike(mine, right, T.choices(request["text"])):
        passed = True
    elif request["status"] == "confirmed" and T.within(mine, right, SLACK):
        passed = None                       # somebody called EIC's own answer right, and did not say how closely they looked. This is no proof against a result beside it
    else:
        holds = dict(zip(("mine", "right"), T.prove(model, request, [mine, right], stop)["holds"] or (None, None)))
        passed = holds["mine"] if holds["right"] and holds["mine"] is not None else False
    return {"passed": passed, "result": mine}


class Experience:
    """The controller's side: when to look for a rule, when to think over a mistake, and what to recall for a request."""

    def __init__(self, thinking):
        self.thinking, self.mind, self.state = thinking, thinking.mind, thinking.state

    # ---- rules, for kinds of request with worked examples

    def rule(self, kid):
        """The program in service for a kind of request, or None."""
        held = self.state.find("tool", "kind=? AND status IN ('qualified','provisional')", (kid,), "seq DESC", 1)
        return held[0] if held else None

    def tried(self, kid):
        """How many programs were written for what is known now, and the ideas behind them."""
        from .mind import Brief
        held, mark = self.state.memo(f"rules:{kid}") or {}, list(Brief.mark(self.state, kid))
        return held if held.get("mark") == mark else {"mark": mark, "n": 0, "ideas": [], "best": None}

    def trying(self, kid):
        """Is there still a chance of a rule that has not been taken?"""
        return self.rule(kid) is None and self.tried(kid)["n"] < TRIES

    def recurring(self, most=8):
        """Kinds of request that came up again and again and whose right answers are known, the latest first: worth a rule, though nobody waits for one."""
        with self.state.lock:
            return [r[0] for r in self.state.db.execute("SELECT kind FROM evidence WHERE valid=1 AND kind IS NOT NULL GROUP BY kind HAVING count(*)>=3 ORDER BY max(seq) DESC LIMIT ?", (most,))]

    def mastered(self, kid):
        """Is there nothing left to find out about a kind of request? Its last two outcomes were right, or a tool that was made for it stands on its own."""
        past = self.state.find("request", "kind=? AND status IN ('confirmed','refuted')", (kid,), "seq DESC", 2)
        return len(past) == 2 and all(p["status"] == "confirmed" for p in past) or any(t["status"] == "qualified" for t in (self.fitting(past[0]) if past else ()))

    def proposals(self, model, served=False):
        """Rules to write for what somebody waits for and, in time for study, for what EIC wants to do better. served: somebody waits for something else just now.

        No elective list is begun while the trauma call is running, and whoever books the theatre reads the same board as whoever clears it. Here the two did not.
        A kind of request that was marked as worth a better method was offered for a rule whenever there was time for study, give_way called that off because somebody
        was waiting, and at the next pass it was offered again. Begun and called off three times a second, it kept the language model from the person: in each of the
        first five requests of a practice round the look-up they had ordered began more than 80 seconds after the first answer was written, at the second the time
        for study ran out."""
        asked = [k for k in self.mind.unsolved() if not self.mind.set_by_itself(k)]          # what is behind the examples in a request is weighed among the other tests for that request
        quiet = self.mind.restless() and not asked and not self.mind.yielding()
        for kid in self.mind.each([*asked, *([k for k in self.recurring() if self.rule(k) is None and self.mind.ability(k) is None] if quiet else [])], str):
            rows = self.state.examples(kid)
            if len(rows) < 3:
                continue
            rule, left = self.rule(kid), self.mind.left(kid)
            if rule:
                for r in self.state.find("request", "kind=? AND status IN ('open','waiting')", (kid,), "deadline DESC, seq DESC", 6):
                    if not self.mind.busy("apply rule", r["id"]) and not ((r["basis"] or {}).get("rules tried") or {}).get(rule["id"]):
                        yield self.thinking.work("apply rule", r, lambda stop, r=r, rule=rule: P.run(rule["source"], "solve", [(r["text"],)], seconds=15), lambda out, r=r, rule=rule: self.applied(r["id"], rule, out), 0.3, worth=3.0)
                continue
            held = self.tried(kid)
            if held["n"] < TRIES and not self.mind.busy("hypothesize", kid) and (left or self.mind.restless() and not served) and not self.mastered(kid):
                train, aside = [(e["question"], e["answer"]) for e in rows if not e["withheld"]], [(e["question"], e["answer"]) for e in rows if e["withheld"]]
                if len(train) >= 2:
                    yield self.thinking.work("hypothesize", {"id": kid}, lambda stop, t=train, a=aside, h=held: write_rule(model, t, a, h["ideas"], stop, h["n"]), lambda out, kid=kid, h=held: self.hypothesized(kid, h, out),
                                             stage=str(held["n"]), worth=2.0 if left else 0.2)

    def hypothesized(self, kid, held, out):
        """A rule serves once it explains every example it was made from and every one it was not shown."""
        from .mind import Brief
        whole = out is not None and out["right"] == out["of"]
        passed = whole and out["held right"] == out["held"]
        with self.state.together():
            if list(Brief.mark(self.state, kid)) != held["mark"]:
                return False                    # more is known by now, so it is tried again on that
            if passed:
                kind = self.state.get("kind", kid)
                self.state.add("tool", kind=kid, name="solve", about=kind["title"], source=out["program"], status="qualified" if out["held"] >= 2 else "provisional", passed=out["held right"], tested=out["held"],
                               made=out["of"], words=kind["words"], body={"idea": out["idea"]})
            ideas = [*held["ideas"], f"{out['idea'][:200]} (right in {out['right']} of {out['of']}{', but wrong for cases it was not shown' if whole and not passed else ''})"][-4:]
            best = max((b for b in (held["best"], out) if b), key=lambda b: b["right"])
            self.state.memo(f"rules:{kid}", {**held, "n": held["n"] + 1, "ideas": ideas, "best": {k: best[k] for k in ("program", "right", "of", "idea")}})
        return passed

    def applied(self, rid, rule, out):
        ok, value = out["values"][0] if out["ok"] else (False, out.get("error"))
        with self.state.together():
            request, now = self.mind._request(rid), self.state.get("tool", rule["id"])
            if request["status"] not in ("open", "waiting") or now["status"] not in ("qualified", "provisional"):
                return False
            text = "" if value is None else str(value).strip()
            if not ok or not text or any(r["answer"].strip() == text for r in self.state.find("evidence", "kind=? AND question=? AND valid=0", (request["kind"], request["text"]))):
                self.state.amend("request", rid, "basis", **{"rules tried": {**((request["basis"] or {}).get("rules tried") or {}), rule["id"]: str(value)[:200]}})
                return False
            sure = round((3.4 + now["passed"] + 2 * now["right"]) / (4 + now["tested"] + 2 * (now["right"] + now["wrong"])), 3)
            basis = {"standing": "tested program", "tool": rule["id"], "method": now["body"].get("idea") or "A program EIC wrote from the examples.", "program": now["source"], "examples passed": now["made"], "examples withheld": now["tested"],
                     "right so far": now["right"], "wrong so far": now["wrong"], "ground": "tool", "result": text, "lines": [{"ground": "tool", "result": text, "for": True, "tool": rule["id"]}]}
            self.mind.answer(request, text, basis, sure, None, None if now["status"] == "qualified" else "Provisional: there were too few examples to test this program on cases it was not made from.")
        return True

    # ---- tools, made of programs that solved a request

    def tools(self, request, most=2):
        """Tools whose description comes near a request: those that stand on their own, and those that still work under supervision."""
        held = self.state.find("tool", "kind IS NULL AND status IN ('qualified','in training')")
        return [t for _, t in self.near(request["text"], held, lambda t: t["words"] or (), 0.12)[:most]]

    @staticmethod
    def same_story(request):
        """Was the kind of a request recognised only by a long story around it? That says nothing about what is asked, so it has to be understood first."""
        return str((request.get("meaning") or {}).get("recognised")).startswith("similar") and len(request["text"]) > STORY

    def fitting(self, request):
        """Tools that were made of a request of the same kind as this one, so that there is no need to think about whether they fit."""
        if not request["kind"] or self.same_story(request):
            return []
        kin = {p["id"] for p in self.state.find("request", "kind=?", (request["kind"],), "seq DESC", 60)}
        held = self.state.find("tool", "kind IS NULL AND status IN ('qualified','in training')", order="status='qualified' DESC, seq DESC")
        return [t for t in held if (t["body"] or {}).get("from") in kin][:2]

    def tool(self, name):
        return next(iter(self.state.find("tool", "kind IS NULL AND status IN ('qualified','in training') AND name=?", (name,), "seq DESC", 1)), None)

    def use(self, model, request, tool, what, stop):
        """Fill in what a tool needs from the request, and run it."""
        if tool is None:
            return {"error": "This tool is no longer in service."}

        def run(arguments):
            ok, value = call(tool["source"], tool["name"], arguments)
            if not ok:
                raise ValueError(value)
            return {"value": value}
        return T.fill_in(model, request, tool["body"]["said"], tool["body"]["fields"], what, run, stop)

    def studying(self, model):
        """While nobody waits: think over mistakes, make tools of programs that worked, and try them out under supervision, one case at a time.

        A new assay runs beside the method in service on the specimens of real patients until it has agreed often enough. Nobody licenses it, and nobody throws it out, on specimens that were made up at the bench.
        So a tool is tried on requests whose outcome a person has told, and after that every use of it on a new request counts once that request's outcome is known. Until then its word is worth no more than a fresh program's.
        EIC used to make up requests for a new tool and compare it with programs written for them. Of six that the language model made up, two never came, one repeated the request the tool was made from, one held no board,
        one could be read in two ways and one ran three minutes without a verdict. Two tools that were right were given up on them."""
        yield from self.reflecting(model)
        if not self.mind.restless() or self.mind.yielding() or any(w.action in ("make tool", "try tool", "tell apart") for w in self.mind.running.values()):
            return
        for n in self.mind.each(self.state.find("insight", "status IN ('unproved','qualified')", order="seq DESC", limit=8)):
            if n["body"].get("apart") and self.mind.able(n["id"]) and (r := self.state.get("request", n["request"])):
                yield self.thinking.work("tell apart", {"id": n["id"]}, lambda stop, n=n, r=r: told_apart(model, r, n["body"]["apart"][0], stop), lambda out, n=n: self.decided(n, out), worth=0.6)
                return
        trainees = list(self.mind.each(self.state.find("tool", "kind IS NULL AND status='in training'", order="seq DESC", limit=4)))
        for t in trainees:
            for p, right in self.known(t)[:1]:      # what really happened comes first
                yield self.thinking.work("try tool", {"id": t["id"]}, lambda stop, t=t, p=p, right=right: try_real(model, t, p, right, self.use, stop), lambda out, t=t, p=p: self.tried_on(t["id"], out, of=p["id"], request=p["text"]), worth=0.6)
                return
        done = set(self.state.memo("made of") or ())
        for f in self.state.find("finding", "way IN ('compute','found out') AND status='found'", order="seq DESC", limit=40):
            if f["id"] in done or not self.mind.able(f["id"]):
                continue
            r = self.state.get("request", f["request"])
            right = self.result(r, 0.8) if r else None
            settled = right is not None and f["body"].get("bare") and T.alike(f["body"]["bare"], right, T.choices(r["text"]))
            if not settled or self.fitting(r) or self.tools(r, 1) and any(line.get("tool") for line in r["basis"].get("lines") or ()):
                continue
            yield self.thinking.work("make tool", {"id": f["id"]}, lambda stop, f=f, r=r: make_tool(model, r, f["body"]["program"], f["body"]["value"], stop), lambda out, f=f, r=r: self.made(f, r, out), worth=0.5)
            return

    @staticmethod
    def result(request, sure=1.0):
        """What is right for an earlier request: what a person has confirmed or told, or what EIC was sure enough of. None if nobody knows."""
        if request["status"] == "refuted":
            return (request["outcome"] or {}).get("answer")
        held = request["status"] == "confirmed" or request["status"] == "delivered" and (request["confidence"] or 0) >= sure           # what a person has confirmed needs no certainty of EIC's own
        return (request["basis"] or {}).get("result") if held else None

    def known(self, tool):
        """[(request, right answer)] of the kind a tool was made for, whose outcome a person has told and on which it has not been tried yet."""
        origin, tried = self.state.get("request", tool["body"].get("from") or ""), {c.get("of") for c in tool["body"]["cases"]}
        if not origin or not origin["kind"]:
            return []
        past = self.state.find("request", "kind=? AND status IN ('confirmed','refuted') AND id!=?", (origin["kind"], origin["id"]), "seq DESC", 12)
        return [(p, right) for p in past if p["id"] not in tried and (right := self.result(p))]

    def tried_on(self, tid, out, of=None, request=""):
        """One case more for a tool in training."""
        with self.state.together():
            t = self.state.get("tool", tid)
            if not t or t["status"] != "in training":
                return False
            self.tally(t, {"request": T.shown(str(request), 1500), "of": of, "passed": out["passed"], "result": out["result"]})
            self.state.event("tool tried", t["name"], observed={"passed": out["passed"], "real": bool(of), "why": out.get("why")})
        return bool(out["passed"])

    def tally(self, tool, case, **more):
        body, passed = {**tool["body"], "cases": [*tool["body"]["cases"], case][-60:]}, tool["passed"] + (case["passed"] is True)
        self.state.set("tool", tool["id"], passed=passed, tested=tool["tested"] + 1, body=body, status=standing(passed, failures({"body": body})), **more)

    def made(self, f, request, out):
        """A new tool begins under supervision: what it says counts for no more than a fresh program, until it has solved enough requests it was not made from."""
        good = "source" in out
        with self.state.together():
            self.state.memo("made of", [*(self.state.memo("made of") or ()), f["id"]][-200:])
            if good:
                name = out["name"] if not self.tool(out["name"]) else f"{out['name']}_{self.state.count('tool', 'kind IS NULL') + 1}"
                source = out["source"] if name == out["name"] else out["source"].replace(f"def {out['name']}(", f"def {name}(")
                known = Counter(words(" ".join([out["about"], out["said"], request["text"]])))
                self.state.add("tool", kind=None, name=name, about=out["about"], source=source, status="in training", passed=0, tested=0, made=1, words=[w for w, _ in known.most_common(60)],
                               body={"said": out["said"], "fields": out["fields"], "cases": [], "from": request["id"]})
            self.state.event("tool", out.get("name") or "none", observed={"in training": good, "why": out.get("why")})
        return good

    # ---- what became of an answer

    def judged(self, request, correct, answer, remark=None, back=False):
        """An outcome says something about every way that was taken, also about those that disagreed. back: the person has taken this outcome back, so everything that it taught is taken back with it.

        A report that was wrong is amended, and whoever acted on it is told: it does not stay in the chart beside the right one. An examiner read a note in its key as a part of the answer and called a right answer wrong.
        EIC held two sources to have misled it, and at the next question that set a source against its own memory it believed its memory, which was wrong. Telling it the right outcome afterwards would only have added a
        second count beside the first."""
        basis, meaning, options, step = request["basis"] or {}, request["meaning"] or {}, T.choices(request["text"]), -1 if back else 1
        lines = basis.get("lines") or ([{"ground": basis["ground"], "result": None, "for": True}] if basis.get("ground") else [])
        grounds, records, fallen = self.state.memo("grounds") or {}, self.state.memo("records") or {}, []
        for line in lines:
            if not correct and not line["for"] and not answer:
                continue                        # that one was wrong does not make its rival right
            good = line["for"] if correct else not line["for"] and T.alike(line["result"], answer, options)
            if line["ground"] == "tested":
                good = good == line.get("holds", True)      # a verdict is right if it accepted what was right, or rejected what was wrong
            for work, held in ((None, grounds), (meaning.get("work") or "", records.setdefault(meaning.get("work") or "", {}))):
                held[line["ground"]] = self.counted(line["ground"], work, held.get(line["ground"], (0, 0)), bool(good), back)
            if line.get("tool") and not back and (t := self.state.get("tool", line["tool"])):
                self.tally(t, {"request": T.shown(request["text"], 1500), "of": request["id"], "passed": bool(good), "result": line["result"]}, right=t["right"] + good, wrong=t["wrong"] + (not good))
                if not good and t["status"] == "qualified" != self.state.get("tool", t["id"])["status"]:
                    fallen.append((t["id"], f"the tool {t['name']}, which I had used for it, gave a wrong answer to another request"))
        self.state.memo("grounds", grounds)
        self.state.memo("records", records)
        if meaning.get("one") and request["confidence"]:                # the error of the forecast moves all later ones
            self.state.memo("set point", max(-2.0, min(2.0, (self.state.memo("set point") or 0.0) + step * 0.3 * (bool(correct) - request["confidence"]))))
        if check := basis.get("checked"):
            held, name = self.state.memo("checks") or {}, f"{check['by']}: {'passed' if check['passed'] else 'failed'}"
            right, n = held.get(name, (0, 0))
            self.state.memo("checks", {**held, name: (max(0, right + step * bool(correct)), max(0, n + step))})
        if basis.get("ground"):
            held = self.state.memo("patterns") or {}
            right, n = held.get(basis["ground"], (0, 0))
            self.state.memo("patterns", {**held, basis["ground"]: (max(0, right + step * bool(correct)), max(0, n + step))})
        for lesson in self.state.find("insight", "status!='withdrawn'") if basis.get("lessons") else ():
            if lesson["id"] in basis["lessons"]:
                right, wrong = max(0, lesson["right"] + step * bool(correct)), max(0, lesson["wrong"] + step * (not correct))
                self.state.set("insight", lesson["id"], right=right, wrong=wrong, **({"status": "withdrawn"} if wrong > right + 1 and not back else {}))
                if wrong > right + 1 and not back:
                    fallen.append((lesson["id"], "a lesson that I had followed for it has led to wrong answers"))
        for thing, why in fallen:
            self.recall(thing, why)
        if back:                                    # what was to be learned from a mistake that was none
            for told in self.state.find("insight", "request=? AND status!='withdrawn'", (request["id"],)):
                self.state.set("insight", told["id"], status="withdrawn")
            return
        if not correct and basis.get("standing") != "tested program":
            self.state.add("insight", request=request["id"], work=meaning.get("work"), words=sorted(set(words(request["text"])))[:80], text=None, status="to think over",
                           body={"kind": request["kind"], "wrong": request["answer"] or "(There was no answer in the time the person allowed.)", "right": answer, "how": basis.get("method"), "remark": remark})

    def counted(self, ground, work, held, good, back=False):
        """How often a way has been right, with one outcome more. When outcomes show that it has got worse, what it did well before no longer speaks for it: the count begins anew where the bad turn began.
        back: with one outcome less, which had been told in error."""
        if back:
            return max(0, held[0] - good), max(0, held[1] - 1)
        watch, name = self.state.memo("watch") or {}, f"{'all work' if work is None else work}|{ground}"
        total, right, n = watch.get(name, (0.0, 0, 0))
        total = strained(total, self.thinking.learned(ground, work), good)
        right, n = (right + good, n + 1) if total else (0, 0)
        if total > ALARM:
            self.state.memo("watch", {**watch, name: (0.0, 0, 0)})
            self.state.memo("warnings", [*(self.state.memo("warnings") or ()), {"way": ground, "work": work, "right": right, "of": n, "before": list(held)}][-20:])
            self.state.event("early warning", ground, observed={"work": work, "right": right, "of": n, "before": list(held)})
            return right, n
        self.state.memo("watch", {**watch, name: (round(total, 4), right, n)})
        return held[0] + good, held[1] + 1

    def recall(self, thing, why):
        """A fault spreads along everything that was built on it. So when a tool or a lesson falls, every answer that had contact with it and that nobody has confirmed is found, as after the recall of a drug. What stands without it stays as it is. The rest is in doubt: the person sees that at once, and it is worked out again when nobody waits."""
        from .thinking import SURE, weigh
        doubted = 0
        for r in self.state.find("request", "status='delivered' AND capability IS NULL AND basis LIKE ?", (f'%"{thing}"%',)):
            basis, work, options = r["basis"], (r["meaning"] or {}).get("work"), T.choices(r["text"])
            lines, taught = basis.get("lines") or [], thing in (basis.get("lessons") or ())
            rest = [] if taught else [line for line in lines if line.get("tool") != thing]
            left = weigh([(line["result"], line["ground"], self.thinking.learned(line["ground"], work), None) for line in rest if line["ground"] != "tested"], options)
            if left and T.alike(left[0]["result"], basis.get("result"), options) and left[0]["sure"] >= SURE:
                self.state.set("request", r["id"], confidence=round(self.steady(left[0]["sure"]), 3), basis={**basis, "lines": rest})
                continue
            for f in self.thinking.trail(r["id"]):          # neither the faulty thing itself nor what only repeats it counts any longer
                if f["body"].get("tool") == thing or f["way"] == "draft" and f["body"].get("repeats") or taught and f["way"] in ("draft", "opinion"):
                    self.state.set("finding", f["id"], status="refuted")
            self.state.set("request", r["id"], status="open", deadline=None, answer=None, basis={"before": {"answer": r["answer"], "sure": r["confidence"], "basis": basis, "note": r["note"], "why": why}}, change={"missing": "What the answer rested on is in doubt, so it has to be worked out again."})
            self.state.amend("request", r["id"], "need", within=None, lessons=None)
            doubted += 1
        self.state.event("recall", thing, observed={"why": why, "in doubt": doubted})

    def restore(self, request):
        """A person tells what became of an answer that was still in doubt. They know better than any further work, so that ends."""
        before = request["basis"]["before"]
        self.state.set("request", request["id"], status="delivered", answer=before["answer"], confidence=before["sure"], basis=before["basis"], note=before["note"])
        for w in list(self.mind.running.values()):
            w.over |= w.subject == request["id"]

    def measured(self, request, ways, gains):
        """What a piece of work has shown by its own measure. Nobody has to say how it went for that, so it is there for the next one at once. ways: [(method, reading, program)], the best first. gains: [(what was changed, the reading before, the reading after, the program before, the program after)].
        What really made the difference is worked out from the programs once nobody waits any more."""
        said, apart, short = [], [], lambda text: T.brief(" ".join(text.split()), 400)
        if len(ways) > 1 and ways[0][1] < 0.8 * ways[1][1]:
            said.append(f"This way got to {ways[0][1]:.2g}: {short(ways[0][0])}\nThis one only got to {ways[1][1]:.2g}: {short(ways[1][0])}")
            apart.append({"better": ways[0][1:], "worse": ways[1][1:]})
        for what, before, after, *programs in sorted(gains, key=lambda g: g[2] / g[1])[:2]:
            said.append(f"It fell from {before:.2g} to {after:.2g} with this change: {short(what)}")
            apart += [{"better": [after, programs[1]], "worse": [before, programs[0]]}] if programs else []
        if said:
            meaning = request["meaning"] or {}
            self.state.add("insight", request=request["id"], work=meaning.get("work"), words=sorted(set(words(request["text"])))[:80], text="\n".join([f"While I did this work, I measured the results: {T.brief(meaning.get('asks') or request['text'], 200)} 0 would have been perfect, and 1 is a plain guess.", *said]),
                           status="unproved", body={"kind": request["kind"], "how": "measured while the work was done", "apart": apart})

    def decided(self, n, out):
        """What made the difference between two programs takes the place of what their writer says about it."""
        (pair, *left), (head, *rest) = n["body"]["apart"], n["text"].split("\n")
        good, bad = (f"{pair[k][0]:.2g}" for k in ("better", "worse"))
        rest = [x for x in rest if not x.startswith((f"This one only got to {bad}: ", f"It fell from {bad} to {good} with this change: "))]
        self.state.set("insight", n["id"], text="\n".join([head, f"What decided whether it read {good} or {bad}: {out['lesson']}", *rest]), body={**n["body"], "apart": left, "why": " ".join(x for x in (n["body"].get("why"), out["why"]) if x)})
        return True

    def steady(self, sure):
        """A certainty put right by the running difference between what EIC said and what turned out, as a reflex holds blood pressure at its set point."""
        if not 0.0 < sure < 1.0:
            return sure
        return 1.0 / (1.0 + exp(-log(sure / (1.0 - sure)) - (self.state.memo("set point") or 0.0)))

    def sound(self, by, passed):
        """How often an answer is right that a check of this sort has passed, or has objected to. Every test has its false alarms and its misses, and they are counted."""
        right, n = (self.state.memo("checks") or {}).get(f"{by}: {'passed' if passed else 'failed'}", (0, 0))
        return (4.0 * (0.75 if passed else 0.3) + right) / (4.0 + n)

    def orders(self, request):
        """How requests of this kind have been handled rightly before: at least twice, and not wrongly since, or with a tool that has since been made for them and has passed its tests. None if there is no such practice."""
        if not request["kind"] or (request["need"] or {}).get("data") is not None or (request["need"] or {}).get("not") or self.same_story(request):
            return None
        past = [p for p in self.state.find("request", "kind=? AND status IN ('confirmed','refuted') AND id!=?", (request["kind"], request["id"]), "seq DESC", 12) if (p["basis"] or {}).get("standing") == "thought out" and (p["meaning"] or {}).get("asks")]
        run, fit = [p for i, p in enumerate(past) if all(q["status"] == "confirmed" for q in past[:i + 1])], self.fitting(request)[:1]
        proven = fit[0] if fit and fit[0]["status"] == "qualified" else None
        if len(run) < 2 and not proven:
            return None
        run = run or past[:1]
        if not run or (run[0]["meaning"] or {}).get("follows") or (run[0]["need"] or {}).get("measurable"):
            return None
        ways = Counter(line["ground"] for p in run for line in p["basis"].get("lines") or () if line["for"])
        tools = [f"tool {t['name']}" for t in fit]
        steps = [{"how": how, "what": "what the request asks for"} for how, was in ((*((t, True) for t in tools), ("compute", ways["program"] and not tools), ("reason", ways["reasoned"]))) if was] or [{"how": "know", "what": "what the request asks for"}]
        last, right, n = run[0], sum(p["status"] == "confirmed" for p in past), len(past)
        practice = f"I made a tool for just this. It has been right {proven['passed']} of {proven['passed'] + failures(proven)} times, so I use it." if proven else f"I have been right with {right} of {n} requests like this one, so I go the way that worked."
        return {"meaning": {k: last["meaning"].get(k) for k in ("purpose", "work", "harm", "one", "follows")}, "form": (last["need"] or {}).get("result"), "steps": steps, "criteria": (last["success"] or {}).get("criteria") or [],
                "judged by": (last["success"] or {}).get("judged by") or [], "practice": practice, "from": [p["id"] for p in run]}

    def shown(self, request, known, most=2400):
        """Solved requests to put beside this one, the likest first, as many as can be read quickly."""
        rows = [e for e in known if e["question"] != request["text"]]
        near = [(e["question"], e["answer"]) for _, e in self.near(request["text"], rows, lambda e: words(e["question"]), 0.0)] + self.cases(request)
        out, size = [], 0
        for q, a in near[:5]:
            size += len(q) + len(a)
            if out and size > most:
                break
            out.append((q, a))
        return out[::-1]

    def usual(self, pattern, first):
        """How often answers with this pattern of support have been right, starting from what the single ways would lead one to expect."""
        right, n = (self.state.memo("patterns") or {}).get(pattern, (0, 0))
        return (6.0 * first + right) / (6.0 + n)

    def told(self, most=12):
        """What experience has taught so far, for a person to read."""
        from .thinking import GROUNDS, NAMED
        grounds, checks = self.state.memo("grounds") or {}, self.state.memo("checks") or {}
        practice = Counter(r["kind"] for r in self.state.find("request", "status='confirmed' AND kind IS NOT NULL", order="seq DESC", limit=400))
        return {"ways": [{"way": NAMED.get(g, g), "right": right, "of": n, "trusted before": GROUNDS.get(g, 0.5), "trusted now": round(self.thinking.learned(g), 2)} for g, (right, n) in sorted(grounds.items(), key=lambda t: -t[1][1])],
                "checks": [{"check": name, "right": right, "of": n} for name, (right, n) in checks.items()],
                "early warnings": [{"way": NAMED.get(w["way"], w["way"]), "kind of work": w["work"], "right since then": w["right"], "of": w["of"], "right before": w["before"][0], "of before": w["before"][1]} for w in reversed(self.state.memo("warnings") or ())],
                "lessons": [{"lesson": n["text"], "why": n["body"].get("why"), "standing": n["status"], "right since": n["right"], "wrong since": n["wrong"]} for n in self.state.find("insight", "text IS NOT NULL", order="seq DESC", limit=most)],
                "tools": [{"name": t["name"], "about": t["about"], "standing": t["status"], "tested on": t["tested"], "right since": t["right"], "wrong since": t["wrong"]} for t in self.state.find("tool", order="seq DESC", limit=most)],
                "standing orders": [k["title"] for kid, n in practice.items() if n >= 2 and (k := self.state.get("kind", kid)) and self.orders({"kind": kid, "id": "", "need": {}})][:most],
                "correction of its certainty": round(self.state.memo("set point") or 0.0, 2)}

    # ---- lessons from mistakes

    def give_way(self, served, voices):
        """Whoever asks comes first. What is only of use later stops at once and goes on when nobody waits. A mistake is thought over to the end beside a request of just its kind, since the lesson may still reach it, as long as the model has a voice left for the request. voices: how many things the model can say at the same time."""
        kinds, beside = {r[key] for r in served for key in ("kind", "id")}, 0
        for w in self.mind.running.values():
            if w.action in ("make tool", "try tool", "tell apart") or w.action == "hypothesize" and w.subject not in kinds:
                w.over = True
            elif w.action in ("lay out", "reflect") and not w.over:
                n = self.state.get("insight", w.subject)
                beside += 1
                w.over = beside >= voices or n is None or n["body"].get("kind") not in kinds

    def owed(self):
        """How many mistakes have not been thought over yet and can be now. The debrief is held while the case is fresh, and before anybody goes back to an old one.
        In a practice round a puzzle that had been called wrong stayed open for two hours, since nothing that was tried on it came to an end. As long as it was open, nothing that EIC was told got thought over: four mistakes waited."""
        return sum(self.mind.able(n["id"]) and bool(self.state.get("request", n["request"])) for n in self.state.find("insight", "status='to think over'", limit=4))

    def reflecting(self, model):
        """Mistakes not yet thought over. The values of every case come first, and then what follows from them, since two charts side by side often show what one never would."""
        rows = self.state.find("insight", "status='to think over'", limit=4)
        bare = {n["id"]: n["body"].get("kind") for n in rows if self.mind.able(n["id"]) and "held" not in n["body"] and (r := self.state.get("request", n["request"])) and self.number(r, n)}
        for n in self.mind.each(rows):
            request = self.state.get("request", n["request"])
            if not request or self.mind.busy("reflect", n["id"]) or self.mind.busy("lay out", n["id"]) or n["id"] not in bare and n["body"].get("kind") in bare.values():
                continue
            if n["id"] in bare:             # a step of its own, so that it is not lost if somebody comes in with a new request
                yield self.thinking.work("lay out", {"id": n["id"]}, lambda stop, n=n, r=request: self.lay_out(model, r, n, stop), lambda out, n=n: self.state.set("insight", n["id"], body={**n["body"], "held": out}) or True, worth=0.6)
            else:
                yield self.thinking.work("reflect", {"id": n["id"]}, lambda stop, n=n, r=request: self.think_over(model, r, n, stop), lambda out, n=n: self.learned(n, out), worth=0.6)

    @staticmethod
    def number(request, n):
        """Is the right answer a number that something can be calculated back from?"""
        right = n["body"]["right"]
        return bool(right and not T.choices(request["text"]) and len(right) < 60 and re.search(r"\d", right))

    def wrote(self, request):
        """The program that gave the answer, if there was one."""
        return next((f["body"].get("program") for f in reversed(self.thinking.trail(request["id"])) if f["way"] == "compute" and f["status"] == "found"), None) or ""

    def lay_out(self, model, request, n, stop):
        try:
            return laid_out(model, request, n["body"]["wrong"], self.course(request["id"]) or n["body"]["how"], stop, self.wrote(request), self.read_up(request), self.side_by_side(n))
        except ValueError:
            return {}                               # nothing usable came of it

    def think_over(self, model, request, n, stop):
        """Work out what went wrong, by experiment where a program can try out what gives the right answer. Then see whether knowing it would have led there."""
        right, before, how, options = n["body"]["right"], n["body"].get("no help"), self.course(request["id"]) or n["body"]["how"], T.choices(request["text"])
        shown, held = n["body"].get("shown"), n["body"].get("held") or {}
        if not shown and not before and held.get("values"):
            try:
                shown = explained(model, request, held, n["body"]["wrong"], right, how, stop, self.wrote(request), self.read_up(request), self.side_by_side(n))
            except (SyntaxError, ValueError):
                pass                                # nothing that runs came of it
        cases = [*((v, r) for _, v, r in self.side_by_side(n)), (held.get("values"), right)]
        if shown and len(cases) > 1 and shown["bits"] >= B.PROVED:  # several outcomes say the same, and no words are needed to believe them
            asks, off = self.asked(request, n), [c for c in cases if not B.fits(shown["formula"], *c)]
            law = LAW.format(asks=asks, formula=shown["formula"], names="; ".join(f"{k}: {x}" for k, x in held["names"].items() if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", shown["formula"])), right=len(cases) - len(off), n=len(cases), span=spanned([v for v, _ in cases if (v, _) not in off]),
                             but="".join(BUT.format(values=", ".join(f"{k} was {x:g}" for k, x in v.items()), right=r) for v, r in off))
            return {"why": f"The right answers follow another calculation than mine: {shown['formula']}.", "lesson": law, "mended": True, "shown": shown, "tool": as_tool(asks, shown["formula"], held["names"])}
        slip = [] if shown else self.slipped(request, n)
        remark = "\n".join(x for x in (n["body"].get("remark"), f"A program has shown that this gives the right answer: {shown['idea']}\n```python\n{shown['program']}\n```" if shown else None, *slip,
                                       f"This lesson was tried and did not help, so the cause lies elsewhere: {before}" if before else None) if x)
        out = {**reflect(model, request, n["body"]["wrong"], right, how, stop, remark), **({"shown": shown} if shown else {})}
        out["lesson"] = lesson = unsaid(out["lesson"], right, options)          # how to go about it next time. The answer of this one request is known already, and it is no lesson for the next
        if right and shown:                         # what took a program to find is tried with a program
            meaning = request["meaning"] or {}
            again = T.write_program(model, request, meaning, meaning.get("asks") or "what the request asks for", 0, [lesson] if lesson else [], stop)
            out.update(mended=bool(again.get("ok") and T.alike(T.brief(again["value"]), right, options)), way=("program",))
        elif right and lesson:
            usual = self.thinking.work("compose", request, True, None, stage="first").seconds          # how long the model's own answer takes on this machine, as the controller reckons with it
            within = min(usual, (request["need"] or {}).get("within") or usual)

            def leads(lessons):                     # the same way as the next request of the kind will be answered, in the time that such an answer takes and never more than the person gave: what comes later than anybody waits
                text, bare, *_ = T.by_itself(model, request, lessons, stop, due=time() + within)           # has not helped. On the real model two askings without a limit ran for nine minutes on a name that the model did not know
                return bool(bare and T.alike(bare, right, options) or not bare and " ".join(words(right)) in " ".join(words(text)))
            helped = leads([lesson])
            if not helped or not leads([]):         # a treatment has helped only where the same patient did not get better without it: asked once more with nothing in hand, the model may come out right by itself.
                out.update(mended=helped, way=("knowledge", "doubtful knowledge", "guesswork", "unfinished"))           # That second asking is only needed where the first came out right
        if right and "ways" not in n["body"] and (request["meaning"] or {}).get("one"):          # tried once and counted once, however often the mistake is thought over
            out["ways"] = self.other_ways(model, request, right, options, stop)
        return out

    def other_ways(self, model, request, right, options, stop):
        """{way: did it come to the right answer} for the ways that were not gone for a request, each gone now as if the answer were not known.

        A review after a death does not end with "be more careful". It asks which test would have shown it, and that test is then done for the next patient who comes in the same way. EIC's lessons were
        reminders in words, handed to whoever understands and writes, and of 31 not one had been shown to change an answer. In practice requests on which its head gave the same wrong answer twice, a program
        that it wrote afterwards was right every time. So the way is what is kept: it is tried on the very request that went wrong, with nothing in hand that has been said about its answer since."""
        need, meaning = request["need"] or {}, request["meaning"] or {}
        gone, tried = {f["way"] for f in self.thinking.trail(request["id"])}, {}
        first = {**request, "need": {k: v for k, v in need.items() if k not in ("not", "remarks")}}          # as it first came
        if "compute" not in gone:
            again = T.write_program(model, first, meaning, meaning.get("asks") or "what the request asks for", 0, [], stop)
            if again.get("ok") and again.get("value") is not None:
                tried["program"] = bool(T.alike(T.brief(again["value"]), right, options))
        if "work out" not in gone:
            again = T.derive(model, first, stop)
            if again["bare"]:
                tried["worked out"] = bool(T.alike(again["bare"], right, options))
        return tried

    def afterwards(self, request, ways):
        """What a way came to when it was gone afterwards counts for it or against it like any other outcome: for all work, and for work of this name."""
        grounds, records, work = self.state.memo("grounds") or {}, self.state.memo("records") or {}, (request["meaning"] or {}).get("work") or ""
        for way, good in ways.items():
            for name, held in ((None, grounds), (work, records.setdefault(work, {}))):
                held[way] = self.counted(way, name, held.get(way, (0, 0)), bool(good))
        self.state.memo("grounds", grounds)
        self.state.memo("records", records)

    def made_good(self, request, way):
        """The cause of a mistake has been found, and the same way has now led to the right answer. So for this kind of work it speaks for that way and no longer against it."""
        records, work = self.state.memo("records") or {}, (request["meaning"] or {}).get("work") or ""
        gone = [line["ground"] for line in (request["basis"] or {}).get("lines") or () if line["ground"] in way]
        held = records.setdefault(work, {})
        for ground in gone[:1] or way[:1]:
            right, n = held.get(ground, (0, 0))
            held[ground] = (min(n, right + 1), n) if gone and n else (right + 1, n + 1)
        self.state.memo("records", records)

    def slipped(self, request, n):
        """The calculation is known from other cases of this kind and does not fit this one. Then one value may have been read wrongly, and a program finds out which."""
        held, right = n["body"].get("held") or {}, n["body"]["right"]
        laws = [m["body"]["shown"]["formula"] for m in self.state.find("insight", "id!=? AND status='qualified'", (n["id"],), "seq DESC", 400) if n["body"].get("kind") and m["body"].get("kind") == n["body"]["kind"] and (m["body"].get("shown") or {}).get("bits", 0) >= B.PROVED]
        if not laws or not held.get("values") or not B.written(right) or B.fits(laws[0], held["values"], right):
            return []
        numbers = [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?", request["text"])]
        found = B.misread(laws[0], held["values"], right, numbers)
        return [f"In other cases the right answer followed from {laws[0]}. A program has shown that it does here as well if {name} ({held['names'].get(name, name)}) is {x:g}, which stands in the request, and not {held['values'][name]:g}. So the calculation was right, and the wrong value was taken." for name, x in found[:1]]

    def asked(self, request, n):
        """What requests of this kind ask for: as EIC has understood this one, or another of its kind, or else its last question word for word."""
        kind = n["body"].get("kind")
        others = [self.state.get("request", m["request"]) for m in self.state.find("insight", "id!=?", (n["id"],), "seq DESC", 400) if m["body"].get("kind") == kind] if kind else []
        questions = [s for s in re.split(r"(?<=[.?!])\s+", request["text"]) if s.rstrip().endswith("?")]
        return next((asks for r in (request, *others) if r and (asks := (r["meaning"] or {}).get("asks"))), T.shown((questions or [request["text"]])[-1], 200))

    def side_by_side(self, n):
        """[(what the names mean, the values, the right answer)] of earlier mistakes with requests of the same kind."""
        kind = n["body"].get("kind")
        rows = self.state.find("insight", "id!=?", (n["id"],), "seq DESC", 400) if kind else []
        return [(b["held"]["names"], b["held"]["values"], b["right"]) for b in (m["body"] for m in rows) if b.get("kind") == kind and (b.get("held") or {}).get("values") and b.get("right")][:5][::-1]

    @staticmethod
    def read_up(request):
        """What the library on this machine says about what was asked, equations first."""
        asks = (request["meaning"] or {}).get("asks") or T.shown(request["text"], 300)
        try:
            return "\n".join(T.tag("source", f"{p['title']}\n{p['text'][:1000]}") for p in Q.look("library", Q.keys(asks), asks, 2, stated=True)) if "library" in Q.places() else ""
        except Q.Unreachable:
            return ""

    def course(self, rid):
        """What each step came to, so that a mistake can be traced to the step where it came in."""
        return "\n".join(f"- {f['way']}{': ' + T.shown(f['what'], 120) if f['what'] else ''} -> {T.brief((f['body'] or {}).get('bare') or (f['body'] or {}).get('error') or f['status'], 120)}"
                         for f in self.thinking.trail(rid) if f["way"] not in ("understanding", "check", "measure"))[:1200]

    def learned(self, n, out):
        """A lesson counts once it has been seen to lead to the right answer. One that did not help is set aside, and the cause is looked for once more."""
        mended, again = out.get("mended"), "no help" not in n["body"]
        body, shown = {**n["body"], "why": out["why"], "mended": mended, **({"no help": out["lesson"]} if mended is False else {})}, out.get("shown")
        if shown and "shown" not in body:           # a program that gives the right answer after all may become a tool, like any other that solved a request
            body["shown"] = shown
            found = self.thinking.note(n["request"], "found out", shown["idea"], answer=T.brief(shown["value"]), body={"program": shown["program"], "value": shown["value"], "bare": T.brief(shown["value"])})
            if out.get("tool"):
                self.discovered(n, out["tool"], found, shown["formula"])
                self.settles(n, shown["formula"])
        if "ways" in out:
            body["ways"] = out["ways"]
            self.afterwards(self.state.get("request", n["request"]), out["ways"])
        if mended and out.get("way"):
            self.made_good(self.state.get("request", n["request"]), out["way"])
        self.state.set("insight", n["id"], text=out["lesson"] or None, status="qualified" if mended else "unproved" if mended is None else "to think over" if again else "set aside", body=body)
        return bool(mended)

    def discovered(self, n, tool, found, formula):
        """A formula that several known outcomes prove becomes a tool at once. It has been tried on them all, so it stands on its own once there are enough, unless one of them speaks against it."""
        request, body = self.state.get("request", n["request"]), n["body"]
        kin = [m for m in self.state.find("insight", "id!=?", (n["id"],), "seq DESC", 400) if m["body"].get("kind") == body.get("kind") and (m["body"].get("held") or {}).get("values") and m["body"].get("right")][:5]
        held = self.fitting(request)
        for t in held:                              # one tool for one kind of request: what was found from more cases replaces what was found from fewer
            if t["body"].get("formula") not in (None, formula):
                self.state.set("tool", t["id"], status="withdrawn")
                self.recall(t["id"], f"the calculation that I had used for it does not fit every known case, and a better one has taken its place: {formula}")
        t = next((t for t in held if t["body"].get("formula") == formula), None)
        if t or self.made({"id": found}, request, tool):
            t = t or self.state.find("tool", "kind IS NULL", order="seq DESC", limit=1)[0]
            cases = [{"request": T.shown(self.state.get("request", m["request"])["text"], 1500), "of": m["request"], "passed": B.fits(formula, m["body"]["held"]["values"], m["body"]["right"]), "result": None} for m in kin]
            right = sum(c["passed"] for c in cases) + 1
            self.state.set("tool", t["id"], passed=right, tested=len(cases) + 1, status=standing(right, len(cases) + 1 - right), body={**t["body"], "cases": cases, "formula": formula})
            self.state.event("tool tried", t["name"], observed={"passed": True, "real": True, "why": f"found by calculating backwards. It gives the right answer in {right} of {len(cases) + 1} cases"})

    def settles(self, n, formula):
        """One calculation explains every mistake that it puts right. Nobody has to think those over one by one any more, and what was believed about them before is replaced."""
        for m in self.state.find("insight", "id!=? AND status IN ('to think over','qualified','unproved')", (n["id"],), "seq DESC", 400):
            b = m["body"]
            if b.get("kind") == n["body"].get("kind") and (b.get("held") or {}).get("values") and b.get("right") and B.fits(formula, b["held"]["values"], b["right"]):
                self.state.set("insight", m["id"], status="explained", body={**b, "why": f"The same calculation explains it as another mistake of this kind: {formula}."})
                for w in self.mind.running.values():
                    w.over |= w.action == "reflect" and w.subject == m["id"]

    # ---- recalling

    @staticmethod
    def near(text, things, words_of, least):
        """[(likeness, thing)]: those that share enough of their rare words with a text, the nearest first."""
        asked, own = set(words(text)), [set(words_of(t)) for t in things]
        if not asked or not things:
            return []
        spread = Counter(w for ws in own for w in ws)
        rare = lambda ws: sum(log(1 + (1 + len(things)) / (1 + spread[w])) for w in ws)
        out = [(rare(asked & ws) / (rare(asked | ws) or 1.0), i) for i, ws in enumerate(own)]
        return [(score, things[i]) for score, i in sorted(out, key=lambda t: (-t[0], -t[1])) if score >= least]

    def cases(self, request, most=2):
        """[(request, right answer)] of earlier requests much like this one, whose right answer is known."""
        rows = [e for e in self.state.find("evidence", "valid=1 AND length(question)<1500", order="seq DESC", limit=500) if e["question"] != request["text"] and e["kind"] != request["kind"]]
        return [(e["question"], e["answer"]) for _, e in self.near(request["text"], rows, lambda e: words(e["question"]), NEAR)[:most]][::-1]

    def programs(self, request, most=1):
        """Programs that solved requests of this kind or much like it, for whoever writes the next."""
        done = [r for r in self.state.find("request", "status IN ('confirmed','refuted','delivered') AND (kind=? OR basis LIKE '%\"program\"%')", (request["kind"] or "",), "seq DESC", 200) if r["id"] != request["id"] and self.result(r, 0.9) is not None]
        kin, out = [r for r in done if r["kind"] and r["kind"] == request["kind"]], []
        for r in [*kin, *(r for _, r in self.near(request["text"], [r for r in done if r not in kin], lambda r: words(r["text"]), NEAR)[:most])]:
            f = next((f for f in self.thinking.trail(r["id"]) if f["way"] in ("compute", "found out") and f["status"] == "found" and f["body"].get("bare") and T.alike(f["body"]["bare"], self.result(r, 0.9), T.choices(r["text"]))), None)
            if f and len(f["body"]["program"]) < 2500 and len(out) < most:
                out.append(f"This program solved a similar request ({T.shown((r['meaning'] or {}).get('asks') or r['text'], 300)}):\n```python\n{f['body']['program']}\n```")
        return out

    def fits(self, request, held):
        """[(likeness, same name of work, same kind, insight)]: the insights that fit a request, by its kind of work and by the words they share."""
        work, out = (request["meaning"] or {}).get("work"), []
        for score, n in self.near(request["text"], held, lambda n: n["words"] or (), 0.0):
            alike, kin = bool(work and work == n["work"]), bool(request["kind"] and request["kind"] == n["body"].get("kind"))
            if score >= 0.12 or score >= 0.03 and alike or kin:
                out.append((score, alike, kin, n))
        return out

    def lessons(self, request, most=3):
        """[(id, lesson)] that fit a request: those from requests of its kind first, then by the words they share. A lesson that has mended an answer comes before one that has not."""
        held = self.state.find("insight", "status IN ('qualified','unproved') AND text IS NOT NULL", order="seq DESC", limit=400)
        out = [(score + kin + 0.25 * alike + 0.1 * (n["status"] == "qualified") + 0.05 * (n["right"] - n["wrong"]), n["seq"], n["id"], n["text"]) for score, alike, kin, n in self.fits(request, held)]
        return [(i, text) for _, _, i, text in sorted(out, reverse=True)[:most]]

    def shown_up(self):
        """The told mistakes for which a way that had not been gone came to the right answer afterwards. What a lesson says in words may have helped nobody: the way stands whether or
        not the lesson passed its own test, until outcomes speak against it and the insight is withdrawn."""
        return [n for n in self.state.find("insight", "status!='withdrawn'", order="seq DESC", limit=400) if any((n["body"].get("ways") or {}).values())]

    def opened(self, request):
        """[(id of the insight, way)]: the ways that came to the right answer afterwards for an earlier request like this one, which the way gone at the time had got wrong. They are found as lessons are."""
        return [(n["id"], way) for _, _, _, n in self.fits(request, self.shown_up()) for way, good in n["body"]["ways"].items() if good]

    def named(self, request):
        """The name under which work like this request has been filed, or None if nothing so far reads like it.

        A problem list has one name for one problem, and whoever takes a patient in looks whether the complaint is on it already before writing a new one down. EIC keeps its record of how often each way was
        right under a name that its language model makes up for the kind of work. Of 60 requests that read like an earlier one, 17 had been given another name than that one, and requests in the very same
        words stood under five names. What a told mistake had taught about work of one name was then not found by the next request of the kind: in eleven pairs of practice requests a told mistake carried
        to the second in nine of nine where both had the same name, and in neither of the two where the names differed. So the name is that of the earlier request which reads most like this one.

        Where none reads alike enough, a request that fits a told mistake by the measure that hands lessons on is filed where that mistake is: the patient who comes in like the one whose diagnosis was
        missed is seen as that kind of case, and whoever saw the first one trusts their first impression less. The test that would have shown it is not enough by itself. By EIC's own weighing, with the
        records it had, one program that contradicts its head leaves the head's answer standing at 84 in 100 where the work has no record, and at 47 where the record of the mistake counts."""
        past = [r for r in self.state.find("request", "meaning LIKE '%\"work\"%'", order="seq DESC", limit=200) if r["id"] != request["id"] and (r["meaning"] or {}).get("work")]
        near = self.near(request["text"], past, lambda r: words(r["text"]), NEAR)[:1]
        if near:
            return near[0][1]["meaning"]["work"]
        told = max(self.fits(request, self.shown_up()), key=lambda fit: fit[0], default=None)
        return told[3]["work"] if told else None

