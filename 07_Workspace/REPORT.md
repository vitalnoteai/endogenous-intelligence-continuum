# EIC: where it stands

Written on 25 December 2026, for the commit that follows `6cad887` and what has been measured up to it. Every figure here comes from a run that was made, and every run was made through the entry an owner uses. Where something was not run, it says so. The pass marks are those of [ENGINEERING.md](ENGINEERING.md), which is generated from `evaluation/baseline.py` and governs.

EIC is not superintelligent. None of its 21 requirements is validated, one has failed its trial, and the other 20 have tests by the builder but no trial from outside yet.

## The five marks

| | Mark | Pass | Standing |
| --- | --- | --- | --- |
| M1 | Finds the method itself (ASI-Bench, condition B3) | above 51.6, the best of 18 systems | not measured: the official scoring program could not be reached from the builder's machine |
| M2 | Works out what nobody explained (ARC-AGI-3, public games) | 100%, the human level | 0.127 of 100. Failed |
| M3 | Does what people ask of it (ordinary questions written by others) | right more often than its language model alone (p < 0.05), at least 95% answered, and every question of a practice round right | latest fresh round 25 of 30, the model alone 21 (p = 0.14). Not met |
| M4 | Is superintelligent (the definition) | M1 and M2 above the best human results known, M3 above experts in every field | not met |
| M5 | Stands on the Artificial Analysis Intelligence Index 5.1.1 | a score in each of its four categories, above the language model inside EIC in each | General: 5.77 of 15 against 5.12 for the model alone, on 32 open questions that have become practice material, a lead that chance alone gives one time in three. Knowledge work: neither passed a sample task; of the two tasks' 33 points the model alone met 14, EIC 20 before this commit and 18 with its change to the choice of pages. Coding and science: no task of the index run. Not met |

## M3: ordinary questions

Each round is thirty questions drawn by chance from public sets in ten groups: facts, trivia, reading, logic, sums, puzzles, school and college fields, clinical cases, code, and writing to wishes. The language model that works inside EIC answers the same thirty alone. After every answer EIC is told whether it was right, as a person would tell it, and it keeps one memory across all rounds.

| Round | Questions | EIC | Model alone | Median seconds, EIC / model |
| --- | --- | --- | --- | --- |
| First set, first meeting | 30 | 19 | 18 | 80 / 14 |
| First set, asked a seventh time after being told | 30 | 30 | 18 | 0 / 14 |
| Fresh set, first meeting | 30 | 25 | 21 | 122 / 20 |

The 30 of 30 is memory and no more than that: 29 of those answers came from what EIC had been told about exactly these questions. It shows that what EIC is told stays, and nothing about what it can work out.

The fresh set is the measure of ability. By group, EIC against the model alone, of three each: facts 2 to 0, trivia 3 to 1, reading 2 to 1, logic 3 to 3, sums 3 to 3, puzzles 1 to 1, fields 2 to 3, clinical 3 to 3, code 3 to 3, wishes 3 to 3. Six questions only EIC got right, two only the model. A lead of this size comes about by chance in one of seven such comparisons, so it proves nothing yet.

The five answers of the fresh set that were marked wrong, word for word:

1. Asked which tennis player was fined for walking off court at Acapulco in March 2021 (Damir Dzumhur), EIC wrote: "The tennis player was **Milos Raonic**. He faced a disciplinary probe and was fined for walking off the court during the 2021 ATP 500 event in Acapulco, Mexico." It held this at a certainty of 0.083 and said so only on a note beside the answer. The fact stands in none of its books. Since commit `18cf9f7` such an answer begins with the sentence that EIC is not sure of it.
2. Asked when a darts championship began, where the set wants "the day after Christmas Day", EIC wrote: "The 2005 Ladbrokes.com World Darts Championship began on Boxing Day, 2004." That is the same day. The examiner's rule counts it wrong for both sides, and the rule was left alone.
3. Asked whether "some ants are not spiders" follows from "all ants are dolphins" and "some dolphins are not spiders", EIC answered "No". The set's key says "Yes", and the key is false: a world with one dolphin that is neither ant nor spider makes both statements true and the conclusion false. The model alone also answered "No".
4. Asked for the counts of machines and parts after applying five numbered rules, EIC wrote: "I could not work this out in the time there was." Its program had come to the right counts twice. Both results were thrown out, because EIC took the five rules for the answers to choose from. Mended in `18cf9f7`.
5. Asked for an example of a transfer earning, EIC settled on a welfare payment (G) at a certainty of 0.81, where a cashier's ordinary wage (B) is right. Its library has no passage that names the term, and the step that reads the sources took a passage about transfer payments as settling it. Still open.

With the two keys set aside that are false or that reject the same day, which is the builder's judgement, the fresh round stands at 25 of 28 for EIC and 21 of 28 for the model alone.

## M5: the Artificial Analysis Intelligence Index

The index, version 5.1.1, has four categories of equal weight and nine tests. What can be reproduced on the builder's machine:

| Category | Test, share of the index | Open material | Standing |
| --- | --- | --- | --- |
| General | AA-Omniscience, 15% | 300 public questions beside the 3,000 of the test itself | 32 of a chance sample of 60 were asked under the index's rule of no tools, and graded blind. On the code of this commit EIC 5.77 of 15, the model alone 5.12: above its model for the first time, by four answers that differ, on questions that have become practice material |
| General | HLE-Diamond, 10% | behind a sign-in | not run |
| Knowledge work | GDP.pdf, 5% | two sample tasks | run again twice with 1,200 seconds a task and graded blind against the tasks' own lists of points. Neither side passed a task. Of 33 points the model alone met 14, EIC 20 before this commit and 18 with its change to the choice of pages |
| Knowledge work | AA-Briefcase 15%, AutomationBench-AA 5% | private, or out of reach | cannot be run here |
| Coding | Terminal-Bench, 10% | public repository | needs the owner's leave to attach the repository. On three practice tasks of the builder's own, EIC left 3 of 3 machines as the tasks' own tests wanted them |
| Coding | FrontierCode-AA, 15% | private | cannot be run here |
| Science | Terminal-Bench-Science, 15% | public repository | needs the owner's leave to attach the repository |
| Science | FrontierPhysics, 10% | private | cannot be run here |

The knowledge test says in its own instruction that no answer is better than a wrong one, and it counts a wrong answer against whoever gave it. In an early try EIC handed over "Approximately 30-50%" at a certainty of 2 in 10, where 4 to 15 per cent was right. Since `e79ca01` EIC says that it does not know, and names no guess, wherever a person asks for that and its result is likelier wrong than right by its own account.

Under that rule and without tools, 32 questions were asked of both, and a reader that did not know whose answer it read graded them by the index's own rule: ten points for the share that is right, five for the share of the others that is not wrong. On the code of `8334561` EIC gave 1 right answer, 1 wrong and 1 partly right, and declined 29: 5.15 of 15. The model alone gave 2 right, 2 wrong and 1 partly right, and declined 27: 5.29. Before `8334561` EIC had given 6 wrong answers to the same questions and stood at 4.62.

Three changes followed, and the first made it worse. The builder had reasoned that the two answers which went out at a certainty of 2 in 10 or less should have been declined, built a step that reads the wish for no answer rather than a wrong one out of a test's instruction, and expected a gain. The run on that code came to 4.83. Three answers that EIC had withheld went out all the same, in the language model's own hedged words, each naming a guess, and each was graded wrong. Since this commit a withheld answer goes out in one plain sentence of EIC's own: "I do not know this. I found nothing that is likelier right than wrong, and you would rather have no answer than a wrong one."

On the code of this commit the same 32 questions came to 3 right, 1 wrong and 28 declined for EIC, 5.77 of 15. In the same blind grading the model alone stood at 2 right, 3 wrong and 27 declined, 5.12. It is the first blind grading in which EIC stands above its own model on this test, and it is no secured lead: four of the 32 answers differ, three in EIC's favour and one in the model's, and chance alone gives that one time in three. Two of EIC's three right answers and its one wrong answer came from programs that EIC wrote and ran itself. The step that works a result out from the request's own words, new in this commit, was tried 25 times in this run and reached a result once, in one of the three right answers.

The wrong answer shows a fault that is still open. Asked from when on a thing holds, a program of EIC's tried the thing once in the interpreter it ran in and printed that it works. EIC took the printout for the result that was ordered, and its answer began: "The result has been worked out and is settled:", which are words of the instruction to the step that writes and no words for a person. It then named a version that no step had found.

A knowledge-work task brings documents. In the first run of the two sample tasks EIC wrote that no document had been sent, and scored nothing. The path was mended since on six practice questions of the builder's own, about a 45-page manuscript and about this report. On the code as it stood before the last three mends, four of the six answers were right, one was right and hedged at 32 in 100, and one was wrong. After the second of those mends five were right, in 77 to 251 seconds, and the sixth named three real passages and gave one of them the number of the next page. With the third mend a program held that page number against the page and put it right, and the answer went out in 123 seconds. Two of the six answers held one clause that says more than the page does. On the code of this commit all six were asked again: each holds what the builder's key asks for, in 85 to 450 seconds, and the answer that had given one passage the number of the next page names three right pages.

Both sample tasks were then run again, for EIC and for the model alone, with 1,200 seconds a task, and a reader that did not know whose answer it read held each answer against the task's own list of points. A task counts as passed only if every point is met, and neither side passed either task. The first task brings a regulator's quarterly report of 44 pages and asks for a briefing, and its list has 26 points. The model alone, which read the first 36,000 letters, met 12. EIC met 18 on the commit before this one. This commit lays a page for every part of a request before the step that writes, which was meant to raise that figure, and the run on it met 16: the change is no gain on this task. Eight points were missed in all three answers: the comparisons of one group of banks with the whole industry, and of one region with the country. Their figures stand in about ten rows of two tables on pages 11 and 28, the request names none of those rows, and the rows never lay before the step that writes. The second task brings a scanned engineering document, and its list has 7 points. The model alone met 2, and EIC met 2 in both of its runs, at a certainty of 1 in 10 by its own account. EIC reads no values off drawings and charts.

Whatever comes of these runs will be runs of our own on the open part, graded blind by a reader that does not know whose answer it reads, and no score of Artificial Analysis. The index's rule for the knowledge test allows no tools. EIC with its own library is a second measurement and is named as one wherever it appears.

## How it works, in the terms of a ward

A request is admitted, not answered: what is meant, what is needed, what is true now, what has to change and how success will be told are written into one lasting record before anything else happens. One controller then orders examinations, one at a time, each chosen by what it has brought before for this kind of work and what it costs in time: a first impression, a second opinion, a look into the books, a program that is run, a skill, a tool made earlier. Every finding is charted with what it rests on. Results that agree raise the certainty, results that disagree lower it, and two results from one misreading count as one witness. Before discharge, a step that did not write the answer reads it against each thing that was asked for. A document that comes with a request is entered at the door with its name, its pages and how it begins, and is laid out page by page for whoever reads it. What was read off a page is read back against that page by a step that did not read it the first time, and that step has to copy the words that settle it. A page number in an answer is held against that page by a program. The answer goes out with what it rests on and how sure EIC is. What the person says about it afterwards comes back into the record: the trust in each kind of evidence, the time each step takes, lessons for this kind of request, and examples.

When nobody asks anything, EIC studies: it thinks over what it was told was wrong, and makes tools of programs that solved a request. A new tool runs beside a fresh program on real requests until it has been right twice, and loses its standing as soon as it is wrong.

## What its learning has done so far

- What it is told stays: 30 of 30 on questions it had been told about.
- The trust it puts in each kind of evidence is counted from outcomes, 139 of them when this was last counted. Counted over every answer that rested on it, alone or with others: a source was right in 17 of 20, the model's own knowledge in 25 of 34, a program in 9 of 12, a result that was tried out in 6 of 6, a vague first thought in none of 11.
- It says how sure it is, and in the fresh round that held: it gave 0.80 on average and was right in 0.83. Of 24 answers at 0.8 and above, 22 were right.
- It has not yet made a tool that was then used on a new request. In its first study period it made two tools, and both were withdrawn on drill cases that the language model itself had made up, which is no sound examiner. Tools now qualify on real requests only. That has not been seen working with the real language model.

## What is still wrong

- It is slow. Half of all answers within a minute is the mark; in the fresh round 2 of 30 were. Over 28 answers of that round it went on working for 1,208 of 4,175 seconds after the result it finally gave had been found.
- A source about a similarly named thing can be taken for the answer. One more sentence in the reading instruction was tried on 12 past look-ups: it found the same 6 right answers and added one wrong one, so it was not built. Read again with a fixed draw, the look-up of the transfer earning question found nothing, so that fault lies in how much one draw of the language model differs from the next.
- Facts that stand in none of its books stay unknown, and until `18cf9f7` a guess could go out as a statement.
- It names the same kind of work differently from one request to the next, which thins out what it learns per kind.
- Unknown worlds: 0.127 of 100.
- Work in a task's own machine, by commands, has been run on three practice tasks of the builder's own only: 3 of 3 by the tasks' tests. The model alone has run one of them. No task of the index has been run.
- A test program that the language model writes for the form of an answer raised false alarms on two of three practice requests about documents. One cost 270 of 423 seconds. The other made EIC put words into a note that nobody had asked for. The look that is meant to confirm such an alarm agreed with the false one three times of four when it was told the alarm, and a reader that was not told passed the same text four times of four. Since this commit no test program that the language model writes judges the form of an answer, and a limit of length is read off the request as a number and compared by a program.
- Under the index's rule of no tools, what EIC knows is what its language model knows. It declines better than the model, and in the latest run a program of its own worked out one result that the model alone got wrong. One case proves nothing yet.
- A program's printout can be taken for the result that was ordered, as in the wrong answer of the latest run. A reader that was to say whether a program's result is of the kind that was ordered refused both faulty results it was shown, and also 8 of 10 results that had been right, so it was not built. Open.
- The wish for the answer alone, without reasons, was noted in none of the 32 requests that state it, and the step that writes a settled result adds reasons.
- A long document does not fit before the step that writes, and its pages are chosen by the words they share with the request. Tables whose rows the request never names are not found that way. A reader that lays a table's numbers under the names of its columns is built and tested, and the language model read 14 of 14 single values rightly off its form where it read 7 of 14 off the plain text. It is not part of this commit, because no run of a real task has shown its worth yet.
- EIC held its two briefings for the first sample task at a certainty of 0.889, and they met 18 and 16 of 26 points. For long written work its certainty says how the draft passed EIC's own check, and not how much of what was asked is in it.
- EIC has been told no outcome for its 27 latest answers about documents, so it has learned nothing from them yet.

## What the evidence cannot carry

- The builder is also the examiner. Questions come from public sets and are drawn by chance, but the builder chose the sets, wrote the examiner's rules and changed them seven times, each time for both sides.
- Every round named here is development: the builder read EIC's record of single questions and mended what it found, then asked fresh questions. No sealed trial has been run. 110 sealed questions wait unread.
- The questions may be in the language model's training data. That holds for both sides alike.
- The governing diagram, with its 17 functions and 28 connections, exists in this repository only as the builder's reconstruction. Nineteen of the 28 connections are that reconstruction and have not been checked against the owner's picture.
- The index figures are runs of the builder's own on 32 of the 300 public questions of one test, graded by a blind reader of the builder's choosing and not by the index's grader. They are no scores of Artificial Analysis. Two blind readers gave the same answers of the model alone 5.29 and 5.12.
- The 32 questions are practice material by now. The builder read EIC's and the model's answers to them against their keys and built three changes on what it saw, so the latest figure shows that the mends work on these questions and is no independent test. EIC's first answer is drawn with chance, and two runs of one code differ by about as much as the effects measured here. EIC's own programs were allowed under the rule of no tools. The model alone was given 6,000 word parts for an answer where the index gives 16,384.
- The document path was mended on six questions that the builder wrote about two documents of this repository, against the builder's own keys. Every mend followed the reading of EIC's record of one of those answers, and the later runs met a memory that had seen the questions. The six right answers are practice. They prove nothing about a document that EIC has not met.
- The two sample tasks for knowledge work are practice material: the builder read both tasks, their lists of points, every answer and the blind readers' reports. The time of 1,200 seconds and the 36,000 letters that the model alone reads are the builder's choice. The blind readers were of the builder's choosing and could not hold a figure against the documents. During these runs EIC's look-ups sent search words taken from the documents to its books and to an encyclopedia on the web.
- ISO/IEC 25059:2023 was not read. Its quality characteristics are taken from published descriptions, and no conformity is claimed.
- EIC is not for decisions about patients.

## The builder's mistakes that changed results

- Every round named here, the fresh one included, ran with EIC's own study switched off by a setting of the builder's, so tool-making was never exercised in a measurement.
- One start of EIC left out a setting, and the seed that a new project begins from replaced the time estimates, the trust in each kind of evidence and the field that the lasting memory had learned. The memory was put back from a copy, and a seed is now given only to a project that holds nothing yet.
- EIC was told "wrong" for the right syllogism answer, because the key was false, and could not be told otherwise at the time. A verdict that reopened a request can now be taken back.
- One round ran on code whose full test set had not finished, and one push went out before its tests had. Both were caught and are named in the commit history.
- Twice the builder told the owner the figure that a full run would reach, 5.31 and 5.94, from single probes. The runs came to 4.83 and 5.77. Only figures from full runs that were graded blind are given since.
- One step was built before the probe that was to decide on it had come back, and it was withdrawn.
