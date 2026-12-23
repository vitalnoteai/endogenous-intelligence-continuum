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
from math import prod
from time import monotonic, time

from . import mechanisms, model as M, sources as Q, thoughts as T
from .experience import Experience

WAYS = {                            # how an answer can be come by, in the words the model chooses from
    "know": "write it from general knowledge: explanations, advice, texts, ideas, opinions. Not for facts that can be looked up",
    "look up": "search an encyclopedia for facts that must be right: people, places, dates, events, definitions. what = only the two to six words to search for, names first",
    "look up medicine": "search medical reference works and research: diagnoses, treatments, doses, risks. what = only the two to six words to search for",
    "look up papers": "search scientific papers in physics, mathematics and computing. what = only the two to six words to search for",
    "compute": "write and run a program: anything that can be calculated, counted, sorted, compared, simulated or searched through, however simple. what = what it has to work out",
    "build": "write code for the person and try it out on tests",
    "reason": "think it through step by step: puzzles, logic, choices, hard judgement",
}
GROUNDS = {                         # how often a result is right that rests on this alone, until experience says otherwise
    "knowledge": 0.6, "reasoned": 0.65, "thought": 0.75, "program": 0.75, "source": 0.85, "skill": 0.85, "tool": 0.9, "tried out": 0.9,
}
NAMED = {"knowledge": "EIC's own knowledge", "reasoned": "working it out step by step", "thought": "thinking it through at length", "program": "a program EIC wrote and ran", "source": "reference works",
         "skill": "one of EIC's skills", "tool": "a tool EIC made and tested earlier", "tried out": "running the code against tests"}
HEAD = {"knowledge", "reasoned", "thought"}     # ways that share one source, the language model's memory, and so its mistakes
FINDING = {"look up", "compute", "apply skill", "use tool", "opinion", "think"}
HOLD = 4.0                          # how many outcomes those first guesses are worth
SURE, SAFE, FAIR = 0.8, 0.9, 0.5    # certain enough to say; the same where a mistake could hurt someone; too unsure to stop looking
ROUNDS = 3                          # times EIC looks for other ways before it says how far it got
LATE = 25.0                         # seconds before an answer is due from which on EIC finishes with what it has
LONG = 3000                         # letters from which on a request is read once and not by two steps at a time


def together(a, b):
    """How likely two ways that are both wrong come to the same wrong result."""
    return 0.65 if a in HEAD and b in HEAD else 0.3 if a == b else 0.25


def weigh(lines, options=None):
    """Rival results and how likely each is, the likeliest first. lines: [(result, what it rests on, how often that is right, id)]."""
    groups = []
    for line in lines:
        group = next((g for g in groups if T.alike(g[0][0], line[0], options)), None)
        group.append(line) if group else groups.append([line])

    def astray(group):
        """The chance that everyone in a group is wrong and they still say the same."""
        return prod((1 - right) * (max(together(ground, g[1]) for g in group[:i]) if i else 1.0) for i, (_, ground, right, _) in enumerate(group))
    off = [astray(g) for g in groups]
    each = [prod(line[2] for line in g) * prod(off[:i] + off[i + 1:]) for i, g in enumerate(groups)]
    whole = sum(each) + prod(off)
    out = [{"result": max(g, key=lambda line: line[2])[0], "sure": e / whole, "lines": [{"ground": line[1], "result": line[0], "id": line[3]} for line in g]} for g, e in zip(groups, each)]
    return sorted(out, key=lambda c: -c["sure"])


def listed(things):
    things = list(things)
    return things[0] if len(things) == 1 else f"{', '.join(things[:-1])} and {things[-1]}"


class Thinking:
    """What can be done about a request by thinking, proposed to the controller step by step from what the shared state holds."""

    def __init__(self, mind):
        self.mind, self.state, self.pool = mind, mind.state, None
        self.experience = Experience(self)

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
        return bool(self.model()) and not (request["basis"] or {}).get("given up")

    def trail(self, rid):
        return self.state.find("finding", "request=?", (rid,))

    def learned(self, ground, work=None):
        """How often results that rest on this have been right: a first guess, moved by outcomes, and moved again by those for this kind of work."""
        right, n = (self.state.memo("grounds") or {}).get(ground, (0, 0))
        rate = (HOLD * GROUNDS.get(ground, 0.5) + right) / (HOLD + n)
        right, n = (self.state.memo("records") or {}).get(work, {}).get(ground, (0, 0))
        return min(0.98, max(0.05, (HOLD * rate + right) / (HOLD + n)))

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

    # ---- what could be done next

    def proposals(self):
        model = self.model()
        if model is None:
            return
        waiting = list(self.mind.each(self.mind.queue("AND kind IS NOT NULL", 8)))
        if awaited := [r for r in waiting if (r["deadline"] or 0) > time()]:       # whoever waits comes first, and what nobody waits for goes on afterwards
            left = {r["id"] for r in waiting} - {r["id"] for r in awaited}
            for w in self.mind.running.values():
                w.over |= w.voice is not None and w.subject in left
            waiting = awaited
        for r in waiting:
            if self.covers(r) and not any(True for _ in self.mind.skills_for(r)):
                known = self.state.examples(r["kind"])
                if len(known) >= 3 and (self.experience.trying(r["kind"]) or self.experience.rule(r["kind"])):
                    continue                    # a rule that can be tested is worth more than an opinion, so that is tried first
                r["shown"] = [(e["question"], e["answer"]) for e in known if e["question"] != r["text"]] + self.experience.cases(r)
                if (r["meaning"] or {}).get("follows"):
                    r["earlier"] = self.earlier(r)
                yield from self.moves(r, model)
        yield from self.experience.proposals(model)
        if any(self.covers(r) for r in waiting):
            for w in self.mind.running.values():        # what is only of use later makes room for whoever waits
                w.over |= w.action == "make tool"
        else:
            yield from self.experience.studying(model)

    def earlier(self, r, most=2):
        """The exchange before a request, for requests that go on from there."""
        before = self.state.find("request", "seq<? AND answer IS NOT NULL", (r["seq"],), "seq DESC", most)
        return [(b["text"], b["answer"]) for b in reversed(before)]

    @staticmethod
    def late(r):
        """Is it time to finish with what there is? Only where the person has said how long they will wait."""
        return bool((r["need"] or {}).get("within")) and (r["deadline"] or 0) - time() < LATE

    def work(self, action, r, voice, finish, seconds, stage="", worth=2.0, chance=None):
        """A step for the controller to weigh. How long such steps take is known from those before."""
        from .mind import Work
        held = self.mind.hazard.get(f"{action}|{stage}") or self.mind.hazard.get(f"{action}|")
        if held and held[1] >= 3 and voice:
            seconds = max(0.5, held[3] / held[1])
        return Work(action, r["id"], finish, seconds=seconds, worth=worth, stage=stage, voice=voice, chance=chance)

    def moves(self, r, model):
        """The steps that make sense for one request as things stand."""
        rid, meaning, need, trail = r["id"], r["meaning"] or {}, r["need"] or {}, self.trail(r["id"])
        mine = [w for w in self.mind.running.values() if w.subject == rid and not w.over]
        doing = {w.action for w in mine}
        if "asks" not in meaning:
            if "understand" not in doing:
                r["earlier"] = self.earlier(r)
                yield self.work("understand", r, lambda stop, r=dict(r): T.understand(model, r, self.ways(r), [*self.lessons(r), *self.experience.records()], self.works(), stop), lambda out: self.understood(rid, out), 10, worth=4.0)
            if len(r["text"]) <= LONG and "compose" not in doing and not any(f["way"] == "draft" for f in trail):       # a first answer straight away, as one line of evidence
                plain = {k: v for k, v in r.items() if k != "earlier"}
                yield self.work("compose", r, lambda stop: T.compose(model, plain, {}, [], [], None, self.lessons(r), stop), lambda out: self.drafted(rid, out, "knowledge", first=True), 10, stage="first")
            return
        if need.get("again"):
            if "reconsider" not in doing:
                yield self.reconsidering(r, meaning, need, trail, model)
            return
        if need.get("measurable") and "tests" not in (r["success"] or {}) and "prepare tests" not in doing:
            yield self.work("prepare tests", r, lambda stop: T.write_tests(model, r, (r["success"] or {}).get("criteria") or [], stop), lambda out: self.prepared(rid, out), 18, worth=1.5)
        lacking = any(f["way"] == "draft" and f["body"].get("bare") == "" for f in trail)          # whoever tried to answer did not know, so a fact is missing and not a better text
        yield from (self.settling if meaning.get("one") or lacking else self.crafting)(r, meaning, need, trail, mine, doing, model)

    # ---- questions with one right answer

    def lines(self, r, trail):
        """What speaks for which result: one line of evidence for every way that came to one by itself."""
        meaning, need, options, out = r["meaning"] or {}, r["need"] or {}, T.choices(r["text"]), []
        for f in trail:
            body = f["body"] or {}
            if f["status"] == "found" and body.get("bare") and not body.get("repeats") and not any(T.alike(body["bare"], str(no), options) for no in need.get("not") or ()):
                out.append((body["bare"], body["ground"], self.learned(body["ground"], meaning.get("work")), f["id"]))
        return out

    def settling(self, r, meaning, need, trail, mine, doing, model):
        """Order one more test for as long as no result is certain enough, then say the result."""
        rivals, turn = weigh(self.lines(r, trail), T.choices(r["text"])), need.get("turn", 0)
        best, harm = rivals[0] if rivals else None, meaning.get("harm")
        looked = not harm or not Q.places() or any(f["way"] == "look up" for f in trail)
        if best and best["sure"] >= (SAFE if harm else SURE) and looked or self.late(r):
            for w in mine:
                w.over |= w.action in FINDING | {"reconsider"}      # settled or due, so the other tests are called off
            yield from self.saying(r, meaning, need, trail, doing, rivals, model)
            return
        more = list(self.further(r, meaning, need, trail, mine, model))
        yield from more
        if more or doing & (FINDING | {"compose", "reconsider"}):
            return
        if turn < (ROUNDS if best or self.open(need) else 1) and (best is None or best["sure"] < FAIR):
            yield self.reconsidering(r, meaning, need, trail, model)
            return
        yield from self.saying(r, meaning, need, trail, doing, rivals, model)

    @staticmethod
    def open(need):
        """Can this be thought or worked out at all, or is it a fact that one either finds or does not?"""
        return bool({s["how"] for s in need.get("steps") or []} & {"know", "reason", "compute", "build"})

    def further(self, r, meaning, need, trail, mine, model):
        """Tests that have not been made yet: first those that were planned, then a second opinion, a second program, and long thought last."""
        rid, turn, work = r["id"], need.get("turn", 0), meaning.get("work", "")
        planned, running = list(self.planned(r, meaning, need, trail, mine, model)), {w.action for w in mine}
        yield from planned
        if planned or running & FINDING:
            return
        found, grounds = self.found(trail)[0], [f["body"].get("ground") for f in trail if f["body"]]
        loose = [f["id"] for f in trail if f["status"] == "found" and f["way"] in ("skill", "tool", "look up", "compute") and not f["body"].get("bare")]
        if loose and "compose" not in running and not any(set(loose) <= set(f["body"].get("from") or ()) for f in trail if f["way"] == "draft"):
            ground = self.found([f for f in trail if f["id"] in loose])[1]          # something was found that has to be read before it is an answer
            yield self.composing(r, meaning, trail, None, model, ground=ground, own=True)
            return
        tried = Counter(f["way"] for f in trail)
        programs = [i for i, s in enumerate(need.get("steps") or []) if s["how"] == "compute"]
        if not self.open(need) and not any(f["status"] == "found" and f["body"].get("bare") for f in trail):
            return                                  # nobody has an idea, and a fact that is not known cannot be thought up
        if programs and tried["compute"] < 2 * (turn + 1):
            s = need["steps"][programs[-1]]
            yield self.computing(r, meaning, None, {**s, "other": tried["compute"]}, model)
        elif tried["opinion"] < 1 + turn:
            yield self.work("opinion", r, lambda stop: T.opinion(model, r, found, self.lessons(r), False, stop, seed=1 + turn), lambda out: self.thought(rid, out, "reasoned"), 14, work)
        elif "thought" not in grounds:
            yield self.work("think", r, lambda stop: T.opinion(model, r, found, self.lessons(r), True, stop), lambda out: self.thought(rid, out, "thought"), 110, work)

    def saying(self, r, meaning, need, trail, doing, rivals, model):
        """Put the settled result into the words the person asked for, and hand it over."""
        rid, options, best = r["id"], T.choices(r["text"]), rivals[0] if rivals else None
        if doing & {"compose", "measure"} or need.get("measurable") and "tests" not in (r["success"] or {}):
            return
        tests = (r["success"] or {}).get("tests")
        drafts = [f for f in trail if f["way"] == "draft" and f["status"] == "found" and f["answer"] and (not best or f["body"].get("bare") and T.alike(f["body"]["bare"], best["result"], options))]
        faults = {f["body"]["of"]: f["body"]["faults"] for f in trail if f["way"] == "measure"}
        written = sum(f["way"] == "draft" and bool(f["body"].get("settled")) for f in trail)
        good = [d for d in drafts if not tests or faults.get(d["id"]) == []]
        unseen = [d for d in drafts if tests and d["id"] not in faults]
        if good and (best or written):
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, good[-1], rivals, []), 0.05, worth=3.0, chance=0.99)
        elif unseen:
            yield self.work("measure", r, lambda stop: T.run_tests(tests, unseen[-1]["answer"]), lambda out: self.gauged(rid, unseen[-1], out), 0.4, worth=3.0)
        elif written < 3:
            last = drafts[-1] if drafts else None
            yield self.composing(r, meaning, trail, {"answer": last["answer"], "faults": faults[last["id"]]} if last and faults.get(last["id"]) else None, model, settled=best["result"] if best else "not known. Say plainly what could not be found out, and what is known")
        else:
            some = drafts or [f for f in trail if f["way"] == "draft" and f["body"].get("settled")]
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, some[-1], rivals, faults.get(some[-1]["id"]) or []), 0.05, chance=0.9)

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
        planned = list(self.planned(r, meaning, need, trail, mine, model))
        yield from planned
        if planned or doing & (FINDING | {"compose", "build", "check", "reconsider"}) or need.get("measurable") and "tests" not in (r["success"] or {}):
            return
        newest = max([f["seq"] for f in trail if f["way"] in ("look up", "compute", "skill", "tool") and f["status"] == "found"], default=0)
        coding = any(s["how"] == "build" for s in need.get("steps") or [])
        fit = [d for d in drafts if d["seq"] > newest and (not coding or "untried" in d["body"] or d["body"]["repeats"])]      # code that nobody has run is no answer yet
        last = fit[-1] if fit else None
        failed = [checks[d["id"]] for d in fit if d["id"] in checks and checks[d["id"]]["status"] == "failed"]
        faults = {"answer": last["answer"], "faults": checks[last["id"]]["body"]["faults"]} if last and last["id"] in checks and checks[last["id"]]["status"] == "failed" else None
        if last and last["id"] not in checks:
            found, tests = self.found(trail)[0], (r["success"] or {}).get("tests")
            yield self.work("check", r, lambda stop: self.examine(model, r, meaning, success, found, tests, last, stop), lambda out: self.checked(rid, last, out), 9)
        elif last and checks[last["id"]]["status"] == "passed":
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, last, [], []), 0.05, worth=3.0, chance=0.99)
        elif last is None or len(failed) < 2 + turn:
            if coding and not any(d["body"].get("untried") for d in fit):
                yield self.work("build", r, lambda stop: T.build(model, r, meaning, success, self.lessons(r), faults, stop, next((d["answer"] for d in drafts if not faults), None)), lambda out: self.built(rid, out), 25)
            else:
                yield self.composing(r, meaning, trail, faults, model)
        elif turn < ROUNDS - 1:
            yield self.reconsidering(r, meaning, need, trail, model)
        else:
            best = min((d for d in drafts if d["id"] in checks), key=lambda d: (len(left(d)), -d["seq"]))
            yield self.work("deliver", r, None, lambda _: self.deliver(rid, best, [], left(best)), 0.05, chance=0.9)

    @staticmethod
    def examine(model, r, meaning, success, found, tests, draft, stop):
        """What can be measured is measured. Only what passes that is read for its meaning."""
        faults = T.run_tests(tests, draft["answer"]) if tests else []
        if faults:
            return {"faults": faults, "missing": "", "answered": True, "by": "measuring"}
        return T.check(model, r, meaning, success, [*found, ("counting", T.measured(draft["answer"]))], draft["answer"], stop)

    # ---- the steps themselves

    def planned(self, r, meaning, need, trail, mine, model):
        """The planned ways of finding something out that have not been gone yet."""
        done, stages = {f["step"] for f in trail if f["step"] is not None}, [w.stage for w in mine]
        for i, s in enumerate(need.get("steps") or []):
            if s["turn"] == need.get("turn", 0) and s["how"] not in ("know", "reason", "build") and i not in done and not any(stage.endswith(f"#{i}") for stage in stages):
                yield self.step(r, meaning, i, s, model)

    def step(self, r, meaning, i, s, model):
        rid, how, what = r["id"], s["how"], s["what"]
        stage = f"{meaning.get('work', '')}#{i}"
        if how == "compute":
            return self.computing(r, meaning, i, s, model)
        if how.startswith("look up"):
            return self.work("look up", r, lambda stop: T.look_up(model, r, meaning, what, self.places(how), stop), lambda out: self.looked(rid, i, s, out), 25, stage, 2.0 * self.learned("source", meaning.get("work")))
        name = how.split(" ", 1)[1]
        if how.startswith("tool "):
            tool = self.experience.tool(name)
            return self.work("use tool", r, lambda stop: self.experience.use(model, r, tool, what, stop), lambda out: self.used(rid, i, s, tool, out), 8, stage, 2.0 * self.learned("tool", meaning.get("work")))
        return self.work("apply skill", r, lambda stop: self.skilled(model, r, name, what, stop), lambda out: self.applied(rid, i, s, out), 12, stage, 2.0 * self.learned("skill", meaning.get("work")))

    def computing(self, r, meaning, i, s, model):
        return self.work("compute", r, lambda stop: T.write_program(model, r, meaning, s["what"], s.get("other", 0), [*self.lessons(r), *self.experience.programs(r)], stop), lambda out: self.computed(r["id"], i, s, out), 15,
                         f"{meaning.get('work', '')}#{'again' if i is None else i}", 2.0 * self.learned("program", meaning.get("work")))

    def composing(self, r, meaning, trail, faults, model, settled=None, ground=None, own=False):
        """An answer written from what was found. own: it reads a result out of findings that do not name one, and so is evidence itself."""
        found, rests = self.found(trail)
        used = [f["id"] for f in trail if f["status"] == "found" and f["way"] in ("skill", "tool", "look up", "compute")]
        success = (r["success"] or {}).get("criteria") or []
        return self.work("compose", r, lambda stop: T.compose(model, r, meaning, success, found, faults, self.lessons(r), stop, settled, seed=len(trail)),
                         lambda out: self.drafted(r["id"], out, ground or rests, used=used, settled=settled is not None, own=own), 12)

    def reconsidering(self, r, meaning, need, trail, model):
        told = [f"{f['way']}: {f['what'] or ''} -> {T.brief(f['body'].get('bare') or f['answer'] or f['body'].get('error') or 'nothing', 200)}" for f in trail if f["way"] not in ("check", "measure", "understanding", "gap")][-7:]
        told += [f"fault found: {x}" for f in trail if f["way"] in ("check", "measure") for x in f["body"]["faults"]][-4:] + [f"The person says that this is wrong: {T.brief(str(x), 200)}" for x in need.get("not") or ()]
        return self.work("reconsider", r, lambda stop: T.reconsider(model, r, meaning, (r["success"] or {}).get("criteria") or [], told, self.ways(r), stop), lambda out: self.replanned(r["id"], out, need.get("turn", 0) + 1), 10)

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
            criteria = [c for c in out["success"] if c.strip()] or ["It answers what was asked, and it is right."]
            self.state.amend("request", rid, "meaning", asks=out["asks"], purpose=out["purpose"], work=out["work"].strip().lower(), harm=out["harm"], one=out["kind"] == "single", follows=out["follows"])
            self.state.amend("request", rid, "need", result=out["form"], format=None, steps=self.plan([*([{"how": "build", "what": out["asks"]}] if out["kind"] == "code" and not any(s["how"] == "build" for s in out["steps"]) else []), *out["steps"]], 0, out, []), turn=0, measurable=out["measurable"] and out["kind"] == "text")
            self.state.set("request", rid, truth={"facts": out["given"], "still unknown": out["missing"]}, change={"missing": " ".join(out["missing"] or ["Nothing has to be found out first."])},
                           success={"criteria": criteria, "judged by": ["ways that do not rest on each other coming to the same result" if out["kind"] == "single" else "a check of the finished answer against each of these points",
                                                                        *(["a program that measures the form"] if out["measurable"] and out["kind"] == "text" else []), "your report of what was right"]})
            self.note(rid, "understanding", out["asks"], body={"steps": out["steps"]})
            if out["follows"]:                      # the first answer was written without what went before
                self.state.db.execute("UPDATE finding SET status='dropped' WHERE request=? AND way='draft'", (rid,))
                for w in self.mind.running.values():
                    w.over |= w.subject == rid and w.action == "compose"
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

    def prepared(self, rid, out):
        """The tests are part of what success means. They were written before any answer was judged by them."""
        self.state.amend("request", rid, "success", tests=out["program"])
        return bool(out["program"])

    def computed(self, rid, i, s, out):
        good, value = bool(out.get("ok") and out.get("value") is not None), out.get("value")
        single = next(iter(value.values())) if isinstance(value, dict) and len(value) == 1 else value
        bare = T.brief(single) if good and single is not None and len(T.brief(single)) <= 90 else None
        self.note(rid, "compute", s["what"], i, "found" if good else "failed", T.brief(value) if good else None, {**{k: out.get(k) for k in ("program", "value", "out", "error", "attempts")}, "bare": bare, "ground": "program"})
        if good:
            self.true(rid, f"{s['what']}: {T.brief(value, 200)}", "a program EIC wrote and ran")
        return good

    def looked(self, rid, i, s, out):
        self.note(rid, "look up", s["what"], i, "found" if out["found"] else "nothing", out["finding"] or None, {**out, "ground": "source"})
        if out["found"]:
            self.true(rid, out["finding"], "; ".join(f"{x['title']} ({x['date']}) {x['url']}" for x in out["sources"]))
        return out["found"]

    def applied(self, rid, i, s, out):
        good = not out.get("error")
        self.note(rid, "skill", s["how"].split(" ", 1)[1], i, "found" if good else "failed", out.get("summary"), {**out, "ground": "skill"})
        return good

    def used(self, rid, i, s, tool, out):
        good = not out.get("error") and out.get("value") is not None
        bare = T.brief(out["value"]) if good and len(T.brief(out["value"])) <= 90 else None
        self.note(rid, "tool", tool["name"], i, "found" if good else "failed", T.brief(out["value"]) if good else None, {**out, "bare": bare, "ground": "tool", "tool": tool["id"]})
        if good:
            self.true(rid, f"{tool['about']}: {T.brief(out['value'], 200)}", "a tool EIC made and tested earlier")
        return good

    def thought(self, rid, out, ground):
        self.note(rid, "opinion", "at length" if ground == "thought" else None, status="found" if out["bare"] else "nothing", answer=out["text"], body={"bare": out["bare"], "ground": ground})
        return bool(out["bare"])

    def found(self, trail):
        """What the steps so far have shown, in the words later steps see, and the best thing an answer built on it rests on."""
        out, grounds, seen = [], [], []
        for f in trail:
            if f["status"] != "found" or f["way"] not in ("compute", "tool", "look up", "skill"):
                continue
            body = f["body"]
            if f["way"] in ("compute", "tool"):
                if any(T.same(body["value"], v) for v in seen):
                    continue
                seen.append(body["value"])
                name = "a tool" if f["way"] == "tool" else "a program" if len(seen) == 1 else "another program, which disagrees"
                out.append((name, f"{f['what']}\nResult: {T.brief(body['value'])}" + (f"\nPrinted: {T.brief(body['out'].strip(), 900)}" if (body.get("out") or "").strip() else "")))
            elif f["way"] == "look up":
                out.append(("looking up " + "; ".join(x["title"] for x in body["sources"]), f["answer"] + "".join(f"\n“{q['words']}”" for q in body["quotes"])))
            else:
                out.append((f"EIC's skill {f['what']}", T.brief({"summary": f["answer"], "data": body.get("data")}, 2500)))
            grounds.append(body["ground"])
        return out, max(grounds, key=lambda g: GROUNDS[g], default="knowledge")

    def drafted(self, rid, out, ground, first=False, used=(), settled=False, own=False):
        text, bare = out
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] != "open" or not text or first and (request["meaning"] or {}).get("follows"):
                return False
            self.note(rid, "draft", None, answer=text, body={"bare": bare, "ground": ground, "from": list(used), "settled": settled, "repeats": not first and not own})
        return True

    def built(self, rid, out):
        """Code that has passed its tests needs no other check. Code that could not be tried is only as good as an opinion."""
        with self.state.together():
            if not self.going(rid):
                return False
            draft = self.note(rid, "draft", None, answer=out["text"], body={"ground": "tried out" if out["tried"] else "knowledge", "untried": not out["tried"], **{k: out.get(k) for k in ("program", "tests", "error", "attempts")}, "repeats": True})
            if out["tried"]:
                self.note(rid, "check", None, status="passed", body={"of": draft, "faults": [], "missing": "", "by": "running it against tests"})
        return out["tried"]

    def gauged(self, rid, draft, faults):
        """What measuring says of a draft. A test program that breaks says nothing, so it is not used again."""
        if faults is None:
            self.state.amend("request", rid, "success", tests=None)
            return False
        self.note(rid, "measure", None, status="passed" if not faults else "failed", body={"of": draft["id"], "faults": faults, "by": "measuring"})
        return True

    def checked(self, rid, draft, out):
        """A draft passes if every point is met and the person gets what they asked for."""
        faults = [f for f in out["faults"] if f.strip()]
        passed = not faults and out["answered"]
        self.note(rid, "check", None, status="passed" if passed else "failed", body={"of": draft["id"], "faults": faults or ([] if passed else ["It does not give the person what they asked for."]), "missing": out["missing"], "by": out.get("by", "reading it against each point")})
        return True

    def deliver(self, rid, draft, rivals, left):
        """Hand the answer over, and say what it rests on and how it was checked."""
        trail = self.trail(rid)
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] not in ("open", "waiting"):
                return False
            meaning, need, best = request["meaning"] or {}, request["need"] or {}, rivals[0] if rivals else None
            if best:
                grounds = list(dict.fromkeys(line["ground"] for line in best["lines"]))
                pattern, others = " + ".join(sorted(line["ground"] for line in best["lines"])), [line for c in rivals[1:] for line in c["lines"]]
                pattern += " against " + " + ".join(sorted(line["ground"] for line in others)) if others else ""
                sure = self.experience.usual(pattern, best["sure"])
                method = f"{listed(NAMED[g] for g in grounds)} {'came to the same result' if len(best['lines']) > 1 else 'gave this result, and nothing else confirms it'}."
                method = method[0].upper() + method[1:] + "".join(f" {NAMED[c['lines'][0]['ground']]} said otherwise: {T.brief(c['result'], 80)}." for c in rivals[1:3])
                self.note(rid, "check", None, status="passed" if best["sure"] >= SURE else "failed", body={"of": draft["id"], "faults": left, "missing": "", "by": method})
            elif meaning.get("one") or draft["body"].get("bare") == "":
                grounds, pattern, sure, method = [], "nothing", 0.1, "No way that EIC tried led to a result."
            else:
                grounds = [draft["body"]["ground"]]
                pattern, sure = grounds[0], round(self.learned(grounds[0], meaning.get("work")) * 0.7 ** len(left), 3)
                method = {"tried out": "The code was run against tests and passed them.", "knowledge": "It comes from EIC's own knowledge and was checked against each point you asked for. Nothing outside EIC confirms it.",
                          "source": "It rests on what was looked up. The passages quoted really stand in the sources."}.get(grounds[0], f"It rests on {NAMED[grounds[0]]} and was checked against each point you asked for.")
            sources = [x for f in trail if f["way"] == "look up" and f["status"] == "found" for x in f["body"]["sources"]] if "source" in grounds else []
            basis = {"standing": "thought out", "ground": pattern, "method": method, "sources": list(dict.fromkeys(f"{x['title']} ({x['date']}) {x['url']}" for x in sources)) or ["Project memory"], "result": best["result"] if best else None,
                     "lines": [{"ground": line["ground"], "result": line["result"], "for": i == 0, **({"tool": t} if (t := next((f["body"].get("tool") for f in trail if f["id"] == line["id"]), None)) else {})} for i, c in enumerate(rivals) for line in c["lines"]],
                     "lessons": need.get("lessons") or [], "searched": sorted({q for f in trail if f["way"] == "look up" for q in f["body"].get("searched", ())}), "doubts": left}
            notes = ["What I could not settle: " + " ".join(left)] if left else []
            if meaning.get("harm") and "source" not in grounds:
                notes.append("I found no source that confirms this. Where someone could come to harm, check it before you act on it.")
            elif best and best["sure"] < SURE:
                notes.append("The ways I tried do not agree well enough for me to be sure of this.")
            self.mind.answer(request, draft["answer"], basis, round(sure, 3), None, " ".join(notes) or None)
        return True

    def refuted(self, rid, given, result):
        """The person says an answer was wrong. Whatever led to it no longer counts, and other ways are looked for."""
        request, wrong = self.mind._request(rid), result or given
        for f in self.trail(rid):
            if f["answer"] == given or f["body"].get("bare") and T.alike(f["body"]["bare"], wrong, T.choices(request["text"])):
                self.state.set("finding", f["id"], status="refuted")
        self.state.amend("request", rid, "need", again=True, within=None, **{"not": [*((request["need"] or {}).get("not") or ()), wrong][-5:]})
        self.state.set("request", rid, change={"missing": "The answer was wrong. What led to it, and what is right, has to be found out."})

    def story(self, rid):
        """The steps taken so far, for whoever wants to follow them."""
        out = []
        for f in self.trail(rid):
            body = f["body"] or {}
            line = {"how": f["way"], "what": f["what"], "status": f["status"], "result": body.get("bare") or (T.brief(f["answer"], 600) if f["answer"] is not None and f["way"] not in ("draft", "opinion") else None)}
            line.update({k: body[k] for k in ("program", "error", "quotes", "sources", "searched", "faults", "by", "type") if body.get(k)})
            out.append({k: v for k, v in line.items() if v is not None})
        return out
