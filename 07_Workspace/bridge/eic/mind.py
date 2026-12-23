"""The continuously running controller.

There is no script. On every cycle the functions of the system look at one snapshot of the shared
state and propose work: read a request, investigate a goal, test a candidate, deliver an answer, ask
for what is missing, practise, retrain judgement, share a part, recheck something that failed. Each
proposal is weighed by its learned chance of success, its cost and its effect on the field, must
pass the gates, and is then compared with what actually happened. The comparison is remembered.
"""
import random
import re
from collections import Counter
from math import exp
from threading import Condition, Event, RLock, Thread
from time import monotonic, time
from uuid import uuid4

from ..kit.engine import digest
from . import mechanisms, understand as U
from .field import Field, FUNCTIONS, recovery, service, stability
from .language import attempt, bits, describe
from .learning import signature
from .state import State
from .values import pack, unpack
from .workers import Crew

SLICES = (1.5, 3.0, 6.0, 10.0)      # seconds given to successive passes over one goal
STAGES = (2, 5, 12, 30, 80)         # effort already spent, for the learned chance of success
LIKE = 0.62                         # wording likeness needed to treat a request as a known kind


class Work:
    """One proposed action."""
    __slots__ = ("action", "subject", "task", "finish", "seconds", "worth", "chance", "short", "key", "before", "started", "value", "stage")

    def __init__(self, action, subject, finish, task=None, seconds=0.05, worth=1.0, chance=None, short=False, key=None, stage=""):
        self.action, self.subject, self.finish, self.task = action, subject, finish, task
        self.seconds, self.worth, self.chance, self.short, self.key, self.stage = seconds, worth, chance, short, key, stage
        self.before, self.started, self.value = None, 0.0, 0.0


class Brief:
    """What is currently known about one kind of request, prepared for searching."""

    def __init__(self, state, kind):
        self.kind = kind
        rows = state.examples(kind["id"])
        self.train = [(r["question"], r["answer"]) for r in rows if not r["withheld"]]
        self.test = [(r["question"], r["answer"]) for r in rows if r["withheld"]]
        self.waiting = [r["text"] for r in state.find("request", "kind=? AND status IN ('open','waiting')", (kind["id"],))]
        self.meaning = U.Meaning.load(kind["reading"]) if kind["reading"] else None
        self.goals = U.goals(self.meaning, self.train, [q for q, _ in self.test] + self.waiting) if self.meaning else []

    @staticmethod
    def stamp(state, kind):
        return (state.count("evidence", "kind=? AND valid=1", (kind["id"],)), state.count("evidence", "kind=? AND valid=1 AND withheld=1", (kind["id"],)),
                state.count("request", "kind=? AND status IN ('open','waiting')", (kind["id"],)), str(kind["reading"])[:4000])


class Mind:
    def __init__(self, project="EIC", workers=None, idle=0.0, seed=0, crew=None):
        """idle: how many seconds of self-directed work to do after the last request is served."""
        self.state, self.crew, self.size, self.shared = State(project), crew, workers, crew is not None
        self.name, self.owner = digest(project)[:12], uuid4().hex
        self.field = Field(self.state.memo("field"))
        self.hazard = self.state.memo("hazard") or {}
        self.running, self.lock, self.wake = {}, RLock(), Condition()
        self.briefs, self.rng, self.idle = {}, random.Random(seed), idle
        self.stopping, self.thread, self.active_at, self.cycles = Event(), None, monotonic(), 0
        self.fresh = {"lessons": 0, "programs": 0, "failed": 0.0}
        self.lib = None
        for r in self.state.find("request", "status='open'"):
            self.state.set("request", r["id"], deadline=0)          # work interrupted by a restart is picked up again

    # ================================================== the person's side

    def ask(self, text, examples=(), wait=20.0, data=None, public=False):
        """Enter a request. Returns its view when answered, when a question arises, or when the wait ends."""
        rid = self.state.add("request", text=text, status="open", deadline=time() + wait,
                             need={"examples": [[q, a] for q, a in examples], "data": data, "public": public})
        self.awaken()
        return self.follow(rid, wait)

    def teach(self, rid, examples, wait=20.0):
        """Worked examples in reply to a question."""
        request = self.state.get("request", rid)
        if not request:
            raise ValueError("Unknown request.")
        added = self.learn_examples(request["kind"], examples, "worked example") if request["kind"] else 0
        if not request["kind"]:
            need = request["need"] or {}
            need["examples"] = (need.get("examples") or []) + [[q, a] for q, a in examples]
            self.state.set("request", rid, need=need)
        self.state.set("request", rid, status="open" if request["status"] != "delivered" else "delivered", deadline=time() + wait)
        self.state.db.execute("UPDATE question SET status='answered' WHERE request=? AND status='open'", (rid,))
        self.state.event("examples received", rid, observed={"added": added})
        self.awaken()
        return self.follow(rid, wait)

    def report(self, rid, correct, answer=None):
        """What really happened. Reality outranks everything the system believed."""
        request = self.state.get("request", rid)
        if not request or request["answer"] is None:
            raise ValueError("Report an outcome for a delivered answer.")
        given = request["answer"]
        self.state.set("request", rid, outcome={"correct": bool(correct), "answer": answer}, status="confirmed" if correct else "refuted")
        capability = self.state.get("capability", request["capability"]) if request["capability"] else None
        if capability:
            self.state.set("capability", capability["id"], **{"right" if correct else "wrong": capability["right" if correct else "wrong"] + 1})
        truth = given if correct else answer
        if truth is not None and request["kind"]:
            self.learn_examples(request["kind"], [(request["text"], truth)], "outcome", withheld=False if not correct else None)
        self.state.event("outcome", rid, {"confidence": request["confidence"]}, {"correct": bool(correct)})
        if not correct and capability:
            self.contradicted(capability, request)
        if not correct and answer is None:
            self.state.set("request", rid, status="open", deadline=0)
        self.awaken()
        return self.view(rid)

    def follow(self, rid, wait):
        """Wait for something worth telling the person."""
        self.start()
        end = monotonic() + wait
        with self.wake:
            while monotonic() < end and self.state.get("request", rid)["status"] == "open":
                self.wake.wait(min(0.25, max(0.01, end - monotonic())))
        return self.view(rid)

    def view(self, rid):
        r = self.state.get("request", rid)
        if not r:
            raise ValueError("Unknown request.")
        questions = self.state.find("question", "request=? AND status='open'", (rid,))
        capability = self.state.get("capability", r["capability"]) if r["capability"] else None
        return {"id": rid, "status": r["status"], "answer": r["answer"], "confidence": r["confidence"], "basis": r["basis"],
                "meaning": r["meaning"], "need": {k: v for k, v in (r["need"] or {}).items() if k != "examples"}, "truth": r["truth"], "change": r["change"],
                "success": r["success"], "question": questions[-1]["text"] if questions else None, "gap": questions[-1]["gap"] if questions else None,
                "wanted": questions[-1]["body"] if questions else None, "note": r["note"], "verified": bool(capability and capability["status"] == "qualified")}

    # ================================================== the loop

    def awaken(self):
        self.active_at = monotonic()
        with self.wake:
            self.wake.notify_all()

    def start(self):
        with self.lock:
            if self.crew is None:
                self.crew = Crew(self.size)
            if self.thread is None or not self.thread.is_alive():
                self.stopping.clear()
                self.thread = Thread(target=self.run, daemon=True, name="eic-controller")
                self.thread.start()

    def leading(self):
        """Only one process at a time runs a project's controller. Others leave their requests in the shared state."""
        with self.state.together():
            held = self.state.memo("controller")
            if held and held["owner"] != self.owner and time() - held["at"] < 6:
                return False
            if not held or held["owner"] != self.owner or time() - held["at"] > 1:
                self.state.memo("controller", {"owner": self.owner, "at": time()})
        return True

    def run(self):
        while not self.stopping.is_set():
            try:
                if not self.leading():
                    with self.wake:
                        self.wake.wait(0.4)
                    continue
                began = self.cycle()
            except Exception as error:      # the loop must outlive any one fault, and the fault must be visible
                import traceback
                self.state.event("fault", type(error).__name__, observed={"error": traceback.format_exc()[-1500:]})
                began = 0
            with self.wake:
                self.wake.notify_all()
                if not began:
                    self.wake.wait(0.03 if self.running else 0.4)

    def close(self):
        self.stopping.set()
        with self.wake:
            self.wake.notify_all()
        if self.thread:
            self.thread.join(timeout=5)
        if self.crew and not self.shared:
            self.crew.close()
        self.remember()
        held = self.state.memo("controller")
        if held and held["owner"] == self.owner:
            self.state.memo("controller", {"owner": "", "at": 0})
        self.state.close()

    def remember(self):
        self.state.memo("field", self.field.state())
        self.state.memo("hazard", self.hazard)

    def cycle(self):
        """One pass: collect results, take a snapshot, propose, weigh, gate, act."""
        self.cycles += 1
        finished = [f for f in list(self.running) if f.done()]
        for future in finished:
            self.conclude(self.running.pop(future), future)
        margins = self.field.observe(self.measure())
        options = [w for propose in (self.reading, self.delivering, self.testing, self.using_skills, self.investigating, self.asking, self.rechecking,
                                     self.improving) for w in propose()]
        gates = self.gates(options)
        for w in options:
            chance = w.chance if w.chance is not None else self.chance(w)
            w.chance = chance
            w.value = chance * w.worth / max(w.seconds, 0.05) + 0.02 * max(0.0, self.field.benefit(w.action))
        began = 0
        for w in sorted(options, key=lambda w: -w.value):
            if w.action in gates["closed"]:
                continue
            w.before, w.started = margins, monotonic()
            if w.task is None:
                self.settle(w, w.finish(None))
                began += 1
                continue
            if not self.crew.idle(w.short):
                continue
            future = self.crew.submit(w.task, w.key, short=w.short)
            if future is not None:
                self.running[future] = w
                future.add_done_callback(lambda _: self.nudge())
                began += 1
        if self.cycles % 200 == 0:
            self.remember()
        return began + len(finished)

    def nudge(self):
        with self.wake:
            self.wake.notify_all()

    def conclude(self, work, future):
        error = future.exception()
        if error is not None:
            self.state.event("worker fault", f"{work.action} {work.subject}", observed={"error": str(error)[:900]})
            self.fresh["failed"] += 1
            self.settle(work, False)
            return
        self.settle(work, work.finish(future.result()))

    def settle(self, work, success):
        """Compare what was forecast with what happened, and learn from the difference."""
        seconds = monotonic() - work.started
        success = bool(success)
        slot = self.hazard.setdefault(f"{work.action}|{work.stage}", [0.0, 0.0, 0.0, 0.0])
        slot[0], slot[1] = slot[0] + success, slot[1] + 1
        slot[2], slot[3] = slot[2] + (work.chance - success) ** 2, slot[3] + seconds
        primary = max(self.field.effect.get(work.action, {"coordination": 1}).items(), key=lambda t: t[1], default=("coordination", 1))[0]
        self.field.blame(primary, not success)
        if work.before:
            now_ = {f: c["demand"] for f, c in self.field.cells.items()}
            after = {f: m[2] for f, m in self.measure().items()}
            self.field.learn(work.action, now_, after)
        self.state.event(work.action, str(work.subject), {"chance": round(work.chance, 3), "seconds": round(work.seconds, 2)}, {"success": success}, round(seconds, 3))

    def chance(self, work):
        """Learned probability that this action achieves its purpose."""
        s, n, *_ = self.hazard.get(f"{work.action}|{work.stage}", (0, 0))
        prior = {"attempt": 0.3, "explore": 0.15}.get(work.action, 0.8)
        fade = exp(-0.5 * STAGES.index(int(work.stage))) if work.stage.isdigit() and int(work.stage) in STAGES else 1.0
        return (s + 3 * prior * fade) / (n + 3)

    # ================================================== what is true of the system now

    def measure(self):
        """The seventeen functions, from counts of real work."""
        s, c = self.state, self.crew
        rate = lambda action: self.success(action)
        unread = s.count("request", "status='open' AND kind IS NULL")
        open_ = s.count("request", "status='open'")
        unsolved = len(self.unsolved())
        candidates = s.count("capability", "status='candidate'")
        qualified, withdrawn = s.count("capability", "status='qualified'"), s.count("capability", "status='withdrawn'")
        right, wrong = s.count("request", "status='confirmed'"), s.count("request", "status IN ('refuted')")
        ready = len(self.ready())
        busy = len(self.running)
        size = c.size if c else 1
        free = len(c.idle(True)) if c else size
        asked = s.count("question", "status='open'")
        doubt = self.brier()
        return {
            "perception": (1.0, rate("read"), unread, 1 - rate("read"), 0.0),
            "memory": (1.0, 1.0, 0.1 * unread, 0.1, 0.0),
            "knowledge": (0.5 + 0.1 * qualified, (qualified + 1) / (qualified + withdrawn + 1), min(3.0, unsolved), 0.3, 0.0),
            "reasoning": (0.4 * size, max(0.2, rate("attempt")), min(4.0, unsolved), 1 - rate("attempt"), 0.2 * rate("explore")),
            "causal model": (1.0, 1 - doubt, 0.3 * min(4, open_), doubt, 0.0),
            "planning": (1.0, 1 - doubt, 0.2 * min(6, open_), doubt, 0.0),
            "learning": (0.5, max(0.3, rate("practise")), min(3.0, self.fresh["lessons"] / 400), 0.3, 0.0),
            "meta-learning": (0.6, max(0.3, rate("tune")), min(2.0, self.fresh["lessons"] / 800), 0.4, 0.0),
            "verification": (1.0, max(0.3, rate("qualify")), candidates, 0.2, 0.0),
            "action delivery": (1.0, (right + 1) / (right + wrong + 1), ready, wrong / max(1, right + wrong), 0.0),
            "resources": (max(0.1, size), 1.0, busy, 0.1, 0.1 * free),
            "coordination": (1.0, 1.0, 0.2 * max(0, open_ - free), 0.2, 0.0),
            "environment": (1.0, 1.0, 0.1 * asked, 0.3, 0.0),
            "recovery": (1.0, max(0.3, rate("recheck")), s.count("request", "status='recheck'"), 0.2, 0.0),
            "governance": (1.0, 1.0, 0.1 * candidates, 0.1, 0.0),
            "care infrastructure": (size, size / (size + self.fresh["failed"] * 0.2 + (c.restarts() if c else 0)), 0.5, 0.1, 0.0),
            "evidence": (1.0, 1.0, min(3.0, asked + 0.5 * unsolved), 0.5 if unsolved else 0.1, 0.0),
        }

    def success(self, action):
        rows = [v for k, v in self.hazard.items() if k.split("|")[0] == action]
        return (sum(r[0] for r in rows) + 1) / (sum(r[1] for r in rows) + 1.25)

    def brier(self):
        """How wrong the controller's own forecasts have been: 0 is perfect, 0.25 is a coin."""
        n = sum(r[1] for r in self.hazard.values())
        return min(1.0, (sum(r[2] for r in self.hazard.values()) + 0.5) / (n + 2))

    def gates(self, options):
        waiting = [(r["id"], 6, max(1, r["deadline"] - time())) for r in self.state.find("request", "status='open' AND deadline>?", (time(),))]
        s = service(waiting, max(1, self.size or (self.crew.size if self.crew else 1)), 40)
        opened = self.state.count("event", "action IN ('attempt','explore') AND observed LIKE '%true%' AND seq>(SELECT coalesce(max(seq),0) FROM event)-200")
        closed = self.state.count("event", "action='qualify' AND seq>(SELECT coalesce(max(seq),0) FROM event)-200")
        b = stability(opened, closed + 1, self.state.count("capability", "status='candidate'"), 6)
        closed_ = set()
        if waiting:
            closed_ |= {"practise", "tune", "compress"}         # people first
        if not s["open"]:
            closed_ |= {"explore"} if len(waiting) > 3 else set()
        if not b["open"]:
            closed_ |= {"practise", "explore"}
        self.last_gates = {"service": s, "stability": b, "closed": sorted(closed_)}
        return {"closed": closed_}

    # ================================================== proposals

    def reading(self):
        """Perception and memory: what is being asked, and has anything like it been met before?"""
        for r in self.state.find("request", "status='open' AND kind IS NULL", limit=8):
            yield Work("read", r["id"], lambda _, r=r: self.recognise(r), worth=2.0, chance=0.95)
        for k in self.state.find("kind", "gap LIKE '%unread%'", limit=8):
            texts = self.texts(k["id"])
            if len(texts) >= 2 and not self.busy("read", k["id"]):
                yield Work("read", k["id"], lambda state, k=k, n=len(texts): self.reread(k, state), {"do": "read", "texts": texts, "seconds": 4}, 0.4, 2.0, 0.95, short=True)

    def recognise(self, request):
        """Find the kind a request belongs to, or start a new one."""
        need, text, best = request["need"] or {}, request["text"], None
        examples = need.pop("examples", None) or []
        kinds = self.state.find("kind", order="seq DESC")
        for k in kinds:
            if k["reading"]:
                facts = U.Meaning.load(k["reading"]).facts(text)
                if facts is not None:
                    fixed = sum(map(len, U.Meaning.load(k["reading"]).wording()))
                    if fixed >= 8 and (best is None or fixed > best[2]):
                        best = (k, "same wording", fixed, facts)
        if best is None and kinds:
            spread = Counter(w for k in kinds for w in set(k["words"] or []))
            score, k = max(((U.likeness(text, k["words"] or [], spread), k) for k in kinds), key=lambda t: t[0])
            if score >= LIKE:
                best = (k, f"similar wording ({score:.0%})", 0, None)
        if best is None:
            kid = self.state.add("kind", title=U.title(text), words=sorted(U.tally([text])), gap=["unread"] if examples else [], spent=0.0)
            how, facts = "new kind of request", None
        else:
            kid, how, facts = best[0]["id"], best[1], best[3]
        self.state.set("request", request["id"], kind=kid, need=need,
                       meaning={"kind": U.title(text) if best is None else best[0]["title"], "recognised": how, "facts": U.telling(facts)})
        if examples:
            self.learn_examples(kid, examples, "worked example")
        if best is not None and facts is None:
            self.flag(kid, "unread")
        self.describe_need(request["id"])
        return True

    def learn_examples(self, kid, examples, source, withheld=None):
        known, added = {r["question"]: r for r in self.state.examples(kid)}, 0
        aside = U.aside([q for q, _ in examples if q not in known])
        with self.state.together():
            for q, a in examples:
                old = known.get(q)
                if old:
                    if old["answer"].strip() != str(a).strip() and source == "outcome":
                        self.state.set("evidence", old["id"], valid=0)
                    else:
                        if withheld is False and old["withheld"]:
                            self.state.set("evidence", old["id"], withheld=0)
                        continue
                self.state.add("evidence", kind=kid, question=q, answer=str(a), source=source, withheld=int(q in aside if withheld is None else withheld))
                added += 1
            if added:
                kind = self.state.get("kind", kid)
                self.state.set("kind", kid, spent=0.0, words=[w for w, c in U.tally(self.texts(kid)).most_common(80)])
                reading = U.Meaning.load(kind["reading"]) if kind["reading"] else None
                if reading is None or any(reading.facts(q) is None for q, _ in examples):
                    self.flag(kid, "unread")
                self.state.db.execute("UPDATE request SET status='open' WHERE kind=? AND status='waiting'", (kid,))
                self.state.db.execute("UPDATE question SET status='answered' WHERE kind=? AND status='open'", (kid,))
        return added

    def texts(self, kid):
        return [r["question"] for r in self.state.examples(kid)][:80] + [r["text"] for r in self.state.find("request", "kind=?", (kid,), "seq DESC", 12)]

    def flag(self, kid, mark, on=True):
        kind = self.state.get("kind", kid)
        gap = [g for g in (kind["gap"] or []) if g != mark]
        self.state.set("kind", kid, gap=gap + [mark] if on else gap)

    def reread(self, kind, reading):
        self.state.set("kind", kind["id"], reading=reading)
        self.flag(kind["id"], "unread", False)
        meaning = U.Meaning.load(reading)
        for r in self.state.find("request", "kind=? AND status IN ('open','waiting')", (kind["id"],)):
            facts = meaning.facts(r["text"])
            told = r["meaning"] or {}
            told["facts"] = U.telling(facts)
            self.state.set("request", r["id"], meaning=told, truth={"facts": told["facts"], "examples known": self.state.count("evidence", "kind=? AND valid=1", (kind["id"],))})
            self.describe_need(r["id"])
        return True

    def describe_need(self, rid):
        """Write down, in the shared state, what this request needs and how success will be judged."""
        r = self.state.get("request", rid)
        kid, brief = r["kind"], self.brief(r["kind"])
        n = len(brief.train) + len(brief.test)
        ability = self.ability(kid)
        form = brief.goals[0][0] if brief.goals else None
        need = dict(r["need"] or {})
        need.update({"result": U.word(form.kind) if form else "not yet known", "format": U.R.outline(form)[:200] if form else None})
        change = ("Nothing: a tested method already exists." if ability and ability["status"] == "qualified" else
                  "A method for this kind of request has to be found and tested." if n >= 2 else "The rule behind this kind of request is unknown. Worked examples would reveal it.")
        success = {"judged by": [f"agreement with {len(brief.test)} worked examples kept out of the search" if brief.test else "agreement with every worked example",
                                 "a second, separately written interpreter reaching the same result", "your report of what was right"]}
        truth = dict(r["truth"] or {})
        truth.update({"facts": (r["meaning"] or {}).get("facts"), "examples known": n})
        self.state.set("request", rid, need=need, change={"missing": change}, success=success, truth=truth)

    # -------------------------------------------------- delivering

    def ability(self, kid):
        rows = self.state.find("capability", "kind=? AND status IN ('qualified','provisional')", (kid,), "seq DESC")
        return min(rows, key=lambda c: (c["status"] != "qualified", -c["seq"])) if rows else None

    def ready(self):
        """Open requests for which some method can already read the facts."""
        out = []
        for r in self.state.find("request", "status='open' AND kind IS NOT NULL", limit=24):
            c = self.ability(r["kind"])
            if c:
                facts = U.Meaning.load(c["reading"]).facts(r["text"])
                if facts is not None and not self.refused(r, c):
                    out.append((r, c, facts))
        return out

    def refused(self, request, capability):
        tried = (request["basis"] or {}).get("refused", [])
        return capability["id"] in tried

    def delivering(self):
        for r, c, facts in self.ready():
            if self.busy("deliver", r["id"]):
                continue
            env = {n: v for n, _, v, _ in facts}
            task = {"do": "apply", "program": unpack(c["program"]), "cases": [env], "library": self.library()[0], "seconds": 20}
            yield Work("deliver", r["id"], lambda out, r=r, c=c, env=env: self.deliver(r, c, env, out), task, 0.3, 3.0, 0.95, short=True)

    def deliver(self, request, capability, env, out):
        ok, value, agreed = out[0]
        form = U.thaw(capability["form"])
        shown = U.wording(form, value) if ok else None
        if shown is None:
            basis = dict(request["basis"] or {})
            basis["refused"] = basis.get("refused", []) + [capability["id"]]
            self.state.set("request", request["id"], basis=basis)
            self.flag(request["kind"], "failed on a new case")
            self.state.set("capability", capability["id"], wrong=capability["wrong"] + 0.5, note=f"no result for one request: {str(value)[:200]}")
            if capability["how"] and capability["how"][0] != "own_examples":
                self.demote(capability, "gave no result for a new request")
            return False
        meaning = U.Meaning.load(capability["reading"])
        names = {n: tag or n for n, _, _, tag in meaning.facts(request["text"])}
        library = self.library()[0]
        basis = {"method": describe(unpack(capability["program"]), names, library)[:1200], "found by": capability["how"], "examples passed": capability["passed"],
                 "examples withheld": capability["tested"], "second interpreter agrees": agreed, "right so far": capability["right"], "wrong so far": capability["wrong"]}
        note = None
        if capability["open"]:
            note = "More than one answer can follow the rules. This is one of them."
        if capability["status"] != "qualified":
            note = "Provisional: this method has not yet passed enough independent checks."
        self.state.set("request", request["id"], answer=shown, status="delivered", capability=capability["id"], basis=basis, note=note,
                       confidence=round(self.confidence(capability) * (1.0 if agreed else 0.7), 3),
                       change={"missing": "Nothing. The answer is ready to be judged."})
        return True

    @staticmethod
    def confidence(c):
        """Chance of being right, from every test and every reported outcome so far."""
        margin = max(0.0, c["evidence"] - c["bits"])
        prior = 4 * (0.55 + 0.4 * (1 - exp(-margin / 60)))
        return (c["passed"] + c["right"] + prior) / (c["tested"] + c["right"] + c["wrong"] + 4)

    # -------------------------------------------------- investigating

    def brief(self, kid):
        kind = self.state.get("kind", kid)
        stamp = Brief.stamp(self.state, kind)
        held = self.briefs.get(kid)
        if held is None or held[0] != stamp:
            held = self.briefs[kid] = (stamp, Brief(self.state, kind))
        return held[1]

    def unsolved(self):
        """Kinds that have examples but no method for what is waiting, newest need first."""
        out = []
        for row in self.state.find("request", "status IN ('open','waiting') AND kind IS NOT NULL", order="seq DESC", limit=60):
            if row["kind"] not in out:
                c = self.ability(row["kind"])
                if c is None or U.Meaning.load(c["reading"]).facts(row["text"]) is None or self.refused(row, c):
                    out.append(row["kind"])
        for k in self.state.find("kind", "gap LIKE '%improve%'", limit=20):
            if k["id"] not in out:
                out.append(k["id"])
        return out

    def busy(self, action, subject):
        return any(w.action == action and w.subject == subject for w in self.running.values())

    def pressing(self, kid):
        return self.state.count("request", "kind=? AND status='open' AND deadline>?", (kid, time())) > 0

    def investigating(self):
        """Reasoning: guided search, and exploration that owes nothing to what was learned."""
        library, forms = self.library()
        policy = self.state.policy()
        for kid in self.unsolved()[:12]:
            kind = self.state.get("kind", kid)
            if "unread" in (kind["gap"] or []) or self.state.count("capability", "kind=? AND status='candidate'", (kid,)):
                continue
            brief = self.brief(kid)
            if not brief.goals or len(brief.train) < 2:
                continue
            spent, pressing = kind["spent"] or 0.0, self.pressing(kid)
            worth = 1.0 if pressing else 0.12
            if not pressing and spent > 400 and not self.renewed(kid, policy):
                continue
            stage = str(next((s for s in STAGES if spent <= s), STAGES[-1]))
            for action, explore in (("attempt", False), ("explore", True)):
                if self.busy(action, kid):
                    continue
                passes = self.state.count("event", "action=? AND subject=?", (action, kid))
                seconds = SLICES[min(passes, len(SLICES) - 1)]
                words = [w for w in (kind["words"] or []) if len(w) > 2][:60]
                key = f"{kid}|{action}|{policy['version'] if policy else 0}|{len(library)}|{len(brief.train)}"
                task = {"do": "investigate", "key": key, "goals": [g for _, g in brief.goals], "seconds": seconds, "explore": explore, "words": words,
                        "library": library, "signatures": forms, "policy": policy["body"] if policy else None, "version": self.edition(policy)}
                yield Work(action, kid, lambda out, kid=kid, b=brief, a=action, s=seconds: self.investigated(kid, b, a, s, out), task, seconds, worth, key=key, stage=stage)

    def edition(self, policy):
        return f"{self.name}:{policy['version'] if policy else 0}"

    def renewed(self, kid, policy):
        """Has judgement or the library changed since this goal was last tried?"""
        last = self.state.memo(f"tried:{kid}")
        mark = [policy["version"] if policy else 0, len(self.library()[0])]
        if last != mark:
            self.state.memo(f"tried:{kid}", mark)
            self.state.set("kind", kid, spent=0.0)
            return True
        return False

    def investigated(self, kid, brief, action, seconds, out):
        kind = self.state.get("kind", kid)
        self.state.set("kind", kid, spent=(kind["spent"] or 0.0) + seconds)
        self.state.memo(f"findings:{kid}", {"partial": out["partial"], "effort": out["effort"], "goals": out["goals"], "done": out["done"], "action": action,
                                           "guesses": [[pack(e), b, r] for _, e, b, _, r, _ in out["guesses"][:2]]})
        if out["faults"]:
            self.state.event("tactic fault", kid, observed={"faults": out["faults"]})
        if self.briefs.get(kid, (None, None))[1] is not brief:
            return False                    # the evidence changed while this was running
        self.take_lessons(out["lessons"], "solved work", 4.0, kind)
        for i, expr, size, how, rate, open_ in out["found"]:
            form, goal = brief.goals[i]
            U.fitted(form, goal, expr, [a for _, a in brief.train], self.library()[0])
            self.state.add("capability", kind=kid, status="candidate", program=expr, form=U.freeze(form), reading=brief.meaning.state(), how=list(how),
                           bits=size, evidence=goal.evidence(), passed=0, tested=0, open=open_, note=f"rate {rate:.2f}" if rate < 1 else None)
        return bool(out["found"])

    def take_lessons(self, lessons, source, weight, kind=None):
        for looks, used, tactic, w in lessons:
            if kind is not None:
                looks = list(looks) + [f"says:{x}" for x in (kind["words"] or [])[:40]]
            self.state.add("lesson", looks=looks, used=used, tactic=tactic, weight=w * weight, source=source)
        self.fresh["lessons"] += len(lessons)

    # -------------------------------------------------- testing

    def testing(self):
        """Verification: examples no search has seen, and a second interpreter."""
        for c in self.state.find("capability", "status='candidate'", limit=6):
            if self.busy("qualify", c["id"]):
                continue
            meaning, brief = U.Meaning.load(c["reading"]), self.brief(c["kind"])
            rows = [(meaning.facts(q), a, True) for q, a in brief.test] + [(meaning.facts(q), a, False) for q, a in brief.train[:12]]
            rows = [(f, a, t) for f, a, t in rows if f is not None]
            waiting = [f for f in (meaning.facts(q) for q in brief.waiting[:6]) if f is not None]
            cases = [{n: v for n, _, v, _ in f} for f in [r[0] for r in rows] + waiting]
            task = {"do": "apply", "program": unpack(c["program"]), "cases": cases, "library": self.library()[0], "seconds": 40}
            yield Work("qualify", c["id"], lambda out, c=c, rows=rows: self.judged(c, rows, out), task, 0.5, 2.0, 0.8, short=True)

    def judged(self, c, rows, out):
        """Turn test results into a standing for the capability."""
        form = U.thaw(c["form"])
        program = unpack(c["program"])
        learned_anew = program[0] == "like_these"
        passed = tested = agree = 0
        for (facts, answer, withheld), (ok, value, same) in zip(rows, out):
            fine = ok and (U.matches(form, answer, value) or self.lawful(program, facts, answer, form))
            agree += same
            if withheld:
                tested, passed = tested + 1, passed + fine
        whole = agree == len(rows) or learned_anew
        exact = not learned_anew
        if exact and (passed < tested or not whole):
            standing = "rejected"
        elif exact:
            standing = "qualified" if tested >= 1 and c["bits"] <= c["evidence"] else "provisional"
        else:
            standing = "provisional" if passed >= 0.4 * max(1, tested) else "rejected"
        gate = recovery("none before" if not self.ability(c["kind"]) else self.ability(c["kind"])["id"], tested or not exact or len(rows) >= 2)
        if standing in ("qualified", "provisional") and not gate["open"]:
            standing = "provisional"
        with self.state.together():
            self.state.set("capability", c["id"], status=standing, passed=passed, tested=tested,
                           note=(c["note"] or "") + ("" if whole else " second interpreter disagreed;") or None)
            if standing != "rejected":
                rivals = self.state.find("capability", "kind=? AND status IN ('candidate','provisional','qualified') AND id!=?", (c["kind"], c["id"]))
                for r in rivals:
                    if r["status"] != "candidate":
                        self.state.set("capability", r["id"], status="replaced")
                self.flag(c["kind"], "improve", standing == "provisional" and exact)
                self.fresh["programs"] += 1
                self.record(c["id"])
            else:
                # Withheld cases that exposed a wrong rule become material for the next search.
                exposed = [q for (q, _), (f, a, w), (ok, value, _) in zip(self.brief(c["kind"]).test, rows, out)
                           if w and not (ok and U.matches(form, a, value))]
                for q in exposed[:3]:
                    self.state.db.execute("UPDATE evidence SET withheld=0 WHERE kind=? AND question=?", (c["kind"], q))
        for r in self.state.find("request", "kind=? AND status='waiting'", (c["kind"],)):
            if standing != "rejected":
                self.state.set("request", r["id"], status="open")
        self.state.event("verdict", c["id"], {"bits": round(c["bits"], 1), "evidence": round(c["evidence"], 1)},
                         {"standing": standing, "passed": passed, "tested": tested, "second": whole})
        return standing != "rejected"

    @staticmethod
    def lawful(program, facts, answer, form):
        if program[0] != "complete":
            return False
        from .constrain import obeys
        ok, given = attempt(program[2], {n: v for n, _, v, _ in facts})
        try:
            return ok and obeys(program[1], given, form.parse(answer))
        except ValueError:
            return False

    def record(self, cid):
        """Enter an accepted capability in the project's evidence journal, so it can be withdrawn with everything built on it."""
        from ..continuum.journal import Journal
        c = self.state.get("capability", cid)
        try:
            j = Journal(self.state.project)
            j.begin("capability", capability=cid)
            body = {"summary": f"Method for: {self.state.get('kind', c['kind'])['title']}", "standing": c["status"], "program": c["program"], "tested": c["tested"], "passed": c["passed"]}
            with j.commit(body):
                pass
            self.state.set("capability", cid, record=j.run)
        except Exception as error:      # the journal may be busy with another request; the capability itself is safe in this state
            self.state.event("journal fault", cid, observed={"error": str(error)[:300]})

    # -------------------------------------------------- asking

    def asking(self):
        """Evidence: say exactly what is missing, once further search is unlikely to pay."""
        for r in self.state.find("request", "status='open' AND kind IS NOT NULL", limit=12):
            kind = self.state.get("kind", r["kind"])
            if "unread" in (kind["gap"] or []) and len(self.texts(r["kind"])) >= 2 or self.state.count("capability", "kind=? AND status='candidate'", (r["kind"],)):
                continue
            c = self.ability(r["kind"])
            if c and U.Meaning.load(c["reading"]).facts(r["text"]) is not None and not self.refused(r, c):
                continue
            if self.busy("use skill", r["id"]) or any(True for _ in self.skills_for(r)):
                continue
            brief = self.brief(r["kind"])
            known = len(brief.train) + len(brief.test)
            if known >= 4 and (kind["spent"] or 0) < self.patience():
                continue
            gap = self.diagnose(r, kind, brief)
            yield Work("ask", r["id"], lambda _, r=r, gap=gap: self.pose(r, gap), worth=1.0, chance=0.9)

    def patience(self):
        """Effort after which asking has so far been more useful than searching on. Learned, within bounds."""
        for s in STAGES:
            tried = [self.hazard.get(f"{a}|{s}", (0, 0))[:2] for a in ("attempt", "explore")]
            won, n = sum(t[0] for t in tried), sum(t[1] for t in tried)
            if n >= 8 and won / n < 0.06:
                return max(6.0, float(s))
        return 30.0

    def diagnose(self, request, kind, brief):
        """Name what is missing: knowledge, representation, reasoning or capability."""
        n = len(brief.train) + len(brief.test)
        if n < 4:
            return {"type": "knowledge", "detail": f"I have {n} worked example{'s' * (n != 1)} of this kind of request. That is too few to tell its rule from a coincidence.",
                    "wanted": {"examples": 6 - n if n else 6}}
        found = self.state.memo(f"findings:{kind['id']}") or {}
        if not brief.goals:
            return {"type": "representation", "detail": "I cannot bring these requests into one structure, so I cannot compare them with each other.", "wanted": {"examples": n}}
        seen = {}
        for _, goal in brief.goals[:1]:
            for r in range(goal.known):
                key = tuple(goal.columns[c][r] for c in goal.names)
                if key in seen and seen[key] != goal.out[r]:
                    return {"type": "representation", "detail": "Two requests that read the same to me have different answers. Something that matters is not in what I am reading.",
                            "wanted": {"examples": 4}}
                seen[key] = goal.out[r]
        lacking = self.unknown_entries(brief)
        if lacking:
            return {"type": "knowledge", "detail": f"I found the rule, but it depends on facts I have not seen: {', '.join(map(str, lacking[:12]))}.", "wanted": {"examples": 2 * n, "about": lacking[:12]}}
        if found.get("guesses") and found["guesses"][0][2] >= 1:
            return {"type": "knowledge", "detail": "I have a rule that fits every example, but it is longer than the evidence supports. More examples would confirm or break it.",
                    "wanted": {"examples": n}}
        if (found.get("partial") or 0) >= 0.3:
            return {"type": "reasoning", "detail": f"One rule explains {found['partial']:.0%} of the examples. The others follow a rule I have not found.", "wanted": {"examples": n}}
        return {"type": "capability", "detail": f"No combination of the operations I have reproduces the examples yet ({found.get('goals', 0)} goals explored, {kind['spent'] or 0:.0f} s).",
                "wanted": {"examples": n}}

    def unknown_entries(self, brief):
        """Things whose values the examples leave open, when amounts add up but do not settle."""
        from .latent import unsettled
        from .tactics import is_list
        for _, goal in brief.goals[:1]:
            if goal.kind not in ("int", "dec"):
                return []
            for name in goal.names:
                kind = goal.kinds[name]
                if is_list(kind) and (kind[1] == "str" or isinstance(kind[1], tuple) and kind[1][0] == "tup" and "str" in kind[1][1:]):
                    found = unsettled(goal, ("var", name), kind[1])
                    if found:
                        return found
        return []

    def pose(self, request, gap):
        wanted = gap.get("wanted", {}).get("examples", 6)
        text = gap["detail"] + f" Please show me about {max(2, min(40, wanted))} more worked examples: the request and its right answer."
        self.state.add("question", kind=request["kind"], request=request["id"], gap=[gap["type"]], text=text, body=gap.get("wanted"), status="open")
        self.state.set("request", request["id"], status="waiting", change={"missing": gap["detail"], "type": gap["type"]})
        return True

    # -------------------------------------------------- existing skills

    def skills_for(self, request):
        if (request["basis"] or {}).get("skill tried"):
            return
        kind = request["kind"]
        if self.state.count("evidence", "kind=? AND valid=1", (kind,)):
            return
        yield from mechanisms.offers(request["text"], request["need"] or {}, self.state)

    def using_skills(self):
        """Coordination: put the project's other mechanisms to work when one fits the request."""
        for r in self.state.find("request", "status='open' AND kind IS NOT NULL", limit=8):
            if self.busy("use skill", r["id"]):
                continue
            for name, arguments, score in list(self.skills_for(r))[:1]:
                task = {"do": "native", "skill": name, "arguments": arguments, "seconds": 60, "public": bool((r["need"] or {}).get("public"))}
                yield Work("use skill", r["id"], lambda out, r=r, name=name: self.skill_done(r, name, out), task, 3.0, 2.0, score, stage=name)

    def skill_done(self, request, name, out):
        result = out["result"]
        self.state.set("request", request["id"], answer=result["summary"], status="delivered", confidence=None,
                       basis={"skill": name, "skill tried": True, "data": result["data"], "sources": result["sources"], "limitations": result["limitations"]},
                       note=None, change={"missing": "Nothing. The answer is ready to be judged."})
        mechanisms.remember(self.state, name, request["text"], True)
        return True

    # -------------------------------------------------- recovering

    def contradicted(self, capability, request):
        """An answer was wrong. Withdraw the rule, everything resting on it, and look again."""
        if (capability["how"] or [""])[0] == "own_examples":        # judged by its record, not by one case
            c = self.state.get("capability", capability["id"])
            if c["wrong"] < 4 or c["right"] >= c["wrong"]:
                return
        self.demote(capability, "contradicted by a reported outcome")
        self.state.db.execute("UPDATE request SET status='recheck' WHERE capability=? AND status='delivered' AND id!=?", (capability["id"], request["id"]))

    def demote(self, capability, why):
        self.state.set("capability", capability["id"], status="withdrawn", note=why)
        self.flag(capability["kind"], "improve")
        self.state.set("kind", capability["kind"], spent=0.0)
        self.state.event("withdrawn", capability["id"], observed={"why": why})
        if capability["record"]:
            from ..continuum.journal import Journal
            try:
                j = Journal(self.state.project)
                j.begin("withdrawal", capability=capability["id"])
                with j.db.tx():
                    j.invalidate(capability["record"])
            except Exception as error:
                self.state.event("journal fault", capability["id"], observed={"error": str(error)[:300]})

    def rechecking(self):
        """Recovery: answers that rested on a withdrawn rule are worked out again."""
        for r in self.state.find("request", "status='recheck'", limit=6):
            c = self.ability(r["kind"])
            if c and c["id"] != r["capability"]:
                facts = U.Meaning.load(c["reading"]).facts(r["text"])
                if facts is None or self.busy("recheck", r["id"]):
                    continue
                task = {"do": "apply", "program": unpack(c["program"]), "cases": [{n: v for n, _, v, _ in facts}], "library": self.library()[0], "seconds": 20}
                yield Work("recheck", r["id"], lambda out, r=r, c=c: self.rechecked(r, c, out), task, 0.3, 0.8, 0.9, short=True)

    def rechecked(self, request, capability, out):
        ok, value, agreed = out[0]
        shown = U.wording(U.thaw(capability["form"]), value) if ok else None
        changed = shown is not None and shown != request["answer"]
        self.state.set("request", request["id"], status="delivered", capability=capability["id"], answer=shown if shown is not None else request["answer"],
                       confidence=round(self.confidence(capability), 3), note="This answer replaces an earlier one that rested on a rule later found to be wrong." if changed else None)
        return True

    # -------------------------------------------------- improving

    def library(self):
        count = self.state.count("operation", "status='active'")
        if self.lib is None or self.lib[0] != count:
            self.lib = (count, *self.state.library())
        return self.lib[1], self.lib[2]

    def restless(self):
        """Is self-directed work allowed right now?"""
        return monotonic() - self.active_at < self.idle

    def improving(self):
        """Learning, meta-learning and knowledge: get better at the work itself while no one is waiting."""
        if not self.restless():
            return
        library, forms = self.library()
        policy = self.state.policy()
        base = {"library": library, "signatures": forms, "policy": policy["body"] if policy else None, "version": self.edition(policy)}
        if self.fresh["programs"] >= 2 and not self.busy("compress", "library"):
            programs = [(c["kind"], unpack(c["program"])) for c in self.state.find("capability", "status='qualified'")]
            yield Work("compress", "library", self.compressed, {"do": "compress", "programs": programs, "library": library, "signatures": forms, "seconds": 5}, 1.0, 0.05)
        if self.fresh["lessons"] >= 600 and not any(w.action == "tune" for w in self.running.values()):
            rows = self.state.find("lesson", order="seq DESC", limit=16000)
            lessons = [(r["looks"], r["used"], r["tactic"], r["weight"]) for r in rows]
            yield Work("tune", "fit", self.fitted_policy, {"do": "fit", "lessons": lessons, "seconds": 30}, 6.0, 0.3)
        running = sum(w.action == "practise" for w in self.running.values())
        if running < max(1, (self.crew.size - 1 if self.crew else 1)):
            memory = self.remembered()
            yield Work("practise", f"set {self.rng.randrange(10 ** 9)}", self.practised,
                       {"do": "practise", "seed": self.rng.randrange(10 ** 9), "seconds": 6, "memory": memory, **base}, 6.0, 0.05)

    def remembered(self):
        """Inputs of real requests, replayed as raw material for practice."""
        out = []
        for k in self.state.find("kind", "reading IS NOT NULL", order="seq DESC", limit=40):
            brief = self.brief(k["id"])
            if brief.goals:
                g = brief.goals[0][1]
                keep = [n for n in g.names if g.costs.get(n, 2) < 7][:4]
                if keep and g.size >= 6:
                    out.append(({n: g.kinds[n] for n in keep}, {n: g.columns[n][:24] for n in keep}))
        return self.rng.sample(out, min(12, len(out)))

    def practised(self, out):
        self.take_lessons(out["lessons"], "practice", 1.0)
        return out["solved"] >= 0.5 * max(1, out["tried"])

    def fitted_policy(self, body):
        """A new judgement is adopted only if it beats the present one on the same goals and clock."""
        self.fresh["lessons"] = 0
        policy = self.state.policy()
        library, forms = self.library()
        goals = self.exam()
        version = self.state.count("policy") + 1
        shared = {"do": "trial", "goals": goals, "library": library, "signatures": forms, "seconds": 0.6}
        old = {**shared, "policy": policy["body"] if policy else None, "version": self.edition(policy)}
        new = {**shared, "policy": body, "version": f"{self.name}:{version}"}
        box = {}

        def compare(which, out):
            box[which] = out
            if len(box) < 2:
                return True
            a, b = box["old"], box["new"]
            better = sum(x[0] for x in b) - sum(x[0] for x in a)
            faster = sum(x[1] for x in b) / max(1e-9, sum(x[1] for x in a))
            wins = better > 0 or better == 0 and faster < 0.97
            gate = recovery(policy["version"] if policy else 0, len(goals) >= 10)
            report = {"goals": len(goals), "solved before": sum(x[0] for x in a), "solved after": sum(x[0] for x in b), "time ratio": round(faster, 3)}
            adopted = wins and gate["open"]
            with self.state.together():
                if adopted and policy:
                    self.state.set("policy", policy["version"], status="previous")
                self.state.add("policy", version=version, created=U.title("") and None, body=body, status="active" if adopted else "rejected", report=report)
            self.state.event("judgement", str(version), observed={"adopted": adopted, **report})
            return adopted

        for which, task in (("old", old), ("new", new)):
            w = Work("tune", which, lambda out, which=which: compare(which, out), task, 0.6 * len(goals), 0.3, 0.6)
            w.started = monotonic()
            future = self.crew.submit(task, limit=3 * len(goals) + 30) or self.crew.submit(task, short=True, limit=3 * len(goals) + 30)
            if future is None:
                return False
            self.running[future] = w
            future.add_done_callback(lambda _: self.nudge())
        return True

    def exam(self, size=36):
        """Goals for comparing judgements: solved real ones, and freshly set ones neither side trained on."""
        from . import practice
        out = []
        for c in self.state.find("capability", "status='qualified'", order="seq DESC", limit=12):
            brief = self.brief(c["kind"])
            kind = self.state.get("kind", c["kind"])
            if brief.goals:
                out.append((brief.goals[0][1], (kind["words"] or [])[:60]))
        rng, library = random.Random(self.rng.randrange(10 ** 9)), self.library()
        composer, end = practice.Composer(rng, library=library[0], signatures=library[1]), monotonic() + 3
        memory = self.remembered()
        while len(out) < size and monotonic() < end:
            made = practice.problem(rng, composer, memory)
            if made and practice.count_nodes(practice.shortest(*made)) >= 5:
                out.append((made[0], []))
        return out

    def compressed(self, parts):
        """Name a shared piece of several proven programs so later programs can use it as one step."""
        self.fresh["programs"] = 0
        library, _ = self.library()
        samples = self.samples()
        kept = 0
        for name, names, body, gain, uses in parts:
            form = None
            for envs in samples(names, body):
                form = signature(names, body, envs, library)
                if form:
                    break
            if form is None:
                continue
            while self.state.get("operation", name):
                name = f"part{int(re.sub(r'[^0-9]', '', name) or 0) + 1}"
            self.state.add("operation", name=name, created=str(time()), form=[pack(form[0]), pack(form[1])], body=[list(names), pack(body)],
                           phrase=describe(body)[:300], uses=uses, status="active")
            self.state.event("part named", name, observed={"what": describe(body)[:300], "bits saved": round(gain, 1), "uses": uses})
            kept += 1
        self.lib = None
        return kept > 0

    def samples(self):
        """Argument values for a candidate part, drawn from kinds that occur in real goals."""
        from .practice import invent_column
        rng = random.Random(1)
        kinds = ("int", "str", ("list", "int"), ("list", "str"), ("list", ("list", "int")), "dec", "bool", ("list", ("tup", "int", "int")), ("list", ("list", "str")))

        def options(names, body):
            for _ in range(160):
                chosen = [rng.choice(kinds) for _ in names]
                columns = [invent_column(k, 6, rng) for k in chosen]
                envs = [dict(zip(names, row)) for row in zip(*columns)]
                if sum(attempt(body, e, None, 20000)[0] for e in envs) >= 3:
                    yield envs
        return options

    # ================================================== looking inside

    def overview(self):
        s = self.state
        return {"requests": {k: s.count("request", "status=?", (k,)) for k in ("open", "waiting", "delivered", "confirmed", "refuted", "recheck")},
                "kinds": s.count("kind"), "examples": s.count("evidence", "valid=1"),
                "capabilities": {k: s.count("capability", "status=?", (k,)) for k in ("qualified", "provisional", "withdrawn", "rejected", "replaced")},
                "shared parts": [{"name": o["name"], "what": o["phrase"], "uses": o["uses"]} for o in s.find("operation", "status='active'", order="created")],
                "judgement": {"version": (s.policy() or {}).get("version", 0), "report": (s.policy() or {}).get("report")},
                "forecast error": round(self.brier(), 3), "field": {f: round(c.get("margin", 0), 2) for f, c in self.field.cells.items()},
                "gates": getattr(self, "last_gates", None), "working on": [f"{w.action} {w.subject}" for w in self.running.values()]}
