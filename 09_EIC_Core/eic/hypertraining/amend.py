"""Says which earlier statement a new message is about, from trained state. No library, network or language model.

    sense = Amends()                                     the state the owner released; raises NotReleased while there is none
    sense.about(message, earlier, heard)                 -> (which of `earlier`, how sure) or (None, how sure)

earlier: what was said before, oldest first, as (what the user was asked, what the user said). It only says what it
takes to be meant. What is done with that, and whether the user is asked, is decided where it is used.

A candidate can be looked at with Amends(file). states/amend.json is the first one. It is kept for the record: its lessons took
any second mention of a choice for a change (see HYPERTRAINING_DECLARED.md).
"""
import json
from pathlib import Path

from . import release
from .views import Sense

STATES = release.STATES
SKILL = "what a message changes"
MOST = 12                          # it learned with at most this many earlier statements


class Amends:
    def __init__(self, state=None):
        self.sense = Sense.restored(json.loads(Path(state).read_text(encoding="utf-8")) if state else release.state(SKILL))

    def about(self, message, earlier, heard=""):
        first = max(0, len(earlier) - MOST)
        if not earlier or not message.strip():
            return None, 1.0
        *each, none = self.sense.chances(dict(history=[list(x) for x in earlier[first:]], heard=heard, message=message))
        best = max(range(len(each)), key=lambda i: each[i])
        return (None, none) if none > sum(each) else (first + best, each[best])
