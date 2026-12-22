# How EIC understands a request

EIC keeps one picture of every request: what the user wants and why, the reality it meets, and how the result will be
used. Every stage reads that picture, adds to it and revises it. The settings page, the reading of a request and the
Understanding panel are three ways into the same picture.

Every requirement, with its stage, owner, state and proof, is in `assurance/UNDERSTANDING_MATRIX.csv`. A line called
built has a test. A test shows that a part does what it says. It does not show that the part helps, and that has not been
shown for most of them. Two tests by outside writers have been run, see "Outside tests".

## The way a request goes

1. **Heard.** The message is kept word for word (`mind.py`). A correction changes the open request.
2. **Read.** The reader takes from the words what they state: kind, outcome, reason, receiver, dates, rules, events
   (`reader.py`). It works by grammar and a dictionary, with no language model.
   Then the situation behind the words (`situation.py`): who receives it, what they know, what they will do with it, how
   long it lasts, what can happen, what a mistake costs. What is only implied is marked as assumed, with its chance.
3. **Filled in.** Permanent settings, earlier requests that were alike, and the dimensions of reality that stand out
   (`store.py`, `experience.py`, `reality.py`).
4. **Rehearsed.** The result is followed from arriving to serving its purpose. A part is added when leaving it out
   would cost more than putting it in (`application.py`).
5. **Asked, rarely.** One question, only when the likely answers lead to results that do not fit each other. Where one result
   serves every likely reading, EIC carries on and shows its guess. Who sets "also about smaller things" is asked more.
6. **Worked on.** For a system in EIC's format, the request steers the design, and a design that fails in the use the
   user described is made to stand it or shown to be impossible (`work.py`).
7. **Learned from.** The user is the one who sees reality. EIC asks what happened when the result was used, and keeps what
   the user saw apart from what they think was the cause. What was seen counts in full, a believed cause a fifth of that,
   and where the two point to different parts both are kept. A correction changes how far a reading rule is trusted. A failure in use changes what is weighed.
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

## From the words to the situation

The first version knew the words it had been given. This one knows what a word is a kind of, and what people say follows
from it, so that a word nobody listed still says something.

| Knowledge | Source | In EIC |
| --- | --- | --- |
| What a word is a kind of: a nurse is a professional | WordNet 3.0, `tools/build_kinds.py` | 68,709 words |
| What people connect with a situation: harm, loss | ATOMIC 2020, CC BY 4.0, `tools/build_consequences.py`, `ATOMIC_LICENSE.txt` | counts from 1,130,077 statements, no sentence kept |

Two rules hold it back. Finding no sign of harm is never taken for safety: "which mushrooms can we eat" has no such sign.
And whoever has to be told something is not taken for an expert in it, whatever their work is.

What it changed, on 44 requests by the author of the reader. 24 were used to tune it. The other 20 were not, but their
totals were looked at several times. This steers the work and is **no evidence** that EIC understands anyone else:

| | Tuned on (24) | Not tuned on (20) |
| --- | --- | --- |
| Facts right, of 149 and 128 | 117 | 77 |
| The same with the kinds of words mixed up by lot, five times | 94 to 98 | 66 to 70 |
| The same without what people connect with a situation | 111 | 77 |
| Picking what matters, from the words and the user (1 is perfect, by lot is below 0) | 0.51 | 0.48 |
| Best fixed list, written by someone who knows the answers | 0.27 | 0.29 |
| The same with the kinds of words mixed up by lot | 0.40 to 0.48 | 0.29 to 0.48 |
| From the words alone, without the user's settings | 0.51 | 0.56 |

So knowing what words are kinds of gives more right facts. That it leads to better choices is not clear yet, since one
mixture did as well on the second set. What people connect with a situation added a little on the first set and nothing on
the second. The user's settings have not been shown to add anything. Of what is only implied, 13 of 42 facts were right on
the second set, and the most common answer gets 19: EIC stays silent on 21 of them. Repeat with `practice/understanding/without.py` and `outside.py`.

## Outside tests

Requests written by someone who had not seen how EIC reads, run once with every connection blocked. This thread gets totals only.

| Choosing what a result needs, equal number of picks | 60 requests, f6c3808 | 72 new requests, 2a4a47b |
| --- | --- | --- |
| Words and user | 0.17 (no user was given) | 0.24 |
| After one question | 0.25 | 0.38 |
| One fixed list | 0.29 | 0.23 |
| Neither, settings only, words only | | 0.06, 0.12, 0.15 |
| Facts right (always the most common answer) | 61 of 151 (52) | 148 of 413 (154) |

In the 60 requests of the second set that had a made-up user, the settings raised the score from 0.18 to 0.29 (likely gain
0.06 to 0.16). The two sets are not the same, so their columns cannot be compared.

What the second test found wrong, and what was changed after it. None of it has met outside requests yet:

- **An old setting won over the message** in 4 of 12 requests. EIC did not understand letting go of something: "skip the
  references" was read as wanting references. It does now, and does not take it for a prohibition. The order of evidence is
  now: your direct word, what the words say, what they clearly point to, settings, earlier requests, what is usual. What
  hung on an earlier receiver or outcome is not carried to another one, and "this time" stops carrying over altogether.
- **About 9 parts named where about 3 are right.** Every part takes attention from the others, so each next one has to be
  worth more (`CROWD`). What the user asked for directly is never crowded out, and what was left out is shown.
- **Most facts are missed.** Not solved. The learned reader is being made in the hypertraining work.

## The architecture of 22 December 2026, stages 01 and 02

`EIC-Architecture.pdf` is the design now. What it changed here:

- **The living chart** (`chart.py`). Its 28 dimensions are places to look, each with the settings that hold it. A dimension is
  known, guessed, open or not touched by the request. A guess is never shown as known. The sides of reality, such as legal or
  biological, stay as what EIC notices around a request.
- **When EIC asks** (`Rehearsal.split`). For each open setting it works out the result every likely answer would lead to, and
  whether one result can serve them all. It asks when even the best single result loses more than `PART` (0.2) under a
  likely answer, and the answer is worth the trouble of giving it. Likely means a chance of 0.2 or more (`LIKELY`).
- **Connected tasks** (`tasks.py`). The orders in a message become tasks, with which one needs which, and what they share.
- **Stop, pause, go on.** Said alone, these words do that. They end every permission for a live system and keep what was made.
  Words can also take a permission back. They can never give one.
- **A change reopens only what it touches.** EIC says which parts a change added or took out. A rehearsed draft counts no longer
  when what it was held against has changed.

Both numbers above are supplied, not learned. On the engineer's own requests, which are no evidence, the new rule asked in 17 of
24 and 14 of 20 cases, and one answer moved the choice of parts from 0.51 to 0.55 and from 0.47 to 0.48.

## What the settings do

There are 83 settings. Each one now does one of these things, and none is only kept (`tests/test_settings_work.py`):

- **It moves the rehearsal.** A place far from help makes a lost connection likely. A mistake that cannot be undone makes a
  second look worth more. (`terms.py`, `LEAN`)
- **It asks something of the result**: a cost limit, a law, a tone. EIC lists it, hands it on and checks a draft for it. The
  check looks for signs and close words. It cannot judge the content, and says nothing about a tone. (`terms.py`, `DEMAND`)
- **It steers how EIC works or asks**, as before. The three about acting outside wait for a live system.

EIC does not write the result for a request in free words. For those requests a setting therefore changes what is asked of the
result and not a finished result.

**What nobody said** is shown as a guess with its chance, and one press sets it.
**The three models speak against each other** (`models.py`): what is known about you, about reality, and about the use. A guess
that is challenged is held less firmly, which can make it worth a question. Your own word stands.
**Another route** is named when the reason you give is trouble. EIC does not know that it is better.
**Who does what to whom** is read from the order of the words (`clauses.py`).
**The stages** get the picture through `mind.desk(id)` (`connect.py`): 03 what is missing, 04 possible classes with their odds,
05 what is and what should be, 06 what an ability is for, 10 what the result has to be like. Their owners have to use it.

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

0. **Several sources at once** (`gather`). Each names the one `part` of EIC it trains and brings its own license record and
   its own share set aside. A line held back in one source is taken out of the lessons of all others.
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
| Which kinds of words stand for which option | `situation.py`, `KINDS`, `OCCASION`, `SKILL` | EIC's settings have to be tied to the dictionary somewhere. It names groups such as "professional", not words | corrections change how far each rule is trusted |
| What usually goes with an outcome | `situation.py`, `OFTEN` | A start where the words are silent | what the user confirmed for that outcome |
| How strong a sign must be | `situation.py`, `HARMFUL`, `COSTLY`, `LEAST` | Below it EIC says nothing | not yet |
| How a permanent setting weighs on one request | `application.py`, `HABITS`, `NAMED` | A habit should count for less where it does not fit | failures and "not needed" |
| How much dearer each further part gets | `application.py`, `CROWD` | Attention is limited. Set on 24 requests by the engineer | "not needed", and parts that turned out missing |
| When this request's words count before a setting | `shared.py`, `CLEAR` | A weak hint should not undo what the user set | not yet |
| What hangs on the receiver and on the outcome | `experience.py`, `HANGS` | What was true for one person need not be for another | not yet |
| What each answer asks of a result, and how far it moves the rehearsal | `terms.py`, `LEAN`, `DEMAND`, `SPEAK` | An answer has to mean something before anything was learned | the weight of the parts it moves |
| What cannot both hold in use | `models.py`, `APART`, `DOUBT` | Six pairs such as "it has to be tested" and "it is due tomorrow" | not yet |
| A believed cause counts a fifth of a seen one | `experience.py` | People see what happens better than why | not yet |
| Word meanings from the WordNet 3.0 dictionary | `words.*.gz` | A start for likeness of words | not at all; to be replaced by what is learned from events |
| 29 dimensions, from Cody's table, with their words | `dimensions.json` | A start for what may matter | kept, removed, added by the user, by a stage or by EIC |
| 24 needs, their costs and prices | `application.py`, `NEEDS` | Something has to be at stake to weigh | failures, "not needed", and needs EIC adds |
| Starting chances | `application.py`, `USUAL`, `EVENT`, `MAYBE` | What to assume when nothing is known | `USUAL`: what this user confirms, each counting against six supplied cases |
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

- English only. What is only implied is still missed more often than not, and some of what it assumes is wrong. It is shown
  as assumed, with its chance, and one press changes it.
- On 30 practice requests by the same author as the reader, 28 or 29 were read right for each setting. That says little
  about anyone else's requests.
- The chances in the rehearsal are estimates that have not been compared with real outcomes.
- EIC does not write the result for a request in free words. It hands the understanding on, or designs a system from a
  description in its own format.
