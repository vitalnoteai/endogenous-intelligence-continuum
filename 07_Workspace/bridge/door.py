"""One check in front of every page and every call of the workspace: is this the person at this computer?

Being on the same computer was enough until now. Any program or other account on it could then give EIC orders in the
owner's name. Now the server makes a link that works once and only for a few minutes. Opening it signs that browser in.
A program of the owner's own can ask for a pass instead: `python -m bridge.door --pass`.

Both are sealed with the owner's key, which is made on this computer and never leaves EIC's folder. Whoever can read that
folder is the owner as far as this can tell.
"""
import hashlib
import hmac
import os
from pathlib import Path
import re
import secrets
import sys
import time

COOKIE = "eic-pass"
LINK, PASS = "link", "pass"
LASTS = {LINK: 600, PASS: 30 * 86400}          # seconds
ORIGIN = "http://127.0.0.1:8714"
used = {}                                      # links opened since the server started, and when each would have run out


def folder():
    base = Path(os.environ.get("EIC_STATE_DIR", Path.home() / ".eic" / "continuum")) / "understanding"
    base.mkdir(parents=True, exist_ok=True)
    return base


def key():
    """The owner's key. It is written whole under another name first, so that nobody ever reads half of it."""
    path = folder() / "owner.key"
    if not path.exists():
        new = path.with_name(f"owner.{secrets.token_hex(8)}")
        with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
            f.write(secrets.token_bytes(32))
        try:
            os.link(new, path)                 # fails if another process was first, and then that one's key counts
        except FileExistsError:
            pass
        except OSError:                        # a disk without links
            if not path.exists():
                os.replace(new, path)
        new.unlink(missing_ok=True)
    return path.read_bytes()


def _seal(what, body):
    return hmac.new(key(), f"{what}:{body}".encode(), hashlib.sha256).hexdigest()


def give(what):
    body = f"{int(time.time()) + LASTS[what]}.{secrets.token_hex(12)}"
    return f"{body}.{_seal(what, body)}"


def good(what, word):
    if not isinstance(word, str) or not re.fullmatch(r"\d{1,12}\.[0-9a-f]{24}\.[0-9a-f]{64}", word):
        return False
    body, seal = word.rsplit(".", 1)
    return hmac.compare_digest(_seal(what, body), seal) and int(body.split(".")[0]) > time.time()


def opened(word):
    """Whether this link may open the workspace. It may once."""
    if not good(LINK, word) or word in used:
        return False
    now = time.time()
    for old in [w for w, until in used.items() if until < now]:
        del used[old]
    used[word] = int(word.split(".")[0])
    return True


def link(origin=ORIGIN, to="ask"):
    """to: "ask", or "" for the page with all the skills."""
    return f"{origin}/open/{give(LINK)}" + ("" if to == "ask" else "?all=1")


def passed(request):
    """Whether a request comes from a browser or a program that the owner let in."""
    said = request.headers.get("authorization", "")
    return good(PASS, request.cookies.get(COOKIE)) or said.startswith("Bearer ") and good(PASS, said[7:])


if __name__ == "__main__":
    print(give(PASS) if "--pass" in sys.argv else link())
