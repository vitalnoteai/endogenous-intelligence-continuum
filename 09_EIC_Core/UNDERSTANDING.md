# How EIC understands a request

EIC keeps one picture of every request: what the user wants and why, the reality it meets, and how the result will be
used. Every stage reads that picture, adds to it and revises it. The settings page, the reading of a request and the
Understanding panel are three ways into the same picture.

Every requirement, with its stage, owner, state and proof, is in `assurance/UNDERSTANDING_MATRIX.csv`. A line called
built has a test. A test shows that a part does what it says. It does not show that the part helps, and that has not been
shown for any of them yet.

## The way a request goes

1. **Heard.** The message is kept word for word (`mind.py`). A correction changes the open request.
2. **Read.** The reader takes from the words what they state: kind, outcome, reason, receiver, dates, rules, events
   (`reader.py`). It works by grammar and a dictionary, with no language model.
3. **Filled in.** Permanent settings, earlier requests that were alike, and the dimensions of reality that stand out
   (`store.py`, `experience.py`, `reality.py`).
4. **Rehearsed.** The result is followed from arriving to serving its purpose. A part is added when leaving it out
   would cost more than putting it in (`application.py`).
5. **Asked, rarely.** One question, when its answer would save more than it costs the user to give.
6. **Worked on.** For a system in EIC's format, the request steers the design, and a design that fails in the use the
   user described is made to stand it or shown to be impossible (`work.py`).
7. **Learned from.** A correction changes how far a reading rule is trusted. A failure in use changes what is weighed.
   A failure nobody foresaw becomes a need, and several alike become a new dimension.

## The contract (`shared.py`)

| | |
| --- | --- |
| Where | Claims `part:<setting>` in the case of the request, in EIC's own record. One claim for each setting |
| An entry | value, how it is known, who said it, on what basis, confidence, what it applies to, until when |
| Order | the user's direct word, their words as read, project settings, permanent settings, what a stage found, what is assumed |
| Read | `value`, `best`, `sure`, `rules`, `answers`, `status` (UBSRL's states), `since(revision)`, `history` |
| Write | `say(id, value, by, how, basis, confidence, until, rule, upon)`. What it rests on goes in `upon`, and it falls with that |
| Objective | A stage can only offer a change. The user settles it |
| Permission | Only the user's direct word counts |
| Outside it | The independent evaluator and the free ways of the search never read it. One wrong reading must not mislead the check too |

## Learning language from events

A lesson is an utterance and several events it could be about. EIC says how likely each one is, is told which it was, and
is scored on that forecast before it learns from it. Words are tied to the BCSO relations in the event. No list says
which word goes with which. A word counts as known while it makes forecasts better, is started over when it stops doing
so, and is dropped when it makes them worse (`language.py`).

What has been measured, all with made-up languages of random letters, so that nothing about English could help:

| | Result |
| --- | --- |
| Right event, in systems never seen, after 1,600 lessons | 76%. Guessing gives 17%, a listener who knows the language 80% |
| The same with the relations mixed up by lot | 22% |
| The same with only the names of the parts | 17% |
| Lessons for 1,000 words used as unevenly as real ones | 5,000 for 9 in 10 of them, 20,000 for all |
| Lessons for 3,000 words, a fifth of the utterances off topic | 20,000 for 87%, 60,000 for 99% |
| Speed on this machine (4 cores, no graphics card) | about 2,600 lessons a second with 1,000 words, 260 with 20,000 |

The speakers in these tests talk about the same relations EIC can see. Real people also talk about things it cannot see,
use one word for several things, and mean things by word order, which is not read yet. Expect real language to need
several times as much, and some of it not to be learnable from events at all.

### When a source arrives

1. **Check** (`training.py`, `check`): license, who made it, private data, whether each line is tied to an event, repeats,
   lines that name a BCSO entry. Text without events is refused, because it cannot show what a word is about.
2. **Set aside** whole systems: 15% for the final test and 10% to see progress, chosen by fingerprint before any lesson.
3. **Learn**, short and well-known scenes first when the source has them. EIC picks between new words, lines it is unsure
   of, and lines by lot. On the made-up world its own choice was no better than by lot, so lot stays in as the comparison.
4. **Stop** when time is up or nothing is gained any more.
5. **Test once** on the systems set aside, with every connection blocked in Python itself (`disconnected`).

What is needed: 50,000 to 100,000 short utterances by many people, about at least 2,000 different events in 100 or more
different systems, each with what was the case before and after and who did it, and each word that matters at least 20
times. Several ways of saying the same thing are worth more than more events of one kind.

### Better than any model in existence

That is the aim. Three measures could show it fairly, against a language model on the same material: understanding gained
for each lesson, being right about what it does not know, and results in the real task. This machine cannot reach the
breadth of a large language model, which has read vastly more text than could pass through it. On that measure EIC will
lose, and the comparison should say so. Today EIC says "none of these" in 60% of the cases where nothing fits, and
wrongly in 11% where something does. That is not good enough yet.

## What the engineer supplied

None of these was learned. Each is a starting value that experience moves, or a limit that must not move.

| Supplied | Where | Why it is there | Moves by |
| --- | --- | --- | --- |
| Reading rules for English | `reader.py` | Without a language model something has to read the words | corrections change how far each is trusted, not the rule |
| Word meanings from the WordNet 3.0 dictionary | `words.*.gz` | A start for likeness of words | not at all; to be replaced by what is learned from events |
| 29 dimensions, from Cody's table, with their words | `dimensions.json` | A start for what may matter | kept, removed, added by the user, by a stage or by EIC |
| 24 needs, their costs and prices | `application.py`, `NEEDS` | Something has to be at stake to weigh | failures, "not needed", and needs EIC adds |
| Starting chances | `application.py`, `USUAL`, `EVENT`, `MAYBE` | What to assume when nothing is known | what is known about the request |
| When a question is worth it | `mind.py`, `MATTERS`, `TROUBLE`, `STAKES`, `MOST_ASKED` | The user's time has a price | the user's setting |
| Permissions and the objective belong to the user | `shared.py` | Cody's rule | never |

## Standards

Kept apart, as in the rest of `assurance/`. No certification or approval is claimed.

- **Method** (NASA NPR 7123.1D): each requirement is traced to code, a test and a check. Tailored: reviews are by AI and
  the owner, not by an independent board.
- **Quality** (INCITS/ISO/IEC 25059:2023): user control and transparency are met by design and tested. Functional
  correctness on real requests, and robustness, are not measured yet.
- **Assurance** (NIST AI RMF): what is supplied, assumed and unknown is shown to the user. Requests and settings stay on
  the user's computer. The licenses of outside data are checked first.
- **Accessibility** (WCAG 2.2 AA): the pages passed an automatic check at three screen widths with no violations. That
  finds only part of the problems, and nobody has tried them with a screen reader.
- **Intelligence**: no claim. That takes the outside sets named in the matrix.

## Known limits

- It reads what is said. What is only implied is mostly missed, in English only.
- On 30 practice requests by the same author as the reader, 28 or 29 were read right for each setting. That says little
  about anyone else's requests.
- The chances in the rehearsal are estimates that have not been compared with real outcomes.
- EIC does not write the result for a request in free words. It hands the understanding on, or designs a system from a
  description in its own format.
