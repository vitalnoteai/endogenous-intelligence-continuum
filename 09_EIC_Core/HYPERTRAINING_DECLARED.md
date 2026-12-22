# Declared before the first final test, December 22, 2026

Written and committed before the test folder was built. Nothing here changes after the test is opened.

**Question.** Someone has said several things and now sends another message. Which of the earlier statements does it change,
or does it change none? Until now EIC takes the latest one, always (`understanding/mind.py`, `hear`).

**Lessons.** Taskmaster-1, people talking to a person who plays an assistant: rides, coffee, pizza, films, restaurants, car
repair. The answers come from a rule read off the choices that people marked in the text (`corrections.py`). A sample read
by the engineer showed that some of these answers are doubtful, mostly messages that only add to an earlier statement.

**Final test.** Taskmaster-2, flights and hotels: other services, other conversations, made a year later. No conversation
of it has been read by the engineer or used in training. Only the published list of its labels was looked at. Same rule for the
answers, applied to the labels that begin with `flight_search` and `hotel_search`. Up to 1,000 messages, half of
them changing something. It is run once by `judge.py`: answers stay with the judge, trained states run in a process of
their own with connections blocked.

**Compared.** The state EIC built (`built`), the best state drawn by lot with the same number of attempts (`by lot`), a
state with views picked by the engineer (`by hand`), and three without training: always the latest, most shared words, guessing.
Of three runs of the search, the state with the best score on services left out of its lessons goes to the test.

To be fair in bits, the two that do not say how sure they are get chances that fit the lessons: half for "changes none".
(This sentence was added after the first commit of this file and before the test folder was built.)

**It counts as learned** only if both hold for `built`:
1. it names the right earlier statement more often than "always the latest", by at least 3 points, and the 95% range
   of the difference stays above zero;
2. its chances are worth more bits than guessing and than "always the latest", again with the range above zero.

**EIC's own way of finding it counts** only if `built` beats `by lot` in bits with the range above zero. Otherwise what was
learned came from the lessons, not from how EIC looked for a representation.

**It goes into EIC** only if it counts as learned and EIC's own tests of understanding give the same results as before. If
not, EIC stays as it was.

**Not shown by any result here.** That EIC knows what people mean in general, that the views are new to the world, or
anything about superintelligence. The pieces the views are made of were supplied by the engineer.
