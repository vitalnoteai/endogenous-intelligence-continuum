# What BCSO's records state, in a form EIC can read

December 22, 2026. Development evidence: the practice systems, the reading rules and the judging are all the engineer's.

**What there is.** `cards/read_records.py` reads the 880 records of RC-3.0 and writes `eic/foundation/cards.csv`: 7,301 facts in six slots (driven by,
ended by, amount, level, time, condition), each with its exact words, field, source grade and rule. `eic/foundation/cards.py` serves them. The release
and the records are only read. The use in forecasts is off by default.

**What the records give.** Of 543 classes that act or change, something could be read for:
driven by 244, ended by 189, amount 29, level 34, time 104, condition 278. None has all six, and 95 have none. How well the reader reads, and how much it misses, is in
`cards/JUDGED.md`.

**Is the content right about hidden behaviour?** `practice/cards_fit.py`, 16 questions on practice systems with the right classes given. The cards
answer 11, and 7.0 agree. Whole cards dealt to classes of the same kind agree on 3.3 (as many or more in 3.2% of 4,000 deals), but mostly because those say
less. With the same slots and shuffled values it is 5.3 (17%). So a difference made by the content itself is not shown. Eleven answers are too few to show a modest one.

**Does it help EIC?** No. `practice/live_cards.py`, 18 systems at 15 steps: absent, real, and nine sets of dealt cards all give 10 of 18 with EIC's own
matches, and all give 9 of 18 with the right classes given. Every arm was the same within its group.

**Why not?** `practice/cards_steps.py` counts the steps until the rule is right for good, for the 11 systems with a labelled part:

| | absent | real | values shuffled (2 sets) | exactly what is so |
| --- | --- | --- | --- | --- |
| Total steps, 8 systems solved | 108 | 108 | 108, 108 | 105 |
| Not solved in 26 steps | 3 | 3 | 3, 3 | 3 |

The last column is no result of BCSO. Its cards were written from the answers, and even they save 3 steps. So this use has almost no room for any
ontology: a step costs nothing here and a few of them settle the question. A better text, a better reader or better matching cannot change that.

**What follows.** Mechanism content has to be tried where watching cannot replace it: when a step is costly, forbidden or irreversible and EIC has to
commit first (page 35 of the architecture). There the cards give questions, not answers: for Reserve capacity they ask what the limit is now (link to
Available capacity) and how long the delay is (link to Latency). `cards.asks()` lists them. Whether asking them improves a choice is not tested.

**Found on the way.** `eic/ontology.py` turns the 15 links that say "ends at" round, as if the ending started at the state. "starts at / ends at" are two
statements, not one said from both sides. The reader reads them rightly by itself.

# Proposal for BCSO, not carried out

1. Give each class that acts or changes a readable block with these six slots, "not stated" allowed, each value with its source. `cards/gaps.csv` lists the
   classes, the most linked first. Do it only once a test shows a use that has room to gain from it.
2. Correct six links whose own note says the opposite of their direction (an earlier version of this list had two; the check had been too narrow).
   To be turned round: Regenerative reserve "depletes" Ageing; Detectable preclinical phase "observes" Screening; Outbreak "observes" Surveillance; Detectable preclinical phase "requires
   precondition" Secondary prevention. To be removed, because the right one is there already: Virulence "contributes to" Defense evasion; Structural determinant "targets" Primordial prevention.
   Only notes that start with a passive verb, or with the other class, were checked.


The next use tried, committing before anything can be observed, is in `COMMIT.md`.
