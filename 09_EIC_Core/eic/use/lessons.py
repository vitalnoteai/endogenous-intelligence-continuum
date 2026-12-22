"""What results that were really used have taught, and which open question would be worth the most to have answered.

A result holds only under certain conditions, and EIC cannot know from its own trials how often those are met outside.
Only people and instruments outside EIC can tell. Each result whose outcome is known adds one line: whether it worked,
and which conditions were seen to happen. From those lines comes how often each happens, and that decides whether the
next result is made or held back with it in mind.

An open question is worth what its answer could change. If no answer that can come would lead to another choice, it is
worth nothing, however little is known about it.
"""
from datetime import datetime, timedelta
from functools import lru_cache
import json

from ..foundation.modes import CANDIDATE, Run
from ..understanding.questions import BY_ID

USED, LESSON, OFF, RANKED = "used:", "lesson:", "off:", "open questions"
OTHER = "something nobody listed"                      # it failed, and nothing that was seen accounts for it
HAPPENS = dict(BY_ID["events"].options) | {OTHER: "Something nobody listed goes wrong"}
SEEN, NOT = 1, 4                                       # the starting guess: as if it had happened once in five uses
# How often something may happen before a result has to stand it, by the worst that can come of a wrong result.
# These numbers and the starting guess are the engineer's, and no outcome has confirmed them.
BEAR = dict(little=.5, waste=.3, loss=.1, injury=.02, many=.01)
AHEAD = 10                                             # answers looked ahead when one question is weighed
LASTS = 365                                            # days without another report after which a lesson is not used until it is seen again
UNSAID = .1                                            # nobody said how bad it would be


def bearable(worst):
    return BEAR.get(worst, UNSAID)


def chance(happened, of):
    return (SEEN + happened) / (SEEN + NOT + of)


def gain(happened, of, bear, more=1):
    """How much better the choice between standing it and living with it gets on average from `more` further uses.

    Living with it costs how often it happens. Making the result stand it costs `bear`. Every number of times it could
    turn up in those uses is weighed by its chance (the beta-binomial distribution).
    """
    a, b = SEEN + happened, NOT + of - happened
    weight, better = 1.0, 0.0                          # the chance of k times out of `more`, for k = 0 first
    for i in range(more):
        weight *= (b + i) / (a + b + i)
    for k in range(more + 1):
        better += weight * min((a + k) / (a + b + more), bear)
        weight *= (more - k) / (k + 1) * (a + k) / (b + more - k - 1) if k < more else 0
    return max(0.0, min(a / (a + b), bear) - better)


@lru_cache(4096)
def per_answer(happened, of, bear):
    """What one answer is worth when more may follow. A single one often cannot tip a choice that three together would tip,
    so the best average over the next few is taken. See practice/use_check.py for what that saves."""
    return max(gain(happened, of, bear, n) / n for n in range(1, AHEAD + 1))


class Lessons:
    def __init__(self, own, owner):
        self.own, self.owner = own, owner

    # ---- keeping

    def note(self, name, use, source):
        """Keep what became of one result in use, or with None take it back because it no longer holds. Whoever saw it is
        outside EIC."""
        if use is not None and (not source or source == "EIC"):
            raise ValueError("only something outside EIC can say what happened outside")
        held = self.own.claims(USED + name)
        if [(c.value, c.source) for c in held] == ([(use, source)] if use is not None else []):
            return ()
        run = Run(self.own, CANDIDATE)                 # in one step, and it can be taken back by name like anything EIC learned
        if held:
            run.own.withdraw(USED + name, "what was reported has changed")
        if use is not None:
            run.own.learn(USED + name, use, "measured", source)
        self._work_out(run.own)
        return run.finish(True, evidence=True).learned

    @staticmethod
    def _work_out(own):
        uses = [c for c in own.claims() if c.name.startswith(USED)]
        for what in HAPPENS:
            told = [(c.name, c.value["worked"] != "yes" and not any(c.value["saw"].values()) if what == OTHER else c.value["saw"].get(what), c.value["worked"])
                    for c in uses]
            told = [x for x in told if x[1] is not None]
            hit = [w for _, seen, w in told if seen]
            if told and own.value(OFF + LESSON + what) is not True:
                own.learn(LESSON + what, dict(happened=len(hit), of=len(told), failed_then=sum(w != "yes" for w in hit), review=Lessons._review(c.value for c in uses if c.name in {n for n, _, _ in told})), "inferred", "EIC", [n for n, _, _ in told])
            elif own.claims(LESSON + what):
                own.withdraw(LESSON + what, "nothing is known of it any more")

    @staticmethod
    def _review(uses):
        """The day after which this is too old to go by, counted from the last report it rests on."""
        return (max(datetime.fromisoformat(u["at"]) for u in uses) + timedelta(days=LASTS)).date().isoformat()

    def forget(self, what):
        """The owner does not want this lesson used. It stays away until the owner says otherwise."""
        if what not in HAPPENS:
            raise ValueError("there is no such lesson")
        with self.own.record.together():
            self.own.learn(OFF + LESSON + what, True, "measured", self.owner)
            self.own.withdraw(LESSON + what, "the owner does not want it used")

    # ---- using

    def known(self, mode):
        """{what can happen: how often it did, in how many uses}, as far as a run in this mode may read it."""
        own = Run(self.own, mode).own
        return {c.name[len(LESSON):]: c.value for c in own.claims() if c.name.startswith(LESSON)}

    def expected(self, mode, worst, today):
        """What a new result has to stand, going by earlier ones. Without a single time it happened, nothing is claimed.
        What nobody has seen again for too long is not used either. It stays on record."""
        return {k: v for k, v in self.known(mode).items() if k != OTHER and v["review"] >= today.isoformat() and v["happened"] and chance(v["happened"], v["of"]) >= bearable(worst)}

    def rank(self, mode, in_use):
        """The open questions, the one worth most first.

        in_use: for each result out in use of which nobody has said how it went, its name, the conditions it rests on and
        how bad a wrong result would be. How often a question will matter again is taken to be about as often as it
        has mattered until now.
        """
        known, out = self.known(mode), []
        uses = [c.value for c in self.own.claims() if c.name.startswith(USED)]
        rests = {k: [r for r in in_use if k in r["rests_on"] or k == OTHER] for k in HAPPENS}
        reach = {k: len(rests[k]) + sum(k in u["rests_on"] or k == OTHER for u in uses) for k in HAPPENS}

        def worth(k, worst, more=None):
            seen = known.get(k, dict(happened=0, of=0))
            at = seen["happened"], seen["of"], bearable(worst)
            return reach[k] * (gain(*at, more) if more else per_answer(*at))
        for r in in_use:
            on = [*r["rests_on"], OTHER]
            out.append(dict(ask="outcome", about=r["name"], conditions=list(r["rests_on"]), worth=round(sum(worth(k, r["worst"]) for k in on), 4)))
        for k, held in rests.items():
            if held:
                worst = min((r["worst"] for r in held), key=bearable)
                out.append(dict(ask="condition", about=k, says=HAPPENS[k], results=len(held), worth=round(worth(k, worst, len(held)), 4)))
        return sorted(out, key=lambda q: (-q["worth"], q["ask"], q["about"]))

    def save(self, ranked):
        """Keep the open questions with what EIC knows, so that they are there when it wakes."""
        if json.dumps(self.own.value(RANKED)) != json.dumps(ranked):
            run = Run(self.own, CANDIDATE)
            run.own.learn(RANKED, ranked, "inferred", "EIC")
            run.finish(True, evidence=True)


__all__ = ["Lessons", "HAPPENS", "OTHER", "bearable", "chance", "gain", "per_answer"]
