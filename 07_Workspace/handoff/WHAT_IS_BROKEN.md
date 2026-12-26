# What is broken, missing or unknown

From the audit of 26 December 2026. Every fault here is a fault of the way EIC was built. The figures about requests come from the 303 practice requests in [records](records), and `python records/numbers.py` works most of them out again. Not in the records, only in EIC's own memory, are the 413 notes, the use of the older skills, the tries at the online encyclopedia and the 3 of 37 look-ups. Speeds and game scores stand in [REPORT.md](../REPORT.md). The line numbers are those of the code of `9f572b6`.

## Learning and inventing

### 1. Learning has not been shown to help on practice questions

- **What happened:** The same sudoku came out wrong three times, and so did the same Game of Life board (requests 6, 15, 45 and 25, 55, 85). They came right only after the code had been changed again.
- **Why:** A mistake mostly becomes a sentence that the small language model gets to read. Many of these only repeat the right answer or say "check a reliable source". One document task scored 17 points with such a lesson and 17 without. EIC also counts how often each way was right, and since `4a252db` it tries other ways after a told mistake. On pairs of questions about alphabetical order that the builder made, a told mistake did carry over (9 of 10 right, 0 of 10 without). None of the 303 requests shows it.
- **Missing:** An outcome that changes what EIC runs the next time, shown on new problems that others made, once told and once not. [learning_trial](learning_trial) has a test for it.
- **Where:** `bridge/eic/experience.py`, `think_over` (773) and `judged` (549). A beginning lies in [unfinished](unfinished).

### 2. In the practice requests, almost nothing that worked is used again

- **What happened:** EIC tried 33 times to turn a working program into a tool. Seven were made, and none was ever tested or used. It took 413 notes on which approach works and never learned from them. Of its 51 older skills, six were ever used. It did use its own program again once, on [research work](#research-tasks).
- **Why:** Other work and new requests kept cutting it off. The builder had EIC's study time switched off in most runs. Learning from the notes starts at 600.
- **Missing:** A tool made from an ordinary request that solves a later one, and the same for a second kind of research work.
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

- **What happened:** 8 wrong answers passed its check, and 13 right ones failed it. Another 19 times it caught a wrong answer and gave it out all the same.
- **Why:** The same small model writes the answer and checks it.
- **Missing:** For most answers, a check that rests on something else: running it, counting it, a source, another model. Today a program checks only code with tests, limits of length and page numbers.

### 6. Right results are thrown away

- **What happened:** Five times EIC had the right result and gave something else (requests 4, 68, 147, 149, 277). Once its first answer was right and two of its programs overruled it, after misreading the question in the same way.
- **Why:** Two programs that agree raise the certainty too much, though the same model writes both (request 277). In the other four a later draft, a memory or a source about a similar term won, or the result was not handed over.
- **Missing:** Right weights. The rule that is there counts two programs as wrong together only 3 times in 10.
- **Where:** `thinking.py`, `GROUNDS` (36), `together` (89) and `weigh` (114).

### 7. Too few facts

- **What happened:** 107 of 188 look-ups found nothing. The online encyclopedia never gave a page: in the 47 look-ups that turned to it, it refused 21 times, and 26 times EIC did not ask because it was still keeping away. Twice a guess went out as a fact (requests 3 and 130).
- **Why:** EIC has four offline books. The online encyclopedia limits callers who do not say who they are, and EIC then leaves it alone for ten minutes.
- **Missing:** The owner's choice of a way to outside facts. A patch that waits as long as the encyclopedia asks lies in [unfinished](unfinished).

### 8. Harder puzzles and code

- **What happened:** Five puzzles failed because none of the programs written for them came to the right result. Two coding questions were answered with almost five minutes of the model talking to itself (requests 262 and 295).
- **Why:** The small model could not write the puzzle programs. For the coding questions, the step that runs the request's own tests and mends the code was started beside the model's long answer and cut off after 208 and 228 seconds. Where that step finished, the answer was right 10 of 10 times.
- **Missing:** Time for that step to finish, and never handing over the model's thinking aloud as an answer.
- **Where:** `thoughts.py`, `build` (1107).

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

- **What happened:** [08_BCSO_Class_Baseline](../../08_BCSO_Class_Baseline) holds 880 concepts, 5,281 links and 60 axioms. EIC's own code uses none of the concepts, and only one small function of the translator beside them (`reserve` in `translator/finite.py`, taken in by `field.py`, line 11). One older skill, `eic.translate`, works with the concepts, and no practice request used it.
- **Why:** The builder decided to build around it.
- **Missing:** The ontology as the base EIC learns on. Several of its records say what a learning cycle needs, and EIC fails them: Learning cycle (0828), Generalization (0670), Procedural memory (0704), Competence (0450). Analogy (0216) says what a likeness to an earlier case does not yet prove.

### 13. The flowmap was never there

- **What happened:** The diagram that governs the design was drawn from words. 19 of its 28 connections are the builder's guesses.
- **Why:** The builder never had the picture and went on.

### 14. The national standards are on paper

- **What happened:** Of 21 requirements none is validated, one failed its trial, and 20 have no real trial yet.
- **Why:** The builder kept building and put the trials off. ISO/IEC 25059 itself was not read, only descriptions of it.

### 15. Parts that never ran in the practice requests

- **What happened:** At least 18 kinds of step never ran in the 303 requests: apply rule, use tool, try tool, use skill, recheck, tune, compress, tell apart, standing orders, explore world, and eight for whole pieces of work (set a target, calibrate, compare, decide, join, take apart, write part, report). All but `join` of these eight ran in the research tasks. The older skills were reached by another step, `apply skill`, 17 times. [README.md](../README.md) describes tools, the re-working of answers after a recall, and early warnings as if they worked. Rules from examples worked once (request 300) and failed once (266).
- **Why:** The builder tested parts by themselves and never the whole way from a mistake to a better next answer.

## The nine tests of the Artificial Analysis Intelligence Index

Two of the nine were tried. The [index](https://artificialanalysis.ai/methodology/intelligence-benchmarking) asks mostly for long work in a machine or in office programs.

| Test | Share | Result | Why |
| --- | --- | --- | --- |
| [AA-Omniscience](https://artificialanalysis.ai/evaluations/omniscience) | 15% | 32 public questions: 3 right, 1 wrong, 28 not answered. The model alone: 2, 3 and 27 | The small model does not hold the facts, and books are not allowed. Three right first guesses were dropped |
| [HLE-Diamond](https://artificialanalysis.ai/evaluations/hle-diamond) | 10% | never run | Behind a sign-in. About a quarter of the questions have pictures, and EIC sees none |
| [GDP.pdf](https://artificialanalysis.ai/evaluations/gdp-pdf) | 5% | two public tasks, both failed: 16 of 26 points and 2 of 7 | Figures taken from the wrong table, and charts cannot be read |
| [AA-Briefcase](https://artificialanalysis.ai/evaluations/aa-briefcase) | 15% | never run, scored tasks private, one [public sample](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite) | Spreadsheets, mails and chats have to become finished spreadsheets, slides and memos. EIC reads only PDF, TXT and MD as documents (`sources.py`, line 722) |
| [AutomationBench-AA](https://artificialanalysis.ai/evaluations/automationbench-aa) | 5% | never run, scored tasks private, [public examples](https://github.com/zapier/AutomationBench) | Needs mail, sheets and other programs. EIC is connected to none |
| [Terminal-Bench 4.1](https://artificialanalysis.ai/evaluations/terminalbench-4-1) | 10% | never run, tasks public | Up to 500 steps. EIC stops at 60 commands (`place.py`, line 34) and reads back the last 9,000 letters of its own work (line 32) |
| [FrontierCode-AA](https://artificialanalysis.ai/evaluations/frontiercode-2-0) | 15% | never run, tasks private | Up to 500 steps in a real code project. The same limits |
| [Terminal-Bench-Science](https://artificialanalysis.ai/evaluations/terminal-bench-science) | 15% | never run, tasks public | Data with pictures and video, which EIC cannot see. The same limits |
| [FrontierPhysics](https://artificialanalysis.ai/evaluations/frontierphysics) | 10% | never run, tasks private | Up to 750 steps and 20 hours. The same limits |

EIC did three small jobs in a machine that the builder had made, and passed all three. Of the four in [machine_jobs](machine_jobs) one was begun: five commands in eight minutes, not finished when it was stopped.

## Research tasks

From the public practice set of ASI-Bench: sixty tasks, twelve of them for building. EIC tried three of the twelve and none of the other 48. The scores are the builder's own comparison with the references that come with the tasks. The official scorer could not be reached.

| Task | Result |
| --- | --- |
| Aligning pairs of point clouds | 50 of 50 right in 78 minutes, after EIC had been changed on this same task. An earlier try got 3 of 50. The model alone got 0 of 50, and 28 of 50 with long thinking. Told that all were right, EIC did 50 other pairs with the same program in 4 minutes 22 seconds, and all were right |
| Photosynthesis of a leaf | begun more than twenty times, never finished |
| Calcium signals in a cell | begun once, no result, because the builder's measure did not work |

## How it was tested badly

- 136 of the 303 requests repeated a question EIC had already had. At the first meeting it was right in 86 of 117.
- Six right answers were called wrong because of a bad key. All six became lessons, and three of these were handed to later requests.
- EIC was never told the outcome of 83 requests, so it had nothing to learn from.
- The builder was also the examiner. The 110 questions kept for a final test were never asked.
- About thirty questions from public tests, some with the right answer, were written into REPORT.md and three test files, where they do not belong.

## Smaller faults

- The reason EIC gives for a result was false in nine of the ten cases that were looked at.
- Requests of the same kind can be filed under two names, so experience with one does not reach the other. Since `4a252db` a request that reads much like an earlier one takes its name. Others still get a new one.
- In 3 of 37 look-ups the page with the fact was in the books and was not brought.
- Tables on pages of the books are cut to pieces.
- EIC can say that it is very sure of an answer that says it does not know.
- Telling EIC the outcome of an answer from a program it learned from examples ends in an error (`KeyError: 'cases'`), right or wrong, and the outcome is lost. `tally` (529) expects a list that `hypothesized` never writes. Mended in `unfinished/learning_step.patch`.

## What nobody knows yet

- Whether the unfinished learning step helps. It has not been measured with the real model.
- How much a stronger language model would mend.
- Why 12 of the 17 games never got past the first level.
- How EIC does on the seven index tests that were never run.
- Whether the build matches the owner's flowmap.
