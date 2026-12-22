"""More corrections by the engineer, written after `amended` was made on own_corrections.py and not used to change it.

    python practice/understanding/own_corrections_check.py
"""
import own_corrections as made

made.CASES = [
    (["Draft a notice for the tenants about the lift repair on Thursday.", "Oops, the repair is on Friday."], dict(receiver="tenants", outcome="make")),
    (["Write a toast for the wedding by December 30.", "They changed it, December 28 now."], dict(deadline="2026-12-28", outcome="make")),
    (["Explain photosynthesis to my niece.", "Better explain it to the whole class."], dict(receiver="class", outcome="explain")),
    (["Plan a training for the volunteers by Monday.", "Tuesday would do as well."], dict(deadline="2026-12-29", receiver="volunteers")),
    (["Write a safety card for the welders.", "Could you do it in Portuguese?"], dict(language="Portuguese", receiver="welders")),
    (["Find out which boiler is best and name your sources.", "You can leave out the sources."], dict(proof="none")),
    (["Write a letter to my doctor.", "Not to my doctor, to the insurance clerk."], dict(receiver="clerk")),
    (["Make a quiz about rivers for my pupils.", "They are only eight years old."], dict(receiver="pupils", level="new")),
    (["Compare three phones for me.", "It's not for me, it's for my grandfather."], dict(receiver="grandfather", outcome="decide")),
    (["Write a report for the council by January 20.", "The council wants it a week earlier."], dict(deadline="2027-01-13", receiver="council")),
    (["Design a badge for the scouts.", "I like it. Next, write a song for them."], dict(outcome="make", receiver="scouts")),
    (["Translate the menu into Greek.", "And also into Turkish."], dict(outcome="make")),
]

if __name__ == "__main__":
    print("%d of %d facts right, %d of %d stayed one request" % made.score(show=True))
