"""The continuously running controller.

There is no script. On every cycle the functions of the system look at one snapshot of the shared
state and propose work: read a request, investigate a goal, test candidates, deliver an answer, ask
for what is missing, practise, retrain judgement, share a part, recheck something that failed. Each
proposal is weighed by its learned chance of success, its cost and its effect on the field, must
pass the gates, and is then compared with what actually happened. The comparison is remembered.
"""
import ctypes
import json
import random
import re
import traceback
from collections import Counter, OrderedDict
from contextlib import suppress
from datetime import datetime, timezone
from heapq import heapify, heappop, heappush
from math import exp, inf, log2
from threading import Condition, Event, RLock, Thread
from time import monotonic, time
from uuid import uuid4

from ..kit.engine import digest
from . import instances, mechanisms, trust, understand as U
from .constrain import lawful
from .cover import ENOUGH, LATE, forked
from .field import Field, recovery, service, stability
from .language import bits, describe, free, steps_in
from .margins import bounds, numbers
from .model import Cut, Silent
from .precedent import FAINT
from .state import CODE, NOTHING, State
from .experience import STORY
from .thinking import APART, ASKED_BEFORE, NEW, Thinking
from .values import pack, unpack
from .workers import Crew

SLICES = (1.5, 3.0, 6.0, 10.0)      # seconds given to successive passes over one goal, as long as the evidence stays the same
PARTING = 2.5                       # seconds before someone stops waiting, in which they hear what is missing if there is no answer
STAGES = (4, 10, 25, 60, 150)       # worker-seconds already spent, for the learned chance of success
LIKE = 0.6                          # likeness of wording needed to treat a request as a known kind
FIXED = 8                           # letters of fixed wording that a layout needs to be told from others by it
GROUP = 4                           # examples needed on each side before one kind of request is divided into two
SURE = 0.6                          # below this, evidence is worth more than an early answer
FALLIBLE = 0.75                     # the same, for a method already known to be wrong sometimes
TESTED = 0.8                        # an answer is called tested only when its method passed every test and EIC is at least this sure of it
SLOW = 0.5                          # seconds the controller may take over one step of its own. Whatever takes longer belongs with a worker
GRACE = 4.0                         # seconds a waiting person gives the search for something better than a fallible method
PRACTICE = 8000                     # lessons from practice worth having. Judgement gains nothing measurable from more, so EIC then rests until it has new parts
AWAITED = 0.3                       # seconds that work someone waits for may stand in line before a search pauses for it
AHEAD = 30.0                        # seconds of work by which such answers may run ahead of what others are looking for
TURNOVER = 30.0                     # seconds after which what finished work took from the machine is handed back to it
SERVING = ("qualified", "provisional", "fallible")      # standings in which a method may answer, best first
SETTLED = (                         # an earlier request p that asked for one right answer, stood by itself, and whose right answer is known
    """(p.status='confirmed' OR p.status='refuted' AND p.outcome LIKE '%"answer":"%') AND (p.need IS NULL OR p.need NOT LIKE '%"files"%' AND (p.need LIKE '%"data":null%' OR p.need NOT LIKE '%"data"%'))"""
    f""" AND (p.meaning IS NULL OR p.meaning NOT LIKE '%"asks"%' OR p.meaning LIKE '%"one":true%' AND (length(p.text)>{STORY} OR p.meaning NOT LIKE '%"follows":true%'))""")


def turn_over():
    """Hand back to the machine what finished work took from it and no longer uses. True if anything went back.

    A ward that never turns a room over after a patient runs out of beds with few patients in it. What EIC reads in its books and searches for a request
    is given up when the work is done, and the library underneath keeps what was given up for the thread that had taken it, until it is asked.
    Nobody asked. After an hour and thirty requests EIC's own process held 2.1 GB where it starts with 0.1, and beside its language model that was more than
    the machine had. Asked every half minute, it held 248 MB after four requests where it had held 422.
    """
    try:
        return bool(ctypes.CDLL(None).malloc_trim(0))
    except (OSError, AttributeError):       # a machine whose library has no such call keeps nothing back in this way
        return False


def sort(action, stage):
    """The sort of step under which it is counted how such steps went: what is done, and for which kind of work. Which step of a plan it was says nothing about that."""
    return f"{action}|{re.sub('#(?:[0-9]+|again)$', '', stage)}"


class Work:
    """One proposed action."""
    __slots__ = ("action", "subject", "made", "finish", "seconds", "worth", "chance", "short", "key", "before", "started", "value", "stage", "brief", "over", "told", "again", "voice", "stop", "gone", "now")

    def __init__(self, action, subject, finish, task=None, seconds=0.05, worth=1.0, chance=None, short=False, key=None, stage="", brief=None, voice=None):
        self.voice, self.stop = voice, Event()                      # what is said to the language model, beside the workers, and how it is cut short
        self.action, self.subject, self.finish, self.made = action, subject, finish, task      # task: the order for a worker, or what makes it once there is a worker
        self.seconds, self.worth, self.chance, self.short, self.key, self.stage = seconds, worth, chance, short, key, stage
        self.before, self.started, self.value = None, 0.0, 0.0
        self.brief, self.over, self.told = brief, False, False      # the evidence it rests on; whether it should end now; whether its worker knows
        self.again = 0.0                                            # seconds to be done once more, because its worker is another one than before
        self.gone = None                                            # how a step of thought is noted if it is called off
        self.now = ""                                               # what a long step is at just now, in words for the person who waits

    @property
    def task(self):
        if callable(self.made):
            self.made = self.made()
        return self.made


class Brief:
    """What is known about one kind of request. Its goals are filled in by a worker."""

    def __init__(self, state, kind, search=None):
        self.kind, self.stamp = kind["id"], self.mark(state, kind["id"])
        rows = state.examples(kind["id"])
        self.entered, self.latest = {r["question"]: r["seq"] for r in rows}, self.stamp[0]
        self.train = [(r["question"], r["answer"]) for r in rows if not r["withheld"]]
        self.test = [(r["question"], r["answer"]) for r in rows if r["withheld"]]
        self.denied = [(r["question"], r["answer"]) for r in state.denied(kind["id"])]
        self.reading, self.goals, self.method, self.passes, self.spent = kind["reading"], None, None, Counter(), 0.0
        self.drafts = {}                        # rules that came close, by method, in the quantities of this reading
        self.must = {}                          # requests that need an answer which the method in service cannot give
        self.search = search or self            # the knowledge that the search goes by: this, or an earlier state of it that still serves

    def serves(self, later):
        """May a search go on with what it knows, although more is known by now?

        Whatever it finds is tested on everything. Were it to begin again with each new example, it would get nowhere
        for as long as examples keep coming. It begins again once a third of the examples are new to it, when
        something it rests on no longer holds, or when it is about none of the requests that need an answer.
        """
        alike = lambda brief: ({**(brief.reading or {}), "from": 0}, [U.freeze(form) for form, _ in brief.goals or ()])
        return (bool(self.goals) and alike(self) == alike(later) and set(self.train) <= {*later.train, *later.test} and 3 * len(self.train) >= 2 * len(later.train)
                and (not later.must or bool(self.must.keys() & later.must.keys())))

    @staticmethod
    def mark(state, kid):
        """The newest piece of evidence, how many examples there are, and how many of them are held back. Any change to what is known changes this."""
        with state.lock:
            return tuple(state.db.execute("SELECT coalesce(max(seq),0), coalesce(sum(valid),0), coalesce(sum(valid AND withheld),0) FROM evidence WHERE kind=?", (kid,)).fetchone())

    @property
    def known(self):
        return len(self.train) + len(self.test)


class Mind:
    def __init__(self, project="EIC", workers=None, idle=0.0, seed=0, crew=None):
        """idle: how many seconds of self-directed work to do after the last request is served."""
        self.state, self.crew, self.size, self.shared = State(project), crew, workers, crew is not None
        self.name, self.owner = digest(project)[:12], uuid4().hex
        self.state.endow()
        self.field = Field(self.state.memo("field"))
        self.hazard = self.state.memo("hazard") or {}
        held = self.state.memo("trust") or []
        self.weights = held if len(held) == len(trust.START) else [*held[:5], *trust.START[len(held[:5]):]]
        self.running, self.lock = {}, RLock()
        self.wake, self.heard = Condition(), 0      # heard: how often there was news. Never touch the state while holding wake: whoever brings news may hold the state
        self.briefs, self.scopes, self.told, self.rng, self.idle, self.met = {}, {}, OrderedDict(), random.Random(seed), idle, {}
        self.stopping, self.thread, self.active_at, self.cycles = Event(), None, monotonic(), 0
        self.turned = -inf                          # when the room was last turned over
        self.fresh = {"lessons": 0, "solved": 0, "programs": 0, "failed": 0.0}
        self.practice = min(PRACTICE, self.state.count("lesson", "kind IS NULL"))      # lessons from practice with the shared parts there are now
        self.lib, self.measured, self.last_gates, self.closed, self.proofs = None, (0.0, {}), None, False, None
        self.at, self.faults = None, {}             # what is in hand, and what has failed: {thing: (times, set aside until)}
        self.slowest, self.gains = {}, {}           # the longest each kind of step has held everyone up; what each kind does for the whole, worked out once a pass
        self.thinking = Thinking(self)
        self.stuck = None                           # since when work that someone waits for has found every worker busy

    # ================================================== the person's side

    def ask(self, text, examples=(), wait=20.0, data=None, public=False, within=None, files=(), place=None):
        """Enter a request. Returns its view when answered, when a question arises, or when the wait ends.

        within: how long the person is prepared to wait in all, when that is longer than this call. files: [(name, contents)] that it is about.
        place: the machine that was set up for the task, if it is to be carried out in one.
        """
        rid = uuid4().hex
        self.thinking.lay_out(rid, files)
        self.state.add("request", id=rid, text=text, status="open", deadline=time() + max(within or wait, 5),
                       need={"examples": [[q, a] for q, a in examples], "data": data, "public": public, "within": within, **({"files": sorted(name for name, _ in files)} if files else {}), **({"place": place} if place else {})})
        self.awaken()
        return self.follow(rid, wait)

    def teach(self, rid, examples, wait=20.0, within=None):
        """Worked examples in reply to a question."""
        with self.state.together():
            request = self._request(rid)
            if request["kind"]:
                # Examples that answer a precise question teach that fact. Holding them back for testing would leave it unlearned.
                told = any((q["body"] or {}).get("about") for q in self.state.find("question", "request=? AND status='open'", (rid,)))
                added = self.learn_examples(request["kind"], examples, "worked example", withheld=False if told else None)
            else:
                held, added = (request["need"] or {}).get("examples") or [], len(examples)
                self.state.amend("request", rid, "need", examples=held + [[q, a] for q, a in examples])
            self.state.event("examples received", rid, observed={"added": added})
            self.reopen(rid, wait, within)
        return self.follow(rid, wait)

    def settle_for(self, rid, wait=20.0, within=None):
        """The person wants the best answer available now, however uncertain."""
        self._request(rid)
        with self.state.together():
            self.state.amend("request", rid, "need", settle=time())
            self.reopen(rid, wait, within)
        return self.follow(rid, wait)

    def supply(self, rid, data, public=False, wait=20.0, within=None):
        """Structured data for a skill that needs it: in reply to a question, or to have an answered request done again with other data."""
        self._request(rid)
        with self.state.together():
            self.state.amend("request", rid, "need", data=data, public=public)
            self.state.amend("request", rid, "basis", drop=("skills tried", "skill faults"))
            self.reopen(rid, wait, within, answered=True)
        return self.follow(rid, wait)

    def stop(self, rid):
        """The person has changed their mind. Nothing more is done for this request, what it taught is kept, and what others wait for goes on."""
        with self.state.together():
            request = self._request(rid)
            status = request["status"]
            if status in ("open", "waiting"):
                self.state.set("request", rid, status="stopped", deadline=0, change={"missing": "Nothing more is being done, as you asked."})
                for w in list(self.running.values()):
                    w.over |= w.subject == rid or w.brief is not None and w.subject == request["kind"] and not self.left(w.subject)
                self.state.db.execute("UPDATE question SET status='withdrawn' WHERE request=? AND status='open'", (rid,))
                self.state.event("stopped", rid)
                if within := self.inside(request):
                    self.stop(within["id"])
            elif status != "stopped":
                raise ValueError("There is nothing to stop. This request has been answered.")
        self.awaken()
        return self.view(rid)

    def reopen(self, rid, wait, within=None, answered=False):
        """Go on with a request. within: when an answer is due. answered: even if it has an answer, since what it asks for has changed."""
        self.faults.pop(rid, None)
        self.state.amend("request", rid, "need", within=within)
        wait = within or wait
        with self.state.together():
            status = self._request(rid)["status"]
            if status in ("open", "waiting", "stopped"):
                self.state.set("request", rid, status="open", deadline=time() + max(wait, 5))
            elif answered:
                self.state.set("request", rid, status="open", deadline=time() + max(wait, 5), answer=None, confidence=None, capability=None, outcome=None, note=None)
            self.state.db.execute("UPDATE question SET status='answered' WHERE request=? AND status='open'", (rid,))
        self.awaken()

    def report(self, rid, correct, answer=None, remark=None):
        """What really happened. Reality outranks everything the system believed. remark: what the person says about it in their own words."""
        outcome = {"correct": bool(correct), "answer": None if correct else answer, **({"remark": remark} if remark else {})}
        with self.state.together():
            request = self._request(rid)
            if request["status"] == "open" and (request["basis"] or {}).get("before"):
                self.thinking.experience.restore(request)
                request = self._request(rid)
            if request["answer"] is None and request["status"] in ("open", "stopped") and (request["basis"] or {}).get("called wrong") and (correct or answer is not None):
                self.thinking.unrefuted(request)            # they speak again about the answer that they had called wrong, so it lies before them as it stood
                request = self._request(rid)
            late = request["answer"] is None                # nobody answered in time, and now the person says what would have been right
            if late and (correct or answer is None or request["status"] not in ("open", "waiting", "stopped")):
                raise ValueError("Report an outcome for a delivered answer, or tell the right answer.")
            if request["status"] in ("confirmed", "refuted") and request["outcome"] == outcome:
                return self.view(rid)                       # already told: one outcome counts once
            given, basis, kid, cid = request["answer"], request["basis"] or {}, request["kind"], request["capability"]
            if (told := request["outcome"]) and request["status"] in ("confirmed", "refuted") and basis.get("standing") in ("thought out", "tested program"):
                self.thinking.experience.judged(request, told["correct"], told.get("answer"), told.get("remark"), back=True)         # the person corrects what they said: one answer gets one verdict, so the first is taken back before the second counts
            self.state.set("request", rid, outcome=outcome, status="confirmed" if correct else "refuted")
            if cid:
                self.count(rid, cid, basis.get("evidence facts"), correct)
            if not kid or (request["need"] or {}).get("data") or (request["meaning"] or {}).get("recognised") == ASKED_BEFORE and len(request["text"]) > STORY:
                pass                                        # the wording alone does not settle the answer, so there is no example in it
            elif not correct and answer is None:
                self.deny(kid, request["text"], given)
            elif not correct:
                self.learn_examples(kid, [(request["text"], answer)], "outcome", withheld=False)
            elif not basis.get("skill"):                    # a skill's own answers would prove nothing about a method
                self.learn_examples(kid, [(request["text"], given)], "outcome")
            if basis.get("skill"):
                mechanisms.remember(self.state, basis["skill"], request["text"], bool(correct))
            if shown := (request["need"] or {}).get("shown"):
                self.taught(shown, (basis.get("result") or given) if correct else answer, basis.get("result") or given)
            if late:
                for w in self.running.values():
                    w.over |= w.subject == rid
            if basis.get("standing") in ("thought out", "tested program") or late:
                self.thinking.experience.judged(request, bool(correct), answer, remark)
            self.state.event("outcome", rid, {"confidence": request["confidence"]}, {"correct": bool(correct)})
            if not correct and cid:
                self.contradicted(self.state.get("capability", cid), request)
            if not correct and answer is None:              # the request is still without its answer
                self.state.set("request", rid, status="open", deadline=time() + 20, answer=None, outcome=None, confidence=None, note=None,
                               basis={k: basis[k] for k in ("skills tried", "skill faults") if k in basis})
                self.thinking.refuted(rid, given, basis.get("result"), remark, was={"answer": given, "sure": request["confidence"], "basis": basis, "note": request["note"], "outcome": outcome})
        self.learn_trust()
        self.awaken()
        return self.view(rid)

    def count(self, rid, cid, facts, correct):
        """One answer of one method gets one verdict. A person who corrects a verdict replaces it."""
        c, correct = self.state.get("capability", cid), int(bool(correct))
        before = [t["right"] for t in self.state.find("trial", "request=? AND method=?", (rid, cid))]
        self.state.set("capability", cid, right=c["right"] + correct - sum(before), wrong=c["wrong"] + 1 - correct - (len(before) - sum(before)))
        self.state.db.execute("DELETE FROM trial WHERE request=? AND method=?", (rid, cid))
        self.state.add("trial", facts=facts, right=correct, request=rid, method=cid)

    def _request(self, rid):
        request = self.state.get("request", rid)
        if not request:
            raise ValueError("Unknown request.")
        return request

    def follow(self, rid, wait, within=None):
        """Wait for something worth telling the person. With a time of its own, a request that waits for an answer is worked on again."""
        self.start()
        end, request = monotonic() + wait, self._request(rid)
        if within and request["status"] in ("waiting", "stopped"):
            if request["kind"]:
                self.state.set("kind", request["kind"], spent=0.0)
                self.faults.pop(request["kind"], None)
            self.reopen(rid, wait, within)
            request = self._request(rid)
        if request["status"] == "open" and (request["deadline"] or 0) < time() + max(wait, within or 0):
            if within:
                self.state.amend("request", rid, "need", within=within)
            self.state.set("request", rid, deadline=time() + max(wait, within or 0))      # someone is waiting for it again
        while True:
            heard = self.heard                      # noted before the state is read, so that news in between is not slept through
            if self._request(rid)["status"] != "open" or monotonic() >= end:
                return self.view(rid)
            with self.wake:
                if self.heard == heard:
                    self.wake.wait(min(0.25, max(0.01, end - monotonic())))

    def view(self, rid):
        r = self._request(rid)
        if r["status"] == "open" and (before := (r["basis"] or {}).get("before")):            # in doubt: what was said stays in sight until it has been worked out again
            r = {**r, "status": "recheck", "answer": before["answer"], "confidence": min(before["sure"] or 0.5, 0.5), "basis": before["basis"], "note": f"In doubt, because {before['why']}. I am working it out again."}
        questions = self.state.find("question", "request=? AND status='open'", (rid,))
        q = questions[-1] if questions else None
        basis = {k: v for k, v in (r["basis"] or {}).items() if k not in ("silent", "evidence facts", "skills tried", "guess", "rules tried")}
        sure, note = r["confidence"], r["note"]
        if r["status"] == "recheck" and r["capability"]:
            behind = self.state.get("capability", r["capability"])
            sure = min(sure or 1.0, round(self.rate(behind), 3))
            note = ("A shorter rule that explains every known case has taken the place of the one behind this answer. It is being worked out again." if behind["status"] == "replaced" else
                    "In doubt. The rule behind this answer was later found to be wrong in another case. The answer will be worked out again as soon as there is a better rule.")
        doing = [self.telling(w) for w in list(self.running.values()) if w.subject == rid]
        return {"id": rid, "status": r["status"], "answer": r["answer"], "steps": self.thinking.story(rid), "doing": doing, "confidence": sure, "basis": basis or None, "outcome": r["outcome"],
                "meaning": r["meaning"], "need": {k: v for k, v in (r["need"] or {}).items() if k not in ("examples", "settle", "turn", "again", "lessons", "measurable")}, "truth": r["truth"],
                "change": r["change"], "success": r["success"], "question": q["text"] if q else None, "gap": q["gap"] if q else None,
                "wanted": q["body"] if q else None, "guess": (r["basis"] or {}).get("guess"), "note": note, "files": self.thinking.handed(r),
                "verified": self.proven(r)}

    def proven(self, r):
        """May this answer be called tested? Only if its method passed every test, stands to this day, and nothing known speaks against the answer."""
        basis, c = r["basis"] or {}, self.state.get("capability", r["capability"]) if r["capability"] else None
        if basis.get("standing") == "tested program":
            tool = self.state.get("tool", basis["tool"])
            return bool(tool and tool["status"] == "qualified" and r["status"] in ("delivered", "confirmed") and (r["confidence"] or 0) >= TESTED)
        return bool(c and r["answer"] is not None and r["status"] in ("delivered", "confirmed") and c["status"] in ("qualified", "replaced")
                    and basis.get("standing") == "qualified" and basis.get("second interpreter agrees") and not basis.get("rival answers")
                    and not basis.get("beyond") and (r["confidence"] or 0) >= TESTED)

    def queue(self, extra="", limit=32):
        """Open requests in the order they deserve attention: people waiting now, soonest deadline first, then the newest."""
        now = time()
        rows = self.state.find("request", f"status='open' {extra}", order=f"(deadline>{now!r}) DESC, CASE WHEN deadline>{now!r} THEN deadline ELSE -seq END", limit=limit)
        return rows

    # ================================================== the loop

    def awaken(self):
        self.active_at = monotonic()
        self._notify()

    def _notify(self):
        with self.wake:
            self.heard += 1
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
            if held and time() - (last := held.get("last") or held["at"]) > (6 if held["owner"] != self.owner else 30):
                self.away(last)
            if not held or held["owner"] != self.owner or time() - held["at"] > 1:
                self.state.memo("controller", {"owner": self.owner, "at": time()})
        return True

    def away(self, since):
        """Nobody could work on anything since then, as the machine was off or asleep. The time that people gave for their requests goes on from where it stopped."""
        self.state.db.execute("UPDATE request SET deadline=deadline+? WHERE status='open' AND deadline>? AND created<?", (time() - since, since, datetime.fromtimestamp(since, timezone.utc).isoformat()))

    def run(self):
        while not self.stopping.is_set():
            self.at, heard = None, self.heard
            try:
                began = self.cycle() if self.leading() else 0
            except Exception as error:      # the loop must outlive any one fault, and the fault must be visible
                began = self.failed(error)
            if monotonic() - self.turned >= TURNOVER:       # between cases and during them, but not at every pass
                self.turned = monotonic()
                turn_over()
            with self.wake:
                news, self.heard = self.heard != heard, self.heard + 1
                self.wake.notify_all()
                if not began and not news:
                    self.wake.wait(0.1 if self.running else 0.4)

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.stopping.set()
        self._notify()
        if self.thread:
            self.thread.join(timeout=5)
        for w in list(self.running.values()):
            w.stop.set()
        self.thinking.close()
        if self.crew and self.shared:
            self.crew.leave(self.owner)
        elif self.crew:
            self.crew.close()
        self.remember()
        held = self.state.memo("controller")
        if held and held["owner"] == self.owner:
            self.state.memo("controller", {"owner": "", "at": 0, "last": time()})
        self.state.close()

    def remember(self):
        self.state.memo("field", self.field.state())
        self.state.memo("hazard", self.hazard)

    def failed(self, error):
        """Something in hand made a part of the system fail."""
        self.fresh["failed"] += 1
        self.set_aside(self.at, f"{type(error).__name__}: {str(error)[:200]}", traceback.format_exc()[-1500:])
        return int(self.at is not None)

    def set_aside(self, thing, what, trace=None):
        """Leave something that fails alone for a while, longer each time. All else goes on, and whoever is waiting hears of it."""
        times = self.faults.get(thing, (0, 0))[0] + 1
        self.faults[thing] = (times, monotonic() + min(600, 2 * 4 ** times))
        try:
            self.state.event("fault", str(thing), observed={"error": trace or what})
            request, method = (self.state.get(table, thing) if thing else None for table in ("request", "capability"))
            if request and request["status"] == "open":
                self.pose(request, self.broken(what))
            elif method or thing and self.state.get("kind", thing):
                self.findings(method["kind"] if method else thing, fault=what)
        except Exception:                   # not even the state can be written, so say it where the operator looks
            traceback.print_exc()

    @staticmethod
    def broken(what):
        return {"type": "fault", "detail": f"Part of me failed while I was working on this, so I have not properly tried yet ({what}). The fault is mine, not in what you wrote. "
                                           "Try again, or show me worked examples."}

    def findings(self, kid, **news):
        """What the search for this kind of request has established so far."""
        held = self.state.memo(f"findings:{kid}") or {}
        return self.state.memo(f"findings:{kid}", {**held, **news}) if news else held

    def able(self, thing):
        return self.faults.get(thing, (0, 0))[1] < monotonic()

    def each(self, things, name=lambda t: t["id"]):
        """One thing at a time, leaving out what has been set aside, and noting which one is in hand."""
        outer = self.at
        for t in things:
            key = name(t)
            if self.able(key):
                self.at = key
                yield t
        self.at = outer

    def cycle(self):
        """One pass: collect results, take a snapshot, propose, weigh, gate, act."""
        self.cycles += 1
        self.gains.clear()
        finished = [f for f in list(self.running) if f.done()]
        for future in finished:
            work, since = self.running.pop(future), monotonic()
            self.at = work.subject
            self.conclude(work, future)
            self.lap(f"conclude {work.action}", since)
        self.at = "snapshot"
        margins, options = self.snapshot() if self.able(self.at) else self.measured[1], []
        for propose in (self.recognising, self.reading, self.auditing, self.delivering, self.testing, self.using_skills, self.thinking.proposals, self.investigating,
                        self.asking, self.rechecking, self.improving):
            self.at, since = propose.__name__, monotonic()
            if self.able(self.at):
                options.extend(propose())
            self.lap(propose.__name__, since)
        self.at = "gates"
        closed = self.gates() if self.able(self.at) else {"practise", "tune", "compress", "explore"}
        queue = [(-self.merit(w), i, w) for i, w in enumerate(options) if w.action not in closed]
        heapify(queue)
        began, stuck, uses, kept = 0, None, {}, 0
        while queue:
            _, i, w = heappop(queue)
            w.before, w.started, self.at = margins, monotonic(), w.subject
            if w.voice:
                apart = w.action in APART                       # it runs in a process of its own and needs no words
                if apart and not any(v.action in APART for v in self.running.values()) or not apart and sum(v.voice is not None and v.action not in APART for v in self.running.values()) < self.thinking.slots() + any(v.voice is not None and self.thinking.overdue(v) for v in self.running.values()):        # the place kept free for a test is kept no longer once that test is long overdue
                    future = self.thinking.submit(w)
                    self.running[future] = w
                    future.add_done_callback(lambda _: self._notify())
                    began += 1
                continue
            if w.made is None:
                self.settle(w, w.finish(None))
                self.lap(w.action, w.started)
                began += 1
                continue
            place, ahead = self.crew.place(self.owner, w.key, w.short), 0.0
            if place is None and self.awaited(w):
                ahead = AHEAD
                place = None if w.short else self.crew.place(self.owner, w.key, ahead=ahead)
                stuck = stuck or (w if place is None else None)
            kept += place is None and w.brief is not None and self.left(w.subject) > 0
            if place:
                before, w.again = w.again, place[1]
                if w.again > before:                        # the worker that remembers this search is taken, so weigh it once more
                    heappush(queue, (-self.merit(w), i, w))
                    continue
            room = self.room(w.subject) if w.brief and (w.again or not place) else inf
            if place is None or room < w.again + 1:
                for worker, again in (() if w.short else self.crew.lacks(w.key).items()):
                    if not again or room >= again + 1:              # it would get further there than it has been
                        uses[worker] = min(uses.get(worker, inf), again - ahead)
                continue
            if w.again:
                w.seconds = w.task["seconds"] = min(w.seconds + w.again, room)
            future = self.crew.submit(w.task, w.key, short=w.short, owner=self.owner, ahead=ahead)
            if future is not None:
                self.running[future] = w
                future.add_done_callback(lambda _: self._notify())
                began += 1
        self.crew.claim(self.owner, uses, self._notify)
        self.at = "hasten"
        if self.able(self.at):
            self.make_way(stuck)
            self.spare(kept)
            self.hasten()
        if self.cycles % 300 == 0:
            self.remember()
        return began + len(finished)

    def merit(self, w):
        """What a step is worth for each second it takes."""
        w.chance = w.chance if w.chance is not None else self.chance(w)
        if w.action not in self.gains:
            self.gains[w.action] = 0.02 * max(0.0, self.field.benefit(w.action))
        w.value = w.chance * w.worth / max(w.seconds + w.again, 0.05) + self.gains[w.action]
        return w.value

    def lap(self, step, since):
        """Everyone waits while the controller does something itself, so it keeps account of what takes long."""
        took = monotonic() - since
        self.slowest[step] = max(took, self.slowest.get(step, 0.0))
        if took > SLOW:
            self.state.event("slow step", step, observed={"seconds": round(took, 2)})

    def awaited(self, w):
        """Is this a step that someone is waiting for, and a small one beside a search?"""
        if w.action not in ("deliver", "audit", "qualify", "read"):
            return False
        thing = self.state.get("request", w.subject) or self.state.get("capability", w.subject)
        return self.left(thing["kind"] if thing else w.subject) > 0

    def make_way(self, stuck):
        """An answer that could be worked out at once must not wait until a worker has finished searching. A search pauses, and goes on later where it was."""
        if not stuck:
            self.stuck = None
        elif self.stuck is None:
            self.stuck = monotonic()
        elif monotonic() - self.stuck > AWAITED:
            paused = self.crew.make_way(self.owner, AHEAD)
            if paused is not None:
                self.stuck, w = None, self.running.get(paused)
                if w:
                    w.over = w.told = True
                self.state.event("pause", w.subject if w else "a search for another project", observed={"for": f"{stuck.action} {stuck.subject}"})

    def spare(self, kept):
        """So many searches that someone waits for found every worker taken. As many that nobody waits for wrap up, and go on later where they were."""
        idle = [w for w in self.running.values() if w.brief is not None and not self.left(w.subject)] if kept else []
        for w in sorted((w for w in idle if not w.over), key=lambda w: w.started)[:max(0, kept - sum(w.over for w in idle))]:
            w.over = True

    def hasten(self):
        """Investigations in progress wrap up when events have overtaken them, or when someone wants to hear what they have so far."""
        for future, w in self.running.items():
            if w.told:
                continue
            if w.brief and not w.over:
                left, brief = self.left(w.subject), self.briefs.get(w.subject)
                w.over = (brief is not None and brief.search is not w.brief or self.settling(w.subject, time() - (monotonic() - w.started))
                          or 0 < left < PARTING + 1 and monotonic() - w.started > 1)
            if w.over and w.voice:
                w.stop.set()
                w.told = True
            elif w.over:
                w.told = self.crew.hasten(future)

    def conclude(self, work, future):
        error = future.exception()
        if isinstance(error, Cut):
            self.settle(work, None)
            return
        if error is not None:
            self.state.event("worker fault", f"{work.action} {work.subject}", observed={"error": str(error)[:900]})
            self.fresh["failed"] += 1
            if work.action in ("attempt", "explore"):
                self.spend(work.subject, work.seconds)
                self.findings(work.subject, fault=str(error).strip().split("\n")[-1][:200])
            elif work.action == "use skill":
                self.skill_failed(work.subject, work.stage, str(error).split(" | ")[0])
            elif isinstance(error, Silent):
                self.thinking.silent(work, error)
            else:
                self.set_aside(work.subject, str(error).split(" | ")[0][:200])
            self.settle(work, False)
            return
        out = future.result()
        if work.again:
            out["seconds"] = max(0.0, out["seconds"] - work.again)      # only what is new counts
        self.settle(work, None if out is None and work.voice is None and work.task["do"] == "apply" else work.finish(out))     # called off before the end, so it says nothing about the method

    def settle(self, work, success):
        """Compare what was forecast with what happened, and learn from the difference. None: it was cut short, so it shows nothing of whether such a step succeeds. How long it ran is kept all the same."""
        seconds, forecast = monotonic() - work.started, {"chance": round(work.chance, 3), "seconds": round(work.seconds, 2)}
        if success is None:
            if work.voice is not None:              # a step of thought that was cut off took that long at least. A search is given its time and does not take it, so there is nothing to learn of it here
                slot = self.hazard.setdefault(sort(work.action, work.stage), [0.0, 0.0, 0.0, 0.0])
                slot[4:] = [(slot[4] if len(slot) > 4 else 0.0) + seconds]
            self.state.event(work.action, str(work.subject), forecast, {"success": None}, round(seconds, 3))
            return
        success = bool(success)
        slot = self.hazard.setdefault(sort(work.action, work.stage), [0.0, 0.0, 0.0, 0.0])
        slot[0], slot[1] = slot[0] + success, slot[1] + 1
        slot[2], slot[3] = slot[2] + (work.chance - success) ** 2, slot[3] + seconds
        primary = max(self.field.effect.get(work.action, {"coordination": 1}).items(), key=lambda t: t[1], default=("coordination", 1))[0]
        self.field.blame(primary, not success)
        self.state.event(work.action, str(work.subject), forecast, {"success": success}, round(seconds, 3))
        if work.before and work.action not in ("deliver", "recognise") and self.able("snapshot"):
            held, self.at = self.at, "snapshot"             # should measuring fail, that is no fault of the thing just worked on
            before = {f: c["demand"] for f, c in self.field.cells.items()}
            self.field.learn(work.action, before, {f: m[2] for f, m in self.measure().items()})
            self.at = held

    def chance(self, work):
        """Learned probability that this action achieves its purpose: a first guess, moved by how such steps of thought went altogether, and moved again by those for the same kind of work."""
        s, n, *_ = self.hazard.get(sort(work.action, work.stage), (0, 0))
        prior = {"attempt": 0.3, "explore": 0.15, "apply skill": 0.3, "look up": 0.35}.get(work.action, 0.8)           # counted on practice questions: 11 of 31 look-ups brought an answer, and 10 of those were right. What happens on this machine soon outweighs it
        if work.voice is not None:
            every = [v for k, v in self.hazard.items() if k.split("|")[0] == work.action]
            prior = (sum(v[0] for v in every) - s + 3 * prior) / (sum(v[1] for v in every) - n + 3)
        fade = exp(-0.5 * STAGES.index(int(work.stage))) if work.stage.isdigit() and int(work.stage) in STAGES else 1.0
        return (s + 3 * prior * fade) / (n + 3)

    def lasting(self, action, stage, guess):
        """How long such a step of thought takes on this machine: all the time that such steps have run, shared among those that came to an end. Until three have, the first guess counts as three more.

        A step that was cut off after four minutes took four minutes at least, and whoever leaves it out reckons with the quick ones only. An emergency department that counts the waits of those
        who were seen, and not of those who left after four hours without being seen, takes itself to be fast. In a practice round 28 of 42 second opinions had been cut off before they ended,
        after 100 seconds on average, and the 14 that ended had taken 36. So a second opinion on a puzzle was still expected back in two minutes. It was ordered before the program that the plan
        had called for, ran for the four minutes that were left, and the program never started."""
        held = self.hazard.get(sort(action, stage)) or self.hazard.get(f"{action}|")
        if not held:
            return guess
        ended, spent = held[1], held[3] + (held[4] if len(held) > 4 else 0.0)
        return max(0.5, spent / ended) if ended >= 3 else (3 * guess + spent) / (3 + ended)

    # ================================================== what is true of the system now

    def snapshot(self):
        at, margins = self.measured
        if monotonic() - at > 0.3:
            margins = self.field.observe(self.measure())
            self.measured = (monotonic(), margins)
        return margins

    def measure(self):
        """The seventeen functions, from counts of real work."""
        s, c, rate = self.state, self.crew, self.success
        status = dict(s.db.execute(f"SELECT status, count(*) FROM request WHERE {s.ASKED} GROUP BY status").fetchall())
        standing = dict(s.db.execute("SELECT status, count(*) FROM capability GROUP BY status").fetchall())
        open_, right, wrong = status.get("open", 0), status.get("confirmed", 0), status.get("refuted", 0)
        unread = s.count("request", "status='open' AND kind IS NULL")
        unsolved = len(self.unsolved())
        candidates, qualified, withdrawn = (standing.get(k, 0) for k in ("candidate", "qualified", "withdrawn"))
        ready, busy, size = len(self.ready()), len(self.running), c.size if c else 1
        free, asked, doubt = len(c.idle(True)) if c else size, s.count("question", "status='open'"), self.brier()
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
            "recovery": (1.0, max(0.3, rate("recheck")), status.get("recheck", 0), 0.2, 0.0),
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

    def gates(self):
        waiting = [(r["id"], 6, max(1, r["deadline"] - time())) for r in self.state.find("request", f"status='open' AND deadline>? AND {self.state.ASKED}", (time(),))]
        s = service(waiting, self.crew.size if self.crew else 1, 40)
        recent = "seq>(SELECT coalesce(max(seq),0) FROM event)-200"
        opened = self.state.count("event", f"action IN ('attempt','explore') AND observed LIKE '%true%' AND {recent}")
        tested = self.state.count("event", f"action='qualify' AND {recent}")
        b = stability(opened, tested + 1, self.state.count("capability", "status='candidate'"), 12)
        closed = set()
        if self.crew:
            self.crew.press(self.owner, bool(waiting))
        if waiting or self.yielding() or any(w.voice for w in self.running.values()):
            closed |= {"practise", "tune", "compress"}          # people first, whichever project they are asking in
            for w in self.running.values():
                w.over |= w.action in ("practise", "tune") or not waiting and w.brief is not None
        if not s["open"] and len(waiting) > 3:
            closed.add("explore")
        if not b["open"]:
            closed |= {"practise", "explore"}
        self.last_gates = {"service": s, "stability": b, "closed": sorted(closed)}
        return closed

    def busy(self, action, subject):
        return any(w.action == action and w.subject == subject for w in self.running.values())

    def base(self):
        """What every worker needs to know: the shared parts and the current judgement."""
        library, forms = self.library()
        policy = self.state.policy()
        return {"library": library, "signatures": forms, "policy": policy["body"] if policy else None, "version": self.edition(policy)}

    def edition(self, policy):
        return f"{self.name}:{policy['version'] if policy else 0}"

    # ================================================== perception and memory

    def recognising(self):
        """What is being asked, and has anything like it been met before?"""
        for r in self.each(self.queue("AND kind IS NULL", 8)):
            yield Work("recognise", r["id"], lambda _, r=r: self.recognise(r), worth=2.0, chance=0.95)

    def recognise(self, request):
        """Find the kind a request belongs to, or start a new one."""
        text, best = request["text"], None
        need = request["need"] or {}
        examples, inner = need.get("examples") or [], need.get("inner")
        kinds, bare = [] if inner else self.state.find("kind", order="seq DESC"), not U.words(text)          # with nothing but figures and signs in it, only the layout can tell. What a rule is asked of never tells which rule is meant
        for k in kinds:
            if k["reading"]:
                meaning = U.Meaning.load(k["reading"])
                facts = meaning.facts(text)
                fixed = sum(map(len, meaning.wording())) if facts is not None else 0
                if (fixed >= FIXED and not U.foreign(text, meaning.wording(), self.texts(k["id"])[0]) or bare and facts is not None and not k["words"]) and (best is None or fixed > best[2]):
                    best = (k, "same layout" if bare else "same wording", fixed, facts)
        bound = None
        if best is None and kinds:
            spread = Counter(w for k in kinds for w in set(k["words"] or []))
            score, k = max(((U.likeness(text, k["words"] or [], spread), k) for k in kinds), key=lambda t: t[0])
            if score >= LIKE:
                best = (k, f"similar wording ({score:.0%})", 0, None)
            elif score >= 0.3 and self.ability(k["id"]) and not examples:
                bound = U.rebind(self.ability(k["id"])["reading"], text)
                if bound:
                    best = (k, f"same facts in other words ({score:.0%} alike)", 0, bound)
        if best is not None:
            kid, how, facts = best[0]["id"], best[1], best[3]
            if facts is None and best[0]["reading"]:
                able = self.ability(kid)
                facts = U.Meaning.load(able["reading"]).facts(text) if able else None
                if facts is None:
                    self.afresh(kid)                # laid out like nothing met before, so the kind is read again with this request in view
        with self.state.together():
            now = self._request(request["id"])
            if now["kind"] or now["status"] != "open" or ((now["need"] or {}).get("examples") or []) != examples:
                return False                        # the person said more meanwhile, so this is looked at again
            if best is None:
                kid, how, facts = self.state.add("kind", title=U.title(text), words=sorted(U.tally([text])), gap=[], spent=0.0), NEW, None
            meaning = {"kind": U.title(text) if best is None else best[0]["title"], "recognised": how, "facts": U.telling(facts)}
            if bound:
                meaning["bound"] = [[n, pack(k), pack(v), tag] for n, k, v, tag in bound]
            self.state.amend("request", request["id"], "need", drop=("examples",))
            self.state.set("request", request["id"], kind=kid, meaning=meaning)
            if examples:
                self.learn_examples(kid, examples, "worked example")
            elif not inner and not need.get("files") and (shown := instances.cases(text)):
                self.set_inside(request, shown)
        self.describe_need(request["id"])
        return True

    # ---- work that EIC sets itself inside a request

    def set_inside(self, request, shown):
        """The request itself shows how it is done and leaves one case open. The rule behind its examples becomes a piece of work of its own, and all that EIC has for finding and testing rules goes to work on it."""
        rid = uuid4().hex
        self.state.add("request", id=rid, text=shown["asked"], status="open", deadline=request["deadline"], need={"examples": [list(pair) for pair in shown["examples"]], "data": None, "public": False, "within": None, "inner": request["id"]})
        self.state.amend("request", request["id"], "need", shown={"request": rid, "examples": [list(pair) for pair in shown["examples"]], "asked": shown["asked"], "said": shown.get("said") or ""})
        self.state.event("examples seen", request["id"], observed={"added": len(shown["examples"])})

    def inside(self, request):
        """The work inside a request that still goes on."""
        shown = (request["need"] or {}).get("shown")
        found = shown and self.state.get("request", shown["request"])
        return found if found and found["status"] in ("open", "waiting") else None

    def set_by_itself(self, kid):
        """Does nobody but EIC itself wait for this kind of request?"""
        rows = self.state.find("request", "kind=? AND status IN ('open','waiting')", (kid,))
        return bool(rows) and all((r["need"] or {}).get("inner") for r in rows)

    def let_go(self, request, gap):
        """Nobody is asked about a piece of work that EIC has set itself. First it takes the best there is, however uncertain, and if there is nothing, the request goes on without it."""
        with self.state.together():
            now = self._request(request["id"])
            if now["status"] not in ("open", "waiting"):
                return False
            if not now["need"].get("settle") and self.ability(now["kind"]):
                self.state.amend("request", now["id"], "need", settle=time())
                return True
            self.state.set("request", now["id"], status="stopped", deadline=0, change={"missing": gap["detail"], "type": gap["type"]})
            self.thinking.ruled(now["need"]["inner"], None, None, gap["detail"])
        return True

    def taught(self, shown, right, wrong):
        """What turned out right for the open case is one more example of the rule behind it, and what turned out wrong rules out the rule that gave it."""
        inner = self.state.get("request", shown["request"])
        if inner and inner["kind"] and right is not None:
            self.learn_examples(inner["kind"], [(shown["asked"], str(right))], "outcome", withheld=False)
        elif inner and inner["kind"] and wrong is not None and inner["answer"] == str(wrong):
            self.deny(inner["kind"], shown["asked"], str(wrong))
            self.state.set("request", inner["id"], status="open", deadline=time() + 20, answer=None, confidence=None, capability=None)

    def facts(self, request, reading):
        """The facts of a request under a given reading, or as they were bound when it was worded differently."""
        key = request["id"], repr(reading)
        if key not in self.told:                    # every waiting request is looked at on every pass
            self.told[key] = U.Meaning.load(reading).facts(request["text"])
            while len(self.told) > 1000:
                self.told.popitem(last=False)
        self.told.move_to_end(key)
        found, bound = self.told[key], (request["meaning"] or {}).get("bound")
        return found if found is not None or not bound else [(n, unpack(k), unpack(v), tag) for n, k, v, tag in bound]

    def scope(self, c):
        """What the examples behind a method cover, worked out once for each state of the evidence and way of reading it."""
        stamp, held = (Brief.mark(self.state, c["kind"]), c["reading"]), self.scopes.get(c["id"])
        if held is None or held[0] != stamp:
            meaning, form, given = U.Meaning.load(c["reading"]), U.thaw(c["form"]), []
            rows = [(meaning.facts(e["question"]), e["answer"]) for e in self.state.examples(c["kind"])[-150:]]
            rows = [r for r in rows if r[0] is not None]
            for _, answer in rows:
                with suppress(ValueError, U.R.Mismatch):
                    given.append((form.kind, form.parse(answer.strip())))
            held = self.scopes[c["id"]] = (stamp, trust.scope([r for r, _ in rows], free(unpack(c["program"])), given), [({n: v for n, _, v, _ in r}, a) for r, a in rows])
        return held[1]

    def beyond(self, request, c, facts):
        """How far a request lies outside what the examples covered, and in what way."""
        if (request["meaning"] or {}).get("bound"):
            return 0.5, ["your wording was new, so the facts were taken in the order you gave them"]
        return trust.beyond(self.scope(c), facts)

    @staticmethod
    def caution(how):
        return [f"I am less sure here, because {'; '.join(how)}."] if how else []

    def unreadable(self, request):
        """Does a request fit no structure even after its kind was read afresh with it in view? Then no search can serve it."""
        brief, c = self.brief(request["kind"]), self.ability(request["kind"])
        if not brief.goals or self.facts(request, brief.reading) is not None:
            return False
        if c and brief.method != c["id"]:       # found since: what it needs decides how far the structure may give way
            self.afresh(request["kind"])
            return False
        return True

    def lacking(self, request, c):
        """What a method needs and this request does not hold where it should, as a question. None if that is not the trouble."""
        if (request["meaning"] or {}).get("bound") or self.facts(request, c["reading"]) is not None or not self.unreadable(request):
            return None
        meaning = U.Meaning.load(c["reading"])
        needs, simple = meaning.misfit(request["text"]), ("int", "dec", "bool")
        if not needs or len(needs) > max(1, len(meaning.shape) // 2) or any((k[1] if isinstance(k, tuple) and k[0] == "list" else k) not in simple for _, k, _ in needs):
            return None
        said = [f"a {U.word(k)}{f' for “{tag}”' if tag else ''}, and your request says {there[:60]!r} there" for tag, k, there in needs[:3]]
        return {"type": "knowledge", "detail": f"I have a method for this kind of request, but it needs {'; it needs '.join(said)}. Ask again with that filled in. If yours has an answer as it stands:",
                "wanted": {"examples": 4, "facts": [tag for tag, _, _ in needs]}}

    def learn_examples(self, kid, examples, source, withheld=None):
        """Take in right answers. The latest word on a request counts, and the answer it replaces is from then on known to be wrong."""
        with self.state.together():
            known, told, added = {r["question"]: r for r in self.state.examples(kid)}, {q: str(a) for q, a in examples}, 0       # said twice, it is still one example
            corrected = bool({r["question"] for r in self.state.denied(kid)} & told.keys())
            aside = U.aside([q for q in told if q not in known])
            for q, a in told.items():
                old, back = known.get(q), q in aside if withheld is None else withheld
                if old and old["answer"].strip() == a.strip():
                    if withheld is False and old["withheld"]:
                        self.state.set("evidence", old["id"], withheld=0)
                    continue
                if old:
                    self.state.set("evidence", old["id"], valid=0)
                    back, corrected = old["withheld"] if withheld is None else back, True
                self.state.add("evidence", kind=kid, question=q, answer=a, source=source, withheld=int(back))
                added += 1
            if added:
                self.news(kid, corrected)
        return added

    def deny(self, kid, question, answer):
        """An answer that is known to be wrong, though nobody has said what is right. No method that gives it can stand."""
        with self.state.together():
            for row in self.state.find("evidence", "kind=? AND question=? AND valid=1", (kid, question)):
                if row["answer"].strip() == answer.strip():
                    self.state.set("evidence", row["id"], valid=0)
            self.state.add("evidence", kind=kid, question=question, answer=answer, source="outcome", withheld=0, valid=0)
            self.news(kid)

    def news(self, kid, corrected=False):
        """More is known about a kind of request, so whatever waited for that goes on.

        corrected: something taken for true was not. Methods that failed because of it get another trial.
        """
        self.state.set("kind", kid, spent=0.0, words=[w for w, c in U.tally(sum(self.texts(kid)[:2], [])).most_common(80)])
        self.state.db.execute("UPDATE request SET status='open' WHERE kind=? AND status='waiting'", (kid,))
        self.state.db.execute("UPDATE question SET status='answered' WHERE kind=? AND status='open'", (kid,))
        if corrected:
            for c in self.state.find("capability", "kind=? AND status IN ('rejected','withdrawn','fallible')", (kid,), "bits", 12):
                self.state.set("capability", c["id"], status="candidate", seen=0)

    def texts(self, kid):
        """The requests of the worked examples, those that people made, and which of these still wait, newest first."""
        shown = [r["question"] for r in self.state.examples(kid)][:80]
        rows = [r for r in self.state.find("request", "kind=?", (kid,), "deadline DESC, seq DESC", 12) if r["text"] not in set(shown) and not (r["meaning"] or {}).get("bound")]
        return shown, list(dict.fromkeys(r["text"] for r in rows)), list(dict.fromkeys(r["text"] for r in rows if r["status"] in ("open", "waiting")))

    def brief(self, kid):
        held = self.briefs.get(kid)
        if held is None or held.stamp != Brief.mark(self.state, kid):
            held = self.briefs[kid] = Brief(self.state, self.state.get("kind", kid), held and held.search)
        return held

    def afresh(self, kid):
        """The structure of a kind is to be worked out again. A search under way goes on if that changes nothing it rests on."""
        held = self.briefs.get(kid)
        if held is not None:
            self.briefs[kid] = Brief(self.state, self.state.get("kind", kid), held.search)

    def reading(self):
        """Work out the structure of a kind of request and state its goal, wherever that is missing."""
        wanted = [(kid, 2.0) for kid in self.unsolved()]
        wanted += [(c["kind"], 2.0) for c in self.state.find("capability", "status='candidate'", limit=24)]
        if self.restless():
            wanted += [(kid, 0.05) for kid in self.state.names("kind", "reading IS NOT NULL", 12)]
        proposed, worth = 0, dict(reversed(wanted))
        for kid in self.each(dict.fromkeys(k for k, _ in wanted), str):
            brief = self.brief(kid)
            if brief.goals is None and len(brief.train) >= 2 and not self.busy("read", kid) and proposed < 12:
                def task(kid=kid, brief=brief):
                    (shown, asked, waiting), c = self.texts(kid), self.ability(kid)
                    brief.method, brief.must = c and c["id"], self.unanswered(brief, c)
                    method = c and (c["reading"], free(unpack(c["program"])))
                    return {"do": "read", "texts": shown, "asked": asked, "waiting": waiting, "method": method, "examples": brief.train, "others": [q for q, _ in brief.test] + asked,
                            "must": brief.must, "reading": self.state.get("kind", kid)["reading"], "seconds": 6,
                            "drafts": [(t["id"], t["reading"], unpack(t["program"])) for t in self.came_close(kid)]}
                proposed += 1
                yield Work("read", kid, lambda out, b=brief: self.read(b, out), task, 0.6, worth[kid], 0.95, short=True)

    def unanswered(self, brief, c):
        """The requests that the method in service leaves without a right answer, each with the answers known to be wrong. A better method must do better there."""
        out = {}
        for q, a in brief.denied:
            out.setdefault(q, []).append(a)
        for r in self.state.find("request", "kind=? AND status IN ('open','waiting')", (brief.kind,), "deadline DESC, seq DESC", 12) if c else ():
            if (self.silence(r, c) or {"fact": True})["fact"] is False:
                out.setdefault(r["text"], [])
        return out

    def read(self, brief, out):
        held = self.state.get("kind", brief.kind)["reading"] or {}
        own, brief.reading = json.loads(json.dumps([out["own"], out["reading"]]))   # in the form the state keeps, so that they can be compared
        if any({**reading, "from": 0} != {**held, "from": 0} for reading in (own, brief.reading)):
            self.state.set("kind", brief.kind, reading=own, spent=0.0)              # seen in a new way, the search starts afresh
        brief.goals, brief.drafts = [(U.thaw(form), goal) for form, goal in out["goals"]], out["drafts"]
        if brief.search is not brief and not brief.search.serves(brief):
            brief.search = brief
        if self.briefs.get(brief.kind) is not brief:
            return False
        self.reassess(brief)
        for r in self.state.find("request", "kind=? AND status IN ('open','waiting')", (brief.kind,)):
            self.state.amend("request", r["id"], "meaning", facts=U.telling(self.facts(r, brief.reading)))
            self.describe_need(r["id"])
        return bool(brief.goals)

    def reassess(self, brief):
        """A method in service rests on all the examples there are today, not only on those it was found with."""
        c = self.ability(brief.kind)
        if c and c["status"] in ("qualified", "provisional") and c["reading"] == brief.reading and not self.behind(c):
            kind = U.thaw(c["form"]).kind
            c["evidence"] = next((goal.evidence() for form, goal in brief.goals if form.kind == kind), c["evidence"])
            self.state.set("capability", c["id"], evidence=c["evidence"], status=self.standing(c))
            self.flag(brief.kind, "improve", self.standing(c) == "provisional" and not c["anew"])

    def describe_need(self, rid):
        """Write down, in the shared state, what this request needs and how success will be judged."""
        with self.state.together():
            r = self._request(rid)
            brief, ability = self.brief(r["kind"]), self.ability(r["kind"])
            if r["status"] not in ("open", "waiting") or "asks" in (r["meaning"] or {}) or not ability and brief.known < 2 and self.thinking.covers(r):
                return                          # it is understood in another way
            form = brief.goals[0][0] if brief.goals else U.thaw(ability["form"]) if ability else None
            change = ("Nothing: a tested method already exists." if ability and ability["status"] == "qualified" else
                      "The present method is wrong in some cases. A better one is being looked for." if ability and ability["status"] == "fallible" and not self.blind(ability) else
                      "A method for this kind of request has to be found and tested." if brief.known >= 2 else
                      "The rule behind this kind of request is unknown. Worked examples would reveal it.")
            success = {"judged by": [f"agreement with {len(brief.test)} worked examples kept out of the search" if brief.test else "agreement with every worked example",
                                     "a second, separately written interpreter reaching the same result", "your report of what was right"]}
            truth = {"facts": (r["meaning"] or {}).get("facts"), "examples known": brief.known, **({"answers known to be wrong": len(brief.denied)} if brief.denied else {})}
            self.state.amend("request", rid, "need", result=U.word(form.kind) if form else "not yet known", format=U.R.outline(form)[:200] if form else None)
            self.state.set("request", rid, success=success, truth=truth, **({"change": {"missing": change}} if r["status"] == "open" else {}))

    # ================================================== delivering

    def ability(self, kid):
        rows = self.state.find("capability", f"kind=? AND status IN {SERVING}", (kid,), "seq DESC", 6)
        return min(rows, key=lambda c: (SERVING.index(c["status"]), -c["seq"])) if rows else None

    @staticmethod
    def record_of(c):
        """How a method has done on cases it was not made from: right, and all."""
        return c["passed"] + c["right"], c["tested"] + c["right"] + c["wrong"]

    def rate(self, c):
        right, cases = self.record_of(c)
        return (right + 1) / (cases + 2)

    @staticmethod
    def blind(c):
        """Is this no rule at all, but the commonest answer, given whatever is asked? It serves as a guess where nothing better is known."""
        return c["how"] == ["approximation"] and not free(unpack(c["program"]))

    def usual(self, c):
        """The commonest answer to requests of this kind, in the form that a method gives its answers: what a rule with exceptions has to beat."""
        answers = Counter(e["answer"].strip() for e in self.state.examples(c["kind"]))
        answer, often = answers.most_common(1)[0] if answers else ("", 0)
        if often < 2 or often < FAINT * sum(answers.values()):
            return None
        try:
            return "const", U.thaw(c["form"]).parse(answer)
        except (ValueError, U.R.Mismatch):
            return None

    def bar(self, c):
        """How sure a method must be of an answer before giving it, rather than asking for more examples. A guess that ignores the request is only given when asked for."""
        if self.blind(c):
            return 2.0
        enough = self.brief(c["kind"]).known >= 40
        return (0.5 if enough else FALLIBLE) if c["status"] == "fallible" else 0 if enough else SURE

    def searched(self, request, c):
        """Has the search for something better than this fallible method had a fair chance while the person waits? If it found something, it stands beside the method."""
        kind, now = self.state.get("kind", request["kind"]), time()
        return ((request["need"] or {}).get("settle") or c["rivals"] or now - self.met.get(request["id"], now) > GRACE and self.rate(c) >= self.bar(c)
                or 0 < request["deadline"] - now < 1.5 or (kind["spent"] or 0) >= self.patience(self.brief(request["kind"]).known))

    def ready(self):
        """Open requests that some method in service can take now."""
        out, waiting, able = [], self.queue(f"AND kind IN (SELECT kind FROM capability WHERE status IN {SERVING})", 200), {}
        self.met = {r["id"]: self.met.get(r["id"], time()) for r in waiting}
        for r in self.each(waiting):
            if r["kind"] not in able:
                able[r["kind"]] = self.ability(r["kind"])
            c = able[r["kind"]]
            if c and not self.silence(r, c) and (c["anew"] or not self.behind(c)) and (c["status"] != "fallible" or self.searched(r, c)):
                facts = self.facts(r, c["reading"])
                if facts is not None:
                    out.append((r, c, facts))
        return out

    def behind(self, c):
        """Has reality moved on since this method was last checked against it?"""
        return Brief.mark(self.state, c["kind"])[0] > (c["seen"] or 0)

    @staticmethod
    def version(c):
        """A method as it now stands. What it could not do before, it may do once its evidence or its rivals have changed."""
        return f"{c['id']}:{c['seen']}:{digest(c['rivals'] or [])[:8]}"

    def silence(self, request, c):
        """Why this method has nothing to say to a request: {"why", "fact": is it only a fact that is missing}. None if it has not been tried on it."""
        return ((request["basis"] or {}).get("silent") or {}).get(self.version(c))

    def application(self, c, facts, left=0.0):
        """The task of applying a method and its rivals to one request. left: how much longer someone waits for it, which is what a rule inside the request may be looked for."""
        programs = [unpack(c["program"])] + [unpack(p) for p, _ in c["rivals"] or []]
        self.scope(c)
        known = self.scopes[c["id"]][2][::-1] if c["status"] != "fallible" and (any(forked(p, self.library()[0]) for p in programs) or numbers(programs[0])) else ()
        return {"do": "apply", "programs": programs, "cases": [{n: v for n, _, v, _ in facts}], "known": [case for case, _ in known], "answers": [a for _, a in known],
                "seconds": 20, **({"form": c["form"]} if not c["anew"] else {"inside": min(5.0, max(1.5, 0.5 * left))}), **self.base()}

    def delivering(self):
        """Action: answer whatever can be answered now."""
        told = [r for r in self.queue(f"AND (EXISTS(SELECT 1 FROM evidence e WHERE e.kind=request.kind AND e.question=request.text AND e.valid=1) OR EXISTS(SELECT 1 FROM request p WHERE p.text=request.text AND p.id!=request.id AND {SETTLED}))", 12)
                if not (r["need"] or {}).get("data") and not (r["need"] or {}).get("files")]
        for r in self.each(told):
            yield Work("deliver", r["id"], lambda _, r=r: self.recall(r), worth=3.0, chance=0.99)
        for r, c, facts in self.each(self.ready(), lambda t: t[0]["id"]):
            if r["id"] not in {t["id"] for t in told} and not self.busy("deliver", r["id"]):
                yield Work("deliver", r["id"], lambda out, r=r, c=c, facts=facts: self.deliver(r, c, facts, out), self.application(c, facts, (r["deadline"] or 0) - time()), 0.3, 3.0, 0.95, short=not c["anew"])

    def recall(self, request):
        """Someone has already given the right answer to this very request."""
        with self.state.together():
            request = self._request(request["id"])
            rows = self.state.find("evidence", "kind=? AND question=? AND valid=1", (request["kind"], request["text"]), "seq DESC", 1)
            before = self.state.find("request p", f"p.text=? AND p.id!=? AND {SETTLED}", (request["text"], request["id"]), "seq DESC", 1)        # a long story is no example of anything else, but asked once more it is the same story
            if not (rows or before) or request["status"] not in ("open", "waiting", "recheck"):
                return False
            right = rows[0]["answer"] if rows else before[0]["answer"] if before[0]["status"] == "confirmed" else before[0]["outcome"]["answer"]
            source = "when you reported what was right" if not rows or rows[0]["source"] == "outcome" else "in a worked example"
            said = f"You gave this answer yourself, {source}." if rows or before[0]["status"] == "refuted" else "You asked exactly this before, and said that this answer was right."
            self.answer(request, right, {"standing": "told", "method": said}, None, None, said)
        return True

    def answer(self, request, text, basis, sure, capability, note):
        """Hand over an answer, and close what was still being asked or thought about it. Whatever still runs for it only takes strength from the next request."""
        self.state.set("request", request["id"], answer=text, status="delivered", capability=capability, basis=basis, confidence=sure, outcome=None, note=note or None,
                       change={"missing": "Nothing. The answer is ready to be judged."})
        self.state.db.execute("UPDATE question SET status='answered' WHERE request=? AND status='open'", (request["id"],))
        for w in list(self.running.values()):
            w.over |= w.voice is not None and w.subject == request["id"]
        if within := self.inside(self._request(request["id"])):
            self.stop(within["id"])
        if whole := (request["need"] or {}).get("inner"):
            found = basis.get("standing") != "guess" and not basis.get("clash")            # the commonest result, or a rule that some examples contradict, explains nothing
            self.thinking.ruled(whole, text if found else None, sure if found else None, basis.get("method") if found else "No rule that EIC's own search can form explains all of them.")

    def deliver(self, request, c, facts, out):
        """Answer if enough speaks for the answer to this very request. If not, say what is in the way.

        An answer that lost its ground when its rule was refuted (status "recheck") is worked out again in the same way.
        """
        with self.state.together():
            request, now = self._request(request["id"]), self.state.get("capability", c["id"])
            if request["status"] not in ("open", "waiting", "recheck") or now["status"] != c["status"] or not now["anew"] and (self.version(now) != self.version(c) or self.behind(now)):
                return False                    # stopped or answered meanwhile, or the method no longer stands as it did
            again, settle = request["status"] == "recheck", (request["need"] or {}).get("settle")
            missing, said = out[0][0][1], self.weigh(request, now, facts, out)
            if isinstance(missing, dict) and not settle and not again:          # the rule stands, one fact is missing
                about = missing["lacking"]
                self.silent(request, c, f"it has never met {about[:120]!r}", fact=True)
                if any(about in q for q, _ in self.brief(c["kind"]).train):
                    return False                # an example already shows it, so learn from that first
                self.pose(request, {"type": "knowledge", "detail": f"I have a method that fits every example, but it has never met {about[:120]!r}.",
                                    "wanted": {"examples": 4, "about": [about[:120]]}})
                return True
            if said is None:
                why = f"it has never met {missing['lacking'][:120]!r}" if isinstance(missing, dict) else "what it gives is known to be wrong" if out[0][0][0] else missing
                if again:
                    return self.doubt(request, f"the better one has no result for your request: {why}")
                self.silent(request, c, why, fact=isinstance(missing, dict))
                self.afresh(c["kind"])          # the goal is stated again, and this request needs an answer in it
                return False
            text, sure, others, how, basis = said
            clash, changed = basis.pop("clash"), again and text != request["answer"]
            refuted = again and self.state.get("capability", request["capability"])["status"] != "replaced"
            if again and not refuted and not changed and sure < (request["confidence"] or 0):
                self.state.set("request", request["id"], status="delivered")       # the rule in its place says the same, so the answer stands as it stood
                return True
            if not settle and sure < self.bar(c):
                if again:
                    return self.doubt(request, f"the better one, which would answer {text[:80]!r}, is not sure of it here" if text != request["answer"] else "the better one gives the same answer without being sure of it here")
                self.state.set("request", request["id"], basis={**(request["basis"] or {}), **basis})
                self.pose(request, {"type": "knowledge", "detail": clash, "wanted": {"examples": 4, "similar": True, "choices": [text, *others][:4] if others else None}} if clash
                          else self.unsure(request, c, [text, *others], sure, how))
                return True
            notes = [f"This answer replaces an earlier one that rested on a rule {'later found to be wrong' if refuted else 'that a shorter one has since replaced'}."] if changed else []
            if clash:
                notes.append(clash)
            elif others:
                notes.append(f"Another rule that also fits every example would answer {others[0][:80]!r}.")
            if clash:
                pass
            elif basis["standing"] == "guess":
                notes.append("Only a guess: this is the commonest answer so far. Going by the commonest of the others, {:.0f} of the {:.0f} known cases would have been guessed right. I have not found the rule.".format(*self.record_of(now)))
            elif c["status"] == "fallible":
                notes.append("Not always right: this method got {:.0f} of the {:.0f} cases right that it was tested on. I am still looking for a better one.".format(*self.record_of(now)))
            elif c["status"] != "qualified":
                notes.append("Provisional: this method has not yet passed enough independent checks.")
            elif sure < TESTED and not how and not others:
                notes.append(f"The method passed {'its only test' if now['tested'] == 1 else 'all {} of its tests'.format(now['tested'])}, which is still little evidence.")
            self.answer(request, text, {**(request["basis"] or {}), **basis}, sure, c["id"], " ".join(notes + self.caution(how)))
        return True

    def weigh(self, request, c, facts, out):
        """What a method and its rivals say to a request: (answer, how sure, other answers, where it goes beyond the evidence, the grounds). None if they say nothing.

        Rivals explain every known case. Where they differ from the method, or only they have an answer, nothing known tells which is
        right. One thing is known if the method is fallible: wherever it and they have differed so far, it was wrong.
        """
        form, wrong, told = U.thaw(c["form"]), {a.strip() for q, a in self.brief(c["kind"]).denied if q == request["text"]}, []
        for (program, size), rows in zip([[c["program"], self.length(c)], *(c["rivals"] or [])], out):
            ok, value, agreed, others, used, apart, open_ = rows[0]
            shown = U.wording(form, value) if ok else None
            told.append(None if shown is None or shown.strip() in wrong else (shown, size, program, agreed, others, used, apart, value))
        heard, fallible, open_ = [t for t in told if t], c["status"] == "fallible", out[0][0][6]
        if not heard:
            return None
        within = {text: p for text, p in open_[0].items() if text is None or text.strip() not in wrong} if told[0] and isinstance(open_, tuple) else {}        # as its numbers may be moved
        answer, share, every = trust.blend([(t[0], t[1], 1.0) for t in (fallible and [t for t in told[1:] if t] or heard) if t is not told[0] or not within]
                                           + [(text, told[0][1], p) for text, p in within.items()])
        every += [t[0] for t in heard if t[0] not in every]
        _, size, program, agreed, others, used, apart, value = next((t for t in heard if t[0] == answer), told[0])
        blind = self.blind(c)
        (strange, how), clash, lead = (0.0, []) if blind else self.beyond(request, c, facts), None, told[0]
        if fallible and (lead is None or lead[0] != answer):
            right, cases = self.record_of(c)
            strange, clash = 1.0, self.exception(c, wrong) if wrong else (
                f"My best rule is wrong in {cases - right:.0f} of the {cases:.0f} cases it was tested on, and " + (f"would answer {lead[0][:80]!r} here." if lead else "has no answer here.")
                + f" A longer one explains every known case and would answer {answer[:80]!r}, but too few cases need what makes it longer.")
        elif lead is None:
            why = "gives an answer known to be wrong" if out[0][0][0] else f"has no result: {out[0][0][1] if isinstance(out[0][0][1], str) else 'a fact is missing'}"
            strange, how = 1.0, [*how, f"the rule that explains the examples best {why}"]
        if others:
            strange, how = max(0.5, strange), [*how, "what the examples have in common leaves more than one answer here"]
        if not agreed:
            strange, how = max(0.5, strange), [*how, "my second interpreter did not reach the same result, which it did in every test"]
        if LATE in (used, open_) and not fallible:
            strange, how = max(0.5, strange), [*how, "there was no time to check whether the examples settle it"]
        elif used is not None and used < ENOUGH and not fallible:
            strange, how = max(0.5 if used else 1.0, strange), [*how, f"it turns on a part of the method that {'hardly any' if used else 'no'} example has put to use"]
        elif apart and not fallible:
            strange, how = max(0.5, strange), [*how, "it brings together what no example has, and each of it matters to the method"]
        if within and open_[1] is None:
            how = [*how, "it turns on several numbers in the method, and the examples leave them so much room together that other answers are possible"]
        elif within:
            low, number, high = open_[1]
            how = [*how, "it turns on a number in the method, {}, of which the examples only show that it lies between {} and {}".format(number, *bounds(low, high))]
        elif not blind and (odd := trust.unlike(self.scope(c), form.kind, value)):
            strange, how = max(odd[0], strange), [*how, odd[1]]
        x = None if fallible else trust.facts(size, c["evidence"], c["surprise"], c["anew"], not agreed, strange)
        names = {n: f"[{tag}]" if tag else n for n, _, _, tag in facts}
        method = "The commonest answer so far, whatever the request says." if blind else describe(unpack(program), names, self.library()[0])[:1200]
        basis = {"method": method, "steps": None if blind else steps_in(unpack(program)), "found by": c["how"], "examples passed": c["passed"], "examples withheld": c["tested"],
                 "second interpreter agrees": agreed, "right so far": c["right"], "wrong so far": c["wrong"], "rival answers": every[1:4], "standing": "guess" if blind else c["status"],
                 "evidence facts": x, "beyond": how, "guess": answer, "clash": clash}
        return answer, round(self.confidence(c, x, strange) * share, 3), every[1:4], how, basis

    def exception(self, c, wrong):
        """What to say about a request for which only a wrong answer is known."""
        return (f"I know that {sorted(wrong)[0][:80]!r} is wrong here, but not what is right. Something about this request must be different "
                f"from the {self.brief(c['kind']).known} cases whose answers I know, and only cases like it can show what.")

    def silent(self, request, c, why, fact=False):
        """Note that a method, as it stands, has nothing to say to this request."""
        self.state.amend("request", request["id"], "basis", silent={self.version(c): {"why": str(why)[:200], "fact": fact}})

    def doubt(self, request, why):
        """An answer has lost its ground and nothing better can be said. It stays, and is called doubtful."""
        held = self.state.get("capability", request["capability"])
        happened = "has since been replaced by a shorter one" if held["status"] == "replaced" else "was later found to be wrong in another case"
        self.state.amend("request", request["id"], "basis", standing="withdrawn")
        self.state.set("request", request["id"], status="delivered", confidence=round(min(request["confidence"] or 1.0, self.rate(held)), 3),
                       note=f"In doubt. The rule behind this answer {happened}, and {why}.")
        return True

    def confidence(self, c, x, strange):
        """Chance of being right: what its evidence is worth, corrected by its own record so far. Once it has been wrong, its record alone.

        All of that was earned on requests like the examples. How far it reaches beyond them is a separate record.
        """
        p, weight = self.rate(c) if x is None else trust.chance(self.weights, x[:5]), 4.0
        if c["anew"] and c["tested"]:           # judged by its rate, not by one rule
            p = (c["passed"] + 1) / (c["tested"] + 2)
        if x is not None:
            p = (weight * p + c["right"]) / (weight + c["right"] + c["wrong"])
        return p * trust.reach(self.weights, strange)

    def learn_trust(self):
        """Every verdict on an answer teaches how far such evidence can be trusted."""
        trials = self.state.find("trial", "facts IS NOT NULL", order="seq DESC", limit=3000)
        if len({t["method"] or t["seq"] for t in trials}) >= trust.FEW:
            self.weights = self.state.memo("trust", trust.refit(trust.findings([(t["method"], t["facts"], t["right"]) for t in trials])))

    # ================================================== investigating

    def unsolved(self):
        """Kinds that have no method for what is waiting. Those that someone replied to last come first."""
        out = []
        for kid in self.each(self.state.waiting(60), str):
            c = self.ability(kid)
            if c is None or c["status"] == "fallible" or any(
                    self.silence(r, c) or (r["basis"] or {}).get("guess") or self.facts(r, c["reading"]) is None and not self.unreadable(r)
                    for r in self.each(self.state.find("request", "kind=? AND status IN ('open','waiting')", (kid,), "deadline DESC, seq DESC", 12))):
                out.append(kid)
        return out + [kid for kid in self.state.names("kind", "gap LIKE '%improve%'", 20) if kid not in out]

    def left(self, kid):
        """Seconds until the last of those who wait for this kind of answer stops waiting. 0 if nobody waits."""
        return max(0.0, self.state.latest(kid) - time())

    def room(self, kid):
        """Seconds a search may take, so that there is still time to test what comes of it, and to tell."""
        left = self.left(kid)
        return max(1.0, left - PARTING - 1) if left else inf

    def settling(self, kid, since=0.0):
        """Has someone who waits asked for the best answer there is, at any time or since a given one?"""
        return any((r["need"].get("settle") or 0) > since for r in self.state.find("request", """kind=? AND status='open' AND need LIKE '%"settle":%'""", (kid,)))

    def investigating(self):
        """Reasoning: guided search, and exploration that owes nothing to what was learned."""
        base, proposed = None, 0
        for kid in self.each(self.unsolved(), str):
            if proposed >= 24:
                break
            brief = self.brief(kid)
            search = brief.search
            if not search.goals or self.state.count("capability", "kind=? AND status='candidate'", (kid,)):
                continue
            base = base or self.base()
            kind = self.state.get("kind", kid)
            spent, left = kind["spent"] or 0.0, self.left(kid)
            if not left and (self.yielding() or not self.restless() or spent > 400 and not self.renewed(kid, base)):
                continue
            stage = str(next((s for s in STAGES if spent <= s), STAGES[-1]))
            for action, explore in (("attempt", False), ("explore", True)):
                if self.busy(action, kid):
                    continue
                seconds = min(SLICES[min(search.passes[action], len(SLICES) - 1)], self.room(kid))
                words = [w for w in (kind["words"] or []) if len(w) > 2][:60]
                key = f"{kid}|{action}|{base['version']}|{len(base['library'])}|{search.stamp}"

                def task(kid=kid, search=search, spoken=kind["words"], explore=explore, seconds=seconds, words=words, key=key):
                    return {"do": "investigate", "key": key, "goals": [g for _, g in search.goals], "forms": [U.freeze(f) for f, _ in search.goals],
                            "answers": [a for _, a in search.train], "seconds": seconds, "explore": explore, "words": words, "refused": self.refused(search),
                            "precedents": [] if explore else self.precedents(kid, spoken), "own": [] if explore else self.drafts(search), **base}
                proposed += 1
                yield Work(action, kid, lambda out, s=search, a=action: self.investigated(s, a, out), task, seconds,
                           1.0 if left else 0.1, key=key, stage=stage, brief=search)

    def refused(self, search):
        """Rules this search has found already, and that failed their test. They explain every example it goes by, so it has to be told."""
        rows = self.state.find("capability", "kind=? AND status='rejected' AND NOT anew AND seen>=?", (search.kind, search.latest), "seq DESC", 40)
        return [unpack(c["program"]) for c in rows if c["reading"] == search.reading]

    def renewed(self, kid, base):
        """Has judgement or the library changed since this goal was last given up?"""
        mark = [base["version"], len(base["library"])]
        if self.state.memo(f"tried:{kid}") != mark:
            self.state.memo(f"tried:{kid}", mark)
            self.state.set("kind", kid, spent=0.0)
            return True
        return False

    def spend(self, kid, seconds):
        self.state.set("kind", kid, spent=(self.state.get("kind", kid)["spent"] or 0.0) + seconds)

    def investigated(self, search, action, out):
        kid = search.kind
        brief = self.brief(kid)
        if out["faults"]:
            self.state.event("tactic fault", kid, observed={"faults": out["faults"]})
        if brief.search is not search:      # it went by something that no longer holds, or by much less than is known now. What it found is tested all the same
            self.propose(search, out["found"], "candidate")
            return True if out["found"] else None
        self.spend(kid, out["seconds"])
        search.passes[action], search.spent = search.passes[action] + 1, search.spent + out["seconds"]
        self.state.memo(f"findings:{kid}", {"partial": out["partial"], "effort": out["effort"], "goals": out["goals"], "done": out["done"], "action": action,
                                           "guesses": len(out["guesses"]), "lacking": out["lacking"]})
        if out["found"]:
            self.state.memo(f"taught:{kid}", out["lessons"])                # worth learning from once a rule has stood its test
            self.propose(search, out["found"], "candidate")
            brief.search = brief            # should all that is known now refute it, that is where the next search begins
            return True
        c, settling = self.ability(kid), self.settling(kid)
        if settling and c is None:
            self.propose(search, out["guesses"], "candidate")
        if settling or self.left(kid) < PARTING + 2 or max(search.spent, self.state.get("kind", kid)["spent"]) >= self.patience(brief.known):
            # Nothing explains everything, so see how far the nearest rules reach, unless someone would rather wait for more.
            self.propose(search, [n for n in out["nearly"] if c is None or c["status"] == "fallible" and n[4] > self.rate(c) and n[1] != unpack(c["program"])], "candidate")
        return None if out["cut"] else False

    def propose(self, brief, found, status):
        """Enter methods as candidates to be tested, unless they have been, on all that is known."""
        c = self.ability(brief.kind)
        held = {repr(unpack(t["program"])) for t in self.state.find("capability", "kind=? AND (status='candidate' OR seen>=?)", (brief.kind, brief.latest))
                if t["reading"] == brief.reading}
        if c and c["reading"] == brief.reading:
            held |= {repr(unpack(p)) for p in (c["program"], *(p for p, _ in c["rivals"] or []))}
        for i, expr, size, how, rate, form in found:
            if repr(expr) in held:
                continue
            self.state.add("capability", kind=brief.kind, status=status, program=expr, form=form, reading=brief.reading, how=list(how),
                           bits=size, evidence=brief.goals[i][1].evidence(), passed=0, tested=0, anew=int(expr[0] == "like_these"), seen=brief.latest,
                           note=f"rate {rate:.2f}" if rate < 1 else None)

    def take_lessons(self, lessons, kind=None):
        """What solving has taught, on one kind of request or in practice."""
        for looks, used, tactic in lessons:
            self.state.add("lesson", looks=looks, used=used, tactic=tactic, kind=kind)
        self.fresh["lessons"] += len(lessons)
        if kind is None:
            self.practice += len(lessons)
        elif lessons:
            self.fresh["solved"] += 1

    # ================================================== testing

    def testing(self):
        """Verification: examples no search has seen, a second interpreter, and rival methods side by side."""
        for kid in self.each(self.state.kinds("capability", "status='candidate'"), str):
            candidates = self.state.find("capability", "kind=? AND status='candidate'", (kid,), limit=24)
            if self.busy("qualify", kid) or not candidates:
                continue
            reading, brief, old = candidates[0]["reading"], self.brief(kid), self.ability(kid)
            if old and self.behind(old) and self.able(old["id"]):
                continue                                            # the method in service answers for what is new first
            candidates = sorted((c for c in candidates if c["reading"] == reading), key=lambda c: c["anew"])
            slow = candidates[0]["anew"]                            # it learns afresh for every case, so it is tested by itself, away from the worker kept for answers
            meaning, candidates = U.Meaning.load(reading), [c for c in candidates if c["anew"] == slow][:6]
            since = min(c["seen"] or 0 for c in candidates)         # the search answered for everything up to here
            beside = not slow and old is not None and not old["anew"] and (old["reading"] == reading or self.blind(old))        # it stands the same test
            company = self.company(old, meaning, brief) if old and not slow else []
            every = beside or company or any(c["how"] == ["approximation"] for c in candidates)
            shown = [] if slow else [(q, a) for i, (q, a) in enumerate(brief.train) if i < 12 or every or brief.entered[q] > since][-90:]
            rows = [(q, a, "withheld") for q, a in brief.test] + [(q, a, "denied") for q, a in brief.denied] + [(q, a, "shown") for q, a in shown]
            rows = [(q, facts, a, how) for q, a, how in rows if (facts := meaning.facts(q)) is not None]
            candidates = [old] * beside + candidates
            task = {"do": "apply", "programs": [unpack(c["program"]) for c in candidates] + [p for p, *_ in company],
                    "cases": [{n: v for n, _, v, _ in f} for _, f, _, _ in rows], "seconds": 40, **self.base()}
            yield Work("qualify", kid, lambda out, b=brief, cs=candidates, rows=rows, co=company: self.judged(b, cs, rows, out, co), task,
                       1.0 * len(rows) if slow else 0.5, 2.0, 0.8, short=not slow)

    def company(self, old, meaning, brief):
        """The rivals of the method in service, to take the same test as its successors: [(program, size, form)].

        Under another way of reading the requests a quantity may go by the name of another one. So each rule is put into
        the quantities of the new reading, the method in service among them, and what cannot be carried over is dropped.
        """
        held, before = list(old["rivals"] or []), U.Meaning.load(old["reading"])
        if before.state() != meaning.state() and not old["anew"] and not self.blind(old):
            held.insert(0, [old["program"], self.length(old)])
        texts = [q for q, _ in brief.train + brief.test]
        moved = [(U.carried(unpack(p), before, meaning, texts), size, old["form"]) for p, size in held]
        return [m for m in moved if m[0] is not None]

    def judged(self, brief, candidates, rows, out, company=()):
        """Turn test results into a standing. The survivor that says most in the fewest words leads, and the others stay as its rivals.

        A rule in service with known exceptions goes on leading as long as it is shorter, exceptions spelled out,
        than any rule without them. Whatever makes the other longer has then not been paid for by a single case.
        A guess that ignores the request gives way to any of them.
        """
        kid, seen, old = brief.kind, [a for _, a in brief.train], self.ability(brief.kind)
        mine = candidates[0] if old is not None and candidates[0]["id"] == old["id"] else None
        new = []
        for c, results in zip(candidates, out):
            record = self.examine(c, rows, results, seen)
            c["misses"], c["steady"] = record.pop("misses"), record.pop("steady")
            if c is mine:
                c["price"] = record["price"]                        # it keeps the tests it has passed
                continue
            c.update(record)
            c["fits"] = c["passed"] == c["tested"] and not c["misses"] and not c["disagreed"] if not c["anew"] else (
                c["passed"] >= 0.4 * max(1, c["tested"]) and not self.outdone(c, old))
            self.state.set("capability", c["id"], **record, status="replaced" if c["fits"] else "rejected", seen=brief.latest)
            new += [c] * c["fits"]
        if mine and mine["misses"] and old["status"] != "fallible":
            self.demote(old, "failed a test that others passed")
            old = self.ability(kid)
            mine = {**mine, "status": "fallible", "rivals": []} if old and old["id"] == mine["id"] else None
        taught = self.state.memo(f"taught:{kid}")
        if taught:
            self.state.memo(f"taught:{kid}", [])
            self.take_lessons(taught if any(not c["anew"] and c["how"] != ["approximation"] for c in new) else [], kid)
        if new:
            leader = min(new + [mine] * (mine is not None and not self.blind(mine) and not all(c["anew"] for c in new)), key=lambda c: (c["anew"], self.length(c)))
            stood = [[pack(p), size] for (p, size, form), results in zip(company, out[len(candidates):]) if form == leader["form"] and self.stands(p, form, rows, results)]
            standing = self.install(brief, leader, new + [mine] * bool(mine and not mine["misses"]), rows, out[candidates.index(leader)] if leader in candidates else (), stood)
        else:
            leader, standing = None, old["status"] if mine and not mine["misses"] else self.make_do(brief, [c for c in candidates if c is not mine], old, mine)
            if not mine or mine["misses"]:
                self.learn_from(rows, out[-1], candidates[-1])
        self.state.event("verdict", kid, {"candidates": len(candidates) - bool(mine)},
                         {"standing": standing, **({k: leader[k] for k in ("passed", "tested", "surprise")} if leader else {}), "rivals": max(0, len(new) - 1)})
        return bool(new)

    def stands(self, program, form, rows, results):
        """Does nothing known speak against a rule?"""
        form = U.thaw(form)
        return all(self.verdict(program, form, facts, answer, ok, value, others, how == "denied") is not False
                   for (_, facts, answer, how), (ok, value, _, others, *_) in zip(rows, results))

    def outdone(self, c, old):
        """A method that learns afresh for every case gives way to any that explains them all, and to whatever has been right more often."""
        return old is not None and (old["status"] != "fallible" and not old["anew"] or self.rate(old) > self.rate(c))

    def examine(self, c, rows, results, seen):
        """How one method did on every case it has to explain, and on those that no search had seen."""
        form, program, record = U.thaw(c["form"]), unpack(c["program"]), Counter()
        surprised, blind, rest = 0.0, self.blind(c), Counter()
        for (_, facts, answer, how), (ok, value, same, others, *_) in zip(rows, results):
            fine = self.verdict(program, form, facts, answer, ok, value, others, how == "denied")
            record["checked"] += how != "denied" and ok is not None
            record["confirmed"] += how != "denied" and ok is not None and (same or isinstance(value, dict))
            record["open"] += how != "denied" and not fine
            record["refuted"] += how == "denied" and fine is False
            if fine is None:
                continue
            record["misses"] += not fine                        # examples that came after the search count as well
            if how == "withheld" or blind and how == "shown":
                record["tested"], record["passed"] = record["tested"] + 1, record["passed"] + fine
                surprised += trust.surprise(answer, seen) if fine else 0.0
                rest[answer.strip()] += not fine
        if blind:                                                   # it was made from the very cases it is judged by, so each of them is guessed from the others
            most = max(rest.values(), default=0)
            record["passed"] = record["passed"] if record["passed"] > most + 1 else record["passed"] / (1 + sum(n == most for n in rest.values())) if record["passed"] == most + 1 else 0
        # Every known case that the rule leaves open has to be spelled out beside it. Of one that it gets wrong, no more may be known than that.
        n = max(1, len(seen))
        price = c["bits"] + record["open"] * (c["evidence"] / n + log2(n + 1)) + record["refuted"] * log2(n + 1)
        return {"passed": round(record["passed"], 2), "tested": record["tested"], "surprise": round(surprised, 2), "disagreed": int(record["confirmed"] < record["checked"]),
                "price": round(price, 2), "misses": record["misses"], "steady": record["confirmed"] >= 0.9 * record["checked"]}

    @staticmethod
    def length(c):
        """How long a rule is, together with every known case that it leaves open."""
        return c["bits"] if c["price"] is None else c["price"]

    def standing(self, c):
        """Qualified: shorter than what it explains, and right on cases that were hard to guess. Provisional: nothing against it, not enough for it."""
        return "qualified" if not c["anew"] and c["tested"] > 0 and self.length(c) <= c["evidence"] and c["surprise"] >= 6 else "provisional"

    def install(self, brief, leader, fits, rows, results, stood=()):
        """Put the leading method into service, with everything that explains the evidence just as well beside it.

        stood: earlier rivals that have stood the same test.
        """
        kid, old = brief.kind, self.ability(brief.kind)
        stays = old is not None and old["id"] == leader["id"]
        standing = "fallible" if stays and old["status"] == "fallible" else self.standing(leader)
        if standing == "qualified" and not recovery(old["id"] if old else "nothing before", leader["tested"] > 0)["open"]:
            standing = "provisional"
        rivals = {repr(unpack(p)): [p, size] for p, size in stood}
        rivals |= {repr(unpack(c["program"])): [pack(unpack(c["program"])), self.length(c)] for c in fits if c["form"] == leader["form"] and not c["anew"]}
        rivals.pop(repr(unpack(leader["program"])), None)
        rivals = sorted(rivals.values(), key=lambda t: t[1])[:4]
        with self.state.together():
            if old and not stays:
                self.state.set("capability", old["id"], status="withdrawn" if old["status"] == "fallible" else "replaced")
                self.suspect(kid)                           # whatever was answered so far is checked by the method that leads now
            self.state.set("capability", leader["id"], status=standing, price=self.length(leader), rivals=rivals, seen=brief.latest)
            self.flag(kid, "improve", standing != "qualified" and not leader["anew"])
            for (q, _, _, how), (_, value, *_) in zip(rows, results):
                if how == "withheld" and isinstance(value, dict):       # facts the rule lacks are taught by the examples that hold them
                    self.state.db.execute("UPDATE evidence SET withheld=0 WHERE kind=? AND question=? AND valid=1", (kid, q))
                    self.flag(kid, "improve")
            if not stays or [p for p, _ in rivals] != [p for p, _ in old["rivals"] or []]:
                self.state.db.execute("UPDATE request SET status='open' WHERE kind=? AND status='waiting'", (kid,))
                self.state.db.execute("UPDATE question SET status='answered' WHERE kind=? AND status='open'", (kid,))
            if not stays and not self.blind(leader):
                self.gather(leader)
        if not stays:
            self.fresh["programs"] += 1
            self.record(leader["id"])
        return standing

    def learn_from(self, rows, results, c):
        """An unseen case that exposed a wrong rule becomes material for the next search."""
        form = U.thaw(c["form"])
        for (q, _, answer, how), (ok, value, *_) in zip(rows, results) if c["how"] != ["approximation"] else ():
            if how == "withheld" and ok is not None and not (ok and U.matches(form, answer, value)):
                self.state.db.execute("UPDATE evidence SET withheld=0 WHERE kind=? AND question=? AND valid=1", (c["kind"], q))
                break

    def make_do(self, brief, candidates, old, mine):
        """No candidate explains everything. The one that explains most in the fewest words may still serve, as long as it is called fallible.

        mine: the method in service, if it stood the same test. Then length decides between them, else their records do.
        """
        kid = brief.kind
        best = min((c for c in candidates if c["steady"] and not c["anew"] and (self.blind(c) or self.rate(c) >= FAINT)), key=self.length, default=None)
        if best is None or old and (old["status"] != "fallible" and not old["anew"]
                                    or (self.length(mine) <= self.length(best) if mine else self.rate(old) >= self.rate(best))):
            return "rejected"
        if old:
            self.state.set("capability", old["id"], status="withdrawn")
        self.state.set("capability", best["id"], status="fallible", seen=brief.latest)
        self.flag(kid, "improve")
        return "fallible"

    def auditing(self):
        """Every method in service answers for evidence that arrived after it was last checked, whatever brought that evidence."""
        for c in self.each(self.state.find("capability", f"status IN {SERVING} AND EXISTS (SELECT 1 FROM evidence e WHERE e.kind=capability.kind "
                                                         "AND e.seq>coalesce(capability.seen,0))", order="seq DESC", limit=24)):
            if self.busy("audit", c["id"]):
                continue
            meaning, latest = U.Meaning.load(c["reading"]), Brief.mark(self.state, c["kind"])[0]
            rows = self.state.find("evidence", "kind=? AND valid=1 AND seq>?", (c["kind"], c["seen"] or 0)) + self.state.denied(c["kind"], c["seen"] or 0)
            rows = [(r, meaning.facts(r["question"])) for r in rows]
            read = [(r, f) for r, f in rows if f is not None]
            strange = len(rows) - len(read)
            if c["anew"]:                       # new cases cannot contradict it, only add to its record, and what was reported about its answers is there already
                read = [(r, f) for r, f in read if r["source"] != "outcome"][-8:]
            slow = c["anew"] and read
            task = {"do": "apply", "programs": [unpack(c["program"])] + [unpack(p) for p, _ in c["rivals"] or []],
                    "cases": [{n: v for n, _, v, _ in f} for _, f in read], "seconds": 40, **self.base()}
            yield Work("audit", c["id"], lambda out, c=c, read=read, latest=latest, strange=strange: self.audited(c, read, strange, latest, out),
                       task, 1.0 * len(read) if slow else 0.2, 3.5, 0.95, short=not slow)

    def audited(self, c, rows, strange, latest, out):
        """New evidence supports a method, shows a fact it lacks, or proves it wrong. Rivals that no longer fit are dropped."""
        form, verdicts = U.thaw(c["form"]), []
        for program, results in zip([c["program"], *(p for p, _ in c["rivals"] or [])], out):
            program = unpack(program)
            verdicts.append([self.verdict(program, form, facts, r["answer"], ok, value, others, not r["valid"]) for (r, facts), (ok, value, _, others, *_) in zip(rows, results)])
        mine, seen = verdicts[0], [a for _, a in self.brief(c["kind"]).train]
        if self.part(c, [r for (r, _), v in zip(rows, mine) if v is False and r["valid"]]):
            return True                                             # they were filed under this kind by mistake
        with self.state.together():
            now = self.state.get("capability", c["id"])
            if now["status"] not in SERVING:
                return False                                        # withdrawn or replaced while this ran
            told = [(r, facts, v, result[2]) for (r, facts), v, result in zip(rows, mine, out[0]) if v is not None and r["source"] != "outcome"]      # a reported outcome counts by itself
            for r, facts, v, agreed in told if now["status"] != "fallible" else ():     # nobody chose these examples by whether the method gets them right
                x = trust.facts(self.length(now), now["evidence"], now["surprise"], now["anew"], not agreed, trust.beyond(self.scope(now), facts)[0])
                self.state.add("trial", facts=x, right=int(v), request=r["id"], method=c["id"])
            now.update(passed=now["passed"] + sum(v for *_, v, _ in told), tested=now["tested"] + len(told),
                       surprise=round(now["surprise"] + sum(trust.surprise(r["answer"], seen) for r, _, v, _ in told if v), 2))
            self.state.set("capability", c["id"], seen=latest, rivals=[rival for rival, v in zip(c["rivals"] or [], verdicts[1:]) if False not in v],
                           **{k: now[k] for k in ("passed", "tested", "surprise")}, status=now["status"] if now["status"] == "fallible" else self.standing(now))
            if strange or None in mine:
                self.flag(c["kind"], "improve")
            wrong = [r for (r, _), v in zip(rows, mine) if v is False]
            if wrong and not c["anew"]:
                self.state.event("contradicted", c["id"], {"holds": now["status"] != "fallible"}, {"holds": False, "new evidence": len(rows), "against": len(wrong)})
                if not self.blind(c):
                    self.state.set("evidence", wrong[0]["id"], withheld=0)      # what exposed a wrong rule becomes material for the next search
                self.demote(c, f"contradicted by {len(wrong)} of {len(rows)} newer examples")
        self.learn_trust()
        return True

    def part(self, c, against):
        """New examples that a proven method gets wrong as a group, and that share a word none of its own cases has, are another kind of request.

        They looked like this one because its requests can be read in a wide sense. Blamed on the method, they would
        take from everyone else what has been right so far, and teach nothing: no rule explains both. True if they were moved.
        """
        kid, moved = c["kind"], {r["id"] for r in against}
        if len(against) < GROUP or c["anew"]:
            return False
        with self.state.together():
            others = [e["question"] for e in self.state.examples(kid) if e["id"] not in moved]
            marks = U.marks([r["question"] for r in against], others)
            if not marks or len(others) < GROUP or self.state.get("capability", c["id"])["status"] not in ("qualified", "provisional"):
                return False
            new = self.state.add("kind", title=U.title(against[0]["question"]), words=[], gap=[], spent=0.0)
            for one in moved:
                self.state.set("evidence", one, kind=new)
            for r in self.state.find("request", "kind=?", (kid,)):
                if marks <= set(U.words(r["text"])):
                    self.move(r, new, "like others at first, and a kind of its own once its examples were compared with theirs")
            self.suspect(new)                                       # whatever the method said to these requests was not meant for them
            self.state.event("kept apart", new, observed={"from": kid, "examples": len(against), "by": sorted(marks)[:5]})
            for one in (new, kid):
                self.news(one)
        return True

    def move(self, r, kid, how):
        """A request turned out to belong to another kind than it seemed to at first."""
        self.state.db.execute("UPDATE question SET status='answered' WHERE request=? AND status='open'", (r["id"],))
        self.state.set("request", r["id"], kind=kid, **({"status": "open"} if r["status"] == "waiting" else {}))
        self.state.amend("request", r["id"], "meaning", kind=self.state.get("kind", kid)["title"], recognised=how)

    def gather(self, c):
        """A discovery may be what others have been waiting for: requests that looked like nothing known when they were made, and have no examples of their own."""
        meaning = U.Meaning.load(c["reading"])
        wording, known = meaning.wording(), self.texts(c["kind"])[0]
        if sum(map(len, wording)) < FIXED:
            return
        for r in self.state.find("request", "status IN ('open','waiting') AND kind IS NOT NULL AND kind!=? AND NOT EXISTS(SELECT 1 FROM evidence e WHERE e.kind=request.kind) "
                                            "AND NOT EXISTS(SELECT 1 FROM capability c WHERE c.kind=request.kind)", (c["kind"],), limit=200):
            if meaning.facts(r["text"]) is not None and not U.foreign(r["text"], wording, known):
                self.move(r, c["kind"], "like a kind of request that was understood later")

    def flag(self, kid, mark, on=True):
        kind = self.state.get("kind", kid)
        gap = [g for g in (kind["gap"] or []) if g != mark]
        self.state.set("kind", kid, gap=gap + [mark] if on else gap)

    def verdict(self, program, form, facts, answer, ok, value, others=False, denied=False):
        """Was a method right about a known case? None if that cannot be said.

        It cannot when the time ran out, when the method names a fact it was never told, or when the known
        answer follows every law the method rests on just as well as the one it would have given. denied:
        the answer is known to be wrong, which speaks against a method that can give no other.
        """
        if ok is None or isinstance(value, dict):
            return None
        same = ok and U.matches(form, answer, value)
        if denied:
            return False if same and not others else None
        if same:
            return True
        try:
            return None if ok and lawful(program, {n: v for n, _, v, _ in facts}, form.parse(answer), self.library()[0]) else False
        except (ValueError, U.R.Mismatch):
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

    # ================================================== asking

    def patience(self, known):
        """Worker-seconds of search before asking for more. Longer when there is more to work with, shorter where searching on has not paid."""
        limit = 1.2 * max(8, known)
        for s in STAGES:
            tried = [self.hazard.get(f"{a}|{s}", (0, 0))[:2] for a in ("attempt", "explore")]
            won, n = sum(t[0] for t in tried), sum(t[1] for t in tried)
            if n >= 12 and won / n < 0.03:
                limit = min(limit, max(10.0, 1.5 * s))
                break
        return limit

    def asking(self):
        """Evidence: say exactly what is missing, once further search is unlikely to pay or the person is about to stop waiting."""
        for r in self.each(self.queue("AND kind IS NOT NULL")):
            kid, brief = r["kind"], self.brief(r["kind"])
            c = self.ability(kid)
            leaving = 0 < (r["deadline"] or 0) - time() < PARTING   # nobody's wait should end without a word about what is missing
            if self.thinking.covers(r) and (brief.known < 3 or not leaving) or self.inside(r) and not leaving:
                continue                        # EIC can still find out for itself
            gap = self.lacking(r, c) if c and not self.silence(r, c) else None
            if gap:
                yield Work("ask", r["id"], lambda _, r=r, gap=gap: self.pose(r, gap), worth=1.0, chance=0.9)
                continue
            broken = not self.able(kid) or c and not self.able(c["id"])
            if (len(brief.train) >= 2 and brief.goals is None and not broken or self.state.count("capability", "kind=? AND status='candidate'", (kid,)) and not broken
                    or c and not self.silence(r, c) and self.facts(r, c["reading"]) is not None and not broken or self.busy("use skill", r["id"]) or any(True for _ in self.skills_for(r))):
                continue
            kind = self.state.get("kind", kid)
            spent, waiting = kind["spent"] or 0.0, (r["deadline"] or 0) > time()
            patience = self.patience(brief.known) * (3 if (r["need"] or {}).get("settle") else 1)
            if brief.known >= 4 and spent < patience and not leaving and not broken and not self.unreadable(r) and (waiting or self.restless()):
                continue
            yield Work("ask", r["id"], lambda _, r=r, k=kind, b=brief: self.pose(r, self.diagnose(r, k, b)), worth=1.0, chance=0.9)

    def unsure(self, request, c, answers, sure, how):
        """A method exists, but the evidence behind it is thin, or this request lies outside it. If all there is is a rule with exceptions, say what is missing for a better one."""
        brief = self.brief(c["kind"])
        n = brief.known
        if c["status"] == "fallible":
            right, cases = self.record_of(c)
            text = (f"The commonest answer so far is {answers[0][:80]!r}. Going by the commonest of the others, {right:.0f} of the {cases:.0f} known cases would have been guessed right, so all I could give you is a guess." if self.blind(c) else
                    f"My best rule so far got {right:.0f} of the {cases:.0f} cases right that it was tested on, so I would not rely on its answer here: {answers[0][:80]!r}.")
            gap = self.diagnose(request, self.state.get("kind", c["kind"]), brief) if n >= 4 and brief.goals is not None else {"type": "knowledge", "detail": "", "wanted": {"examples": max(6, n)}}
            return {**gap, "detail": f"{gap['detail']} {text}".strip()}
        if how:
            return {"type": "knowledge", "detail": f"I have a method for this kind of request, but I cannot rely on it for yours, because {'; '.join(how)}.",
                    "wanted": {"examples": 4, "similar": True}}
        if len(answers) > 1:
            text = f"Two rules fit everything you have shown me, and they disagree on your request: {answers[0][:80]!r} or {answers[1][:80]!r}."
        else:
            text = f"I have a rule that fits all {n} examples, but I am only {sure:.0%} sure of it, because so few examples could fit by coincidence."
        return {"type": "knowledge", "detail": text, "wanted": {"examples": max(6, n), "choices": answers[:4] if len(answers) > 1 else None}}

    def diagnose(self, request, kind, brief):
        """Name what is missing: knowledge, representation, reasoning or capability."""
        n = brief.known
        if n < 4:
            detail = "I have not met this kind of request before." if not n else f"I have {n} worked example{'s' * (n != 1)} of this kind of request, too few to tell its rule from a coincidence."
            faults = (request["basis"] or {}).get("skill faults") or {}
            detail += "".join(f" I tried the skill {name}, and it said: {why}" for name, why in list(faults.items())[-2:])
            fits = mechanisms.near(request["text"], request["need"] or {}) if not n else None
            if fits and fits[0] not in faults and fits[2]:
                detail += f" If the skill “{fits[1]}” is what you need, send me its data: {', '.join(fits[2][:6])}. If not:"
            return {"type": "knowledge", "detail": detail, "wanted": {"examples": 10 - n, "skill": fits and fits[0]}}
        found, c = self.findings(kind["id"]), self.ability(kind["id"])
        if found.get("fault"):
            return self.broken(found["fault"])
        silence, wrong = c and self.silence(request, c), {a.strip() for q, a in brief.denied if q == request["text"]}
        if wrong and c:
            return {"type": "knowledge", "detail": self.exception(c, wrong), "wanted": {"examples": 4, "similar": True}}
        if silence and c["anew"]:
            return {"type": "knowledge", "detail": f"Each request of this kind shows cases of its own, and I learn its rule from them. With yours that did not work: {silence['why']}. "
                                                   "If you can, ask again with more cases in the request.", "wanted": {"inside": True}}
        if silence and not silence["fact"] and c["status"] != "fallible":
            return {"type": "knowledge", "detail": f"My method for this kind of request is right in every known case, but it has no result for yours: {silence['why']}. "
                                                   "If yours has a right answer as it stands, my rule is not the whole story.", "wanted": {"examples": 4, "similar": True}}
        if not brief.goals:
            return {"type": "representation", "detail": "I cannot bring these requests into one structure, so I cannot compare them with each other.", "wanted": {"examples": n}}
        if self.unreadable(request):
            return {"type": "representation", "detail": "I know this kind of request, but yours is laid out differently from every example, so I cannot tell what each part of it means. "
                                                        f"One I can read: “{brief.train[0][0][:200]}”", "wanted": {"examples": 4}}
        seen, goal = {}, brief.goals[0][1]
        for r in range(goal.known):
            key = tuple(goal.columns[c][r] for c in goal.names)
            if key in seen and seen[key] != goal.out[r]:
                return {"type": "representation", "detail": "Two requests that read the same to me have different answers. Something that matters is not in what I am reading.", "wanted": {"examples": 4}}
            seen[key] = goal.out[r]
        if found.get("lacking"):
            return {"type": "knowledge", "detail": f"These requests are carried out step by step. I still have to work out what these steps do: {'; '.join(found['lacking'][:6])}.",
                    "wanted": {"examples": n, "about": found["lacking"][:6]}}
        lacking = self.unknown_entries(goal)
        if lacking:
            return {"type": "knowledge", "detail": f"I found the rule, but it depends on facts I have not seen: {', '.join(map(str, lacking[:12]))}.", "wanted": {"examples": n, "about": lacking[:12]}}
        if found.get("guesses"):
            return {"type": "knowledge", "detail": "I have a rule that fits every example, but it is longer than the evidence supports. More examples would confirm or break it.", "wanted": {"examples": n}}
        if (found.get("partial") or 0) >= 0.3:
            return {"type": "reasoning", "detail": f"One rule explains {found['partial']:.0%} of the examples. The others follow a rule I have not found.", "wanted": {"examples": n}}
        return {"type": "capability", "detail": f"No combination of the operations I have reproduces the examples yet, in {found.get('goals', 0)} ways of taking them apart.", "wanted": {"examples": n}}

    @staticmethod
    def unknown_entries(goal):
        """Things whose values the examples leave open, when amounts add up but do not settle."""
        from .latent import unsettled
        from .tactics import is_list
        if goal.kind in ("int", "dec"):
            for name in goal.names:
                kind = goal.kinds[name]
                if is_list(kind) and (kind[1] == "str" or isinstance(kind[1], tuple) and kind[1][0] == "tup" and "str" in kind[1][1:]):
                    found = unsettled(goal, ("var", name), kind[1])
                    if found:
                        return found
        return []

    def pose(self, request, gap):
        """Tell the person what is missing, unless they have stopped the request or it has been answered meanwhile."""
        if (request["need"] or {}).get("inner"):
            return self.let_go(request, gap)
        need = gap.get("wanted") or {}
        wanted = max(2, min(40, need.get("examples", 6))) if gap["type"] != "fault" and not need.get("inside") else 0
        about = " like this one" if need.get("similar") else " that include it" if len(need.get("about") or ()) == 1 else " that include them" if need.get("about") else ""
        with self.state.together():
            if self._request(request["id"])["status"] not in ("open", "waiting"):
                return False
            text = gap["detail"] if not wanted else gap["detail"] + f" Please show me about {wanted} {'worked' if not request['kind'] or self.brief(request['kind']).known < 4 else 'more worked'} examples{about}: the request and its right answer."
            self.state.db.execute("UPDATE question SET status='answered' WHERE request=? AND status='open'", (request["id"],))
            self.state.add("question", kind=request["kind"], request=request["id"], gap=[gap["type"]], text=text, body=gap.get("wanted"), status="open")
            self.state.set("request", request["id"], status="waiting", change={"missing": gap["detail"], "type": gap["type"]})
        return True

    # ================================================== existing skills

    def skills_for(self, request):
        """Skills that can take this request as it stands and have not yet been tried on it."""
        if not self.state.count("evidence", "kind=? AND valid=1", (request["kind"],)):
            tried = (request["basis"] or {}).get("skills tried") or []
            yield from (offer for offer in mechanisms.offers(request["text"], request["need"] or {}, self.state) if offer[0] not in tried)

    def using_skills(self):
        """Coordination: put the project's other mechanisms to work when one fits the request."""
        for r in self.each(self.queue("AND kind IS NOT NULL", 12)):
            if self.busy("use skill", r["id"]):
                continue
            for name, arguments, score in list(self.skills_for(r))[:1]:
                task = {"do": "native", "skill": name, "arguments": arguments, "seconds": 60, "public": bool((r["need"] or {}).get("public"))}
                yield Work("use skill", r["id"], lambda out, r=r, name=name: self.skill_done(r, name, out), task, 3.0, 2.0, score, stage=name)

    def skill_done(self, request, name, out):
        result = out["result"]
        with self.state.together():
            request = self._request(request["id"])
            if request["status"] not in ("open", "waiting"):
                return False                            # the person stopped it while this ran
            basis = request["basis"] or {}
            self.answer(request, result["summary"], {**{k: basis[k] for k in ("skill faults",) if k in basis}, "skills tried": (basis.get("skills tried") or []) + [name],
                                                     "skill": name, "data": result["data"], "sources": result["sources"], "limitations": result["limitations"]},
                        None, None, "Another skill answered this. I had no worked examples to compare it with.")
            self.state.set("request", request["id"], success={"judged by": ["the checks built into the skill", "your report of what was right"]})
        return True

    def skill_failed(self, rid, name, why):
        """The next skill that fits gets its turn. If none is left, the person hears what went wrong."""
        with self.state.together():
            basis = self._request(rid)["basis"] or {}
            self.state.amend("request", rid, "basis", **{"skills tried": (basis.get("skills tried") or []) + [name],
                                                         "skill faults": {**(basis.get("skill faults") or {}), name: why.split(": ", 1)[-1][:300]}})

    # ================================================== recovering

    def contradicted(self, capability, request):
        """An answer was wrong. The rule loses its standing, everything resting on it is in doubt, and the search opens again."""
        if capability["anew"]:              # judged by its record, not by one case
            c = self.state.get("capability", capability["id"])
            if c["wrong"] < 4 or c["right"] >= c["wrong"]:
                return
        self.demote(capability, "contradicted by a reported outcome", request["id"])

    def suspect(self, kid, but=""):
        """Every unconfirmed answer of this kind is in doubt, including those given by earlier versions of the rule."""
        self.state.db.execute("UPDATE request SET status='recheck' WHERE kind=? AND capability IS NOT NULL AND status='delivered' AND id!=?", (kid, but))

    def demote(self, capability, why, but=""):
        """A method was wrong. It stays in service, now called fallible, until something explains the known cases in fewer words.

        A few bad reports in a row say little, so all that is known decides, whatever order it came in. The
        search opens again, and the rivals that explained as much as the method did are examined next, as is
        the commonest answer, which any rule with exceptions has to beat. Only a method that is hardly ever
        right, or one that found a new rule for each case, is withdrawn at once. What entered service with
        one case in five has to fall well below that to leave, or chance alone would throw it out.
        """
        with self.state.together():
            c = self.state.get("capability", capability["id"])
            if c["status"] not in SERVING:
                return
            standing, usual = "withdrawn" if c["anew"] or self.rate(c) < FAINT / 2 else "fallible", self.usual(c)
            self.state.set("capability", c["id"], status=standing, rivals=[], note=why)
            rows = [(program, size, c["how"]) for program, size in c["rivals"] or []]
            if usual and usual != unpack(c["program"]) and not self.state.count("capability", "kind=? AND status='candidate'", (c["kind"],)):
                rows.append((usual, bits(usual), ["approximation"]))
            for program, size, how in rows:
                self.state.add("capability", kind=c["kind"], status="candidate", program=program, form=c["form"], reading=c["reading"],
                               how=how, bits=size, evidence=c["evidence"], passed=0, tested=0, anew=0, seen=0)
        self.flag(c["kind"], "improve")
        self.state.event(standing, c["id"], observed={"why": why, "record": self.record_of(c)})
        if c["status"] == "fallible":
            return                                              # already known to be wrong sometimes, so nothing else changes
        self.state.set("kind", c["kind"], spent=0.0)
        self.suspect(c["kind"], but)
        if c["record"]:
            from ..continuum.journal import Journal
            try:
                j = Journal(self.state.project)
                j.begin("withdrawal", capability=capability["id"])
                with j.db.tx():
                    j.invalidate(capability["record"])
            except Exception as error:
                self.state.event("journal fault", capability["id"], observed={"error": str(error)[:300]})

    def rechecking(self):
        """Recovery: answers that rested on a rule since found to be wrong are worked out again, as soon as there is a better one."""
        for r in self.each(self.state.find("request", "status='recheck' AND EXISTS(SELECT 1 FROM capability c WHERE c.kind=request.kind AND c.status IN ('qualified','provisional'))", limit=12)):
            c = self.ability(r["kind"])
            if self.behind(c) or self.busy("recheck", r["id"]):
                continue
            facts = self.facts(r, c["reading"])
            if facts is None:
                yield Work("recheck", r["id"], lambda _, r=r: self.doubt(r, "the better one cannot read your request"), worth=0.8, chance=0.9)
            else:
                yield Work("recheck", r["id"], lambda out, r=r, c=c, facts=facts: self.deliver(r, c, facts, out), self.application(c, facts), 0.3, 0.8, 0.9, short=not c["anew"])

    # ================================================== improving

    def library(self):
        count = self.state.count("operation", "status='active'")
        if self.lib is None or self.lib[0] != count:
            self.lib = (count, *self.state.library())
        return self.lib[1], self.lib[2]

    def precedents(self, kid, spoken, most=24):
        """Methods proved on other kinds of request, those with the most similar wording first, as drafts for this one."""
        count = self.state.count("capability", "status='qualified'")
        if self.proofs is None or self.proofs[0] != count:
            words = {k["id"]: set(k["words"] or ()) for k in self.state.find("kind")}
            held = {}
            for c in self.state.find("capability", "status='qualified' AND reading IS NOT NULL"):
                kinds = {n: k for n, k, _ in U.Meaning.load(c["reading"]).shape or ()}
                held[c["kind"]] = (c["kind"], words.get(c["kind"], set()), (kinds, U.thaw(c["form"]).kind, unpack(c["program"])))
            for p in self.state.memo("inherited") or ():
                gives = unpack(p["gives"]) if "gives" in p else U.thaw(p["form"]).kind              # a project begun by an earlier version keeps the form it was given
                held[len(held)] = ("", set(), ({n: unpack(k) for n, k in p["kinds"].items()}, gives, unpack(p["program"])))
            self.proofs = (count, list(held.values()))
        mine = set(spoken or ())
        near = sorted((p for p in self.proofs[1] if p[0] != kid), key=lambda p: -len(p[1] & mine) / (1 + len(p[1] | mine)))
        return [p[2] for p in near[:most]]

    def came_close(self, kid, most=6):
        """Rules that came close for this very kind of request, best record first. What is wrong with them is often one part."""
        held = self.state.find("capability", "kind=? AND status IN ('fallible','withdrawn','rejected') AND NOT anew", (kid,), "seq DESC", 40)
        return sorted((c for c in held if not self.blind(c)), key=lambda c: (c["status"] != "fallible", -self.rate(c)))[:most]

    def drafts(self, brief):
        """The rules that came close, in the quantities of the reading the search goes by."""
        held = [(U.thaw(c["form"]).kind, brief.drafts.get(c["id"]) or c["reading"] == brief.reading and unpack(c["program"])) for c in self.came_close(brief.kind)]
        return [(kind, program) for kind, program in held if program]

    def restless(self):
        """Is self-directed work allowed right now?"""
        return monotonic() - self.active_at < self.idle

    def yielding(self):
        """Another project sharing these workers has someone waiting."""
        return bool(self.crew) and self.crew.wanted(self.owner)

    def improving(self):
        """Learning, meta-learning and knowledge: get better at the work itself while no one is waiting."""
        if not self.restless() or self.yielding():
            return
        base = self.base()
        if self.fresh["programs"] >= 2 and not self.busy("compress", "library"):
            programs = [(c["kind"], unpack(c["program"])) for c in self.state.find("capability", "status='qualified'")]
            yield Work("compress", "library", self.compressed, {"do": "compress", "programs": programs, "seconds": 5, **base}, 1.0, 0.05)
        rehearsed = self.practice >= PRACTICE
        if (self.fresh["lessons"] >= 600 or rehearsed and self.fresh["solved"]) and not any(w.action == "tune" for w in self.running.values()):
            first = self.state.policy(1)
            prior = first["body"] if first and (first["report"] or {}).get("source") == "seed" else None
            yield Work("tune", "fit", self.fitted_policy, {"do": "fit", "lessons": self.state.lessons(PRACTICE), "prior": prior, "seconds": 30, "exam": 24,
                                                           "seed": self.rng.randrange(10 ** 9), "memory": self.remembered(), **base}, 6.0, 0.3)
        if not rehearsed and sum(w.action == "practise" for w in self.running.values()) < max(1, self.crew.size - 1):
            seed = self.rng.randrange(10 ** 9)
            yield Work("practise", f"set {seed}", self.practised, {"do": "practise", "seed": seed, "seconds": 3, "memory": self.remembered(), **base}, 3.0, 0.05)

    def remembered(self):
        """Inputs of real requests, replayed as raw material for practice."""
        out = []
        for brief in list(self.briefs.values()):
            if brief.goals:
                g = brief.goals[0][1]
                keep = [n for n in g.names if g.costs.get(n, 2) < 7][:4]
                if keep and g.size >= 6:
                    out.append(({n: g.kinds[n] for n in keep}, {n: g.columns[n][:24] for n in keep}))
        return self.rng.sample(out, min(12, len(out)))

    def practised(self, out):
        self.take_lessons(out["lessons"])
        return out["solved"] >= 0.5 * max(1, out["tried"])

    def fitted_policy(self, made):
        """A new judgement of what operations are worth is adopted only if it beats the present one on the same goals and clock.

        Which approach to try has been examined already, on kinds of request it was not learned from, so both sides use it.
        """
        self.fresh["lessons"] = self.fresh["solved"] = 0
        policy, goals, version = self.state.policy(), self.solved() + made["goals"], self.state.count("policy") + 1
        old = {"do": "trial", "goals": goals, "seconds": 0.6, **self.base(), "policy": made["present"], "version": f"{self.name}:{version}:present"}
        new = {**old, "policy": made["policy"], "version": f"{self.name}:{version}"}
        box = {}

        def compare(which, out):
            box[which] = out
            if len(box) < 2:
                return True if out is not None else None
            if None in box.values():        # someone came in meanwhile, so the comparison is made another time
                self.fresh["lessons"] = max(self.fresh["lessons"], 600)
                return None
            a, b = box["old"], box["new"]
            better = sum(x[0] for x in b) - sum(x[0] for x in a)
            faster = sum(x[1] for x in b) / max(1e-9, sum(x[1] for x in a))
            gate = recovery(policy["version"] if policy else 0, len(goals) >= 10)
            adopted = (better > 0 or better == 0 and faster < 0.97) and gate["open"]
            report = {"goals": len(goals), "solved before": sum(x[0] for x in a), "solved after": sum(x[0] for x in b), "time ratio": round(faster, 3), "approaches": made["approaches"]}
            changed = adopted or made["moved"]
            with self.state.together():
                if changed and policy:
                    self.state.set("policy", policy["version"], status="previous")
                self.state.add("policy", version=version, created=None, body=made["policy" if adopted or not changed else "present"], status="active" if changed else "rejected", report=report)
            self.state.event("judgement", str(version), observed={"adopted": adopted, **report})
            return adopted

        for which, task in (("old", old), ("new", new)):
            w = Work("tune", which, lambda out, which=which: compare(which, out), task, 0.6 * len(goals), 0.3, 0.6)
            w.started, limit = monotonic(), 3 * len(goals) + 30
            future = self.crew.submit(task, limit=limit, owner=self.owner) or self.crew.submit(task, short=True, limit=limit)
            if future is None:
                return False
            self.running[future] = w
            future.add_done_callback(lambda _: self._notify())
        return True

    def solved(self, most=12):
        """Real goals that have been met, with the words of their requests."""
        out = []
        for c in self.state.find("capability", "status='qualified'", order="seq DESC", limit=most):
            brief = self.briefs.get(c["kind"])
            if brief and brief.goals:
                out.append((brief.goals[0][1], (self.state.get("kind", c["kind"])["words"] or [])[:60]))
        return out

    def compressed(self, parts):
        """Name a shared piece of several proven programs so later programs can use it as one step."""
        self.fresh["programs"] = 0
        for name, names, body, gain, uses, form in parts:
            while self.state.get("operation", name):
                name = f"part{int(re.sub(r'[^0-9]', '', name) or 0) + 1}"
            self.state.add("operation", name=name, created=str(time()), form=[pack(form[0]), pack(form[1])], body=[list(names), pack(body)],
                           phrase=describe(body)[:300], uses=uses, status="active")
            self.state.event("part named", name, observed={"what": describe(body)[:300], "bits saved": round(gain, 1), "uses": uses})
        self.lib = None
        self.practice = 0 if parts else self.practice           # new parts are worth practising with
        return bool(parts)

    # ================================================== looking inside

    def recent(self, count=20):
        out = []
        for r in self.state.find("request", self.state.ASKED, order="seq DESC", limit=count):
            v = self.view(r["id"])
            out.append({"id": r["id"], "text": r["text"][:2000], "answer": v["answer"][:2000] if v["answer"] is not None else None,
                        **{k: v[k] for k in ("status", "confidence", "verified", "question")}, **{k: (v["basis"] or {}).get(k) for k in ("standing", "skill")}})
        return out

    def overview(self):
        s = self.state
        policy = s.policy() or {}
        return {"running": {"code": CODE, "workers": self.crew.size if self.crew else self.size, "study seconds": self.idle},
                "started from": (s.memo("endowed") or {}).get("seed", NOTHING),
                "requests": {k: s.count("request", f"status=? AND {s.ASKED}", (k,)) for k in ("open", "waiting", "delivered", "confirmed", "refuted", "recheck", "stopped")},
                "kinds": s.count("kind"), "examples": s.count("evidence", "valid=1"),
                "capabilities": {k: s.count("capability", "status=?", (k,)) for k in ("qualified", "provisional", "fallible", "withdrawn", "rejected", "replaced")},
                "shared parts": [{"name": o["name"], "what": o["phrase"], "uses": o["uses"]} for o in s.find("operation", "status='active'", order="created")],
                "judgement": {"version": policy.get("version", 0), "report": policy.get("report")}, "trust": [round(w, 3) for w in self.weights],
                "forecast error": round(self.brier(), 3), "slowest steps": {k: round(v, 3) for k, v in sorted(list(self.slowest.items()), key=lambda t: -t[1])[:5]}, "functions": self.field.report(), "recent": self.recent(),
                "experience": self.thinking.experience.told(), "gates": self.last_gates, "working on": [self.telling(w) for w in list(self.running.values())], "to think over": self.thinking.experience.owed()}

    def telling(self, work):
        """A line a person can read about a piece of work in progress."""
        kind = self.state.get("kind", work.subject) if len(str(work.subject)) == 32 else None
        done = {"attempt": "looking for a method", "explore": "exploring without its learned habits", "read": "reading requests", "qualify": "testing methods",
                "audit": "checking a method against new evidence",
                "deliver": "working out an answer", "practise": "practising on problems it set itself", "tune": "testing a new search judgement",
                "compress": "looking for parts that methods share", "recheck": "reworking an earlier answer", "use skill": "using another skill",
                "understand": "understanding what is wanted", "look up": "looking it up", "compute": "writing and running a program", "apply skill": "using one of its skills", "compose": "writing an answer",
                "hypothesize": "writing down the rule behind the examples as a program", "follow examples": "working it out together with some of your examples whose answers are known", "apply rule": "using a program it wrote", "reflect": "thinking over a mistake", "lay out": "writing down which numbers the right answer rests on", "tell apart": "finding out what made the difference between two programs", "standing orders": "going the way that worked before", "mend": "putting faults right by a program",
                "check": "checking the answer against what you want", "reconsider": "finding another way",
                "build": "writing the code and trying it out", "opinion": "working it out a second time, step by step", "think": "thinking it through at length", "prove": "testing the result against what you asked for", "read back": "reading the result back against the page it stands on", "read order": "reading again what you asked me to do if I am not sure", "read limits": "reading off your request how long the answer may be", "work out": "working it out from what your request itself says", "use tool": "using a tool it made earlier", "explore world": "trying out how this world works", "make tool": "making a tool from what worked", "try tool": "trying out a new tool on requests it was not made from",
                "survey": "looking at what the files hold", "set a target": "settling how the results will be measured, before there are any", "calibrate": "checking whether the measure notices results that were spoiled on purpose", "compare": "holding the results of two methods against each other", "join": "letting every case keep the best result it has had", "take apart": "taking the work apart", "write part": "writing one function of the program", "decide": "finding out which of two is right", "carry out": "writing the program for the whole work, running it and mending it", "report": "writing down what came of it"}
        return (work.now or done.get(work.action, work.action)) + (f": {kind['title']}" if kind else "")
