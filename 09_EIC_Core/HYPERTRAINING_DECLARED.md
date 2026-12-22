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

# Second test: does practice let EIC solve what it could not? Declared before the test folder was opened

**Question.** The core thread gave EIC a way to make operations of its own (`foundation/words.py`). Do the operations it makes
for itself help on public problems it never met?

**Practice.** `EIC.advance` with `Operations()`, on work EIC sets itself, 1,800 processor seconds. No public problem is used.
A second EIC may also practise on the number-only problems among the 185 set apart for practice from MBPP.

**Test.** The 113 problems of MBPP set aside by fingerprint, opened by nobody. EIC sees 12 to 16 cases of each, numbers and
results only, and an answer counts when it is right on up to 24 other cases it never saw. 100,000 effort for each problem.
Compared: the same EIC with nothing kept, and with what it kept. Run once.

**It counts** only if with what it kept EIC solves more problems than without, and a sign test over the problems where the two
differ gives less than 1 in 20 by luck. Problems it could solve before and no longer can are reported beside it.

**Known limit.** Which general pieces exist (going on a number of times, or while something holds) was decided by the
engineer, after hearing that EIC lacked repetition over numbers. The published solutions were not looked at.

## What the first test turned out not to show (written after it)

The first trained state met both declared rules. Tried by hand afterwards, it said "nothing" to "actually make it 8 pm"
after "7 pm". Reading 40 lessons drawn by lot from the practice side showed why: the rule that reads the labels counts any
second mention of the same kind of choice, such as the size of a second pizza or the same question about another
restaurant. Fewer than half were real changes of mind (one reader, the engineer). The final test was made by the same rule,
so its 47% is about "where was this kind of thing last spoken of", not about changes. The state is kept for the record and
is not used in EIC. The next lessons come from a source that records what the user wants after each message.

# Third test: what does a message change? Declared before the test folder was built

**Question.** As in the first test, but a change is now observed: the record says that one choice held a value and holds
another after the message (`wanted.py`). 30 lessons drawn by lot were read by the engineer before; nearly all were real changes.

**Lessons.** MultiWOZ 2.2: hotels, restaurants, trains, taxis, places to see. 4,620 messages, half of them changes.

**Final test.** Schema-Guided Dialogue, all its conversations that touch no service like those of the lessons: without hotels,
restaurants, travel, ride sharing, trains and buses. Up to 500 changes and as many messages that change nothing. No
conversation of it has been read by the engineer. Only the names of its services were looked at. Run once by `judge.py`.

**Compared.** `built`, `by lot` and `by hand` as in the first test, the state of the first test, and rules without training. A new rule
is added because it is the obvious one: if the message holds a word like "instead", "actually" or "how about", the last
exchange is changed, otherwise nothing (`cue words`).

**The mark that counts is the whole answer** (`right`): "nothing" where nothing is changed, and otherwise a change and the
right statement. The first test looked at the two halves apart, and that hid that the state was of no use.

**It counts as learned** only if `built` gives the right whole answer more often than `cue words`, `latest` and `same words`, by at
least 3 points each, with the 95% range above zero. **EIC's own search counts** only if `built` beats `by lot` in bits, as before.
**It goes to the thread that builds the reader** only if it counts as learned and gets at least 8 of 10 plain cases right that the engineer
wrote before seeing any result (`PLAIN` in `tests/test_hypertraining.py`). That thread decides by its own cases whether EIC gets better.

**Known limits.** In the lessons a change mostly follows "nothing is free" or "that is booked out", so a sudden change of
mind is rarer than in life. Messages that change two statements at once are left out. Half of the test messages are changes,
far more than in life, so its share of right answers does not carry over to ordinary talk.

**Added after the folder was built and before anything was run on it:** 1,000 messages, 500 changes. Services with few changes
(calendar, media, movies, weather) count together as one, so that a service with one change does not weigh as much as one with a hundred.
Also added before anything was run on it: the four arms of page 8 of the new architecture go to the same test. One checkpoint (no lessons yet),
the views of the first `built` search, 2,000 lessons for each arm, three seeds, the best in development frozen: adaptive `6968babe0c495b4f`; single:Taskmaster-1 `f2146f7a28882093`; single:MultiWOZ `fbb82674e8b0a06b`; uniform `2e584628c245a7cc`; unaided `d948852e2f3de466`.
The adaptive arm is worth its trouble only if it beats `uniform` in bits with the 95% range above zero. A first version of it failed in development: it
compared gains of different moments and settled on whichever source it met first (`practice/hypertraining/arms_first_picker.json`).
The network trained on the owner's graphics card does not go to this test: with the same services left out it reached
0.92 bits (borrowed) and 0.71 (blank) on average, against 1.15 for the first `built` search.
Fingerprints: items `569656a3a103c5623d98ef2b29cd868f55f29834539da7be6014f360274b2137`, answers `b449f0a784973f4aa4db6d00e1482009668498bfc99b61002d604043f128fbf3`.

# Fourth test: words tied to what was observed. Declared before the rooms set aside were opened

**Question.** From ALFRED: a person's sentence and the steps of a task as codes (`grounded.py`). Which step is it about?

**Lessons and final test.** `understanding/training.py` sets whole rooms aside by fingerprint. The 9,590 sentences of the rooms
in its `held` part are asked once. On 1,500 sentences of the practice rooms a first run got 79% right where guessing gets 25%;
nothing was changed after that.

**Compared.** The same learner whose lessons name a step drawn by lot from the same task (`shuffled`), and the steps that are
most common in the lessons, whatever the sentence says (`usual step`). Three runs with other seeds, up to 20,000 lessons each.

**It counts as learned** only if the worst of the three runs gets more right than the best of either comparison by at least
10 points, with the 95% range, rooms drawn anew, above zero.

**Known limits.** The rooms are new, the kinds of objects and actions mostly are not. A right answer here means that a word is tied to
the right observed thing, not that EIC understands a request. The learner itself was built by the thread that owns
`eic/understanding`.

# Fifth test: finding out what foretells a measured world. Declared before three of the four worlds were downloaded

**Question.** EIC gets a record of measured quantities, hour by hour, and has to say the next value (1 hour ahead, and 24 hours
ahead) before it is shown (`foresight.py`). Does it find out by itself what to look at?

**Practice.** Household power, UCI 235 (CC BY 4.0), its first 17,500 hours. The program was written on these, and nowhere else.

**Final test.** The later hours of the power record, and three worlds that nobody here has looked at: bike hire (UCI 275), air
quality in Beijing (UCI 381) and road traffic (UCI 492), all CC BY 4.0 as listed by UCI, to be confirmed. In each, EIC searches
the first half (three searches of 400 attempts, the best on practice is kept) and foretells the second half once, learning on each week
from what has been shown. The program is not changed for them. Missing hours are filled with the last known value. For traffic, hours
that are missing from the record are put in as gaps.

**Compared**, with the same learning from week to week: windows drawn by lot with as many attempts (`by lot`), and the windows
of an engineer who knows of days and weeks (`by hand`, 30 windows; EIC may use 12). Without learning: the value stays as it is, and
the value of a day ago.

**It counts** only if over the eight cases `built` has less squared error than `by lot` in at least 7, and less than "as it is" and
"a day ago" in all 8. **It counts as better than the engineer** only if it is below `by hand` in at least 6 of 8 with the 95% range,
whole weeks drawn anew, above zero, and nowhere above it with the range below zero.

**Known limits.** Least squares, windows and the ways of changing them were supplied. A pattern that foretells is not a cause.

## Result of the fifth test, and why it failed (written after it)

It did not count: `built` was below `by lot` in 5 of 8, where 7 were asked for. On road traffic EIC found nothing at all. The cause was a fault of
the program. A year of that record is missing. The missing hours had been filled with the last known value, and EIC was then
judged on those made-up hours, on which "it stays as it is" is never wrong. Now a value that was not measured is no evidence. On the same
four worlds, which are no longer unseen, `built` is then below the engineer's windows in all 8 cases and below `by lot` in 7
(`practice/hypertraining/foresight_again.json`). That is a repair, not a result.

# Sixth test: the same question on four other worlds. Declared before any of them was downloaded

Power use of the city of Tetouan (UCI 849), appliances of a house (UCI 374), both CC BY 4.0 as listed, to be confirmed. Water level at The Battery, New
York (NOAA station 8518750, hourly heights, 2021 to 2023), and the flow of the Potomac (USGS station 01646500, 2021 to 2023),
both works of the United States government. The tide is there because days and weeks do not rule it: what an engineer knows
of people's habits is of little use, and EIC has to find another rhythm. The first quantity named is foretold: zone 1 for Tetouan.

Same program as in the last repeat, same comparisons, same rules: below `by lot` in at least 7 of 8, below "as it is" and "a day ago" in all 8. Better than
the engineer only if below `by hand` in at least 6 of 8 with the range above zero, and nowhere above it with the range below
zero. The reader of the files may be corrected if a file has another form than expected; the program may not.

## Result of the sixth test (written after it)

It did not count. `built` was below `by lot` in 5 of 8 and below "as it is" in 7 of 8, where 7 and 8 were asked for. It was
below the engineer's windows in 4 of 8. Where a world has a strong rhythm and a long record it did well: on the tide it was below all others at both
distances, with a rhythm nobody had told it of. On the short record of a house (3,290 hours) it learned chance patterns, and on
the river a day ahead it did worse than "it stays as it is". Both come from trusting one explanation.

The repair (`foresight.together`) keeps rival explanations side by side and leans to those that foretold best of late. On the
worlds now known, the river a day ahead goes from 1.02 to 0.76 and the house from 0.71 to 0.65. Windows drawn by lot gain as
much from it. So a gain of EIC's own search is so far seen in worlds with a rhythm and not in the others. The next test needs new worlds.

# What came of the second test

It was not run, and its folder stays unopened. `EIC.advance` used 4,086 processor seconds on one round, wrote 24 operations of its own and
kept none: the best, a remainder made by taking away until less is left, did no better on 140 fresh pieces of work than going without
(43 done either way). With nothing kept, "before" and "after" would be the same EIC.

# Seventh test: foretelling with rivals side by side, on four other worlds. Declared before any of them was downloaded

Air in an Italian city (UCI 360, the first sensor for CO) and bikes in Seoul (UCI 560), both CC BY 4.0 as listed, to be confirmed. Water temperature
at San Francisco (NOAA station 9414290) and air pressure at Key West (NOAA station 8724580), hourly, 2021 to 2023, works of the United
States government. If a file cannot be had, its two cases fall away and the numbers asked for fall in proportion, rounded up.

Every way now keeps rival explanations side by side (`foresight.together`), in the same manner: EIC's three sets, the three drawn by lot, and the
engineer's set, each with "it stays as it is". The rules stay those of the sixth test: below `by lot` in at least 7 of 8, below "as it is" and "a day
ago" in all 8. Better than the engineer only if below `by hand` in at least 6 of 8 with the range above zero, and nowhere above it with the range below zero.

## Result of the seventh test (written after it)

It did not count, by one case of eight. `built` was below `by lot` in 7 of 8, as asked, and below "a day ago" in all 8. It was below "as it is" in 7 of 8:
air pressure one hour ahead came out 1% above it. It was below the engineer's windows in 6 of 8, with the range above zero in 4. On the bikes of
Seoul a day ahead the engineer's windows were better beyond doubt, so EIC is not shown to be better than the engineer.

Most of what sets EIC's own search apart from drawing by lot is in three cases with a strong rhythm of people an hour ahead. In the other cases the two are
within about 1% of each other. The part stays a candidate and is not proposed for release.
