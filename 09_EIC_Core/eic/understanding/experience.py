"""What working with this user has shown: how often each reading was right, what was said before, what went wrong in use.

Nothing here changes the user's permanent settings. When the same answer keeps coming back it is offered as one, and the
user says yes or no. Everything is a claim in EIC's own case, so it can be read, traced and taken back.
"""
from datetime import date, timedelta
from functools import lru_cache
import json

from .application import Need
from .questions import BY_ID, PROFILE
from .words import HOME, content, meaning, near

BEFORE = 4                        # how many cases the starting record of a rule counts for at most
KEEP, LIKE = 180, 0.55            # days a remembered request counts, and how alike one has to be
HANGS = dict(receiver=("receiver", "level", "language", "operator", "access"), outcome=("outcome", "use", "form", "lasts"))      # what holds only as long as this stays the same
START = 6                         # how many cases a supplied starting chance counts for
AGAIN = 3                         # the same answer in this many requests is offered as a permanent setting
LASTING = {id for id, q in BY_ID.items() if q.section in {s[0] for s in PROFILE}} | {"level", "operator", "access", "fits", "bound", "lasts", "use"}


@lru_cache(1)
def starting():
    """rule -> [right, wrong] on the engineer's practice requests. See practice/understanding/score.py."""
    path = HOME / "track.json"
    return json.loads(path.read_text(encoding="utf-8"))["rules"] if path.exists() else {}


def _last(value):
    return value.lower().split()[-1:] if isinstance(value, str) else value


class Experience:
    def __init__(self, own, today=None):
        self.own, self.today = own, today or date.today()

    def _get(self, name, empty):
        return self.own.value(name) or empty

    def _put(self, name, value):
        self.own.learn(name, value, "measured", "experience")

    # ---- how far to trust a reading

    def trust(self, rule, start=None):
        """The chance that what this rule reads is right: its record in practice, counted lightly, and its record here.
        start: the chance the reader gives itself, for a rule without a record in practice. The user's word outweighs it."""
        if start is not None and rule not in starting():
            right, wrong = self._get("track", {}).get(rule, (0, 0))
            return round((BEFORE * start + right) / (BEFORE + right + wrong), 3)
        right, wrong = starting().get(rule, (0, 0))
        scale = min(1.0, BEFORE / (right + wrong)) if right + wrong else 0
        here = self._get("track", {}).get(rule, (0, 0))
        return round((1 + scale * right + here[0]) / (2 + scale * (right + wrong) + sum(here)), 3)

    def mark(self, rule, right):
        if rule:
            track = dict(self._get("track", {}))
            a, b = track.get(rule, (0, 0))
            track[rule] = [a + bool(right), b + (not right)]
            self._put("track", track)

    def usual(self, outcome, setting, value, chance):
        """What usually goes with an outcome: a starting guess, against what the user confirmed for that outcome so far."""
        count = {json.dumps(value): BEFORE * chance}
        whole = BEFORE
        for r in self._get("requests", []):
            if r["settings"].get("outcome", r.get("outcome")) == outcome and setting in r["settings"]:
                k = json.dumps(r["settings"][setting])
                count[k] = count.get(k, 0) + 1
                whole += 1
        best = max(count, key=count.get)
        return json.loads(best), round(count[best] / whole, 3)

    def start(self, setting, usual):
        """Starting chances of a setting, moved by what this user confirmed so far. The supplied ones count as a few cases."""
        seen = [v for r in self._get("requests", []) if isinstance(v := r["settings"].get(setting), str) and v in usual]
        return {k: (START * x + seen.count(k)) / (START + len(seen)) for k, x in usual.items()} if seen else usual

    def crowd(self, supplied):
        """How dear each further part is. It rises when the user keeps saying "not needed" and falls when parts turn out missing."""
        turned = self._get("needs", {}).values()
        failed, spared = sum(t[0] for t in turned), sum(t[1] for t in turned)
        return min(3 * supplied, max(supplied / 3, supplied * (START + spared) / (START + failed)))

    # ---- earlier requests

    def remember(self, id, text, confirmed, outcome=None):
        """Keep what the user confirmed about a request, by what the request is about."""
        kept = [r for r in self._get("requests", []) if r["id"] != id]
        if confirmed:
            kept.append(dict(id=id, about=content(text), settings=confirmed, outcome=outcome, at=self.today.isoformat()))
        self._put("requests", kept[-200:])

    def recall(self, text, id=None, now=None):
        """Settings that held for requests like this one: (setting, value, how alike, the request, its last day).
        now: what this request says itself. Where it goes to someone else or wants something else than the earlier one did, what
        hung on that is not carried over."""
        now = now or {}
        r, found = meaning(text), {}
        for old in self._get("requests", []):
            last = date.fromisoformat(old["at"]) + timedelta(KEEP)
            like = near(r, meaning(old["about"]))
            if old["id"] != id and last >= self.today and like >= LIKE:
                other = {h for on, hang in HANGS.items() if on in now and (was := old["settings"].get(on) or (old.get(on) if on == "outcome" else None))
                         and _last(was) != _last(now[on]) for h in hang}
                for k, v in old["settings"].items():
                    if k in other:
                        continue
                    if k not in found or like > found[k][1]:
                        found[k] = (v, like, old["id"], last.isoformat())
        return [(k, *v) for k, v in found.items()]

    def lasting(self, answered):
        """Answers that keep coming back and could become permanent settings: (setting, value, how often)."""
        seen = {}
        for r in self._get("requests", []):
            for k, v in r["settings"].items():
                if k in LASTING:
                    seen.setdefault(k, []).append(json.dumps(v, sort_keys=True))
        return [(k, json.loads(v[-1]), len(v)) for k, v in seen.items() if k not in answered and len(v) >= AGAIN and len(set(v[-AGAIN:])) == 1]

    # ---- outcomes

    def outcome(self, text, worked, failed_need="", note=""):
        """What happened when a result was used. A failure nobody had a need for becomes a need of its own."""
        if failed_need or worked:
            turned = dict(self._get("needs", {}))
            for id in ([failed_need] if failed_need else []):
                a, b = turned.get(id, (0, 0))
                turned[id] = [a + 1, b]
            self._put("needs", turned)
        if not worked and note and not failed_need:
            own = [n for n in self._get("own needs", []) if n["note"] != note]
            own.append(dict(note=note, about=content(text), hits=1 + sum(n["hits"] for n in self._get("own needs", []) if n["note"] == note)))
            self._put("own needs", own[-60:])

    def believed(self, need):
        """The user thinks this part was missing, but nothing they saw says so. It counts a fifth of a failure that was seen."""
        turned = dict(self._get("needs", {}))
        a, b = turned.get(need, (0, 0))
        turned[need] = [round(a + .2, 3), b]
        self._put("needs", turned)

    def summary(self):
        """What has been learned with this user, in numbers and words they can judge."""
        track = self._get("track", {})
        return dict(requests=len(self._get("requests", [])), readings_right=sum(t[0] for t in track.values()), readings_wrong=sum(t[1] for t in track.values()),
                    went_wrong=[n["note"] for n in self._get("own needs", [])], dimensions=[d["name"] for d in self.own.value("dimensions") or []])

    def forget(self):
        """The user takes back everything learned. Permanent settings are theirs and stay."""
        for name in {c.name for c in self.own.claims()}:
            self.own.withdraw(name, "forgotten at the user's request")

    def factor(self, need):
        """A need weighs more after it was the reason something failed, and less after the user said it was not needed."""
        failed, spared = self._get("needs", {}).get(need, (0, 0))
        return (1 + .5 * failed) / (1 + .5 * spared)

    def spared(self, need):
        """The user said a part was not needed after all."""
        turned = dict(self._get("needs", {}))
        a, b = turned.get(need, (0, 0))
        turned[need] = [a, b + 1]
        self._put("needs", turned)

    def needs(self, picture):
        """Needs EIC added itself from failures, where the request is like the one that failed."""
        r, out = meaning(str(picture.value("want") or picture.case.words)), []
        for n in self._get("own needs", []):
            like = near(r, meaning(n["about"]))
            if like >= LIKE:
                cost = min(.9, like * (1 - .5 ** n["hits"]) + .2)
                out.append(Need("learned: " + n["note"], 7, "An answer to what went wrong before: " + n["note"], "The same thing happens again", (),
                                lambda v, c=cost: c, "|".join(content(n["note"])[:4]), .06))
        return out
