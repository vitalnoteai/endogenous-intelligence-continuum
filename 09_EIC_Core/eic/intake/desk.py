"""The front door: who is asking, which case it belongs to, what it rests on, and handing it to the foundation.

Everything is kept in the foundation's one record. A request, each file, each thing a file shows, each fact and the goal
are claims, and each rests on the ones it was made from. So when a file is replaced, what was drawn from it falls, the
goal and the design made from it fall with it, and what rests on other sources stands.
"""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
import hashlib
import hmac
import json
import re

from ..foundation.record import Stale, now
from . import files, passages
from .form import Evidence
from .understand import ADOPTED, EVIDENCE, REQUEST, Source, fits, understand


class NotAllowed(PermissionError):
    """The instruction did not come through the owner's own channel, or is about someone else's case."""


@dataclass(frozen=True)
class Instruction:
    """What a person says, sealed with their key. The seal covers the words, the files, the answers and the case and
    revision meant, so none of them can be changed on the way, and an old one cannot be used again."""
    owner: str
    words: str = None             # None leaves the words of the case as they are
    case: str = None              # None: a new request, or one that is found again by its content
    revision: int = None          # the revision the person was looking at
    files: tuple = ()             # (name, version, adopted, observed_at, valid_to, rights, copy_of)
    drop: tuple = ()              # names of files that no longer count
    answers: tuple = ()           # (question id, answer)
    zone: str = None
    at: str = None
    seal: str = ""

    def body(self):
        return json.dumps({k: v for k, v in asdict(self).items() if k != "seal"}, sort_keys=True).encode()


def _named(f):
    return (f.name, f.version, f.adopted, f.observed_at, f.valid_to, f.rights, f.copy_of)


def sealed(key, owner, words=None, attached=(), answers=None, at=None, **more):
    """An instruction as the owner's own channel makes it. Only something that holds the key can."""
    i = Instruction(owner, words, files=tuple(_named(f) for f in attached), answers=tuple(sorted((answers or {}).items())), at=at or now(), **more)
    return replace(i, seal=hmac.new(key, i.body(), hashlib.sha256).hexdigest())


def same(words):
    """Words with only their spacing evened out, to tell a request that comes back."""
    return re.sub(r"\s+", " ", words or "").strip()


def details(v):
    """A file apart from its name. Whether it is the request or only evidence is part of what was asked."""
    return [v[k] for k in ("version", "adopted", "observed_at", "valid_to", "rights", "copy_of")]


def _details(f):
    return details(dict(version=f.version, adopted=f.adopted, observed_at=f.observed_at, valid_to=f.valid_to, rights=f.rights, copy_of=f.copy_of))


def content(words, files):
    return hashlib.sha256(json.dumps([same(words), sorted(files, key=repr)]).encode()).hexdigest()


class Desk:
    def __init__(self, eic, keys, read=files.read):
        """keys: owner -> secret key, held by whatever signs people in. read: how a file is read, in its own process."""
        self.eic, self.keys, self._read = eic, dict(keys), read

    # ---- finding a case

    def _own(self, owner, id):
        row = self.eic.record.db.execute("SELECT owner FROM cases WHERE id=?", (id,)).fetchone()
        if row is None or row["owner"] != owner or not id.startswith("intake "):
            raise NotAllowed("there is no such case for this person")        # the same words whether it exists or not
        return self.eic.record.open(id)

    def find(self, owner, words=None, attached=()):
        """This person's cases with the same words and files, and then those that share either. Nobody else's are mentioned."""
        versions, sent, out = {f.version for f in attached}, [_details(f) for f in attached], []
        for row in self.eic.record.db.execute("SELECT id FROM cases WHERE owner=? AND id LIKE 'intake %' ORDER BY rowid", (owner,)).fetchall():
            case = self.eic.record.open(row["id"])
            held = case.value("request")
            kept = [details(c.value) for c in case.claims() if c.name.startswith("source:")]
            have = {k[0] for k in kept}
            if words is not None and content(held["words"], kept) == content(words, sent):
                out.append((0, dict(case=case.id, revision=held["revision"], why="the same words and the same files")))
            elif words is not None and same(words) and same(held["words"]) == same(words):
                out.append((1, dict(case=case.id, revision=held["revision"], why="the same words, with other files or other details about them")))
            elif have & versions:
                out.append((2, dict(case=case.id, revision=held["revision"], why="it uses a file sent now")))
        return [x for _, x in sorted(out, key=lambda x: x[0])]

    # ---- receiving

    def receive(self, instruction, attached=()):
        """Take in a request, a change to one, or answers. Returns what `state` says, and whether the case was there before."""
        i = instruction
        key = self.keys.get(i.owner)
        if key is None or not hmac.compare_digest(hmac.new(key, i.body(), hashlib.sha256).hexdigest(), i.seal):
            raise NotAllowed("this did not come through the owner's channel")
        if tuple(_named(f) for f in attached) != tuple(map(tuple, i.files)):
            raise NotAllowed("the files are not the ones the owner sent")
        if len({f.name for f in attached}) != len(attached) or any(f.name == REQUEST for f in attached):
            raise ValueError("every file needs a name of its own")
        alike = []
        if i.case is None:
            alike = self.find(i.owner, i.words or "", attached)
            if alike and alike[0]["why"] == "the same words and the same files" and i.zone in (None, self._own(i.owner, alike[0]["case"]).value("request")["zone"]):
                return self.state(i.owner, alike[0]["case"]) | dict(returning=True, alike=alike[1:])
            if self.eic.record.db.execute("SELECT 1 FROM claims WHERE name='request' AND value LIKE ?", (f'%"{i.seal}"%',)).fetchone():
                raise Stale("this instruction was already taken in, and its case has changed since")
            case, old = None, dict(revision=0, words="", answers={}, zone=None)
        else:
            case = self._own(i.owner, i.case)
            old = case.value("request")
            if i.revision != old["revision"]:
                raise Stale(f"{i.case} is at revision {old['revision']}, not {i.revision}")
        asked = {q["id"]: q for q in case.value("intake")["questions"]} if case else {}
        for id, answer in i.answers:
            if id not in asked or not fits(asked[id], answer):
                raise ValueError(f"{answer!r} does not answer an open question" + (f': {asked[id]["says"]}' if id in asked else ""))
        read = {f.name: self._read(f) for f in attached}          # slow, and outside the record's lock
        with self.eic.record.together():
            if case is None:
                case = self.eic.record.open(self._new(i, attached), i.words or "", i.owner)
            elif case.value("request")["revision"] != old["revision"]:
                raise Stale(i.case)                               # someone changed it while the files were being read
            for name in i.drop:
                case.withdraw(f"source:{name}", "the owner took this file out")
            case.learn("request", dict(words=old["words"] if i.words is None else i.words, revision=old["revision"] + 1,
                                       answers=old["answers"] | dict(i.answers), zone=i.zone or old["zone"], at=i.at if i.words is not None or not old["revision"] else old["at"], seal=i.seal),
                       "measured", f"owner:{i.owner}")
            for f in attached:
                case.learn(f"source:{f.name}", dict(name=f.name, version=f.version, adopted=f.adopted, observed_at=f.observed_at, valid_to=f.valid_to,
                                                    rights=f.rights, copy_of=f.copy_of, read=read[f.name]), "measured", f"file:{f.name}")
            self._work_out(case, i.owner)
        return self.state(i.owner, case.id) | dict(returning=False, alike=alike)

    def _new(self, i, attached):
        """A name for the case that says nothing of its content, and does not run into another."""
        base = hashlib.sha256((i.owner + "\0" + content(i.words, [_details(f) for f in attached])).encode()).hexdigest()[:16]
        n = self.eic.record.db.execute("SELECT COUNT(*) FROM cases WHERE id LIKE ?", (f"intake {base}%",)).fetchone()[0]
        return f"intake {base}" + (f" {n + 1}" if n else "")

    def _sources(self, case):
        """The request and every standing file, with copies traced to the one they were made from."""
        held = case.value("request")
        out, origin, texts = [Source("request", REQUEST, passages.typed(held["words"]), origin="request", version=str(held["revision"]))], {}, {}
        kept = {c.value["name"]: c.value for c in case.claims() if c.name.startswith("source:")}
        for name, v in kept.items():
            found, problems = passages.of(v["read"])
            print_ = re.sub(r"\W+", "", "".join(p.text for p in found)).lower()
            origin[name] = texts.setdefault(print_, name) if print_ else name      # the same content under another name or form
            out.append(Source(name, ADOPTED if v["adopted"] else EVIDENCE, found, [*v["read"].get("unsupported", ()), *problems], refused=v["read"].get("refused"), version=v["version"], notes=v["read"].get("notes", ())))
        for name, v in kept.items():
            seen = {name}
            while v["copy_of"] in kept and v["copy_of"] not in seen:
                seen.add(v["copy_of"])
                v = kept[v["copy_of"]]
            if v["name"] != name:
                origin[name] = origin[v["name"]]
        for s in out[1:]:
            s.origin = origin[s.name]
        return out

    def _work_out(self, case, owner):
        """Read everything that stands once more, and write down what now follows from what."""
        held, sources = case.value("request"), self._sources(case)
        u = understand(sources, held["answers"], owner, held["zone"], held["at"], held["revision"])
        by = {s.name: s for s in sources}
        upon = ["request"]
        for s, name in u.used:
            upon.append(self._show(case, by[name], s.passage))
        self._forget(case, u.facts)
        for name, found in u.facts.items():
            for value, source, origin, s in found:
                where = self._show(case, by[source], s.passage)
                twin = len({str(v[0]) for v in found if v[2] == origin}) > 1            # copies that do not say the same are kept apart
                case.learn(f"fact:{name}", value, "measured", f"origin:{origin}" + (f" as read in {source}" if twin else ""), [where])
        case.learn("goal", asdict(u.goal), "inferred", "intake", list(dict.fromkeys(upon)))
        case.learn("intake", dict(questions=[asdict(q) for q in u.questions], unread=u.unread, set_aside=u.set_aside, cannot=u.cannot, not_made=u.not_made,
                                  assumptions=u.assumptions, supported=u.supported,
                                  notes=[dict(source=s.name, says=n) for s in sources for n in s.notes],
                                  read=[dict(form=s.form, means=s.args, strength=s.strength, span=s.span()) for s, _ in u.used],
                                  unsupported=[dict(source=s.name, refused=s.refused) if s.refused else dict(source=s.name, **p) for s in sources for p in ([None] if s.refused else s.problems)]),
                   "inferred", "intake", ["goal"])
        if u.supported:           # the same claim EIC().ask makes, and it also rests on the goal, so it cannot outlive it
            case.learn("asked", u.description, "measured", "owner", ["goal", *(f"fact:{n}" for n in u.facts)])
        elif case.claims("asked"):
            case.withdraw("asked", "the request as it stands now is not fully understood")

    @staticmethod
    def _forget(case, facts):
        """Facts nobody gives any more fall. The ones that still stand on the same words are left exactly as they are."""
        for c in case.claims():
            if c.name.startswith("fact:"):
                given = {(json.dumps(v[0]), f"origin:{v[2]}") for v in facts.get(c.name[5:], ())}
                if (json.dumps(c.value), c.source.partition(" as read in ")[0]) not in given:
                    case.withdraw(c.name, "no longer given by any source in use")

    def _show(self, case, source, passage):
        """Keep one thing a source shows as evidence, and return the name of the claim."""
        if source.name == "request":
            return "request"
        v = case.value(f"source:{source.name}")
        id = f"{v['version'][:12]}:{hashlib.sha256(json.dumps(passage.places, sort_keys=True).encode()).hexdigest()[:10]}"
        e = Evidence(id, passage.text, source.name, v["version"], passage.places, v["observed_at"], v["valid_to"], v["rights"],
                     v["read"].get("method"), passage.sure, [source.origin] if source.origin != source.name else [],
                     [dict(read=passage.text[p.start:p.end], could_be=list(p.others), at=p.at, sure=p.sure, **({"note": p.note} if p.note else {}))
                      for p in passage.parts if p.others or p.sure < 0.8 or p.note])
        name = f"evidence:{source.name}:{id}"
        case.learn(name, asdict(e), "measured", f"file:{source.name}", [f"source:{source.name}"])
        return name

    # ---- looking, and going on

    def state(self, owner, id):
        """The case as it stands for its owner: goal, questions, what was not used and why, and effects still to be settled."""
        case = self._own(owner, id)
        held = case.value("intake")
        return dict(case=id, revision=case.value("request")["revision"], goal=case.value("goal"), description=case.value("asked"),
                    **held, evidence=[c.value for c in case.claims() if c.name.startswith("evidence:")], duties=self.eic.outside.duties(case))

    def support(self, owner, id, fact):
        """Who says so: one line for each separate source. Copies of one source are one line."""
        return [dict(value=c.value, source=c.source.removeprefix("origin:")) for c in self._own(owner, id).claims(f"fact:{fact}")]

    def pursue(self, owner, id, **how):
        """Let the foundation work on it. A request that is not fully understood goes back to the person instead."""
        now_ = self.state(owner, id)
        if not now_["supported"]:
            return dict(met=False, why="the request is not fully understood yet", answer=None, question=now_["questions"], unread=now_["unread"], cannot=now_["cannot"])
        return self.eic.pursue(id, **how)
