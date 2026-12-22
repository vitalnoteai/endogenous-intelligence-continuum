"""Requests by the engineer that a later message changes: what should change, and what should stay. No evidence of anything.
Written before the trained part for corrections was seen, to compare EIC with and without it.

    python practice/understanding/own_corrections.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import outside as O  # noqa: E402

# messages, what then holds after the last one
CASES = [
    (["Write a leaflet about sun safety for the kindergarten by January 8.", "Sorry, I meant January 15."], dict(deadline="2027-01-15", receiver="kindergarten", outcome="make")),
    (["Write a leaflet about sun safety for the parents.", "No, for the teachers."], dict(receiver="teachers", outcome="make")),
    (["Plan a hike for my sister on Sunday.", "Actually, make it Saturday.", "And she is bringing her two kids."], dict(deadline="2026-12-26", outcome="plan")),
    (["Compare these two vans and cite your sources.", "Forget the sources, a rough opinion is fine."], dict(proof="none", outcome="decide")),
    (["Write the invitation in French.", "On second thought, English is better."], dict(language="English", outcome="make")),
    (["Explain the new tax rule to my clients.", "They already know the basics, by the way."], dict(receiver="clients", outcome="explain", level="some")),
    (["Set up a rota for the lifeboat crew.", "It has to be ready by Friday."], dict(deadline="2026-12-25", receiver="crew")),
    (["Write a manual for the pump. It must not be longer than two pages.", "Three pages is fine too."], dict(outcome="make")),
    (["Build a spreadsheet for my bookkeeper.", "Wait, it is for my brother, he has never used a spreadsheet."], dict(receiver="brother", level="new", outcome="make")),
    (["Write a speech for the ceremony on Tuesday.", "The ceremony was moved to Wednesday."], dict(deadline="2026-12-30", outcome="make")),
    (["Give me three names for a bakery.", "Rather in Italian."], dict(language="Italian")),
    (["Translate this letter into Polish for my neighbour.", "No, into Ukrainian."], dict(language="Ukrainian", receiver="neighbour")),
    (["Prepare the slides for the board by Monday.", "Good. Monday still stands, but the audience is now the staff."], dict(deadline="2026-12-28", receiver="staff")),
    (["Write a recipe card for the canteen cooks.", "Thanks, that is right."], dict(receiver="cooks", outcome="make")),
]


def score(show=False):
    right = asked = kept = 0
    for messages, truth in CASES:
        m, id = O.mind(dict(messages=messages), "both")
        held = m.picture(id).held()
        kept += len(m.requests()) == 1
        for k, x in truth.items():
            e = held.get(k)
            good = bool(e) and O.same(k, e.value, x)
            right, asked = right + good, asked + 1
            if show and not good:
                print(f"{messages[-1][:70]} | {k}: meant {x}, held {e and (e.value, e.how)}")
    return right, asked, kept, len(CASES)


if __name__ == "__main__":
    print("%d of %d facts right, %d of %d stayed one request" % score(show=True))
