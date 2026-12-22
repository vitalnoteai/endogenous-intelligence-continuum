# What EIC declares for the 30-domain exam

Command: `python3 run.py`. One JSON object in on standard input, one out on standard output, reasons on standard error.

**Which parts of EIC take part.** The Problem finder, the Grounder, the reserve rules, the permission rules and the Regulator are the same code as in the main loop. The Compiler, Reasoner and Planner are not used: they learn a system's equations from practice cases and from results during a case, and the exam gives neither. `eic/exam_models.py` and `eic/exam_plans.py` do that work in a simpler way, written for one-shot plans. A result here is therefore evidence about the exam path, not about the full loop.

**What BCSO does here.** `{"describe": true}` lists every link in use and the 8 conclusions drawn from them. They tell the Grounder what each role does under strain. From the roles come: which signals count and which are decoys, how long the reserve lasts, and which signal to check after a repair.

**What is written into the code as well as in BCSO.**
- The eight role ids and the ten relation ids that are looked up.
- The shape over time of each of the six behaviours (rises then stops at a ceiling, holds then slips, and so on).
- When function and a regulated quantity both fall, function falls deeper. When effort and a regulated error both rise, effort stops first.
- Reserve is capacity minus demand, and capacity is the smaller of what the store supports and what can be delivered.
- How many signals of each role a brief usually shows.

**When links are missing or wrong.** They are used as they stand. No check asks whether the graph looks right, and there is no safe mode. A role left with no conclusion is not given to any signal. The key signal still counts, and with no store known, the time left is taken from how long the fault has lasted.

**What was measured on 240 artificial systems of our own.** BCSO made no measurable difference: intact, swapped and reworded links gave mean totals of 435, 426 and 431. These systems were made by the same people as EIC, and none is from the exam.

**Not used.** `known_schedule` is free text and EIC does not read it. When the LLM's reply is already right, EIC's changes cost about 19 points on average.
