"""Says which earlier statement a new message is about, from trained state. No library, network or language model.

NOT FOR USE IN EIC YET. The first state passed its declared test, but the lessons and the test share a weakness: they
count any second mention of the same kind of choice as a change. It misses plain changes of mind ("actually make it 8 pm").

    sense = Amends()                                     the state that passed its test, from states/amend.json
    sense.about(message, earlier, heard)                 -> (which of `earlier`, how sure) or (None, how sure)

earlier: what was said before, oldest first, as (what the user was asked, what the user said). It only says what it
takes to be meant. What is done with that, and whether the user is asked, is decided where it is used.
"""
import json
from pathlib import Path

from .views import Sense

STATES = Path(__file__).parent / "states"
MOST = 12                          # it learned with at most this many earlier statements


class Amends:
    def __init__(self, state=STATES / "amend.json"):
        self.sense = Sense.restored(json.loads(Path(state).read_text(encoding="utf-8")))

    def about(self, message, earlier, heard=""):
        first = max(0, len(earlier) - MOST)
        if not earlier or not message.strip():
            return None, 1.0
        *each, none = self.sense.chances(dict(history=[list(x) for x in earlier[first:]], heard=heard, message=message))
        best = max(range(len(each)), key=lambda i: each[i])
        return (None, none) if none > sum(each) else (first + best, each[best])
