"""The one door into EIC, for people, HTTP clients and other models alike.

Say what you want. If the system does not know how, it says what is missing. Show it, and it goes
back to work on the same request. When the answer is wrong, say so, and it learns from that.
"""
import atexit
import binascii
import os
import re
from base64 import b64decode
from pathlib import PurePosixPath
from threading import Lock

from pydantic import Field, JsonValue, field_validator, model_validator

from ..contracts import Inputs, Result, Skill
from .mind import Mind
from .state import unfinished, used
from .workers import Crew

_minds, _crew, _lock = {}, [], Lock()


def mind(project):
    """The controller of one project, started on first use and kept for the life of the process."""
    with _lock:
        if project not in _minds:
            if not _crew:
                _crew.append(Crew(int(os.environ.get("EIC_WORKERS", 0)) or None))
            _minds[project] = Mind(project, crew=_crew[0], idle=float(os.environ.get("EIC_STUDY_SECONDS", 600)))
        return _minds[project]


def resume():
    """After a restart, take up what was left unfinished, without waiting for somebody to ask for it. And go on studying, as long as the time for study is not switched off.

    A ward does not wait for the next admission before it holds its teaching round. EIC was started with fifteen minutes to study and three programs that had each solved a request,
    and did nothing until somebody looked at an old request."""
    for project in dict.fromkeys([*unfinished(), *(used() if float(os.environ.get("EIC_STUDY_SECONDS", 600)) > 0 else ())]):
        mind(project).start()


def close():
    with _lock:
        for m in _minds.values():
            m.close()
        for c in _crew:
            c.close()
        _minds.clear()
        _crew.clear()


atexit.register(close)


class Example(Inputs):
    request: str = Field(min_length=1, max_length=60000, description="A request of the same kind.")
    answer: str = Field(min_length=1, max_length=60000, description="Its right answer, written the way you want answers written.")


class Outcome(Inputs):
    correct: bool = Field(description="Was the delivered answer right?")
    answer: str | None = Field(default=None, max_length=60000, description="The right answer, when the delivered one was wrong and you know it.")
    remark: str | None = Field(default=None, max_length=4000, description="What was wrong or good about it, in your own words.")


class File(Inputs):
    name: str = Field(min_length=1, max_length=200, description="Its name, with folders if it has any, such as measurements/day1.csv.")
    base64: str = Field(max_length=40_000_000, description="Its contents in base64.")

    @field_validator("name")
    @classmethod
    def plain(cls, name):
        name = name.removeprefix("./").removeprefix("data/")
        if not name or name.startswith("/") or "\\" in name or "\0" in name or ":" in name or any(p.startswith(".") for p in PurePosixPath(name).parts):
            raise ValueError("Use a plain name such as measurements/day1.csv.")
        return name

    @field_validator("base64")
    @classmethod
    def readable(cls, body):
        try:
            b64decode(body, validate=True)
        except (binascii.Error, ValueError):
            raise ValueError("This is not base64.") from None
        return body


PROJECT = Field(default="local", pattern=r"^[A-Za-z0-9_-]{1,48}$", title="Project", description="Requests in one project share memory, methods and evidence.")


class Request(Inputs):
    project: str = PROJECT
    request: str | None = Field(default=None, max_length=60000, title="What do you need?", description="Write the request in your own words, with whatever facts it depends on.")
    examples: list[Example] = Field(default_factory=list, max_length=400, description="Worked examples of the same kind of request, if you have any.")
    files: list[File] = Field(default_factory=list, max_length=400, title="Files", description="Files to work with. EIC finds them under data/, and keeps the files it makes for you with the request.")
    data: dict[str, JsonValue] | None = Field(default=None, description="Structured data the request refers to, or that a skill asked for.")
    place: str | None = Field(default=None, max_length=80, pattern=r"^(docker:)?[A-Za-z0-9][A-Za-z0-9_.-]*$", title="Machine", description="The container that was set up for this task, if EIC is to carry the task out in it by commands. Only names that the operator has opened are worked in.")
    regarding: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$", title="Earlier request", description="The id of an earlier request, to look at it again, answer its question or report what happened.")
    outcome: Outcome | None = Field(default=None, description="What really happened with the answer to the earlier request.")
    settle: bool = Field(default=False, description="Answer the earlier request with the best method so far, even if it is not yet well supported.")
    stop: bool = Field(default=False, description="Stop working on the earlier request. What it taught is kept, and you can take it up again later.")
    wait_seconds: float = Field(default=20, ge=0, le=300, description="How long to wait before returning. Work continues afterwards either way.")
    within_seconds: float | None = Field(default=None, ge=0, le=14400, description="How long you are prepared to wait in all, if that is longer than this call. EIC answers or says what is missing before then. "
                                                                              "Sent about an earlier request with nothing else, it asks EIC to go on looking for that long.")
    public_sources: bool = Field(default=False, description="Allow this request to be sent to public data services when one fits.")

    @model_validator(mode="after")
    def complete(self):
        if not self.regarding and not (self.request and self.request.strip()):
            raise ValueError("Write a request, or name an earlier one.")
        if self.regarding and self.request:
            raise ValueError("Send either a new request or a reply about an earlier one.")
        if self.files and self.regarding:
            raise ValueError("Files belong to a new request.")
        if len({f.name for f in self.files}) < len(self.files):
            raise ValueError("Two files have the same name.")
        if self.outcome and not self.regarding:
            raise ValueError("An outcome belongs to an earlier request.")
        if self.stop and (not self.regarding or self.examples or self.outcome or self.settle or self.data is not None):
            raise ValueError("Stopping concerns an earlier request, and nothing else can be sent with it.")
        return self


def piece(project, rid, name):
    """Where a file lies that was made for a request, or None."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", project) or not re.fullmatch(r"[a-f0-9]{32}", rid):
        return None
    return mind(project).thinking.piece(rid, name)


def words(view):
    """What to say first."""
    if view["status"] == "refuted":
        right = (view["outcome"] or {}).get("answer")
        if view["answer"] is None:
            return f"I had no answer in time. You told me the right one: {right}"
        return "My answer was wrong, and I do not know the right one." if right is None else f"My answer was wrong. You told me the right one: {right}"
    if view["status"] in ("delivered", "confirmed", "recheck") and view["answer"] is not None:
        return view["answer"] if view["answer"].strip() else "(an empty answer)"
    if view["question"]:
        return view["question"]
    if view["status"] == "stopped":
        return "Stopped. Nothing more is being done for this request. What it taught me is kept."
    return "I am still working on this. Ask again with this request's id, or wait longer."


def request(args):
    m = mind(args.project)
    examples, times = [(e.request, e.answer) for e in args.examples], {"wait": args.wait_seconds, "within": args.within_seconds}
    if args.regarding:
        if args.stop:
            return finish(m.stop(args.regarding))
        if args.outcome:
            view = m.report(args.regarding, args.outcome.correct, args.outcome.answer, args.outcome.remark)
        if examples:
            view = m.teach(args.regarding, examples, **times)
        elif args.data is not None:
            view = m.supply(args.regarding, args.data, args.public_sources, **times)
        elif args.settle:
            view = m.settle_for(args.regarding, **times)
        elif not args.outcome or view["status"] == "open":
            view = m.follow(args.regarding, **times)
    else:
        view = m.ask(args.request, examples, data=args.data, public=args.public_sources, files=[(f.name, b64decode(f.base64)) for f in args.files], place=args.place, **times)
    return finish(view)


def finish(view):
    basis = view["basis"] or {}
    limits = list(basis.get("limitations", []))
    if view["status"] in ("delivered", "recheck"):
        limits += [view["note"]] if view["note"] else []
        if not basis.get("skill") and basis.get("standing") not in ("told", "guess", "thought out", "tested program"):
            limits.append("The method was worked out from examples. It is right for cases like them, and can be wrong for a case they never showed.")
    said = words(view)
    return Result(summary=said if len(said) <= 8000 else said[:7900] + "… (full answer in data)", data=view, sources=basis.get("sources", ["Project memory"]), limitations=limits)


class Look(Inputs):
    project: str = PROJECT


def look(args):
    view = mind(args.project).overview()
    ready, asked = view["capabilities"]["qualified"], sum(view["requests"].values())
    return Result(summary=f"{asked} requests so far. {ready} kinds of request can be answered with a tested method, using {len(view['shared parts'])} shared parts.",
                  data=view, sources=["Project memory"])


SKILLS = (
    Skill("eic.request", "Ask EIC", "Say what you need. EIC answers with a method it has tested, uses another skill that fits, or works out what it is missing, learns it and returns to your request.",
          ["Chat", "Discover", "Invent", "Automate"], Request, request, persistent=True),
    Skill("eic.state", "Look inside EIC", "See what the system knows, what it is working on, how well its forecasts hold and which methods it has built.",
          ["Chat", "Validate"], Look, look, persistent=True, read_only=True),
)
