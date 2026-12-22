"""What the request page and the settings page talk to. It holds no judgment of its own: everything goes to EIC's `Mind`.

Permanent settings and what was learned with the user live in one file, the requests of this workspace in another, both on
this computer. Nothing here calls a language model or any other service.
"""
from contextlib import contextmanager
import os
from pathlib import Path
import sys

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

sys.path.append(str(Path(__file__).resolve().parents[2] / "09_EIC_Core"))
from eic.foundation import EIC  # noqa: E402
from eic.foundation.record import Record  # noqa: E402
from eic.understanding import Mind, Refused  # noqa: E402
from eic.understanding.questions import PROFILE, QUESTIONS, SECTIONS  # noqa: E402

router = APIRouter(prefix="/api/understanding", include_in_schema=False)
PERMANENT = {s[0] for s in PROFILE}
OPEN = {"new"}                    # hangs on what a request asks for, so as a permanent setting it is always open
Id = Field(min_length=1, max_length=80)


class Said(BaseModel):
    text: str = Field(min_length=1, max_length=20000)


class Setting(BaseModel):
    id: str = Id
    value: object = None


class Suggestion(BaseModel):
    id: str = Id
    source: str = Id
    yes: bool


class Dimension(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    matters: bool = True


class Draft(BaseModel):
    text: str = Field(min_length=1, max_length=200000)


class Outcome(BaseModel):
    worked: str = Field(pattern="^(yes|partly|no)$")
    note: str = Field("", max_length=1000)
    need: str = Field("", max_length=1100)
    think: str = Field("", max_length=1000)


class Need(BaseModel):
    need: str = Field(min_length=1, max_length=1100)


class System(BaseModel):
    description: dict


def folder():
    base = Path(os.environ.get("EIC_STATE_DIR", Path.home() / ".eic" / "continuum")) / "understanding"
    base.mkdir(parents=True, exist_ok=True)
    return base


@contextmanager
def mind():
    """EIC's mind for one call. What does not fit is said in EIC's own words."""
    eic, base = EIC(str(folder() / "requests.sqlite")), Record(str(folder() / "all-work.sqlite"))
    try:
        yield Mind(eic, base, "This workspace")
    except Refused as err:
        raise HTTPException(422, str(err)) from None
    finally:
        eic.record.close()
        base.close()


def _question(q):
    options = [[name, [[x, x] for x in group]] for name, group in q.options] if q.kind == "pick" else \
        [[str(i), label] for i, label in enumerate(q.options, 1)] if q.kind == "scale" else [list(o) for o in q.options]
    return dict(id=q.id, section=q.section, permanent=q.section in PERMANENT, kind=q.kind, ask=q.ask, name=q.short, help=q.help, example=q.example, options=options, other=q.other,
                effect=q.effect, changes=q.changes, low=q.low, high=q.high, unit=q.unit,
                columns=[dict(id=n, name=label, options=[list(o) for o in opts], needed=need) for n, label, opts, need in q.columns])


@router.get("/questions")
def questions():
    return dict(sections=[dict(id=a, name=b, about=c, permanent=a in PERMANENT) for a, b, c in SECTIONS], questions=[_question(q) for q in QUESTIONS])


def _settings(m):
    base = m.setup.base
    return dict(answers=base.own(), asked=[*(q.id for q in base.asked()), *(q.id for q in QUESTIONS if q.id in OPEN)], suggested=base.proposals(), clashes=base.clashes(m.today), learned=m.experience.summary())


@router.get("/settings")
def settings():
    with mind() as m:
        return _settings(m)


@router.post("/settings")
def save(new: Setting):
    with mind() as m:
        m.setup.base.state({new.id: new.value})
        return _settings(m)


@router.post("/settings/suggestion")
def settle(word: Suggestion):
    with mind() as m:
        m.setup.base.settle(word.id, word.source, word.yes)
        return _settings(m)


@router.post("/settings/forget")
def forget():
    with mind() as m:
        m.experience.forget()
        return _settings(m)


@router.get("/requests")
def requests():
    with mind() as m:
        waiting = set(m.waiting())
        return [dict(id=r, title=m._title(r), waiting=r in waiting) for r in reversed(m.requests())][:50]


@router.post("/requests")
def hear(said: Said):
    with mind() as m:
        return m.view(m.hear(said.text))


def _on(path, model):
    """A step on one request that ends with the understanding as it then is."""
    def register(step):
        def call(id: str, word: model):
            with mind() as m:
                m.case(id)
                extra = step(m, id, word)
                return dict(m.view(id), **(extra or {}))
        router.add_api_route("/requests/{id}/" + path, call, methods=["POST"], name=path)
        return step
    return register


@router.get("/requests/{id}")
def view(id: str):
    with mind() as m:
        return m.view(id)


@router.get("/requests/{id}/brief")
def brief(id: str):
    with mind() as m:
        return dict(text=m.brief(id))


@_on("say", Said)
def say(m, id, word):
    m.hear(word.text, id)


@_on("correct", Setting)
def correct(m, id, word):
    m.correct(id, word.id, word.value)


@_on("answer", Setting)
def answer(m, id, word):
    if m.view(id)["question"] is None or m.view(id)["question"]["setting"] != word.id:
        raise Refused("That question is no longer open.")
    m.answer(id, word.value)


@_on("confirm", BaseModel)
def confirm(m, id, word):
    m.confirm(id)


@_on("offer", Suggestion)
def offer(m, id, word):
    m.picture(id).settle(word.id, word.source, word.yes)


@_on("dimension", Dimension)
def dimension(m, id, word):
    m.dimension(id, word.name, word.matters)


@_on("spare", Need)
def spare(m, id, word):
    m.spare(id, word.need)


@_on("rehearse", Draft)
def rehearse(m, id, word):
    m.rehearse(id, word.text)


@_on("outcome", Outcome)
def outcome(m, id, word):
    made = m.outcome(id, word.worked, word.note, word.need, word.think)
    return dict(new_dimension=made["name"]) if made else None


@_on("work", System)
def work(m, id, word):
    m.setup.attach(word.description)
    return dict(result=m.work(id, folder() / "checks.jsonl"))
