"""Signing a test in the way the owner's browser or program is signed in. No test goes round the check."""
from bridge import door


def signed(client):
    client.cookies.set(door.COOKIE, door.give(door.PASS))
    return client


def enter(page, origin, at=""):
    """Open the page with all the skills through a link that works once, then go where the test wants to be."""
    page.goto(door.link(origin, to=""))
    if at:
        page.goto(origin + at)
