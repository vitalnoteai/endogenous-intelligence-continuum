# What is broken, missing or unknown

From the audit of 26 December 2026. Every fault here is a fault of the way EIC was built. The figures about requests come from the 303 practice requests in [records](records), and `python records/numbers.py` works most of them out again. Not in the records, only in EIC's own memory, are the 413 notes, the use of the older skills, the 54 tries at the online encyclopedia and the 3 of 37 look-ups. Speeds and game scores stand in [REPORT.md](../REPORT.md). The line numbers are those of the code of `9f572b6`.

## Learning and inventing

### 1. Learning changes nothing

- **What happened:** The same sudoku came out wrong three times, and so did the same Game of Life board (requests 6, 15, 45 and 25, 55, 85). They came right only after the code had been changed again.
- **Why:** A mistake becomes a sentence that the small language model gets to read. Nothing in what EIC does changes. One document task scored 17 points with such a lesson and 17 without. Many lessons only repeat the right answer or say "check a reliable source".
- **Missing:** An outcome that changes what EIC runs the next time, shown on new problems of the same kind, once told and once not.
- **Where:** `bridge/eic/experience.py`, `think_over` (773) and `judged` (549). A beginning lies in [unfinished](unfinished).

### 2. Nothing that worked is used again

- **What happened:** EIC tried 33 times to turn a working program into a tool. Seven were made, and none was ever tested or used. It took 413 notes on which approach works and never learned from them. Of its 51 older skills, six were ever used.
- **Why:** Other work and new requests kept cutting it off. The builder had EIC's study time switched off in most runs. Learning from the notes starts at 600.
- **Missing:** One case, seen from end to end, in which a program from one request solves a later one.
- **Where:** `experience.py`, `studying` (472) and `give_way` (728); `mind.py`, line 2032.

### 3. No idea of a goal in an unknown world

- **What happened:** In 17 games of ARC-AGI-3 that it had never met, EIC finished 6 levels in 5 games and scored 0.127 of 100. People score 100. It used up all 2,000 actions in every game.
- **Why:** It finds out what each control moves and then tries whatever is new. No step asks what the goal might be, and no other part of EIC takes part, the language model included.
- **Missing:** Forming and testing ideas of the goal, and the rest of EIC at work in the game. Nothing EIC has done so far is a discovery or an invention.
- **Where:** `worlds.py`, `plan` (431).

### 4. What is missing is named and rarely found

- **What happened:** EIC named something missing 78 times in 39 requests. The next step found something 7 times.
- **Why:** That next step is mostly the same small model again, or a few offline books.
- **Missing:** A way to build a new ability, representation or way of reasoning. That has not happened once.

## Answers

### 5. EIC checks its work with the same head that did it

- **What happened:** 8 wrong answers passed its check, and 13 right ones failed it. Another 19 times it caught a wrong answer and had nothing better.
- **Why:** The same small model writes the answer and checks it.
- **Missing:** A check that rests on something else: running it, counting it, a source, another model.

### 6. Right results are thrown away

- **What happened:** Five times EIC had the right result and gave something else (requests 4, 68, 147, 149, 277). Once its first answer was right and two of its programs overruled it, after misreading the question in the same way.
- **Why:** Two programs that agree count as proof, though the same model writes both.
- **Missing:** A rule for which result wins that takes a shared source of error into account.
- **Where:** `thinking.py`, `GROUNDS` (36).

### 7. Too few facts

- **What happened:** 107 of 188 look-ups found nothing, and all 54 tries at the online encyclopedia failed. Twice a guess went out as a fact (requests 3 and 130).
- **Why:** EIC has four offline books. The online encyclopedia limits callers who do not say who they are, and EIC then leaves it alone for ten minutes.
- **Missing:** The owner's choice of a way to outside facts. A patch that waits as long as the encyclopedia asks lies in [unfinished](unfinished).

### 8. Harder puzzles and code

- **What happened:** Five puzzles failed because none of the programs written for them came to the right result. Two coding questions were answered with almost five minutes of the model talking to itself (requests 262 and 295).
- **Why:** The small model could not write the puzzle programs. The coding questions brought their own tests, and EIC does not use them to mend its code.
- **Missing:** Running the tests that a request brings, and mending the code until they pass.

### 9. Simple slips

- **What happened:** Told to write without commas, EIC used one. Asked for a word with given last letters, it gave one that ends otherwise.
- **Why:** The small model guesses where it should count or spell. The check caught both, and the wrong answers went out all the same.
- **Missing:** Mending what the check has caught.

## Speed and crashes

### 10. Slow

- **What happened:** In the three rounds of 30 new questions, half of the answers took longer than 122, 109 and 81 seconds. The model alone took 20, 16 and 13.
- **Why:** Many steps share one small model on three processor cores, and a fifth of the working time went into steps that brought nothing (14,195 of 68,745 seconds).

### 11. It crashes, and that is not mended

- **What happened:** On 26 December the language model was killed twice for lack of memory. The first time the builder ran tests beside it. The second time a search for a question already answered went on, grew to 2.7 GB, and the next question got no answer.
- **Why:** EIC lets its searches count on 60% of the machine's memory as if the language model, 10 to 12 GB, were not there. Nothing ends a search once its request is settled, and nothing starts the model again.
- **Missing:** Counting the model's memory, ending such searches, and starting the model again or telling the person.
- **Where:** `workers.py`, `available` (32) and line 467.

## The foundation

### 12. The ontology is not used

- **What happened:** [08_BCSO_Class_Baseline](../../08_BCSO_Class_Baseline) holds 880 concepts, 5,281 links and 60 axioms. EIC uses none of the concepts, and only one small function of the translator beside them (`reserve` in `translator/finite.py`, taken in by `field.py`, line 11).
- **Why:** The builder decided to build around it.
- **Missing:** The ontology as the base EIC learns on. Several of its records say what a learning cycle needs, and EIC fails them: Learning cycle (0828), Generalization (0670), Procedural memory (0704), Competence (0450), Analogy (0216).

### 13. The flowmap was never there

- **What happened:** The diagram that governs the design was drawn from words. 19 of its 28 connections are the builder's guesses.
- **Why:** The builder never had the picture and went on.

### 14. The national standards are on paper

- **What happened:** Of 21 requirements none is validated, one failed its trial, and 20 have no real trial yet.
- **Why:** The builder kept building and put the trials off. ISO/IEC 25059 itself was not read, only descriptions of it.

### 15. Parts that have never run

- **What happened:** Nine kinds of step never ran in 303 requests: apply rule, use tool, try tool, use skill, recheck, tune, compress, tell apart, rest. (`use skill` is the older road to the 51 skills. The newer one, `apply skill`, ran 17 times.) Among them is every step that uses again a program or tool that EIC made. [README.md](../README.md) describes tools, recalls, early warnings and rules from examples as if they worked.
- **Why:** The builder tested parts by themselves and never the whole way from a mistake to a better next answer.

## The nine tests of the Artificial Analysis Intelligence Index

Two of the nine were tried. The [index](https://artificialanalysis.ai/methodology/intelligence-benchmarking) asks mostly for long work in a machine or in office programs.

| Test | Share | Result | Why |
| --- | --- | --- | --- |
| [AA-Omniscience](https://artificialanalysis.ai/evaluations/omniscience) | 15% | 32 public questions: 3 right, 1 wrong, 28 not answered. The model alone: 2, 3 and 27 | The small model does not hold the facts, and books are not allowed. Three right first guesses were dropped |
| [HLE-Diamond](https://artificialanalysis.ai/evaluations/hle-diamond) | 10% | never run | Behind a sign-in. About a quarter of the questions have pictures, and EIC sees none |
| [GDP.pdf](https://artificialanalysis.ai/evaluations/gdp-pdf) | 5% | two public tasks, both failed: 16 of 26 points and 2 of 7 | Figures taken from the wrong table, and charts cannot be read |
| [AA-Briefcase](https://artificialanalysis.ai/evaluations/aa-briefcase) | 15% | never run, tasks private | Spreadsheets, mails and chats have to become finished spreadsheets, slides and memos. EIC reads only PDF, TXT and MD as documents (`sources.py`, line 722) |
| [AutomationBench-AA](https://artificialanalysis.ai/evaluations/automationbench-aa) | 5% | never run, tasks private | Needs mail, sheets and other programs. EIC is connected to none |
| [Terminal-Bench 4.1](https://artificialanalysis.ai/evaluations/terminalbench-4-1) | 10% | never run, tasks public | Up to 500 steps. EIC stops at 60 commands (`place.py`, line 34) and reads back the last 9,000 letters of its own work (line 32) |
| [FrontierCode-AA](https://artificialanalysis.ai/evaluations/frontiercode-2-0) | 15% | never run, tasks private | Up to 500 steps in a real code project. The same limits |
| [Terminal-Bench-Science](https://artificialanalysis.ai/evaluations/terminal-bench-science) | 15% | never run, tasks public | Data with pictures and video, which EIC cannot see. The same limits |
| [FrontierPhysics](https://artificialanalysis.ai/evaluations/frontierphysics) | 10% | never run, tasks private | Up to 750 steps and 20 hours. The same limits |

EIC did three small jobs in a machine that the builder had made, and passed all three. Of the four in [machine_jobs](machine_jobs) one was begun: five commands in eight minutes, not finished when it was stopped.

## How it was tested badly

- 136 of the 303 requests repeated a question EIC had already had. At the first meeting it was right in 86 of 117.
- Six right answers were called wrong because of a bad key. One of them became a lesson.
- EIC was never told the outcome of 83 requests, so it had nothing to learn from.
- The builder was also the examiner. The 110 questions kept for a final test were never asked.
- About thirty questions from public tests, some with the right answer, were written into REPORT.md and three test files, where they do not belong.

## Smaller faults

- The reason EIC gives for a result was false in all five cases that were looked at.
- Requests of the same kind are filed under two names, so experience with one does not reach the other.
- In 3 of 37 look-ups the page with the fact was in the books and was not brought.
- Tables on pages of the books are cut to pieces.
- EIC can say that it is very sure of an answer that says it does not know.
- Telling EIC the outcome of an answer from a program it learned from examples ends in an error. `tally` (529) expects a list that `hypothesized` never writes. Mended in `unfinished/learning_step.patch`.

## What nobody knows yet

- Whether the unfinished learning step helps. With the real model it solved 0 of 8 new problems.
- How much a stronger language model would mend.
- Why 12 of the 17 games never got past the first level.
- How EIC does on the seven index tests that were never run.
- Whether the build matches the owner's flowmap.
