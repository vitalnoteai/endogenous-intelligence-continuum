"""The two ends of EIC for the person at this computer: send a finished result, say how it did, and see what is still open.

The workspace is for one person, who is its owner. Their key is made on this computer, stays in EIC's folder, and seals what
this page sends, so that everything goes through the same door as any other word. Results arrive as files in one folder.
Nothing here holds a judgment of its own.
"""
from contextlib import contextmanager
import os
import secrets
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .understanding import folder, mind
from eic.foundation.effects import Folder
from eic.use import NotAllowed, Place, Use, sealed

OWNER = "owner"
router = APIRouter(prefix="/api/use", include_in_schema=False)


class Send(BaseModel):
    after: float = Field(1, gt=0, lt=365)


class Report(BaseModel):
    result: str = Field(min_length=1, max_length=40)
    worked: str = Field(pattern="^(yes|partly|no)$")
    saw: dict[str, bool] = Field(default_factory=dict, max_length=40)
    note: str = Field("", max_length=1000)
    think: str = Field("", max_length=1000)


def _key():
    path = folder() / "owner.key"
    try:
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
            f.write(secrets.token_bytes(32))
    except FileExistsError:
        pass
    return path.read_bytes()


@contextmanager
def use():
    """EIC's two ends for one call. What is refused is said in EIC's own words."""
    with mind() as m:
        key = _key()
        ends = Use(m, OWNER, {OWNER: key}, dict(files=Place(Folder(folder() / "delivered"), (OWNER,), True)), folder() / "checks.jsonl")
        try:
            yield lambda act, id, **said: ends.take(sealed(key, OWNER, act, time.time(), id, **said)), ends
        except NotAllowed as err:
            raise HTTPException(404, str(err)) from None


@router.get("/requests/{id}")
def state(id: str):
    with use() as (say, _):
        return say("state", id)


@router.post("/requests/{id}/send")
def send(id: str, word: Send):
    with use() as (say, _):
        return say("send", id, place="files", after=word.after)


@router.post("/requests/{id}/report")
def report(id: str, word: Report):
    with use() as (say, _):
        return say("report", id, **word.model_dump())


@router.post("/requests/{id}/accept")
def accept(id: str):
    with use() as (say, _):
        return say("accept", id, yes=True)


def look():
    """One look at everything owed. The page asks for it when it opens, and `python -m bridge.use` is for the computer's own timer."""
    with use() as (_, ends):
        return ends.wake()


@router.post("/wake")
def wake():
    return look()


if __name__ == "__main__":
    found = look()
    for q in found["ask"]:
        print(f"How did result {q['result']} do? ({q['case']})")
    print("Look again: " + (found["next"].isoformat() if found["next"] else "when somebody speaks"))
