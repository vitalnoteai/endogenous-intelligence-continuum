"""Signing a test in the way the owner's browser or program is signed in. No test goes round the check."""
import os
import subprocess

from bridge import door


def signed(client):
    client.cookies.set(door.COOKIE, door.give(door.PASS))
    return client


def enter(page, origin, at=""):
    """Open the page with all the skills through a link that works once, then go where the test wants to be."""
    page.goto(door.link(origin, to=""))
    if at:
        page.goto(origin + at)


def private(path):
    """Whether other people with an account on this computer are kept out of a file."""
    if os.name != "nt":
        return path.stat().st_mode & 0o77 == 0
    may = subprocess.run(["icacls", str(path)], capture_output=True, text=True, check=True).stdout      # Windows takes this from the person's own folder
    return bool(may.strip()) and not any(who in may for who in ("Everyone:", "BUILTIN\\Users:", "Authenticated Users:"))
