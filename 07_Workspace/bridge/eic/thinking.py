"""Thinking a request through.

What a person writes is first understood: what they want and what for, what they have told, what is still missing, and how
one could tell a right answer from a wrong one. Then EIC goes several ways that do not rest on each other.

A question with one right answer is treated like a diagnosis. Every way that comes to a result by itself is a test with an
error rate of its own, known from what became of earlier answers. Results that agree make each other likelier, and rival
results make each other less so. EIC orders one more test for as long as no result is certain enough, and it wants more
certainty where a mistake could hurt someone. Everything else, such as texts, advice or code, is written, tried out and
checked against each point of success, and written again where it fails. When no way leads on, what is missing is named, and
other ways are looked for.

Every step is a piece of work that the controller weighs, starts and learns from like any other, and leaves what it found in
the shared state. So the trail survives a restart, other mechanisms can use it, and the person can follow it.
"""
from collections import Counter
from itertools import combinations, takewhile
from math import erf, log, prod
from pathlib import Path
from time import monotonic, time

from . import experience as E, instances, mechanisms, model as M, sources as Q, thoughts as T, understand as U, worlds as W
from .experience import Experience
from .place import Hands
from .projects import Projects

WAYS = {                            # how an answer can be come by, in the words the model chooses from
    "know": "write it from general knowledge: explanations, advice, texts, ideas, opinions. Not for facts that can be looked up",
    "look up": "search an encyclopedia for facts that must be right: people, places, dates, events, definitions. what = only the two to six words to search for, names first",
    "look up medicine": "search medical reference works and research: diagnoses, treatments, doses, risks. what = only the two to six words to search for",
    "look up papers": "search scientific papers in physics, mathematics and computing. what = only the two to six words to search for",
    "compute": "write and run a program: anything that can be calculated, counted, sorted, compared, simulated or searched through, however simple. what = what it has to work out",
    "build": "write code for the person and try it out on tests",
    "reason": "think it through step by step: puzzles, logic, choices, hard judgement",
}
GROUNDS = {                         # how often a result is right that rests on this alone, until experience says otherwise. Counted on development questions: the model's own way 23 of 29, programs 7 of 8 and, in another count, 4 of 6, a first thought that was held firmly 8 of 18, any other 8 of 45, an answer that was cut short 0 of 2
    "sure thought": 0.5, "likely thought": 0.5, "vague thought": 0.2,
    "knowledge": 0.78, "reasoned": 0.75, "unfinished": 0.4, "thought": 0.75, "inferred": 0.5, "program": 0.78, "source": 0.85, "skill": 0.85, "tool": 0.9, "tool in training": 0.75, "tried out": 0.9,
    "document": 0.5,                # what the one head read out of a document that the person sent and that lay before it. Nothing has been counted for it yet: a first guess, and outcomes move it
    "document addendum": 0.5,       # an answer that a person called incomplete, with what they missed added from rows that a program drew from their document. One case so far: a first guess, and outcomes move it
    "seen working": 0.6, "not seen working": 0.1,           # work in a task's own machine, after the check before handing over. Nothing has been counted for these yet: they are first guesses, and outcomes move them
    "rule": 0.7, "rule written": 0.85,        # what is behind the examples in a request: found by EIC's own search, which says each time how sure it is, or written as a program that gets every one of them right
    "by example": 0.85, "untried": 0.5, "misread": 0.15,       # what the language model makes of such a request: together with examples whose results it was not told and got right, without having been tried on any, and where it got one of them wrong
    "doubtful knowledge": 0.45, "guesswork": 0.15,             # the model's own way where it did not hold the decisive words firmly. On 46 questions about facts it was right 9 times of 11 where it did, 5 of 11 in between, and 4 of 24 where it held them loosely
    "tested": 0.8,                  # a verdict on a result that is already there, by a test written from the request alone
    "worked out": 0.7,              # what was reasoned out of the request's own words after the model had said in full that it did not know, where whoever reasoned said that the steps reach the result. On 32 development questions that was said of 3, and all 3 were right: too few to put it higher
}
PLAIN = 0.35                        # how much of its doubt stays when the search has found a rule behind the examples in a person's request. They are chosen to show it. Of 26 rules found that way behind development examples 25 were right, where the search itself expected ten mistakes
KNOWN = ((0.75, "knowledge"), (0.5, "doubtful knowledge"), (0.0, "guesswork"))       # the model's own answer, by how firmly it held the words of the result where they first stand
THOUGHTS = ((0.8, "sure thought"), (0.5, "likely thought"), (0.0, "vague thought"))       # a first thought, by how firmly the model held it
HUNCHES = tuple(name for _, name in THOUGHTS)
NAMED = {"by example": "EIC's reading of your examples, which also got right what it was not told", "untried": "EIC's own reading of the request, which was not tried on your examples", "misread": "EIC's own reading of the request, which gets one of your examples wrong", "rule": "a rule that EIC's own search found behind your examples and that explains all of them", "rule written": "a program that EIC wrote from your examples and that gets every one of them right", "sure thought": "EIC's first thought", "likely thought": "EIC's first thought", "vague thought": "EIC's first thought", "knowledge": "EIC's own knowledge", "doubtful knowledge": "EIC's own knowledge, which it was not sure of", "guesswork": "a guess out of EIC's own memory", "reasoned": "answering it a second time", "inferred": "what EIC concluded from reference works that do not say it in so many words", "document": "what you sent, as EIC read it", "document addendum": "what you sent, read again for what you said was missing", "unfinished": "an answer that it had not finished thinking about", "thought": "thinking it through at length", "program": "a program EIC wrote and ran", "source": "reference works",
         "skill": "one of EIC's skills", "tool": "a tool EIC made and tested earlier", "tool in training": "a tool EIC has made and is still trying out", "tried out": "running the code against tests", "tested": "a test of the result against what you asked for",
         "read back": "a second reading of those pages by a step that had not seen the first", "own pages": "the pages you sent", "worked out": "EIC's own working out from what your request itself states", "seen working": "a check by commands in the task's own machine", "not seen working": "work in the task's own machine that no check has shown to be done"}
HEAD = {"by example", "untried", "misread", "knowledge", "doubtful knowledge", "guesswork", "reasoned", "unfinished", "thought", "inferred", "document", "sure thought", "likely thought", "vague thought"}     # ways that share one source, the language model's memory, and so its mistakes
OWN = {"knowledge", "doubtful knowledge", "guesswork", "unfinished"}           # what an answer of the model in its own way rests on
SELDOM = 0.4                        # how likely a reference work still has something to say where the request itself holds what is needed
FINDING = {"look up", "compute", "apply skill", "use tool", "opinion", "think", "prove", "read back", "hypothesize", "follow examples", "work out"}
WAY = {"think": "opinion", "apply skill": "skill", "use tool": "tool", "hypothesize": "rule", "follow examples": "examples", "read back": "prove"}          # under which name what came of a step is noted, where that is another one
FACTS = ("compute", "tool", "look up", "skill", "rule", "examples")          # ways whose results stand by themselves, so that an answer can be written from them
SOUGHT = {WAY.get(way, way) for way in FINDING - {"work out"}}     # under these names it is noted that something was looked for, whatever came of it. Working it out looks nothing up: where that reaches nothing, the first words still say all there is to say
HOLD = 4.0                          # how many outcomes those first guesses are worth
SURE, SAFE, FAIR = 0.8, 0.9, 0.5    # certain enough to say; the same where a mistake could hurt someone; too unsure to stop looking
SILENT = "I do not know this. I found nothing that is likelier right than wrong, and you would rather have no answer than a wrong one."
NEW, ASKED_BEFORE = "new kind of request", "asks for the same as an earlier one"          # how the kind of a request was recognised
ROUNDS = 3                          # times EIC looks for other ways before it says how far it got
LATE = 8.0                          # seconds before an answer is due from which on EIC hands over what it has
MANY = "Whoever answered this in full says that it has no single right answer. So it is something to be written well, and not something to be found."
LONG = 25.0, 300                    # seconds after which nobody waits any longer for the first answer to a question with one right answer, and word parts, for a machine that writes slowly
READS = 80.0                        # letters a second that even a slow machine reads
WORDY = 200                         # words from which on such an answer is put more briefly before the person sees it
PATIENCE = 2.0                      # a test that takes this many times as long as expected is called off, if there is a result that may well be right
PRICE = 0.0012                      # how much more an answer has to be worth for each second that the person waits for it, as long as they have not said how long they will wait
SAME = 0.75                         # how likely a second answer of the same head repeats the first one where that is wrong: 8 times of 11, where the model had held its words firmly
DOUBT = 0.05                        # the share of wrong answers that a person puts up with: 95 of 100 have to be right. All of the time that they allow is worth that much to them
LENGTH = {                          # word parts that could be written in the time that a step mostly takes, as measured in 96 practice requests. What that means in seconds depends on the machine, and experience takes over after a few times
    "understand": 270, "compose": 270, "opinion": 400, "prove": 550, "think": 1800, "check": 200, "build": 600, "compute": 550, "look up": 380, "apply skill": 400, "use tool": 60, "mend": 200, "reconsider": 130, "amend": 1200,
    "read back": 120, "read order": 60, "read limits": 80, "work out": 500, "survey": 1, "set a target": 1600, "calibrate": 700, "compare": 1, "join": 1, "take apart": 3500, "write part": 300, "decide": 1200, "carry out": 1500, "report": 250, "reflect": 250, "lay out": 250, "tell apart": 1200, "make tool": 900, "try tool": 400, "hypothesize": 900, "follow examples": 300}
PACE = 40.0                         # word parts a second, as long as EIC has not seen how fast its model is
COUNTED = "counting it against the limits of the request"            # and the count has its own
PAGED = "holding each page it names against that page"            # the name under which the page scan is known among the checks: every instrument has its own record of false alarms
HELD = "holding each figure of an addendum against the rows that were drawn for it"            # the read-back of an addendum, which has its own record of false alarms as well
DRAWN = 2000                        # word parts of ordered rows that lie before whoever writes an addendum. With that many, ordering and writing one took 176 seconds on four cores
ELSE = "\x00another result"          # stands for a result that nobody has come to yet
APART = {"explore world"}           # steps that need no language model and run in a process of their own
THINKS = {"compose", "opinion", "think", "reconsider"}          # steps in which the language model only thinks about the answer. For another one of these, no first answer has to wait. For the reading of its own request it does


def together(a, b, among=0):
    """How likely two ways that are both wrong come to the same wrong result. among: how many answers there are to choose from, 0 if that is open."""
    return max(0.65 if a in HEAD and b in HEAD else 0.3 if a == b else 0.25, 1 / (among - 1) if among > 1 else 0.0)


def echo(ground, right, others, among=0):
    """How likely a way that is wrong repeats what others say who are wrong too. Agreement never speaks against a result, however little a way knows. A verdict has no result of its own, so it always speaks about theirs."""
    return 1.0 if ground == "tested" else min(right / (1 - right), max((together(ground, o, among) for o in others if o != "tested"), default=0.25))


def among(lines, options):
    """How many answers there are to choose from, as far as that can be seen."""
    return len(options) if options else 2 if lines and all(T.norm(str(line[0])) in T.EITHER for line in lines) else 0


def worth(sure):
    """What an answer is worth that is right with this chance: the chance itself, less the doubt p(1-p) that it is handed over with."""
    return sure * sure


def cited(source):
    """Where something stands, as a person is told it: a page with its date and address, or the part of their own text."""
    return f"{source['title']} ({source['date']}) {source['url']}" if source["date"] or source["url"].startswith("http") else f"{source['title']}, {source['url']}"


def weigh(lines, options=None):
    """Rival results and how likely each is, the likeliest first. lines: [(result, what it rests on, how often that is right, id)]. The best ground of a result is counted first, so that a weaker one can add to it and never takes anything from it, whichever came first.

    A finding against a diagnosis never makes it more certain. Where two voices of one head named different results, they counted as having cleared each other, since two that are both wrong mostly say the same: a guessed "no" raised a doubtful "yes" from 45 to 81 in 100.
    So no result is more certain than it would be if the others had said nothing. And with few answers to choose from, nobody is wrong more often than a coin: whoever were, would be worth hearing for the opposite.

    A reading that wanders is no reading. Where the model gave two answers of its own to one question, the first was right 35 times of 45 if they were the same, and once in 12 if they differed. So voices of the one head that differ are all guesswork,
    and those that agree are one witness heard twice: the second adds what it is worth that a wrong answer would not always have come again, and no more."""
    groups, few = [], among(lines, options)
    for line in sorted(lines, key=lambda line: (line[1] == "tested", line[1] in HUNCHES, -line[2])):
        group = next((g for g in groups if T.alike(g[0][0], line[0], options)), None)
        group.append(line) if group else groups.append([line])
    wavers = sum(any(line[1] in HEAD and line[1] not in HUNCHES for line in g) for g in groups) > 1

    def held(ground, right):
        right = min(right, GROUNDS["guesswork"]) if wavers and ground in HEAD else right
        return right if ground == "tested" or few < 2 else max(right, 1 / few)
    groups = [sorted(((result, ground, held(ground, right), i) for result, ground, right, i in g), key=lambda line: (line[1] == "tested", line[1] in HUNCHES, -line[2])) for g in groups]

    def again(i, group):
        """Is this the same head speaking once more? Then it is right whenever the voice before it is, and what it adds is 1 for a first thought, which was right as often where the answer differed from it as where it did not."""
        return group[i][1] in HEAD and any(line[1] in HEAD for line in group[:i]) and (1.0 if group[i][1] in HUNCHES else SAME)

    def said(group):
        """The chance that everyone in a group is right."""
        return prod(1.0 if again(i, group) else line[2] for i, line in enumerate(group))

    def astray(group):
        """The chance that everyone in a group is wrong and they still say the same."""
        return prod(again(i, group) or (1 - right) * (echo(ground, right, [g[1] for g in group[:i]], few) if i else 1.0) for i, (_, ground, right, _) in enumerate(group))

    def apart(some):
        """The chance that groups which are all wrong name different results."""
        return prod(max(0.02, 1 - max((together(a[1], b[1], few) for a in g for b in h if "tested" not in (a[1], b[1])), default=0.0)) for g, h in combinations(some, 2))
    off = [astray(g) for g in groups]
    each = [said(g) * prod(off[:i] + off[i + 1:]) * apart(groups[:i] + groups[i + 1:]) for i, g in enumerate(groups)]
    whole = sum(each) + prod(off) * apart(groups)
    out = [{"result": max(g, key=lambda line: line[2])[0], "sure": e / whole, "lines": [{"ground": line[1], "result": line[0], "id": line[3]} for line in g]} for g, e in zip(groups, each)]
    for c, g, a in zip(out, groups, off):
        if not any(line[1] == "tested" for h in groups if h is not g for line in h):          # what a test found out about the others stays: on a question with two answers, whatever refutes one speaks for the other
            c["sure"] = min(c["sure"], said(g) / (said(g) + a))
    return sorted(out, key=lambda c: -c["sure"])


def gain(lines, ground, right, options=None):
    """By how much one more test is expected to raise what the answer is worth, whatever it may show. ground: what it rests on. right: how often such a test is right."""
    now, after, left, few = weigh(lines, options), 0.0, 1.0, among(lines, options)
    if ground == "tested":                          # it finds no result, but accepts or rejects the one there is
        yes = now[0]["sure"] * right + (1 - now[0]["sure"]) * (1 - right)
        return sum(p * worth(weigh([*lines, (now[0]["result"], ground, v, None)], options)[0]["sure"]) for p, v in ((yes, right), (1 - yes, 1 - right))) - worth(now[0]["sure"])
    heads = sum(any(line["ground"] in HEAD for line in c["lines"]) for c in now) if ground in HEAD else 0
    for c in now:
        chance = c["sure"] * right + (1 - c["sure"]) * (1 - right) * echo(ground, right, [line["ground"] for line in c["lines"]], few)       # it says the same because both are right, or because both err alike
        if heads and any(line["ground"] in HEAD for line in c["lines"]):          # the same head says the same again if it was right, and mostly if it was wrong
            chance = (c["sure"] + (1 - c["sure"]) * SAME) / heads
        after, left = after + chance * worth(weigh([*lines, (c["result"], ground, right, None)], options)[0]["sure"]), left - chance
    return after + max(0.0, left) * worth(weigh([*lines, (ELSE, ground, right, None)], options)[0]["sure"]) - (worth(now[0]["sure"]) if now else 0.0)


def in_time(seconds, left):
    """How likely a step that mostly takes so many seconds is over before the time is up. Such times scatter by about a half, up and down."""
    return 0.5 + 0.5 * erf(log(max(left, 0.01) / max(seconds, 0.01)) / 0.6)


def rests(ground, held):
    """What a result out of the model's memory rests on, by how firmly it held it. None: that cannot be told."""
    return ground if held is None or held >= KNOWN[0][0] else next(name for least, name in KNOWN if held >= least)


def listed(things):
    things = list(things)
    return things[0] if len(things) == 1 else f"{', '.join(things[:-1])} and {things[-1]}"


def laid(chosen):
    """Pieces of a document as they lie before a reader: each under the place where it stands."""
    return "\n\n".join(f"[{where}]\n" + "\n".join(said) for _, where, said in chosen)


class Thinking:
    """What can be done about a request by thinking, proposed to the controller step by step from what the shared state holds."""

    def __init__(self, mind):
        self.mind, self.state, self.pool = mind, mind.state, None
        self.experience, self.projects, self.hands, self.read = Experience(self), Projects(self), Hands(self), {}        # read: the documents that came with the requests that are open, in parts
        self.entry = {}                             # and what every step is told of them: what came, and which of its parts lie before whoever answers
        self.lay_out, self.handed, self.piece = self.projects.lay_out, self.projects.handed, self.projects.piece

    # ---- what there is to work with

    def model(self):
        return M.found()

    def slots(self):
        model = self.model()
        return model.slots if model else 0

    def submit(self, work):
        from concurrent.futures import ThreadPoolExecutor
        if self.pool is None:
            self.pool = ThreadPoolExecutor(4, thread_name_prefix="eic-thought")
        return self.pool.submit(work.voice, work.stop)

    def close(self):
        if self.pool:
            self.pool.shutdown(wait=False, cancel_futures=True)

    def covers(self, request):
        """Can thinking still get somewhere with this request?"""
        return bool(self.world(request) or self.model()) and not (request["basis"] or {}).get("given up") and not (request["need"] or {}).get("inner")

    @staticmethod
    def world(r):
        """The address of a world that the person handed over with a request, or None."""
        held = ((r["need"] or {}).get("data") or {}).get("world")
        held = {"address": held} if isinstance(held, str) else held
        return held if isinstance(held, dict) and str(held.get("address", "")).startswith(("http://", "https://")) else None

    def trail(self, rid):
        return self.state.find("finding", "request=?", (rid,))

    def learned(self, ground, work=None):
        """How often results that rest on this have been right: a first guess, moved by outcomes, and moved again by those for this kind of work."""
        right, n = (self.state.memo("grounds") or {}).get(ground, (0, 0))
        rate = (HOLD * GROUNDS.get(ground, 0.5) + right) / (HOLD + n)
        right, n = (self.state.memo("records") or {}).get(work, {}).get(ground, (0, 0))
        return min(0.98, max(0.05, (HOLD * rate + right) / (HOLD + n)))

    def taking_in(self, r, model):
        """What is meant, needed and missing is written down first, for every request alike. Whoever takes a request in is handed the lessons that fit it and the names of work so far, like the chart at
        the bedside holds this patient's findings. The record of how often each kind of evidence was right is the controller's to reckon with, as numbers."""
        rid = r["id"]
        return self.work("understand", r, lambda stop, r=dict(r): T.understand(model, r, self.ways(r), self.lessons(r), self.works(), stop), lambda out: self.understood(rid, out), worth=4.0)

    def ways(self, r):
        """The ways open for a request: the general ones, and the skills and tools whose description comes near it."""
        ways = {k: v for k, v in WAYS.items() if not k.startswith("look up") or self.places(k)}
        ways.update({f"tool {t['name']}": t["about"] for t in self.experience.tools(r)})
        ways.update({f"skill {name}": about for name, about in mechanisms.suited(r["text"], r["need"] or {})})
        return ways

    @staticmethod
    def places(how):
        """Where a way of looking something up leads."""
        here = Q.places()
        general, wanted = [p for p in here if p in ("library", "encyclopedia")], {"look up": [], "look up medicine": ["medical literature"], "look up papers": ["scientific papers"]}[how]
        special = [p for p in here if p in wanted]
        return general if how == "look up" else [*general, *special] if special or how == "look up medicine" and general else []

    def works(self):
        """Kinds of work named so far, the commonest first."""
        seen = Counter((m or {}).get("work") for m in (x["meaning"] for x in self.state.find("request", "meaning LIKE '%\"work\"%'", order="seq DESC", limit=200)))
        return [w for w, _ in seen.most_common(12) if w]

    def lessons(self, r):
        """What earlier requests taught that fits this one. Which lessons were used is noted, so that the outcome counts for them."""
        found = self.experience.lessons(r)
        if found:
            self.state.amend("request", r["id"], "need", lessons=sorted({*((self.mind._request(r["id"])["need"] or {}).get("lessons") or ()), *(i for i, _ in found if i)}))
        return [text for _, text in found]

    def opened(self, r):
        """The ways that experience has opened for requests like this one. Which insight opened them is noted, so that the outcome counts for it or against it, as it does for a lesson.
        What came with examples is tried on them, and what came with pages is read there: no other way is ordered for either."""
        found = [] if (r["need"] or {}).get("shown") or self.documents(r) else self.experience.opened(r)
        if found:
            self.state.amend("request", r["id"], "need", lessons=sorted({*((self.mind._request(r["id"])["need"] or {}).get("lessons") or ()), *(i for i, _ in found)}))
        return {way for _, way in found}

    # ---- what could be done next

    def proposals(self):
        waiting = list(self.mind.each(self.mind.queue(f"AND kind IS NOT NULL AND {self.state.ASKED}", 8)))
        for r in waiting:
            if self.world(r):
                yield from self.venturing(r)
        waiting = [r for r in waiting if not self.world(r)]
        model = self.model()
        if model is None:
            return
        awaited = [r for r in waiting if (r["deadline"] or 0) > time()]
        if awaited or self.experience.owed():       # whoever waits comes first. Then what was told is thought over, since that is of use to everything that comes later. What nobody waits for goes on after both
            left = {r["id"] for r in waiting} - {r["id"] for r in awaited}
            for w in self.mind.running.values():
                w.over |= w.voice is not None and w.subject in left
            waiting = awaited
        for r in waiting:
            if (r["need"] or {}).get("place"):       # a task that is carried out in its own machine, by commands
                yield from self.hands.steps(r, model) if self.covers(r) else ()
            elif (r["need"] or {}).get("files") and not self.documents(r):
                yield from self.projects.steps(r, model) if self.covers(r) else ()
            elif self.covers(r) and not any(True for _ in self.mind.skills_for(r)):
                known, rule = self.state.examples(r["kind"]), self.experience.rule(r["kind"])
                shown = sum(e["source"] == "worked example" for e in known) >= 3 and self.experience.trying(r["kind"])
                if shown or rule and not ((r["basis"] or {}).get("rules tried") or {}).get(rule["id"]):
                    continue                    # a rule that can be tested is worth more than an opinion, so that is tried first where the person has shown examples
                r["shown"] = self.experience.shown(r, known)
                if (r["meaning"] or {}).get("follows"):
                    r["earlier"] = self.earlier(r)
                yield from self.moves(r, model)
        served = [r for r in waiting if self.covers(r)]
        yield from self.experience.proposals(model, bool(served))
        if served:
            self.experience.give_way(served, getattr(model, "slots", 1))
        else:
            yield from self.experience.studying(model)

    def earlier(self, r, most=2):
        """The exchange before a request, for requests that go on from there. A request that brings papers of its own goes on only from an exchange about the same papers,
        and a request in the very words of the one before it does not go on from that one.

        A new chart is a new patient, and a measurement that is repeated is taken again and not read off the last one. A request came with a report and spoke of "this report".
        The request before it had been about another document. EIC took the new one for its continuation, as its own summary of it shared one common word with the earlier answer,
        whoever wrote was shown that exchange, and the account ended with a sentence about the other document. 5 of 33 requests that came with a document had been read like that."""
        own, said = self.papers(r), " ".join(r["text"].split())
        before = self.state.find("request", f"seq<? AND answer IS NOT NULL AND {self.state.ASKED}", (r["seq"],), "seq DESC", most)
        goes = takewhile(lambda b: (not own or self.papers(b) == own) and " ".join(b["text"].split()) != said, before)
        return [(b["text"], b["answer"]) for b in reversed(list(goes))]

    @staticmethod
    def papers(r):
        """The names of what came with a request."""
        return sorted((r["need"] or {}).get("files") or ())

    @staticmethod
    def late(r):
        """Is it time to finish with what there is? Only where the person has said how long they will wait."""
        return bool((r["need"] or {}).get("within")) and (r["deadline"] or 0) - time() < LATE

    def due(self, r):
        """When a train of thought has to come to its result, so that there is time left to say it. None if nobody waits."""
        need = r["need"] or {}
        return (r["deadline"] or 0) - LATE - min(max(6.0, 60 / self.pace()), self.left(r, need) / 2) if need.get("within") else None

    def pace(self):
        """Word parts a second that the language model manages on this machine, reading and waiting included. The first guess counts as much as ten seconds of experience."""
        spent = getattr(self.model(), "spent", None) or {}
        return max(0.5, (spent.get("written", 0) + 10 * PACE) / (spent.get("seconds", 0.0) + 10))

    def work(self, action, r, voice, finish, seconds=None, stage="", worth=2.0, chance=None, gone=None):
        """A step for the controller to weigh. How long such steps take is known from those before, or else from how much there is to write. gone: (way, what, step), as it is noted if it is called off."""
        from .mind import Work
        seconds = LENGTH[action] / self.pace() if seconds is None else seconds
        if voice:
            seconds = self.mind.lasting(action, stage, seconds)
        out = Work(action, r["id"], finish, seconds=seconds, worth=worth, stage=stage, voice=voice, chance=chance)
        out.gone = gone or (action, None, None)
        return out

    def moves(self, r, model):
        """The steps that make sense for one request as things stand."""
        rid, meaning, need, trail = r["id"], r["meaning"] or {}, r["need"] or {}, self.trail(r["id"])
        mine = [w for w in self.mind.running.values() if w.subject == rid and not w.over]
        doing = {w.action for w in mine}
        if self.documents(r):
            r["sent"] = self.sent(r, model)         # whatever is done about the request from here on is done knowing what came with it
        if "asks" not in meaning and (orders := self.experience.orders(r)):
            yield self.work("standing orders", r, None, lambda _: self.ordered(rid, orders), 0.05, worth=4.0, chance=0.95)
            return
        if "asks" not in meaning:
            if "understand" not in doing:
                r["earlier"] = self.earlier(r)
                yield self.taking_in(r, model)
            if self.documents(r):                   # nobody gives an opinion on a chart that they have not opened: what came with the request is read first, and the model is not asked blind
                if "look up" not in doing and self.unopened(r, trail):
                    yield self.reading(r, meaning, model)
            elif "compose" not in doing and not any(f["way"] == "draft" for f in trail):        # at the same time the model answers in its own way
                yield self.recalling({k: v for k, v in r.items() if k != "earlier"}, meaning, model)
            if "use tool" not in doing:             # a tool for just this is used before EIC has thought about anything
                yield from [w for w, _ in self.at_hand(r, meaning, need, trail, mine, model)][:1]
            if "look up" not in doing and self.recalled(trail) and self.unread(r, trail):          # the answer came out of a memory that does not hold it, so the books are opened while EIC still thinks about what is meant
                yield self.leafing(r, meaning, model)
            return
        if need.get("again"):
            if not doing & {"reconsider", "amend"}:         # where the answer as it stood can be added to, that is tried once. Otherwise, and where it came to nothing, other ways are looked for
                yield self.amending(r, need, model) if self.amendable(r, need, trail) else self.reconsidering(r, meaning, need, trail, model)
            return
        if need.get("measurable") and "limits" not in (r["success"] or {}) and "read limits" not in doing:          # the request sets rules for the form: what it says of the answer's length is read off it as numbers
            yield self.work("read limits", r, lambda stop: T.limits(model, r, stop), lambda out: self.limited(rid, out), worth=1.5)
        lacking = any(f["way"] == "draft" and f["body"].get("bare") == "" for f in trail)          # whoever tried to answer did not know, so a fact is missing and not a better text
        yield from (self.settling if meaning.get("one") or lacking else self.crafting)(r, meaning, need, trail, mine, doing, model)

    # ---- worlds that nobody has explained

    def venturing(self, r):
        """A world is worked out by acting in it. What paid off in earlier worlds says what to try first, and the way through a stage that is known already is gone at once."""
        rid, world = r["id"], self.world(r)
        if "asks" not in (r["meaning"] or {}):
            yield self.work("standing orders", r, None, lambda _: self.faced(rid, world), 0.05, worth=4.0, chance=0.99)
        elif not any(w.subject == rid and not w.over for w in self.mind.running.values()):
            seconds, most = max(5.0, (r["deadline"] or 0) - time() - 5.0), min(20000, max(1, int(world.get("actions") or 2000)))
            yield self.work("explore world", r, lambda stop: W.explore(world["address"], most, seconds, self.state.memo("worlds"), (self.state.memo("routes") or {}).get(world["address"]), stop, lambda text: self.going(rid) and self.true(rid, text, "what the world did")),
                            lambda out: self.explored(rid, world, out), seconds, worth=4.0, chance=0.9)

    def faced(self, rid, world):
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] != "open":
                return False
            self.state.amend("request", rid, "meaning", asks=T.shown((T.sentences(request["text"]) or [request["text"]])[0], 200), purpose="find out how this world works and finish it", work="unknown world", harm=False, one=False, follows=False)
            self.state.amend("request", rid, "need", result="the world finished, and an account of how it works", format=None, steps=[{"how": "explore", "what": world["address"], "turn": 0}], turn=0, measurable=False)
            self.state.set("request", rid, truth={"facts": [], "still unknown": ["what its controls do", "what the things in it are", "what counts as success"]}, change={"missing": "Nobody has explained this world to me, so I find out by acting in it.", "type": "knowledge"},
                           success={"criteria": ["The world itself says that every stage is done."], "judged by": ["the world"]})
        return True

    def explored(self, rid, world, out):
        """What was learned about trying things serves in every later world, and the way through a stage serves when this one is met again."""
        with self.state.together():
            if out.get("learnt"):
                self.state.memo("worlds", W.merged(self.state.memo("worlds"), out["learnt"]))
            if out.get("routes"):
                self.state.memo("routes", dict([*(self.state.memo("routes") or {}).items(), (world["address"], out["routes"])][-50:]))
            if not self.going(rid):
                return False
            stages, actions = out.get("stages", 0), out.get("actions", 0)
            said = f"{'I finished the whole world' if out.get('won') else f'I finished {stages} stage' + 's' * (stages != 1)} in {actions} actions." if actions else "I could not get into this world."
            self.note(rid, "explore", world["address"], 0, "found" if stages else "nothing", said, {**{k: out.get(k) for k in ("won", "stages", "actions", "won by", "error")}, "ground": "tried out"})
            note = None if out.get("won") else f"It is not finished. {'It stopped answering: ' + out['error'] if out.get('error') else 'I did not find out what the next stage wants of me.'}"
            self.mind.answer(self.mind._request(rid), "\n".join([said, *(f"- {x}" for x in out.get("account") or ())]), {"standing": "thought out", "ground": "tried out", "method": "I acted in it and compared what happened with what I expected. The world itself reported each finished stage.", "sources": [world["address"]], "result": None,
                             "lines": [], "checked": None, "lessons": [], "searched": [], "doubts": [note] if note else []}, 0.95 if out.get("won") else 0.05, None, note)
        return bool(stages)

    # ---- questions with one right answer

    def choices(self, r, trail):
        """The answers a request offers to choose from, by label. None at all if two steps or more came to a result and not one of the results is among them: then the list was never the choices.

        When every reading falls outside the reference range, the range is looked at before the readings are thrown away. A list that a request ends with may be what there is to choose from, or what there is
        to add up, and its words do not always tell which. What the ways come to does: whoever is asked to choose names a choice. Asked what was left of three machines after five numbered rules, EIC's program
        came to the right counts twice, and both were thrown out because they were none of the five rules."""
        options = T.choices(r["text"])
        found = [f["body"]["bare"] for f in trail if f["status"] == "found" and (f["body"] or {}).get("bare")] if options else ()
        return options if len(found) < 2 or any(T.offered(bare, options) for bare in found) else {}

    def lines(self, r, trail):
        """What speaks for which result: one line of evidence for every way that came to one by itself."""
        meaning, need, options, out = r["meaning"] or {}, r["need"] or {}, self.choices(r, trail), []
        shown = (need.get("shown") or {}).get("examples") or []
        wrong = [f["answer"] for f in trail if f["way"] == "examples" and f["status"] == "failed"]
        for f in trail:
            body = f["body"] or {}
            if f["status"] == "found" and body.get("bare") and not body.get("repeats") and T.offered(body["bare"], options) and instances.fits(body["bare"], shown) and not any(T.alike(body["bare"], str(no), options) for no in need.get("not") or ()):
                ground = body["ground"]
                sure = min(0.95, body["sure"]) if ground == "rule" else self.learned(ground, meaning.get("work"))
                if shown and ground in HEAD and ground != "by example":            # the examples could test it and have not. Saying the same again tries nothing either
                    ground = "misread" if any(T.alike(body["bare"], w, options) for w in wrong) else "untried"         # it came from a reading that gets an example wrong
                    sure, same = min(sure, self.learned(ground, meaning.get("work"))), next((i for i, line in enumerate(out) if line[1] == ground and T.alike(line[0], body["bare"], options)), None)
                    if same is not None:
                        out[same] = max(out[same], (out[same][0], ground, sure, f["id"]), key=lambda line: line[2])
                        continue
                out.append((body["bare"], ground, sure, f["id"]))
        seen = {f["id"] for f in trail if (f["body"] or {}).get("saw") or (f["body"] or {}).get("ground") in ("inferred", "document")}
        if informed := [line for line in out if line[3] in seen]:          # the same head has answered since with a finding in view. What it said before it knew of that says nothing any more where it differs: an impression from before the laboratory result
            out = [line for line in out if line[1] not in HEAD or line[3] in seen or any(T.alike(line[0], known[0], options) for known in informed)]       # has no vote against the one after it. Of two answers of the model that differed, the first was right once in 12
        if self.unknown(trail):                     # asked in full, the head said that it does not know. That is a finding too. What the same head offers when it is pressed, with nothing new in view, is a guess then,
            guess = self.learned("guesswork", meaning.get("work"))           # and the first thought that it was made to give is none at all. An order that says "hold if unsure" is not overruled by asking once more
            out = [(line[0], "guesswork", min(line[2], guess), line[3]) if line[1] in HEAD and line[1] != "by example" and line[3] not in seen else line for line in out if line[1] not in HUNCHES]
        if any(line[1] in HEAD and line[1] not in HUNCHES for line in out):         # the same head has thought about it since. Of 218 practice answers 77 of 109 were right where the first thought had been the same, and 81 of 109 where it had not, so it says nothing any more
            out = [line for line in out if line[1] not in HUNCHES]
        known = [line[0] for line in out]
        for f in trail:                             # a verdict speaks for a result or against it, as strongly as such verdicts have been right
            for result, holds in (f["body"] or {}).get("verdicts") or () if f["way"] == "prove" else ():
                if any(T.alike(result, k, options) for k in known):
                    right = self.learned("tested", meaning.get("work"))
                    out.append((result, "tested", right if holds else 1.0 - right, f["id"]))
        return out

    @staticmethod
    def unknown(trail):
        """The answer in which the model, asked in full and in its own way, said that it does not know. None if it gave a result, or has not answered."""
        return next((f for f in trail if f["way"] == "draft" and f["status"] == "found" and f["answer"] and (f["body"] or {}).get("bare") == "" and not f["body"].get("settled") and not f["body"].get("repeats")), None)

    def fact(self, need, trail):
        """Is this a fact that the model, asked in full, said it does not know, and that the plan wanted looked up and nothing else?"""
        return bool(self.unknown(trail)) and all(s["how"].startswith("look up") for s in need.get("steps") or [] if not s["turn"])

    @staticmethod
    def unsaid(meaning, best, said=None):
        """Is no answer the answer here? Where the person has said that they would rather have none than a wrong one, and what was found is likelier wrong than right by EIC's own account.

        A laboratory prints no number below its limit of quantification where the ward has asked for values it can act on: it prints that the value lies below the limit. EIC was asked for a share,
        under the words that saying so is better than a wrong answer, and handed over a range at a certainty of 2 in 10. The range was wrong.
        said: the model's own words that it does not know, where nothing more than a guess has come since. Those are no answer either, and they do not go out in its place: of 31 answers that EIC withheld, three went out
        in such words with a result named in them after all, and whoever read them counted each as a wrong answer."""
        return bool((meaning or {}).get("abstain") or (meaning or {}).get("wish")) and (said is not None or best is not None and best["sure"] < FAIR)

    @staticmethod
    def hold_unread(r, meaning, best, said=None):
        """Is it still to be read what the person ordered for the case that EIC does not know? Only where that case has arisen: the result so far is likelier wrong than right, or the model has said that it does not know
        and nothing more than a guess has come since (said), nothing of such an order was noted at admission, and the request says more than what it asks.
        On 12 of 32 questions that carried such an order it was never read, as there was no result that could have stood below one chance in two: there was none at all."""
        return (said is not None or best is not None and best["sure"] < FAIR) and not meaning.get("abstain") and "wish" not in meaning and len(T.own_sentences(r)) > 1

    def hold_noted(self, rid, words):
        """Note the words of the request that order to say so where the answer is not known, or that it has none."""
        self.state.amend("request", rid, "meaning", wish=words)
        return True

    def quiet(self, rid):
        """EIC's own plain words that it does not know, noted as what goes out."""
        return self.state.get("finding", self.note(rid, "draft", None, answer=SILENT, body={"bare": "", "ground": "knowledge", "from": [], "settled": True, "repeats": True}))

    def declining(self, rid):
        """Hand over that EIC does not know, in EIC's own plain words, which name no guess.

        A laboratory that cannot validate a result reports that there is none. It does not release the value with a remark beside it, because whoever reads the report acts on the value.
        The model's own words went out here before, where it had said that it did not know. Asked in which version something was first supported, it wrote that it should not guess, named a version in the next sentence
        and added that it was not sure. That was EIC's "I do not know", and the version was wrong."""
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] != "open":
                return False
            draft = self.quiet(rid)
        return self.deliver(rid, draft, [], [])

    def withheld(self, trail, best):
        """The model's own words that it does not know, if nothing has been found since that is more than a guess. A guess is then not put in their place: whoever asked hears what is known, and that is nothing.
        Where something was looked for in the meantime and not found, a last sentence says so, as "I would have to look that up" is no longer true then. Only when the time is up do its first words stand for that as well."""
        return self.unknown(trail) if best is None or best["sure"] < FAIR and (all(line["ground"] == "guesswork" for line in best["lines"]) or self.failed(trail, best)) else None

    @staticmethod
    def failed(trail, best):
        """Did a test that was written from the request say of this result that it does not hold, and none that it does? Then it is no finding: a value whose control run failed is not reported as preliminary.
        Asked in which version something was added, the model said that it did not know. A program then found that it works in the version at hand and said "true", the test said that "true" does not hold,
        and when the time was up the answer began "Take it as my best guess" and named no version."""
        verdicts = [holds for f in trail if f["way"] == "prove" and f["status"] == "found" for result, holds in f["body"].get("verdicts") or () if holds is not None and T.alike(result, best["result"])]
        return bool(verdicts) and not any(verdicts)

    def settling(self, r, meaning, need, trail, mine, doing, model):
        """Order one more test for as long as no result is certain enough, then say the result."""
        rid, rivals, turn = r["id"], weigh(self.lines(r, trail), self.choices(r, trail)), need.get("turn", 0)
        for c in rivals:
            c["sure"] = self.experience.steady(c["sure"])
        best, harm = rivals[0] if rivals else None, meaning.get("harm")
        if self.late(r):
            for w in mine:
                w.over = True
            yield self.work("deliver", r, None, lambda _: self.closing(rid, rivals), 0.05, worth=4.0, chance=0.99)
            return
        if self.hold_unread(r, meaning, best, self.withheld(trail, best)) and "read order" not in doing:           # likelier wrong than right so far: what the person ordered for that case is read now, so that it is known by the time anything could go out
            yield self.work("read order", r, lambda stop: T.hold(model, r, stop), lambda out: self.hold_noted(rid, out), worth=3.0)
        looked = not harm or not Q.places() or any(f["way"] == "look up" for f in trail)
        thought = best and all(line["ground"].endswith("thought") and line["ground"] != "thought" for line in best["lines"])        # a first thought is never the last word
        within = self.mind.inside(r)
        within = within and within["deadline"] > time()             # the search for the rule behind the examples in a request. It takes nobody's voice and ends by itself after seconds
        owed = self.owed(r, meaning, need, trail, mine, best, model)
        if best and best["sure"] >= (SAFE if harm else SURE) and looked and not thought and not owed:
            if within and not any(line["ground"] == "rule written" for line in best["lines"]):
                return                              # what the examples themselves say is heard before an answer goes out
            for w in mine:
                w.over |= w.action in FINDING | {"reconsider"} or w.stage == "first"          # settled, so the other tests are called off
            yield from self.saying(r, meaning, need, trail, doing, rivals, model)
            return
        for w in mine:
            if best and best["sure"] >= FAIR and self.overdue(w):
                w.over = True                       # whoever waits for a test that does not come back loses time and learns nothing
                self.note(rid, *w.gone, "nothing", body={"error": "This took too long, so I went on without it.", "ground": "thought" if w.action == "think" else None})
        first = next((w for w in mine if w.stage == "first" and not w.over), None)
        long = first and self.dragging(first)
        if any(w.action in FINDING | {"compose", "reconsider"} for w in mine if not w.over and not (long and w is first) and not self.overdue(w)):           # one test at a time, as each result decides whether the next is needed at all.
            return                                  # But nobody stands idle behind a test that is long overdue: it goes on, and the next one is ordered beside it
        test = self.next_test(r, meaning, need, trail, mine, model)
        if test and owed not in (None, True) and test.action != owed.action and in_time(owed.seconds, self.left(r, need) - test.seconds) < SURE:
            test = owed                             # another test goes before the one that the plan called for only if that one would still be back in time afterwards. In a practice round a second opinion was ordered before
                                                    # the program for a puzzle and ran until the time was up, and a skill that did not fit took 119 seconds of another's, after which the program no longer fitted. Neither program started
        if not test and not looked:                 # what could hurt someone is looked up in any case, however seldom that has brought anything so far
            test = next((w for w in self.planned(r, meaning, need, trail, mine, model) if w.action == "look up" and w.seconds <= self.left(r, need)), None)
        if not test and owed is not True:
            test = owed
        if test:
            yield test
            return
        if first or within:
            return
        desk = bool(self.documents(r)) and not self.found(trail)[0]           # the pages were looked through, and no one sentence of them answers
        if (desk or thought and not self.documents(r)) and not self.answered(trail):
            yield self.from_the_desk(r, meaning, trail, model) if desk else self.recalling(r, meaning, model)         # an answer has to be written in any case. Whoever writes it does not hear the first thought, and so checks it at no cost
            return
        if turn < (ROUNDS if self.idea(trail) or self.open(need) else 1) and (best is None or best["sure"] < FAIR) and (Q.places() or not self.fact(need, trail)):
            again = self.reconsidering(r, meaning, need, trail, model)          # not for a fact when there is no book at hand: a new plan could lead to nothing but a book. Asked under a rule that allows no look-ups, EIC planned three more times
                                                    # for a fact that it had said it did not know, and so took 281 seconds to say what it had said after 46
            test = self.work("look up", r, None, None, stage=meaning.get("work", ""))          # what it leads to takes about as long as such a test
            if self.mind.chance(again) * 0.5 ** (1 + sum(self.vain(trail).values())) * (worth(GROUNDS["source"]) - worth(best["sure"] if best else 0.0)) / (again.seconds + test.seconds) > self.price(need, harm):
                yield again
                return
        yield from self.saying(r, meaning, need, trail, doing, rivals, model)

    def owed(self, r, meaning, need, trail, mine, best, model):
        """The test that the plan itself called for and nobody has gone yet: a program for what is to be worked out, a source for a fact. As long as only EIC's own head has spoken and the test would be back in time, no answer goes out without it. True if it is under way.

        Nobody is sent home with the test they were booked for outstanding. Of 18 practice questions whose plan named such a test, eleven were answered without it, as a second look by the same eyes had seemed enough or no second of waiting worth it.
        Where EIC's own answer was wrong, its second opinion did not once say so. Its programs did in two cases of three, and a source in all twelve where one was found."""
        if not best or not all(line["ground"] in HEAD for line in best["lines"]):
            return None
        if any(w.action in ("compute", "look up") and not w.over for w in mine):
            return True
        gone, brought = {f["way"] for f in trail}, T.brings(r["text"])
        if self.unopened(r, trail) and (w := self.reading(r, meaning, model)).seconds <= self.left(r, need):
            return w                                # their own records are read before anybody says what stands in them
        for w in self.planned(r, meaning, need, trail, mine, model):             # what the plan names. A program for whatever is reasoned out is a test like any other, and is ordered if it is worth its time
            program = w.action == "compute" and "compute" not in gone
            source = w.action == "look up" and not brought and "look up" not in gone and Q.places()
            if (program or source) and w.seconds <= self.left(r, need):
                return w
        for w in self.on_order(r, meaning, need, gone, model):
            if w.seconds <= self.left(r, need):
                return w
        return None

    def on_order(self, r, meaning, need, gone, model):
        """The tests that experience has ordered for requests like this one and that nobody has gone yet. A test that would have shown what was missed is done for the next patient who comes in the same way,
        whatever the plan for them says: where EIC's head had given the same wrong answer twice and its plan named a look-up, no program was on offer, and the answer went out on the head's word."""
        opened, rid = need.get("opened") or (), r["id"]
        if "program" in opened and "compute" not in gone:
            yield self.computing(r, meaning, None, {"how": "compute", "what": meaning.get("asks") or "what the request asks for", "other": 0}, model)
        if "worked out" in opened and "work out" not in gone:
            yield self.work("work out", r, lambda stop: T.derive(model, r, stop), lambda out: self.derived(rid, out), stage=meaning.get("work", ""))

    @staticmethod
    def vain(trail):
        """How often each way has come to nothing for this request. Each time makes it half as likely that the same way helps after all."""
        return Counter(f["way"] for f in trail if f["status"] in ("nothing", "failed"))

    @staticmethod
    def overdue(w):
        """Has a test taken so much longer than such tests take that nobody should wait behind it any more? A consultation that does not come is chased, and meanwhile the next thing is done.
        In a practice round a skill that did not fit the question took 203 of its 300 seconds and failed. The program that would have answered it waited behind that the whole time, and never started."""
        return w.action in FINDING and monotonic() - w.started > PATIENCE * max(w.seconds, 10.0)

    def dragging(self, first):
        """Whoever is still thinking about the first answer is not stopped, but nobody waits for them any longer. The time counts from the first word on, because a long text has to be read before anybody can answer."""
        begun = getattr(self.model(), "begun", {}).get(first.stop) or first.started + max(0, len(self.mind._request(first.subject)["text"]) - 1000) / READS
        return monotonic() - begun > max(LONG[0], LONG[1] / self.pace())

    def outweighed(self, rid, model):
        """Is another kind of test of the same request being written or read just now? It was only ordered because the first answer drags, and is worth more for its time. So that answer waits meanwhile, as in shock the blood goes first to the organs that cannot wait: two replies at once each take twice as long.
        The same holds while the request is being understood. The primary survey is finished before anybody starts on the rest: it is short, and what is to be tested, what counts as success and when an answer may go out all wait for it.
        Understanding one practice question took 64 seconds, 20 to read it and 43 to write 211 word parts at half speed beside the first answer, which was called off later. Alone it writes them in 19."""
        speaking = getattr(model, "speaking", ())
        return any(w.stop in speaking for w in list(self.mind.running.values()) if w.subject == rid and w.voice and not w.over and w.action not in THINKS)

    @staticmethod
    def idea(trail):
        """Has any way come to a result by itself, apart from a first thought?"""
        return any(f["status"] == "found" and f["way"] != "guess" and f["body"].get("bare") and not f["body"].get("repeats") for f in trail)

    @staticmethod
    def answered(trail):
        """Has the language model answered in its own way, or with the pages before it that the person sent?"""
        return any(f["way"] == "draft" and f["body"].get("ground") in OWN | {"document"} for f in trail)

    @staticmethod
    def blank(trail):
        """Has EIC thought about it and said that it does not know?"""
        return any(f["way"] == "opinion" and f["status"] == "nothing" and not f["body"].get("error") for f in trail)

    @staticmethod
    def programs(need):
        """The steps that a program could work out, and those that have to be reasoned out, as whoever plans mostly does not see that sorting, counting and comparing are work for a program. One that only states an answer is found out.
        Where the request shows examples there are none: a program for the open case alone only carries out what somebody has made of the request, right or wrong, and one that does the examples as well can be tested on them."""
        return [s for s in need.get("steps") or () if s["how"] in ("compute", "reason") and not need.get("shown")]

    def computable(self, need, trail, options):
        """Is this for a program to work out? So the plan says, until a program has come back without a result that could be right."""
        back = [f["body"].get("bare") for f in trail if f["way"] == "compute"]
        return bool(self.programs(need)) and (not back or any(bare and T.offered(bare, options) for bare in back))

    @staticmethod
    def open(need):
        """Can this be thought or worked out at all, or is it a fact that one either finds or does not?"""
        return bool({s["how"] for s in need.get("steps") or []} & {"know", "reason", "compute", "build"})

    def further(self, r, meaning, need, trail, mine, model):
        """Every test that could still be ordered, each worth what its result is expected to change. The order follows from that and from experience, and stands nowhere."""
        rid, turn, work = r["id"], need.get("turn", 0), meaning.get("work", "")
        found, tried, first = self.found(trail)[0], Counter(f["way"] for f in trail), any(w.stage == "first" for w in mine)
        unseen = bool(self.documents(r))            # what came as a document is before nobody but whoever reads it, so nobody else is asked what it says: an opinion on a chart that was never opened
        loose = [f["id"] for f in trail if f["status"] == "found" and f["way"] in ("skill", "tool", "look up", "compute") and not f["body"].get("bare")]
        if loose and not any(set(loose) <= set(f["body"].get("from") or ()) for f in trail if f["way"] == "draft"):
            ground = self.found([f for f in trail if f["id"] in loose])[1]          # something was found that has to be read before it is an answer
            if all(f["way"] == "look up" and f["body"].get("open") for f in trail if f["id"] in loose):
                ground = "inferred"                 # no source names the result. It is what the one head makes of what a source says, and as often right as that has turned out to be
            yield self.composing(r, meaning, trail, None, model, ground=ground, own=True), ground
        if self.recalled(trail) and self.unread(r, trail):
            yield self.leafing(r, meaning, model), "source"
        if self.unopened(r, trail):
            yield self.reading(r, meaning, model), "source"
        for w in self.planned(r, meaning, need, trail, mine, model):
            yield w, self.standing(self.experience.tool(w.stage.split("#")[-1])) if w.action == "use tool" else {"look up": "source", "compute": "program"}.get(w.action, "skill")
        yield from self.at_hand(r, meaning, need, trail, mine, model)
        if not self.answered(trail) and not first and not self.documents(r):
            yield self.recalling(r, meaning, model), "knowledge"
        if need.get("shown"):                       # whoever shows examples has said how to test an answer. So what follows is tried on them, and nobody is asked for one more opinion
            rules, followed = [f for f in trail if f["way"] == "rule" and f["body"].get("ground") == "rule written"], tried["examples"]
            if followed < 2 * (1 + turn):           # first as quickly as possible. Only if that gets an example wrong is it thought through aloud
                w = self.work("follow examples", r, lambda stop: T.by_example(model, need["shown"], followed, stop, aloud=followed % 2 == 1), lambda out: self.followed(rid, out), stage=work)
                w.seconds = max(w.seconds, (self.as_long(rid, mine) or 0.0) if followed % 2 else 0.0)
                yield w, "by example"
            if len(rules) < 1 + turn:
                yield self.work("hypothesize", r, lambda stop: E.written(model, need["shown"], [f["body"]["idea"] for f in rules], stop, len(rules)), lambda out: self.wrote_rule(rid, out), stage=work), "rule written"
            return
        if (self.fact(need, trail) or not self.open(need)) and (not self.idea(trail) or self.blank(trail)):
            if self.unknown(trail) and not tried["work out"] and not unseen:           # before it stands as unknown: does it follow from what the request itself states?
                yield self.work("work out", r, lambda stop: T.derive(model, r, stop), lambda out: self.derived(rid, out), stage=work), "worked out"
            return                                  # nobody has an idea, and a fact that is not known cannot be thought up. That holds whatever is planned later, where it has said itself that it does not know, and that the answer rests on what a reference work would hold
        programs = self.programs(need)
        aloud = any(f["way"] == "compute" and f["body"].get("aloud") for f in trail)           # it has to be thought through, which somebody does already
        if (programs or "program" in (need.get("opened") or ()) or not need.get("shown") and self.learned("program", work) > GROUNDS["program"]) and tried["compute"] < 2 * (turn + 1) and not aloud and not unseen:
            yield self.computing(r, meaning, None, {**(programs[-1] if programs else {"how": "compute", "what": "what the request asks for"}), "other": tried["compute"]}, model), "program"
        if tried["opinion"] < 1 + turn and not first and not unseen:           # asking the same mind twice at once only makes both answers take twice as long
            second = self.work("opinion", r, lambda stop: T.opinion(model, r, [], self.lessons(r), False, stop, seed=1 + turn, due=self.due(r)), lambda out: self.thought(rid, out, "unfinished" if out["cut"] else rests("reasoned", out.get("held"))), stage=work)
            second.seconds = max(second.seconds, self.as_long(rid, mine) or 0.0)
            yield second, "guesswork" if self.recalled(trail) else "reasoned"         # a memory that does not hold something does not hold it the second time either
        lines = self.lines(r, trail)
        results = [c["result"] for c in weigh(lines, self.choices(r, trail))][:4] if lines else []
        pages = self.cited(r, trail) if unseen and results else []            # what was read off the person's own pages is read back against them, and nobody who was only told it is asked what they think of it
        if pages and tried["prove"] < 1 + turn:
            reads = getattr(model, "reads", None)
            takes = LENGTH["read back"] / self.pace() + sum(len(text) for _, text in pages) / 3 / (reads() if reads else M.READS)           # the pages have to be read before anything is said of them
            yield self.work("read back", r, lambda stop: T.on_the_page(model, r, results, pages, stop), lambda out: self.proved(rid, results, out), takes, stage="own text", gone=("prove", "the pages it stands on", None)), "tested"
        if lines and programs and tried["prove"] < 1 + turn and not unseen:
            yield self.work("prove", r, lambda stop: T.prove(model, r, results, stop), lambda out: self.proved(rid, results, out), stage=work), "tested"
        if "thought" not in [f["body"].get("ground") for f in trail if f["body"]] and not first and (not unseen or found and not pages):
            yield self.work("think", r, lambda stop: T.opinion(model, r, found, self.lessons(r), True, stop), lambda out: self.thought(rid, out, "thought", bool(found)), stage=work, gone=("opinion", "at length", None)), "guesswork" if self.recalled(trail) else "thought"

    def as_long(self, rid, mine):
        """How long a second opinion takes at least: as long as the first answer did, since it is the same request to the same model. If that one is still being written, as long as those took in the end that were not finished by then either.
        Whoever has the same training puzzles over it just as long, and then another sort of test is worth more."""
        first = next((w for w in mine if w.stage == "first"), None)
        if not first:
            return next((e["seconds"] for e in self.state.find("event", "action='compose' AND subject=?", (rid,), "seq", 1)), None)
        spent = monotonic() - first.started
        past = sorted(e["seconds"] for e in self.state.find("event", "action='compose' AND seconds>?", (spent,), "seq DESC", 200))
        return past[len(past) // 2] if len(past) >= 5 else 2 * spent

    @staticmethod
    def left(r, need):
        """Seconds until the answer has to be there."""
        return (r["deadline"] or 0) - time() - LATE if need.get("within") else 1e9

    @staticmethod
    def price(need, harm=False):
        """What each second of waiting has to bring. Whoever has said how long they will wait has given that time, and nobody is sent home while the test they were booked for is still outstanding and the clinic is open.
        Of 29 practice questions EIC handed over two wrong answers after 29 and 40 seconds of the 300 it had: its own plan had called for a program, which was never run, as no second of waiting seemed worth it."""
        within = need.get("within")
        return (min(PRICE, DOUBT / within) if within else PRICE) * (0.3 if harm else 1.0)

    def next_test(self, r, meaning, need, trail, mine, model):
        """The test that is expected to change the decision most for each second it takes. None if no test is worth the time."""
        lines, options, best, most = self.lines(r, trail), self.choices(r, trail), None, self.price(need, meaning.get("harm"))
        left, vain, first = self.left(r, need), self.vain(trail), any(w.stage == "first" for w in mine)
        held = self.computable(need, trail, options) or T.brings(r["text"])          # the request itself holds what is needed
        late = {w.action for w in mine if not w.over and self.overdue(w)}            # what does not come back is not ordered a second time beside itself
        for w, ground in self.further(r, meaning, need, trail, mine, model):
            if w.action in late or w.seconds > left or first and held and ground == "source":            # it would not be back in time, or takes the machine from somebody who is thinking it through, for something that seldom helps
                continue
            w.worth = gain(lines, ground, self.learned(ground, meaning.get("work")), options)
            w.chance = self.mind.chance(w) * in_time(w.seconds, left) * (SELDOM if held and ground == "source" and w.stage != "own text" else 1.0) * 0.5 ** vain[WAY.get(w.action, w.action)]
            if (value := w.chance * w.worth / max(w.seconds, 0.5)) > most:
                best, most = w, value
        return best

    def saying(self, r, meaning, need, trail, doing, rivals, model):
        """Put the settled result into the words the person asked for, and hand it over."""
        rid, options, best = r["id"], self.choices(r, trail), rivals[0] if rivals else None
        if doing & {"compose", "mend"}:
            return
        said = self.withheld(trail, best)
        if self.hold_unread(r, meaning, best, said):          # nothing goes out below one chance in two, and no "I do not know" in the model's words either, before it is known what the person ordered for that case
            return
        drafts = [f for f in trail if f["way"] == "draft" and f["status"] == "found" and f["answer"] and (not best or f["body"].get("bare") and T.alike(f["body"]["bare"], best["result"], options) and T.stated(best["result"], f["answer"], options)) and (f["body"].get("settled") or len(f["answer"].split()) <= WORDY)]
        written = sum(f["way"] == "draft" and bool(f["body"].get("settled")) for f in trail)
        if self.unsaid(meaning, best, said):        # they would rather have no answer than a wrong one, and this one is likelier wrong than right, or there is none: EIC says so in its own words
            yield self.work("deliver", r, None, lambda _: self.declining(rid), 0.05, worth=3.0, chance=0.99)
            return
        if said:                                    # it has said that it does not know, and nothing more than a guess has come since. A guess is not put in the place of its words
            best, rivals = None, []
            drafts = [f for f in trail if f["way"] == "draft" and f["status"] == "found" and f["body"].get("settled")]
        if said and not any(f["way"] in SOUGHT and (f["way"] != "look up" or f["body"].get("searched")) for f in trail):       # nothing was looked for since either, so its own words still say all there is to say, and nobody writes them again
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, said, [], []), 0.05, worth=3.0, chance=0.99)
        elif drafts and (best or written):
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, drafts[-1], rivals, []), 0.05, worth=3.0, chance=0.99)
        elif written < 3:
            yield self.composing(r, meaning, trail, None, model, settled=self.settled(best), result=best and best["result"])
        else:
            some = [f for f in trail if f["way"] == "draft" and f["body"].get("settled")]
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, some[-1], rivals, []), 0.05, chance=0.9)

    @staticmethod
    def settled(best):
        """What the last words to the person start from."""
        if best is None:
            return "This could not be found out. Say plainly what is not known, and what is."
        rows = f"All {str(best['result']).count(chr(10)) + 1} lines of it belong to the answer, one below the other, also where one line is asked for. " if "\n" in str(best["result"]) else ""
        if best["sure"] < FAIR:
            return f"This could not be settled. The likeliest is {best['result']}\n{rows}Give it as your best guess, unchanged and in the form that the request asks for, and say plainly that you could not confirm it."
        if T.attached(best["result"]):             # a printout is attached to the report, and nobody types it in again
            return (f"The result has been worked out and is settled: {best['result']}\nIt is long, so do not write it out again. Write the answer in the form that the request asks for, and put {T.HERE} on a line of its own "
                    f"where the result belongs: the result will be put there exactly as it is. Give the reason in one to three sentences, unless the request leaves no room for it. If the request asks for the result and nothing else, reply with {T.HERE} alone.")
        return f"The result has been worked out and is settled: {best['result']}\n{rows}Write the answer with exactly this result in it, unchanged, in the form that the request asks for. Follow everything the request says about the form, also about the last line. Give the reason in one to three sentences, unless the request leaves no room for it."

    # ---- everything that has to be written: texts, advice, plans, explanations, code

    def crafting(self, r, meaning, need, trail, mine, doing, model):
        rid, turn, success = r["id"], need.get("turn", 0), (r["success"] or {}).get("criteria") or []
        checks = {f["body"]["of"]: f for f in trail if f["way"] == "check"}
        drafts = [f for f in trail if f["way"] == "draft" and f["status"] == "found" and f["answer"]]
        left = lambda d: checks[d["id"]]["body"]["faults"] if d["id"] in checks else ["There was no time left to check this answer."]
        if drafts and self.late(r):
            for w in mine:
                w.over = True
            soundest = min(drafts, key=lambda d: (len(left(d)), d["id"] not in checks, -d["seq"]))
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, soundest, [], left(soundest)), 0.05, chance=0.9)
            return
        if self.late(r):                            # nothing has been written yet, and nobody is left waiting without a word
            for w in mine:
                w.over = True
            yield self.work("deliver", r, None, lambda _: self.closing(rid, []), 0.05, worth=4.0, chance=0.99)
            return
        planned, coding = list(self.planned(r, meaning, need, trail, mine, model)), any(s["how"] == "build" for s in need.get("steps") or [])
        if self.documents(r) and self.unopened(r, trail) and not any(w.stage == "own text" for w in mine):
            planned.append(self.reading(r, meaning, model))          # nobody writes about a document that nobody has read
        yield from planned
        doing = {w.action for w in mine if not (coding and w.stage == "first" and self.dragging(w))}            # a program can be written and tried while somebody still thinks aloud about it
        if planned or doing & (FINDING | {"compose", "build", "check", "mend", "reconsider"}):
            return
        newest = max([f["seq"] for f in trail if f["way"] in FACTS and f["status"] == "found"], default=0)
        fit = [d for d in drafts if d["seq"] > newest and (not coding or "untried" in d["body"] or d["body"]["repeats"])]      # code that nobody has run is no answer yet
        last = fit[-1] if fit else None
        failed = [checks[d["id"]] for d in fit if d["id"] in checks and checks[d["id"]]["status"] == "failed"]
        faults = {"answer": last["answer"], "faults": checks[last["id"]]["body"]["faults"]} if last and last["id"] in checks and checks[last["id"]]["status"] == "failed" else None
        own = next((d for d in drafts if "untried" not in d["body"] and not d["body"].get("repeats") and T.blocks(d["answer"]) and not any(b["body"].get("of") == d["id"] for b in drafts)), None)
        if coding and own and not (last and last["id"] in checks and checks[last["id"]]["status"] == "passed"):           # the first answer holds a program that nobody has run yet
            yield self.building(r, meaning, success, None, own, model)
        elif last and last["id"] not in checks:
            if need.get("measurable") and "limits" not in (r["success"] or {}):             # the count is held against the limits of the request, so they are read off it first.
                return                              # Asked by what is under way, the check was ordered in the same pass as that look, passed, and the delivery called the look off after 3 thousandths of a second
            found, parts = self.found(trail)[0], self.brought(r)[0]
            yield self.work("check", r, lambda stop: self.examine(model, r, meaning, success, found, last, stop, parts), lambda out: self.checked(rid, last, out))
        elif last and (checks[last["id"]]["body"].get("declined") or (checks[last["id"]]["body"].get("missing") or "").strip()) and self.beyond(r, trail):
            yield self.reading(r, meaning, model, further=True)            # what the pages on the desk leave open is looked for in the others, before anybody writes the same pages up again or says that it is not known
        elif last and (checks[last["id"]]["body"].get("declined") or checks[last["id"]]["status"] == "passed" or self.experience.sound(checks[last["id"]]["body"]["by"], False) >= FAIR):
            # A check that has mostly cried wolf holds nothing up. And whoever has said that they do not know is not asked again with nothing new in hand: they could only make something up
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, last, [], []), 0.05, worth=3.0, chance=0.99)
        elif last is None or len(failed) < 2 + turn:
            if coding and not any(d["body"].get("untried") for d in fit):
                yield self.building(r, meaning, success, faults, None, model)
            elif faults and checks[last["id"]]["body"].get("relabelled") and self.mendable(trail, last):
                yield self.mending(r, last, checks[last["id"]]["body"]["relabelled"])
            else:
                yield self.composing(r, meaning, trail, faults, model)
        elif turn < ROUNDS - 1:
            yield self.reconsidering(r, meaning, need, trail, model)
        elif not any(w.stage == "first" for w in mine):             # nobody is handed something known to be faulty while a first answer is still being written
            best = min((d for d in drafts if d["id"] in checks), key=lambda d: (len(left(d)), -d["seq"]))
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, best, [], left(best)), 0.05, chance=0.9)

    def building(self, r, meaning, success, faults, first, model):
        return self.work("build", r, lambda stop: T.build(model, r, meaning, success, self.lessons(r), faults, stop, first and first["answer"]), lambda out: self.built(r["id"], out, first and first["id"]))

    @staticmethod
    def examine(model, r, meaning, success, found, draft, stop, parts=()):
        """A draft is read against each point of the request by a step that did not write it, with what can be counted in it counted beforehand. parts: what came with the request, page by page.

        A monitor's own reading is taken before anybody examines the patient, and it is the monitor that counts the pulse. For rules about an answer's form the language model used to write a test program, before
        any answer was there. Of 13 objections of such programs to practice answers ten were wrong. On three requests about documents two of them raised false alarms: one counted how often the word "limitation"
        stood in a text that had to name three limitations, and sent a right draft back three times, 270 of 423 seconds. The other demanded words that nobody had asked for, and EIC put them in.
        The look that was to confirm such an alarm agreed with a false one three times of four when it was told the alarm, and a reader that was not told passed the same text four times of four.
        So no such program is written any more. EIC's own counter counts, and the reader holds the count against the request."""
        if off := Q.mislabelled(draft["answer"], parts):            # a page that the answer names is held against that page, and whoever reads the answer afterwards reads it with the right one
            return {"faults": [f"Page {n} is named for what stands on page {best}: {T.brief(line, 120)}" for line, n, best in off], "missing": "", "answered": True, "by": PAGED, "relabelled": Q.relabelled(draft["answer"], off)}
        if broken := T.over((r["success"] or {}).get("limits"), draft["answer"]):           # a limit is a number, and a program compares numbers: the reader passed two texts in three that were too long
            return {"faults": broken, "missing": "", "answered": True, "by": COUNTED}
        if (desk := draft["body"].get("desk")) and T.ADDED in draft["answer"]:
            first, added = draft["answer"].split(T.ADDED, 1)
            if loose := Q.unfounded(added, desk["text"], first):            # a value is read back against the sheet before it goes into the chart: a line whose figure stands on no sheet is not charted
                kept = "\n".join(line for line in added.split("\n") if not Q.unfounded(line, desk["text"], first)).strip()
                return {"faults": [f"{f} stands neither in the rows that were drawn nor in the first answer, and does not follow from two figures beside it." for f in loose], "missing": "", "answered": True, "by": HELD,
                        **({"relabelled": f"{first}{T.ADDED}\n\n{kept}"} if kept else {})}
            r = {**r, "sent": {"about": desk["about"], "text": desk["text"]}}            # whoever reads an addendum has the rows before them that it was written from, and not the pages of the first answer
        return T.check(model, r, meaning, success, [*found, ("counting", T.measured(draft["answer"], success))], draft["answer"], stop)

    # ---- the steps themselves

    @staticmethod
    def standing(tool):
        return "tool" if tool and tool["status"] == "qualified" else "tool in training"

    def at_hand(self, r, meaning, need, trail, mine, model):
        """Tools that were made for requests of this kind and have not been used on this one, whether or not anybody thought of them."""
        used = {f["what"] for f in trail if f["way"] == "tool"} | {w.stage.split("#")[-1] for w in mine if w.action == "use tool"} | {s["how"].split(" ", 1)[-1] for s in need.get("steps") or [] if s["how"].startswith("tool ")}
        for t in self.experience.fitting(r):
            if t["name"] not in used:
                yield self.using(r, meaning, None, {"what": meaning.get("asks") or "what the request asks for"}, t, model), self.standing(t)

    def using(self, r, meaning, i, s, tool, model):
        name = (tool or {}).get("name") or ""
        return self.work("use tool", r, lambda stop: self.experience.use(model, r, tool, s["what"], stop), lambda out: self.used(r["id"], i, s, tool, out), stage=f"{meaning.get('work', '')}#{name}", worth=2.0 * self.learned(self.standing(tool), meaning.get("work")), gone=("tool", name, i))

    def planned(self, r, meaning, need, trail, mine, model):
        """The planned ways of finding something out that have not been gone yet."""
        done, stages = {f["step"] for f in trail if f["step"] is not None}, [w.stage for w in mine]
        opened = "own text" in stages or bool(self.documents(r)) and (self.unopened(r, trail) or not self.aside(r) or not need.get("turn", 0) and self.spoken(trail))
        # Somebody is reading what the person sent, or nobody has yet: one reader of their records at a time. Where all of them lie before whoever answers, there is nowhere left to look.
        # And a search that was planned before anybody had opened them is not gone once they have answered: it was thought up without them, and mostly names the document itself
        for i, s in enumerate(need.get("steps") or []):
            if s["turn"] == need.get("turn", 0) and s["how"] not in ("know", "reason", "build", *(["compute"] if need.get("shown") else [])) and i not in done and not any(stage.endswith((f"#{i}", f"#{s['how'].split(' ', 1)[-1]}")) for stage in stages) and not (opened and s["how"].startswith("look up")):
                yield self.step(r, meaning, i, s, model)

    @staticmethod
    def spoken(trail):
        """Has a reading of what the person sent found something that answers?"""
        return any(f["way"] == "look up" and f["status"] == "found" for f in trail)

    def aside(self, r):
        """The parts of what a person sent that do not lie before whoever answers. What is asked about their records is looked for there, and nowhere else.

        A value that stands in the chart is not looked up in a textbook, and nobody reads a patient's notes out in the library. For 12 of 33 requests that came with a document EIC went on
        to its books and to an encyclopedia elsewhere, with search words taken from that document: 20 look-ups of 51 to 201 seconds, 1598 seconds in all. 19 brought nothing,
        and one brought a sentence about another year, which went into the draft as a finding."""
        on = set((self.entry.get(r["id"]) or {}).get("on") or ())
        return [m for m in self.brought(r)[0] if m[1] not in on]

    @staticmethod
    def recalled(trail, most=60):
        """Was the model's own answer a fact out of its memory that it did not hold firmly? What was worked out is long, and there the words of the result follow from what stands before them."""
        return any(f["way"] == "draft" and f["body"].get("ground") in ("doubtful knowledge", "guesswork") and len(f["answer"].split()) <= most for f in trail)

    def unread(self, r, trail):
        """Has nobody opened a book for this yet, and is there one?"""
        need = r["need"] or {}
        return not any(f["way"] == "look up" for f in trail) and not need.get("files") and not need.get("shown") and need.get("data") is None and not T.choices(r["text"]) and "library" in Q.places()

    def leafing(self, r, meaning, model):
        """Read what the words of the request itself lead to in the books on this machine. That takes no thought about what to search for."""
        rid, s = r["id"], {"how": "look up", "what": "what the request itself names"}
        return self.work("look up", r, lambda stop: T.look_up(model, r, meaning, "", ["library"], stop, ahead=Q.glance(r["text"])["pages"], rounds=2), lambda out: self.looked(rid, None, s, out), stage="own words", worth=2.0 * self.learned("source", meaning.get("work")), gone=("look up", s["what"], None))

    @staticmethod
    def documents(r):
        """The files of a request, if all of them are there to be read. A request with data is a piece of work."""
        names = (r["need"] or {}).get("files") or []
        return names if names and all(name.lower().endswith(Q.DOCUMENTS) for name in names) else []

    def brought(self, r):
        """What a request brings along to be read, in parts, and the rest of it, which asks: a long text in the request itself, and the documents that came with it.
        Whoever comes with their own records has them read before anything is looked up elsewhere, whatever they are printed on."""
        material, rest = Q.sent(r["text"])
        if names := self.documents(r):
            if r["id"] not in self.read:
                for gone in list(self.read)[:-8]:           # those of requests long answered
                    del self.read[gone]
                    self.entry.pop(gone, None)
                texts = {name: self.projects.pages(r["id"], name) for name in names}
                self.read[r["id"]] = [part for name in names for part in Q.pages(name, texts[name])]
                self.entry[r["id"]] = {"came": [Q.came(name, texts[name]) for name in names]}
            material = [*material, *self.read[r["id"]]]
        return material, rest

    def sent(self, r, model):
        """What came with a request, as every step is told it: what each document is, and its own words as far as they can lie before whoever answers. Of a document that does not fit there,
        the parts that say most about what is asked are laid out, in the order of the document. The rest is read for notes where those leave open what is asked.

        Whoever comes with their records has them entered at the door and laid on the desk of whoever sees them. A study of 34 pages had come with a request. Looking through it for one sentence
        that answers found none, nobody further on was told that a study had come, and the answer began: "no document, paper, or dataset was supplied"."""
        self.brought(r)
        entry, parts = self.entry[r["id"]], self.read[r["id"]]
        if "about" not in entry:
            count, room = getattr(model, "parts", None) or (lambda text: len(text) // 3 + 1), getattr(model, "desk", None)
            whole, most, on = laid(parts), room() if room else M.HOLDS - M.ROOM, list(range(len(parts)))
            size = count(whole) if whole else 0
            if size > most:
                entry["notes"], most = int(M.KEPT * most), most - int(M.KEPT * most)           # an abstract of the rest has its place on the desk as well
                rank = {where: n for n, where in enumerate(Q.spread(parts, Q.sent(r["text"])[1]))}
                on, held = [], 0.0
                for i in sorted(range(len(parts)), key=lambda i: rank.get(parts[i][1], len(parts))):
                    more = len(laid([parts[i]])) * size / len(whole)
                    if held + more > most:
                        break
                    on, held = [*on, i], held + more
                whole, size = laid([parts[i] for i in sorted(on)]), int(held)
            about = "\n".join(Q.entered(c) for c in entry["came"])
            if len(on) < len(parts):
                about += f"\nNot all of it fits before one reader. Laid out as they stand: {Q.standing([parts[i][1] for i in sorted(on)])}. The other pages are read where these leave open what is asked."
            entry.update(about=about, text=whole, on=[parts[i][1] for i in sorted(on)], parts=size)
        return {k: entry[k] for k in ("about", "text", "parts")}

    def writing(self, r, model):
        """Seconds that the answer itself takes once everything is found: reading what lies on the desk, writing, and one look by somebody who did not write it.
        A work-up that ends when the theatre slot has passed is worth nothing. A report of 44 pages was read until 55 seconds before the time was up, and what had been found in it was never written down."""
        reads = getattr(model, "reads", None)
        return ((r.get("sent") or {}).get("parts") or 0) / (reads() if reads else M.READS) + sum(self.mind.lasting(action, "", LENGTH[action] / self.pace()) for action in ("compose", "check"))

    def unopened(self, r, trail):
        """Does the request bring something along to be read that nobody has read part by part yet?"""
        return not any(f["way"] == "look up" and f["what"] == Q.SENT for f in trail) and bool(self.brought(r)[0])

    def beyond(self, r, trail):
        """Does what the person sent go on beyond the pages that lie before whoever answers, with nobody having read on in it yet?"""
        entry = self.entry.get(r["id"]) or {}
        return "on" in entry and len(entry["on"]) < len(self.brought(r)[0]) and not any(f["way"] == "look up" and f["what"] == Q.SENT and "read" in f["body"] for f in trail)

    def reading(self, r, meaning, model, further=False):
        """Read what the request itself brings along for what it asks: the parts that say most about it first, and on from there. Whoever reads sees the question and those parts, and not all of it at once, where the one sentence that matters is one among a hundred.

        further: read on in the pages that do not lie before whoever answers, with notes and the page beside each, for as long as leaves the time to write.
        A chart of 45 pages is opened at the pages that bear on the complaint, and whoever sees the patient reads those and writes. The rest is gone through where they leave the question open, and not before.
        Asked what a manuscript of 45 pages says about its limits, EIC had the three quarters of it that did not lie before whoever answers read for notes before anybody had written a word:
        nine readings of 42 seconds each, which noted nothing, while the pages that named the limits lay on the desk."""
        rid, s, (material, rest) = r["id"], {"how": "look up", "what": Q.SENT}, self.brought(r)
        laid, notes = set((self.entry.get(rid) or {}).get("on") or ()), (self.entry.get(rid) or {}).get("notes")

        def read(stop):
            if not further:
                first = Q.spread(material, rest)[:3]                # whoever reads first starts where whoever writes does: at a page for each of the first things asked
                return T.look_up(model, {**r, "text": rest}, meaning, "", [Q.SENT], stop, ahead=Q.within([m for m in material if m[1] in first], Q.keys(rest, 40), rest), rounds=4, own=material)
            due = self.due(self.mind._request(rid))
            return T.read_through(model, {**r, "text": rest}, meaning, [m for m in material if m[1] not in laid], stop, due=due and due - self.writing(r, model), room=notes and 3 * notes)
        return self.work("look up", r, read, lambda out: self.looked(rid, None, s, out), stage="own text", worth=2.0 * self.learned("source", meaning.get("work")), gone=("look up", s["what"], None))

    def step(self, r, meaning, i, s, model):
        rid, how, what = r["id"], s["how"], s["what"]
        stage = f"{meaning.get('work', '')}#{i}"
        if how == "compute":
            return self.computing(r, meaning, i, s, model)
        if how.startswith("look up"):
            sent = bool(self.documents(r))
            material, rest = (self.aside(r), self.brought(r)[1]) if sent else ((), r["text"])          # what is asked about a document is looked for in the document, in the pages that do not lie before whoever answers
            return self.work("look up", r, lambda stop: T.look_up(model, {**r, "text": rest}, meaning, what, [Q.SENT] if sent else self.places(how), stop, own=material), lambda out: self.looked(rid, i, s, out), stage=stage, worth=2.0 * self.learned("source", meaning.get("work")), gone=("look up", what, i))
        name = how.split(" ", 1)[1]
        if how.startswith("tool "):
            return self.using(r, meaning, i, s, self.experience.tool(name), model)
        return self.work("apply skill", r, lambda stop: self.skilled(model, r, name, what, stop), lambda out: self.applied(rid, i, s, out), stage=stage, worth=2.0 * self.learned("skill", meaning.get("work")), gone=("skill", name, i))

    def computing(self, r, meaning, i, s, model):
        return self.work("compute", r, lambda stop: T.write_program(model, r, meaning, s["what"], s.get("other", 0), [*self.lessons(r), *self.experience.programs(r)], stop), lambda out: self.computed(r["id"], i, s, out),
                         stage=f"{meaning.get('work', '')}#{'again' if i is None else i}", worth=2.0 * self.learned("program", meaning.get("work")), gone=("compute", s["what"], i))

    def recalling(self, r, meaning, model):
        """What the language model answers in its own way, without orders and without anything that has been found out. So it is evidence of its own, and it is not replaced by anything that is less certain."""
        return self.work("compose", r, lambda stop: T.by_itself(model, r, self.lessons(r), stop, lambda: (self.mind._request(r["id"])["meaning"] or {}).get("one", True), due=self.due(r), hold=lambda: self.outweighed(r["id"], model)), lambda out: self.drafted(r["id"], out[:2], "unfinished" if out[2] else rests("knowledge", out[3]), first=True, held=out[3], alone="earlier" not in r), stage="first", gone=("draft", None, None))

    def from_the_desk(self, r, meaning, trail, model):
        """The answer of whoever has the pages before them that the person sent. It stands where the model's own answer stands for a request that brought nothing, and is evidence as that is.

        A physician who is sent in without the chart can say only that there is no chart. Asked for three limitations that a manuscript names, EIC looked through its best pages for one sentence that answers
        and found none. The request had been taken for one with a single right answer, and on that path the model was then asked in its own way, without the manuscript. After 245 seconds the answer
        ended: "Please share the manuscript and I'll extract those details for you"."""
        return self.composing(r, meaning, trail, None, model, first=True)

    def composing(self, r, meaning, trail, faults, model, settled=None, ground=None, own=False, result=None, first=False):
        """An answer written from what was found. own: it reads a result out of findings that do not name one, and so is evidence itself. first: nobody has answered yet, so it stands for itself."""
        found, rests = self.found(trail)
        if not found and (r.get("sent") or {}).get("text"):
            rests = "document"                      # written from the person's own document by the one head that has it before it: as often right as that turns out to be
        used = [f["id"] for f in trail if f["status"] == "found" and f["way"] in FACTS]
        success = (r["success"] or {}).get("criteria") or []
        desk = result is None and bool((r.get("sent") or {}).get("text"))           # the pages lie before whoever writes, unless a result that was read off one of them is only to be written up
        return self.work("compose", r, lambda stop: T.compose(model, r, meaning, success, found, faults, self.lessons(r), stop, settled, seed=len(trail), result=result, whole=desk),
                         lambda out: self.drafted(r["id"], out, ground or rests, first=first, used=used, settled=settled is not None, own=own and (ground == "inferred" or self.carried(used, out[1], T.choices(r["text"])))),
                         stage="desk" if desk else "")             # how long that takes is counted by itself: reading thirty pages first is another piece of work than writing three lines

    def carried(self, used, bare, options):
        """Does a result that was read out of findings stand in them? Otherwise it comes from whoever read them, who has been heard already. A laboratory report that does not name a value confirms none."""
        if not bare:
            return True
        held = [self.state.get("finding", i) for i in used]
        return T.stands(bare, " ".join(str([f["answer"], *(f["body"].get(k) for k in ("value", "out", "data", "quotes", "sources"))]) for f in held), options)

    @staticmethod
    def mendable(trail, draft):
        """Has no program tried yet to put this draft right?"""
        return not any(f["way"] == "mend" and f["body"]["of"] == draft["id"] for f in trail)

    def mending(self, r, draft, ready):
        """ready: the text as the program that found the faults has put it right already. It goes in the draft's place without anybody being asked."""
        return self.work("mend", r, None, lambda _: self.mended(r["id"], draft, ready), 0.05, chance=0.95)

    def reconsidering(self, r, meaning, need, trail, model):
        stands = lambda f: "".join(f" It stands in {q['url']}: “{T.brief(q['words'], 160)}”" for q in (f["body"].get("quotes") or ())[:1] if f["status"] == "found")        # a finding is told with its place, or it reads like a guess
        told = [f"{f['way']}: {f['what'] or ''} -> {T.brief(f['body'].get('bare') or f['answer'] or f['body'].get('error') or 'nothing', 200)}{stands(f)}" for f in trail if f["way"] not in ("check", "measure", "mend", "understanding", "gap")][-7:]
        told += [f"fault found: {x}" for f in trail if f["way"] in ("check", "measure") for x in f["body"]["faults"]][-4:] + [f"The person says that this is wrong: {T.brief(str(x), 200)}" for x in need.get("not") or ()]
        return self.work("reconsider", r, lambda stop: T.reconsider(model, r, meaning, (r["success"] or {}).get("criteria") or [], told, self.ways(r), stop), lambda out: self.replanned(r["id"], out, need.get("turn", 0) + 1))

    def amendable(self, r, need, trail):
        """Is there an answer that something can be added to? The person sent a document and said what the answer lacked, the answer is kept as it stood, and nobody has tried an addendum since they spoke."""
        said, was = (need.get("remarks") or [None])[-1], ((r["basis"] or {}).get("called wrong") or {}).get("answer")
        return bool(said and was and self.documents(r)) and not any(f["way"] == "amend" and f["what"] == said for f in trail)

    def amending(self, r, need, model):
        """An addendum to an answer that a person says left something out. One call names what has to be looked up, a program draws those rows from the tables of their document,
        and one writer adds what was missing. The answer as it stood stays.

        A note covers the whole patient, and a problem that it left open is not answered by writing the note again. It gets a consult: a named question, the tests ordered by name,
        the result sheets that hold them, and an addendum under the note. Told what its briefing of a report had left out, EIC marked the whole briefing wrong, wrote it anew
        from the same pages in 396 seconds and left the same two gaps: 16 of 26 points before and after, by a reader who did not know whose text it was.
        The addendum took 176 seconds and came to 19, with nothing lost. It did not supply everything: its second half broke off, and one figure was read off the neighbouring column."""
        rid, said, was = r["id"], need["remarks"][-1], r["basis"]["called wrong"]["answer"]
        came, count = "\n".join(Q.entered(c) for c in self.entry[rid]["came"]), getattr(model, "parts", None) or (lambda text: len(text) // 3 + 1)

        def voice(stop):
            names, groups = T.lacking(model, r, said, stop)
            on, asked = [], f"{Q.sent(r['text'])[1]} {said}"
            for name in self.documents(r):
                on += Q.drawn(name, self.projects.pages(rid, name), names, groups, asked, DRAWN - sum(count(laid([m])) for m in on), count)
            out = {"names": names, "of": groups, "on": [m[1] for m in on]}
            if not on or stop.is_set():
                return out
            about = f"{came}\nLaid out for what the person says was missing: {Q.standing([m[1] for m in on])}."
            return {**out, "about": about, "text": laid(on), "added": T.add(model, r, was, said, f"{about}\n\n{laid(on)}", stop)}
        return self.work("amend", r, voice, lambda out: self.amended(rid, said, was, out))

    def amended(self, rid, said, was, out):
        """What was added stands under the answer as it was. From here on it is a draft like any other: a program reads its figures back, somebody who did not write it reads it, and it is handed over or it is not.
        The answer as it stood is no longer among those known to be wrong, since the draft begins with it. What the person said stays, and whoever checks the draft holds it against that."""
        with self.state.together():
            if not self.going(rid):
                return False
            added = (out.get("added") or "").strip()
            self.note(rid, "amend", said, status="found" if added else "nothing", body={k: out.get(k) for k in ("names", "of", "on")})
            if added:
                request = self.mind._request(rid)
                need, gone = request["need"] or {}, ((request["basis"] or {}).get("called wrong") or {}).get("basis") or {}
                self.note(rid, "draft", None, answer=f"{was}\n\n{T.ADDED}\n\n{added}", body={"bare": None, "ground": "document addendum", "from": [], "settled": False, "repeats": True, "desk": {"about": out["about"], "text": out["text"]}})
                self.state.amend("request", rid, "need", again=False, **{"not": [x for x in need.get("not") or () if x != (gone.get("result") or was)]})
        return bool(added)

    @staticmethod
    def skilled(model, r, name, what, stop):
        """Fill in what one of EIC's own skills needs, and run it."""
        from .. import registry
        skill = registry.SKILLS[name]
        fields = {k: {x: y for x, y in v.items() if x in ("type", "description", "default", "minimum", "maximum", "pattern", "enum", "items", "anyOf")} for k, v in skill.inputs.model_json_schema().get("properties", {}).items()}
        return T.fill_in(model, r, f"{skill.title}. {skill.description}", fields, what, lambda arguments: registry.execute(name, arguments, allow_public=bool((r["need"] or {}).get("public")))["result"], stop)

    # ---- what came of it

    def silent(self, work, error):
        """The language model did not reply. It is looked for again, and the step stays open."""
        self.mind.faults[work.subject] = (1, monotonic() + 5)
        M.forget()

    def note(self, rid, way, what=None, step=None, status="found", answer=None, body=None, sure=None):
        return self.state.add("finding", request=rid, way=way, what=what, step=step, status=status, answer=answer, body=body or {}, sure=sure)

    def going(self, rid):
        return self.mind._request(rid)["status"] == "open"

    def true(self, rid, what, whence):
        """Something that was found out joins what is taken to be true for this request."""
        truth = self.mind._request(rid)["truth"] or {}
        self.state.set("request", rid, truth={**truth, "found": [*(truth.get("found") or []), {"what": T.brief(what, 400), "from": whence}][-8:]})

    def understood(self, rid, out):
        """Write what the person means, needs and knows, what must change and how success will be judged into the shared state."""
        with self.state.together():
            if not self.going(rid):
                return False
            if kin := self.kindred(rid, out["asks"]):
                self.state.set("request", rid, kind=kin[0])
                self.state.amend("request", rid, "meaning", kind=self.state.get("kind", kin[0])["title"], recognised=kin[1])
            reread = out["kind"] == "single" and self.manifold(self.trail(rid))
            if reread:                              # the answer was there before the reading, and whoever wrote it knows what kind of thing they wrote
                out = {**out, "kind": "text"}
            criteria = [c for c in out["success"] if c.strip() and (out["kind"] != "single" or Q.ASKS.search(c.strip()))] or ([out["asks"]] if out["kind"] == "single" and out["asks"].strip() else ["It answers what was asked, and it is right."])          # what a question tells is not what its answer has to fulfil
            self.state.amend("request", rid, "meaning", asks=out["asks"], purpose=out["purpose"], work=self.experience.named(self.mind._request(rid)) or out["work"].strip().lower(), harm=out["harm"], abstain=out["abstain"], one=out["kind"] == "single", follows=out["follows"])
            self.state.amend("request", rid, "need", result=out["form"], format=None, steps=self.plan([*([{"how": "build", "what": out["asks"]}] if out["kind"] == "code" and not any(s["how"] == "build" for s in out["steps"]) else []),
                                                                                               *([{"how": "compute", "what": out["asks"]}] if out["kind"] == "single" and not any(s["how"] in ("compute", "reason") for s in out["steps"]) and T.quantity(self.mind._request(rid)["text"]) else []),         # a quantity that follows from given quantities is calculated, whatever the plan says, and before anything is looked up
                                                                                               *out["steps"]], 0, out, []), turn=0, measurable=out["measurable"] and out["kind"] == "text")
            self.state.set("request", rid, truth={"facts": out["given"], "still unknown": out["missing"]}, change={"missing": " ".join(out["missing"] or ["Nothing has to be found out first."])},
                           success={"criteria": criteria, "judged by": ["ways that do not rest on each other coming to the same result" if out["kind"] == "single" else "a check of the finished answer against each of these points",
                                                                        *(["a count of its words, sentences and lines by a program"] if out["measurable"] and out["kind"] == "text" else []), "your report of what was right"]})
            self.state.amend("request", rid, "need", opened=sorted(self.opened(self.mind._request(rid))))
            self.note(rid, "understanding", out["asks"], body={"steps": out["steps"]})
            if reread:
                self.true(rid, MANY, "its own answer")
            if out["follows"]:                      # whoever has answered already did not know what was said before
                for w in list(self.mind.running.values()):
                    w.over |= w.subject == rid and w.stage == "first"
                for f in self.trail(rid):
                    if f["way"] == "draft":
                        self.state.set("finding", f["id"], status="nothing", body={**f["body"], "error": "This was written without what we had said before.", "ground": None})
            elif out["kind"] != "single":           # whoever has answered already was asked for the bare result before anybody knew that there is none, and "unknown" then does not mean that a fact is missing
                for f in self.trail(rid):
                    if f["way"] == "draft" and f["body"].get("bare") is not None:
                        self.state.set("finding", f["id"], body={**f["body"], "bare": None, "ground": "knowledge" if f["body"]["ground"] in OWN - {"unfinished"} else f["body"]["ground"]})
            if out["kind"] == "single" and T.result_of(f"RESULT: {out['guess']}")[1] and out.get("odds") is not None and not T.echoes(out["guess"], self.mind._request(rid)["text"]) and not self.documents(self.mind._request(rid)):         # "unknown" is no idea either, and nor is a guess at what stands on pages that nobody has read yet
                self.note(rid, "guess", answer=out["guess"].strip(), body={"bare": out["guess"].strip(), "odds": out["odds"], "ground": next(name for least, name in THOUGHTS if out["odds"] >= least)})
        return True

    def kindred(self, rid, asks):
        """(the kind that asks for the same, how it was recognised), if its wording has not told already. People are sorted by what brings them here, and not by the story of their lives."""
        r = self.mind._request(rid)
        new, story = (r["meaning"] or {}).get("recognised") == NEW, self.experience.same_story(r)
        if not (new or story) or (r["need"] or {}).get("data") is not None or T.choices(r["text"]):
            return None                             # "choose the right answer" says nothing about what is asked
        asked = self.state.find("request", "id!=? AND kind IS NOT NULL AND meaning LIKE '%\"asks\"%'", (rid,), "seq DESC", 300)
        kin = next((p["kind"] for p in sorted(asked, key=lambda p: p["kind"] != r["kind"]) if T.same_ask(asks, p["meaning"]["asks"]) and not self.mind.ability(p["kind"])), None)         # a rule that reads the wording is only for that wording
        if kin or new:
            return kin and (kin, ASKED_BEFORE)
        other = any(p["kind"] == r["kind"] for p in asked)          # the same story with another question is another matter
        return self.state.add("kind", title=U.title(r["text"]), words=sorted(U.tally([r["text"]])), gap=[], spent=0.0) if other else r["kind"], NEW

    def ordered(self, rid, orders):
        """A kind of request that EIC has handled rightly again and again needs no new work-up: what it means and how to go about it is known, and only the facts of this one differ."""
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] != "open" or "asks" in (request["meaning"] or {}):
                return False
            told = T.sentences(request["text"])
            asks = next((s for s in reversed(told) if s.rstrip("\"'”)").endswith("?")), told[0] if told else request["text"][:110])
            self.state.amend("request", rid, "meaning", **{**orders["meaning"], "asks": T.shown(asks, 200)})
            self.state.amend("request", rid, "need", result=orders["form"], format=None, steps=[{**s, "turn": 0} for s in orders["steps"]], turn=0, measurable=False)
            self.state.set("request", rid, truth={"facts": [], "still unknown": []}, change={"missing": f"Nothing new. {orders['practice']}"},
                           success={"criteria": [s for s in told if s in orders["criteria"]] or orders["criteria"][:1], "judged by": orders["judged by"]})
            self.note(rid, "understanding", "as with earlier requests of this kind", body={"steps": orders["steps"], "from": orders["from"]})
        return True

    def plan(self, steps, turn, about, before):
        """The steps of one round. What could hurt someone is looked up in any case."""
        out, seen = [], {(s["how"], s["what"].lower()) for s in before}
        for s in steps:
            if (s["how"], s["what"].lower()) not in seen and not (s["how"] == "compute" and any(t["how"] == "compute" for t in out)):
                out.append({**s, "turn": turn})
        if about.get("harm") and Q.places() and not any(s["how"].startswith("look up") for s in [*before, *out]):
            out.append({"how": "look up medicine" if self.places("look up medicine") else "look up", "what": about.get("asks") or steps[0]["what"], "turn": turn})
        return [*before, *out]

    def replanned(self, rid, out, turn):
        with self.state.together():
            if not self.going(rid):
                return False
            before = (self.mind._request(rid)["need"] or {}).get("steps") or []
            steps = self.plan(out["steps"], turn, {}, before)
            self.state.amend("request", rid, "need", steps=steps, turn=turn, again=False)
            self.state.set("request", rid, change={"missing": out["missing"], "type": out["kind"]})
            self.note(rid, "gap", out["missing"], body={"type": out["kind"], "steps": out["steps"]})
        return len(steps) > len(before)

    def limited(self, rid, out):
        """The limits that a request sets for the length of its answer are part of what success means. They are numbers, and stand there as numbers."""
        self.state.amend("request", rid, "success", limits=out)
        return True

    def computed(self, rid, i, s, out):
        good, value = bool(out.get("ok") and out.get("value") is not None), out.get("value")
        single = next(iter(value.values())) if isinstance(value, dict) and len(value) == 1 else value
        bare = T.brief(single) if good and single is not None and len(T.brief(single)) <= 600 else None
        self.note(rid, "compute", s["what"], i, "found" if good else "failed", T.brief(value) if good else None, {**{k: out.get(k) for k in ("program", "value", "out", "error", "attempts", "aloud")}, "bare": bare, "ground": "program"})
        if good:
            self.true(rid, f"{s['what']}: {T.brief(value, 200)}", "a program EIC wrote and ran")
        return good

    def looked(self, rid, i, s, out):
        self.note(rid, "look up", s["what"], i, "found" if out["found"] else "nothing", out["finding"] or None, {**out, "ground": "source"})
        if out["found"]:
            self.true(rid, out["finding"], "; ".join(map(cited, out["sources"])))
        return out["found"]

    def applied(self, rid, i, s, out):
        good, data = not out.get("error"), out.get("data") or {}
        if good and data.get("filename") and isinstance(data.get("text"), str):          # a file goes to the person as it is, and the answer only has to speak of it
            name = Path(data["filename"]).name
            self.projects.lay_out(rid, [(f"../work/{name}", data["text"].encode())])
            out = {**out, "summary": f"{out['summary']} The person gets it as the file {name}.", "data": {k: v for k, v in data.items() if k != "text"}}
        self.note(rid, "skill", s["how"].split(" ", 1)[1], i, "found" if good else "failed", out.get("summary"), {**out, "ground": "skill"})
        return good

    def used(self, rid, i, s, tool, out):
        good = not out.get("error") and out.get("value") is not None
        bare = T.brief(out["value"]) if good and len(T.brief(out["value"])) <= 600 else None
        self.note(rid, "tool", s["how"].split(" ", 1)[-1] if tool is None else tool["name"], i, "found" if good else "failed", T.brief(out["value"]) if good else None, {**out, "bare": bare, "ground": self.standing(tool), "tool": (tool or {}).get("id")})
        if good:
            self.true(rid, f"{tool['about']}: {T.brief(out['value'], 200)}", NAMED[self.standing(tool)])
        return good

    def ruled(self, rid, answer, sure, how):
        """What EIC's own search for the rule behind the examples in a request has come to."""
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] not in ("open", "waiting"):
                return False
            many, sure = len(request["need"]["shown"]["examples"]), None if answer is None else round(1.0 - PLAIN * (1.0 - sure), 3)
            self.note(rid, "rule", how, status="nothing" if answer is None else "found", answer=answer, body={"bare": answer, "ground": "rule", "sure": sure, "examples": many})
            if answer is not None:
                self.true(rid, f"A rule that explains all {many} examples in the request gives {T.brief(answer, 200)} for the open case", "EIC's own search for a rule")
                if not self.covers(request):            # there is nobody else who could work on it
                    method = f"{NAMED['rule'][0].upper()}{NAMED['rule'][1:]}." + (f" It goes like this: {how}" if how else "")
                    self.mind.answer(request, answer, {"standing": "thought out", "ground": "rule", "method": method, "sources": ["Your examples"], "result": answer, "lines": [{"ground": "rule", "result": answer, "for": True}], "checked": None, "lessons": [], "searched": [], "doubts": []},
                                     sure, None, None if sure >= SURE else f"{many} examples leave room for more than one rule, so I am not certain.")
        return answer is not None

    def wrote_rule(self, rid, out):
        self.note(rid, "rule", out["idea"], status="failed" if out["answer"] is None else "found", answer=out["answer"], body={"bare": out["answer"], "ground": "rule written", "examples": out["of"] + (out.get("held") or 0), "right": out["right"], "idea": f"{out['idea'][:200]} (right in {out['right']} of {out['of']})", "program": out["program"]})
        if out["answer"] is not None:
            self.true(rid, f"A program that gets all examples in the request right gives {T.brief(out['answer'], 200)} for the open case", "a program EIC wrote and ran")
        return out["answer"] is not None

    def followed(self, rid, out):
        """The open case, worked out beside examples whose results were not told. If one of those comes out wrong, this result is not used, and what was thought before counts for little."""
        good = not out["missed"]
        self.note(rid, "examples", out["rule"], status="found" if good else "failed", answer=out["result"], body={"bare": out["result"] if good else None, "ground": "by example", "controls": out["controls"], "missed": out["missed"]})
        return good

    def proved(self, rid, results, out):
        """What a test written from the request alone says of every result there is, or a second reading of the pages that it was read off."""
        verdicts = [[r, v] for r, v in zip(results, out["holds"]) if v is not None]
        self.note(rid, "prove", "the pages it stands on" if out.get("pages") else None, status="found" if verdicts else "nothing",
                  body={"verdicts": verdicts, "program": out.get("program"), "error": out.get("error"), "ground": "tested", **({k: out[k] for k in ("pages", "words")} if out.get("pages") else {})})
        return bool(verdicts)

    def cited(self, r, trail, most=6):
        """The pages of what the person sent that results were read off: those that the quotes of a finding stand on, and those that an answer names. [(where, its words)], in the order of the document,
        and no more than are read in a moment."""
        parts = self.brought(r)[0]
        on = {q["url"] for f in trail if f["way"] == "look up" and f["status"] == "found" for q in f["body"].get("quotes") or ()}
        named = Q.named([f["answer"] or "" for f in trail if f["way"] == "draft"], parts)
        return [(where, "\n".join(said)) for _, where, said in parts if where in on | named][:most]

    def closing(self, rid, rivals):
        """The time is up. The likeliest result is handed over as it stands, or it is said that there is none."""
        with self.state.together():
            request, best = self.mind._request(rid), rivals[0] if rivals else None
            if request["status"] != "open":
                return False
            options = self.choices(request, self.trail(rid))
            draft = next((f for f in reversed(self.trail(rid)) if best and f["way"] == "draft" and f["status"] == "found" and f["body"].get("bare") and T.alike(f["body"]["bare"], best["result"], options) and T.stated(best["result"], f["answer"], options)), None)
            said = self.withheld(self.trail(rid), best)
            if self.unsaid(request["meaning"], best, said):
                draft, rivals, best = self.quiet(rid), [], None
            elif said:
                draft, rivals = said, []            # it has said that it does not know. That says more than that the time ran out
            if draft is None:
                hunch = best and all(line["ground"] in HUNCHES for line in best["lines"])          # nobody takes a hunch for a finding because it came without a word about that
                text = f"I could not finish working this out in the time there was. My first thought, which nothing confirms:\n{best['result']}" if hunch else best["result"] if best else "I could not work this out in the time there was."
                draft = self.state.get("finding", self.note(rid, "draft", None, answer=text, body={"bare": best["result"] if best else "", "ground": "knowledge", "from": [], "settled": True, "repeats": True, **({"unconfirmed": True} if hunch else {})}))
        return self.deliver(rid, draft, rivals, [])

    def derived(self, rid, out):
        """What was worked out from the request's own words is a finding with its own ground: it does not rest on remembering the result, and its steps stand beside it for whoever checks them."""
        out = out or {"text": "", "bare": ""}
        self.note(rid, "work out", None, status="found" if out["bare"] else "nothing", answer=out["text"], body={"bare": out["bare"], "ground": "worked out"})
        return bool(out["bare"])

    def thought(self, rid, out, ground, saw=False):
        """saw: it had in view what was found."""
        self.note(rid, "opinion", "at length" if ground == "thought" else None, status="found" if out["bare"] else "nothing", answer=out["text"], body={"bare": out["bare"], "ground": ground, **({"saw": True} if saw else {})})
        if out.get("program"):                      # it came out as a program, so it counts as one
            return self.computed(rid, None, {"what": "what the request asks for"}, {"ok": True, "attempts": 1, **out})
        return bool(out["bare"])

    def found(self, trail):
        """What the steps so far have shown, in the words later steps see, and the best thing an answer built on it rests on."""
        out, grounds, seen = [], [], []
        for f in trail:
            if f["status"] != "found" or f["way"] not in FACTS:
                continue
            body = f["body"]
            if f["way"] in ("compute", "tool"):
                if any(T.same(body["value"], v) for v in seen):
                    continue
                seen.append(body["value"])
                name = "a tool" if f["way"] == "tool" else "a program" if len(seen) == 1 else "another program, which disagrees"
                out.append((name, f"{f['what']}\nResult: {T.brief(body['value'])}" + (f"\nPrinted: {T.brief(body['out'].strip(), 900)}" if (body.get("out") or "").strip() else "")))
            elif f["way"] in ("rule", "examples"):
                out.append((NAMED[body["ground"]].replace("your", "the"), f"Result for the open case: {f['answer']}" + (f"\nThe rule: {f['what']}" if f["what"] else "")))
            elif f["way"] == "look up":
                out.append(("looking up " + "; ".join(x["title"] for x in body["sources"]), f["answer"] + "".join(f"\n“{q['words']}”" for q in body["quotes"])))
            else:
                out.append((f"EIC's skill {f['what']}", T.brief({"summary": f["answer"], "data": body.get("data")}, 2500)))
            grounds.append(body["ground"])
        return out, max(grounds, key=lambda g: GROUNDS[g], default="knowledge")

    def drafted(self, rid, out, ground, first=False, used=(), settled=False, own=False, alone=False, held=None):
        """alone: whoever wrote it did not know what was said before. held: how firmly the model held the result."""
        text, bare = out
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] != "open" or not text or alone and (request["meaning"] or {}).get("follows"):
                return False
            self.note(rid, "draft", None, answer=text, body={"bare": bare, "ground": ground, "from": list(used), "settled": settled, "repeats": not first and not own, **({"held": held} if held is not None else {})})
            if first and (request["meaning"] or {}).get("one") and self.manifold(self.trail(rid)):
                self.reread(rid)
        return True

    @staticmethod
    def manifold(trail):
        """Has whoever answered the request in full said of it that there is no single right answer? An answer that was cut off has said nothing of that."""
        return any(f["way"] == "draft" and f["status"] == "found" and f["answer"] and not f["body"].get("repeats") and f["body"].get("bare") is None and f["body"].get("ground") != "unfinished" for f in trail)

    def reread(self, rid):
        """The request was taken for a question with one right answer, and whoever answered it in full says that it has none. Their word counts: they have done the work, and the reading was made from the request alone.

        A patient who was sorted at the door is sorted again when the findings do not fit the lane, and is not sent for more of the lane's tests. Somebody asked for a list of ten facts about a country, written without
        commas. That was read as a fact to look up. The first answer was such a list, right and without commas, after 29 seconds, and its writer said that there was no single right answer, as did three more who were asked.
        Each wrote another list, no two agreed, three look-ups found no such list, and after 275 seconds the first thought of eight words went out, with commas."""
        request = self.mind._request(rid)
        self.state.amend("request", rid, "meaning", one=False)
        self.state.set("request", rid, success={**(request["success"] or {}), "judged by": ["a check of the finished answer against each of these points", "your report of what was right"]})
        self.true(rid, MANY, "its own answer")
        for w in self.mind.running.values():
            w.over |= w.subject == rid and w.action in ("opinion", "think", "prove", "read back")          # nobody looks on for the one result

    def mended(self, rid, draft, text):
        with self.state.together():
            if not self.going(rid):
                return False
            self.note(rid, "mend", None, status="found" if text else "nothing", body={"of": draft["id"]})
            if text:
                self.note(rid, "draft", None, answer=text, body={**{k: v for k, v in draft["body"].items() if k != "untried"}, "repeats": True})
        return bool(text)

    def built(self, rid, out, of=None):
        """Code that has passed its tests needs no other check. Code that could not be tried is only as good as an opinion. of: the answer whose program was tried."""
        with self.state.together():
            if not self.going(rid):
                return False
            failed = not out["tried"] and out.get("tests") and "AssertionError" in str(out.get("error"))          # it runs, and does something else than the tests ask for
            draft = self.note(rid, "draft", None, answer=out["text"], body={"ground": "tried out" if out["tried"] else "knowledge", "untried": not out["tried"] and not failed, **{k: out.get(k) for k in ("program", "tests", "error", "attempts")}, "of": of, "repeats": True})
            if out["tried"]:
                self.note(rid, "check", None, status="passed", body={"of": draft, "faults": [], "missing": "", "by": "running it against tests"})
            elif failed:
                self.note(rid, "check", None, status="failed", body={"of": draft, "faults": [f"It does not pass its tests: {T.shown(out['error'], 300)}"], "missing": "", "by": "running it against tests"})
        return out["tried"]

    def checked(self, rid, draft, out):
        """A draft passes if every point is met and the person gets what they asked for. declined: whoever wrote it says that they do not know, and names no result.

        An audit that finds the diagnosis field empty has found that the diagnosis is not known. It sends the chart for a finding, or lets the field say so, and does not send it back until somebody has written
        one in. Asked when a stopgap in a test suite is acceptable, the model said that it did not have enough to go on. The check failed that for having nothing where the answer belongs, the same model was told
        to write it again, and what it then made up went out at 85 in 100, wrong, where the model asked alone had declined."""
        faults = [f for f in out["faults"] if f.strip()]
        passed = not faults and out["answered"]
        declined = bool(out.get("declined")) and not draft["body"].get("bare")
        self.note(rid, "check", None, status="passed" if passed else "failed", body={"of": draft["id"], "faults": faults or ([] if passed else ["It does not give the person what they asked for."]), "missing": out["missing"], "by": out.get("by", "reading it against each point"),
                                                                                    **({"declined": True} if declined else {}), **({"relabelled": out["relabelled"]} if out.get("relabelled") else {})})
        return True

    def deliver(self, rid, draft, rivals, left):
        """Hand the answer over, and say what it rests on and how it was checked."""
        trail = self.trail(rid)
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] not in ("open", "waiting"):
                return False
            meaning, need, best = request["meaning"] or {}, request["need"] or {}, rivals[0] if rivals else None
            check = next((f for f in reversed(trail) if f["way"] == "check" and f["body"]["of"] == draft["id"]), None)
            if best:
                verdicts = {f["id"]: f["body"]["verdicts"] for f in trail if f["way"] == "prove"}
                holds = lambda line: line["id"] not in verdicts or any(v and T.alike(x, line["result"], T.choices(request["text"])) for x, v in verdicts[line["id"]])
                grounds = list(dict.fromkeys(line["ground"] for line in best["lines"] if holds(line))) or [best["lines"][0]["ground"]]
                pattern, others = " + ".join(sorted(line["ground"] if holds(line) else "not tested right" for line in best["lines"])), [line for c in rivals[1:] for line in c["lines"] if line["id"] not in verdicts]
                pattern += " against " + " + ".join(sorted(line["ground"] for line in others)) if others else ""
                sure = self.experience.usual(pattern, best["sure"])
                back = any(f["way"] == "prove" and f["body"].get("pages") for f in trail)            # the verdict came from the pages themselves, and the person is told that,
                theirs = {f["id"] for f in trail if f["way"] == "look up" and f["body"].get("sources") and all(s["place"] == Q.SENT for s in f["body"]["sources"])}          # and that it was read in what they sent and in no reference work
                told = {**({"tested": "read back"} if back else {}), **({"source": "own pages"} if all(line["id"] in theirs for line in best["lines"] if line["ground"] == "source") else {})}
                method = f"{listed(NAMED[told.get(g, g)] for g in grounds)} {'came to the same result' if len(grounds) > 1 else 'gave this result, and nothing else confirms it'}."
                method = method[0].upper() + method[1:] + "".join(f" {(said := NAMED[c['lines'][0]['ground']])[0].upper()}{said[1:]} said otherwise: {T.brief(c['result'], 80)}." for c in rivals[1:3])
                self.note(rid, "check", None, status="passed" if best["sure"] >= SURE else "failed", body={"of": draft["id"], "faults": left, "missing": "", "by": method})
            elif meaning.get("one") or draft["body"].get("bare") == "" or check and check["body"].get("declined"):
                grounds, pattern, sure, method = [], "nothing", 0.1, "No way that EIC tried led to a result."
            else:
                grounds = [draft["body"]["ground"]]
                checked = {"by": check["body"]["by"], "passed": check["status"] == "passed"} if check else None
                pattern, sure = grounds[0], round(self.learned(grounds[0], meaning.get("work")), 3)
                if checked and grounds[0] != "tried out":
                    sure = round((sure + 2 * self.experience.sound(**checked)) / 3, 3)
                method = {"tried out": "The code was run against tests and passed them.", "knowledge": "It comes from EIC's own knowledge and was checked against each point you asked for. Nothing outside EIC confirms it.",
                          "source": "It rests on what was looked up. The passages quoted really stand in the sources."}.get(grounds[0], f"It rests on {NAMED[grounds[0]]} and was checked against each point you asked for.")
            sources, checked = [x for f in trail if f["way"] == "look up" and f["status"] == "found" for x in f["body"]["sources"]] if "source" in grounds else [], None if best or not grounds else checked
            named = list(dict.fromkeys(map(cited, sources))) or [f"{c['name']} ({Q.SENT})" for c in (self.entry.get(rid) or {}).get("came", ()) if "document" in pattern]
            basis = {"standing": "thought out", "ground": pattern, "method": method, "sources": named or ["Project memory"], "result": best["result"] if best else None,
                     "lines": [{"ground": line["ground"], "result": line["result"], "for": i == 0, **({"holds": holds(line)} if line["ground"] == "tested" else {}), **({"tool": t} if (t := next((f["body"].get("tool") for f in trail if f["id"] == line["id"]), None)) else {})} for i, c in enumerate(rivals) for line in c["lines"]],
                     "checked": checked, "lessons": need.get("lessons") or [], "searched": sorted({q for f in trail if f["way"] == "look up" for q in f["body"].get("searched", ())}), "doubts": left}
            notes = ["What I could not settle: " + " ".join(left)] if left else []
            doubt = ("The ways I tried do not agree well enough for me to be sure of this." if len(rivals) > 1 else "Nothing that I tried confirms this. Take it as my best guess.") if best and best["sure"] < (SURE if len(rivals) > 1 else FAIR) else ""
            marked = bool(doubt) and sure < FAIR and not draft["body"].get("unconfirmed")
            # A preliminary result carries that word on the report itself, and not on a slip beside it: whoever passes the report on passes the word on with it. Asked who had been fined for walking off a court, EIC found nothing in its books
            # and got three different replies out of its own memory. The first went out word for word as a statement, at a stated certainty of 8 in 100, with the doubt on a note that nobody who was sent the answer would have seen.
            # Only below one chance in two by its own account, where an answer is likelier wrong than right. What it said itself when the time ran out, that nothing confirms its first thought, is not said twice.
            if meaning.get("harm") and "source" not in grounds:
                notes.append("I found no source that confirms this. Where someone could come to harm, check it before you act on it.")
            elif doubt and not marked:
                notes.append(doubt)
            if before := (request["basis"] or {}).get("before"):       # it had been in doubt, and the person has seen the earlier answer
                same = best and T.alike(best["result"], before["basis"].get("result"), T.choices(request["text"])) or draft["answer"].strip() == before["answer"].strip()
                notes.insert(0, f"I have worked this out again, because {before['why']}. " + ("It stays as it was." if same else f"This takes the place of what I had said before: {T.brief(before['answer'], 160)}"))
            self.mind.answer(request, f"{doubt}\n\n{draft['answer']}" if marked else draft["answer"], basis, round(sure, 3), None, " ".join(notes) or None)
        return True

    def refuted(self, rid, given, result, remark=None, was=None):
        """The person says an answer was wrong. Whatever led to it no longer counts, and other ways are looked for.
        was: the answer as it stood, with what it rested on. It is kept for as long as the request has no other answer, so that the person can take their word back."""
        request, wrong, gone = self.mind._request(rid), result or given, []
        for f in self.trail(rid):
            if f["answer"] == given or f["body"].get("bare") and T.alike(f["body"]["bare"], wrong, T.choices(request["text"])):
                gone.append((f["id"], f["status"]))
                self.state.set("finding", f["id"], status="refuted")
        need = request["need"] or {}
        if was:
            self.state.amend("request", rid, "basis", **{"called wrong": {**was, "findings": gone, "need": {k: need.get(k) for k in ("again", "within", "not", "remarks")}, "change": request["change"]}})
        self.state.amend("request", rid, "need", again=True, within=None, **{"not": [*(need.get("not") or ()), wrong][-5:]}, **({"remarks": [*(need.get("remarks") or ()), remark][-5:]} if remark else {}))
        self.state.set("request", rid, change={"missing": "The answer was wrong. What led to it, and what is right, has to be found out."})

    def unrefuted(self, request):
        """A person speaks again about an answer that they had called wrong, before there was another: it was right after all, or this would have been right. Their word is about that answer,
        so it lies before them again as it stood, with what they said of it. From there a corrected verdict replaces the first, as it does for any other answer.

        A laboratory that has phoned a critical value from a mislabelled specimen phones again, and the first value is struck from the chart with the reason. A key said that a conclusion followed which did not.
        EIC's right answer was called wrong and the request was open again. The word that it had been right after all was refused: there was no answer left that it could have been about."""
        was = request["basis"]["called wrong"]
        for fid, status in was["findings"]:
            self.state.set("finding", fid, status=status)
        self.state.amend("request", request["id"], "need", **was["need"])
        self.state.set("request", request["id"], status="refuted", answer=was["answer"], confidence=was["sure"], basis=was["basis"], note=was["note"], outcome=was["outcome"], change=was["change"])
        for w in list(self.mind.running.values()):
            w.over |= w.subject == request["id"]

    def story(self, rid):
        """The steps taken so far, for whoever wants to follow them."""
        out = []
        for f in self.trail(rid):
            body = f["body"] or {}
            line = {"how": f["way"], "what": f["what"], "status": f["status"], "result": body.get("bare") or (T.brief(f["answer"], 600) if f["answer"] is not None and f["way"] not in ("draft", "opinion") else None)}
            if f["way"] == "version" and body.get("reading") is not None:
                line["result"] = f"The measure reads {body['reading']:.3g}. 0 would be perfect, and 1 is what a plain guess gets."
            line.update({k: body[k] for k in ("program", "error", "quotes", "sources", "searched", "faults", "by", "type", "declined") if body.get(k)})
            out.append({k: v for k, v in line.items() if v is not None})
        return out
