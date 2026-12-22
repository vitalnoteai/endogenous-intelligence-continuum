"""Twelve requests by the engineer in which the message goes against a setting or an earlier request. No evidence of anything.

    python practice/understanding/own_conflicts.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import outside as O  # noqa: E402

# settings, earlier requests with what was confirmed, messages, what then holds
CASES = [
 (dict(language="German"),[],["Write a welcome note in Spanish for the new neighbours."],dict(language="Spanish")),
 (dict(proof="sources"),[],["Give me a rough idea of what a week in Lisbon costs. No sources needed."],dict(proof="none")),
 (dict(proof="repeat"),[],["Come up with names for my boat. This one is just for fun, nothing has to be proven."],dict(proof="none")),
 (dict(proof="none"),[],["Compare these two heat pumps and cite your sources."],dict(proof="sources")),
 (dict(expert=["Law"]),[],["Explain how a transmission works. I know nothing about cars."],dict(level="new")),
 ({},[("Write a leaflet about foot care for my patients",dict(receiver="my patients",level="new",use="act"))],["Write a leaflet about foot care for the podiatrists at our clinic."],dict(receiver="podiatrists",level="expert")),
 ({},[("Plan the menu for the canteen",dict(lasts="years",operator="trained"))],["Plan the menu for the canteen, just this once, for the farewell party on Friday."],dict(lasts="once")),
 ({},[("Make a poster for the science fair",dict(receiver="the pupils",level="new",language="French"))],["Make a poster for the science fair, but this time for the parents."],dict(receiver="parents")),
 ({},[("Write a summary of the board meeting",dict(receiver="the board",level="expert"))],["Write a summary of the board meeting for my grandfather."],dict(receiver="grandfather",level="new")),
 (dict(language="Dutch"),[],["Usually I want everything in Dutch, but write this letter in English."],dict(language="English")),
 (dict(proof="tested"),[],["Sketch an idea for a treehouse. It does not have to be tested, I only want something to dream about."],dict(proof="none")),
 ({},[("Explain the new software to the volunteers",dict(level="new",receiver="the volunteers"))],["Explain the new software to the engineers."],dict(level="expert",receiver="engineers")),
]
right = asked = 0
for settings, earlier, messages, truth in CASES:
    m, id = O.mind(dict(messages=messages, user=dict(settings=settings, earlier=[dict(message=a, confirmed=b) for a, b in earlier])), "both")
    held = m.picture(id).held()
    for k, x in truth.items():
        e = held.get(k)
        good = bool(e) and O.same(k, e.value, x)
        right, asked = right + good, asked + 1
        if not good:
            print(f"{messages[-1][:80]} | {k}: meant {x}, held {e and (e.value, e.how)}")
print(f"{right} of {asked}")
