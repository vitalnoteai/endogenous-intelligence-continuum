"""The two ends of EIC for the person at this computer: describe a situation, get a result out, say how it did, and see what is still open.

The workspace is for one person, who is its owner. Their key (see door.py) seals what this page sends, so that everything
goes through the same door as any other word. Results arrive as files in one folder. Nothing here holds a judgment of its own.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import logging
import threading
import time

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from .describe import Situation, described
from .door import folder, key
from .understanding import mind
from eic.foundation.effects import Folder
from eic.understanding import Refused
from eic.understanding.questions import BY_ID
from eic.use import NotAllowed, Place, Use, sealed

OWNER = "owner"
AT_MOST = 3600                     # seconds between two looks: a computer that slept, or another program, may have changed what is due
router = APIRouter(prefix="/api/use", include_in_schema=False)
Result = Field(min_length=1, max_length=40)


class Work(BaseModel):
    situation: Situation | None = None
    description: dict | None = None


class Accept(BaseModel):
    yes: bool = True


class Send(BaseModel):
    after: float = Field(1, gt=0, lt=365)


class Reached(BaseModel):
    result: str = Result
    usable: bool | None = None
    used: bool | None = None
    ask_in: float | None = Field(None, gt=0, lt=365)


class Report(BaseModel):
    result: str = Result
    worked: str = Field(pattern="^(yes|partly|no)$")
    saw: dict[str, bool] = Field(default_factory=dict, max_length=40)
    note: str = Field("", max_length=1000)
    need: str = Field("", max_length=1100)
    think: str = Field("", max_length=1000)


@contextmanager
def use():
    """EIC's two ends for one call. What is refused is said in EIC's own words."""
    with mind() as m:
        mine = key()
        ends = Use(m, OWNER, {OWNER: mine}, dict(files=Place(Folder(folder() / "delivered"), (OWNER,), True)), folder() / "checks.jsonl")
        try:
            yield lambda act, id, **said: ends.take(sealed(mine, OWNER, act, time.time(), id, **said)), ends
        except NotAllowed as err:
            raise HTTPException(404, str(err)) from None


def _shown(state):
    """What the page needs of a case. The program itself is in the delivered file."""
    state["report"].pop("module", None)
    return state | dict(folder=str(folder() / "delivered"), risks=[list(o) for o in BY_ID["events"].options])


@router.get("/requests/{id}")
def state(id: str):
    with use() as (say, _):
        return _shown(say("state", id))


@router.post("/requests/{id}/work")
def work(id: str, word: Work):
    """Let EIC work on a situation from the form, on a description file, or again on what it already has."""
    with use() as (say, _):
        if word.situation and word.description:
            raise Refused("Send either the form or a file.")
        given = {}
        if word.situation:
            given = dict(zip(("description", "counts"), described(word.situation)))
        elif word.description is not None:
            given = dict(description=word.description)
        return _shown(say("work", id, **given))


@router.post("/requests/{id}/accept")
def accept(id: str, word: Accept):
    with use() as (say, _):
        say("accept", id, yes=word.yes)
        return _shown(say("state", id))


@router.post("/requests/{id}/send")
def send(id: str, word: Send):
    with use() as (say, _):
        sent = say("send", id, place="files", after=word.after)
    reminder.ring()
    return sent


@router.get("/requests/{id}/results/{result}")
def fetch(id: str, result: str):
    """The delivered file, as it lies in the folder."""
    with use() as (say, _):
        found = next((r for r in say("state", id)["results"] if r["result"] == result and r["arrived"]), None)
        text = found and Folder(folder() / "delivered").look("", found["where"])
        if text is None or found is None:
            raise HTTPException(404, "The file is not there. Say so on the page, and it can be sent again.")
        return PlainTextResponse(text, headers={"Content-Disposition": f'attachment; filename="eic-{result}.py"'})


@router.post("/requests/{id}/reached")
def reached(id: str, word: Reached):
    with use() as (say, _):
        found = say("reached", id, **word.model_dump())
    reminder.ring()
    return found


@router.post("/requests/{id}/report")
def report(id: str, word: Report):
    with use() as (say, _):
        found = say("report", id, **word.model_dump())
    reminder.ring()
    return found


def look():
    """One look at everything owed."""
    with use() as (_, ends):
        found = ends.wake()
        for q in found["ask"]:
            q["title"] = ends.mind._title(q["case"])
        return found


@router.post("/wake")
def wake():
    return look()


@router.get("/due")
def due():
    """What EIC wants to know now, as of its last look. Cheap, so that an open page can keep asking."""
    return reminder.found


class Reminder:
    """EIC's own clock in the workspace. It sleeps until something falls due or somebody did something, looks, and sleeps again."""

    def __init__(self):
        self.found = dict(ask=[], next=None)
        self._bell, self._over, self._thread = threading.Event(), threading.Event(), None

    def start(self):
        self._over.clear()
        self._thread = threading.Thread(target=self._run, name="EIC reminder", daemon=True)
        self._thread.start()

    def stop(self):
        self._over.set()
        self._bell.set()
        if self._thread:
            self._thread.join(10)

    def ring(self):
        self._bell.set()

    def _run(self):
        while not self._over.is_set():
            self._bell.clear()
            rest = AT_MOST
            try:
                found = look()
                self.found = dict(ask=found["ask"], next=found["next"])
                if found["next"]:
                    rest = min(AT_MOST, max(1.0, (found["next"] - datetime.now(timezone.utc)) / timedelta(seconds=1)))
            except Exception:                    # what is owed is on record, so nothing is lost by trying again later
                logging.getLogger("eic.reminder").exception("EIC could not look at what is due. It tries again in five minutes.")
                rest = 300
            self._bell.wait(rest)


reminder = Reminder()

if __name__ == "__main__":                       # for the computer's own timer, when the workspace is not running
    seen = look()
    for q in seen["ask"]:
        print(f"How did it go? {q['title']} (result {q['result']})")
    print("Look again: " + (seen["next"].isoformat() if seen["next"] else "when somebody speaks"))
