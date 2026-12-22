# What EIC declares for the 30-domain exam

Command: `python3 run.py`. One JSON object in on standard input, one out on standard output, reasons on standard error.

**Which parts of EIC take part.** The Problem finder, Grounder, Compiler, Reasoner, Planner, Regulator and the permission rules are the code of the main loop. `eic/exam_models.py` turns the packet into what they work from. `eic/exam_tree.py` runs them ahead of time on readings that the rival models imagine, and joins the moves they choose into one plan. `eic/exam_plans.py` checks the LLM's plan, plays it, EIC's plan and doing nothing in every rival model, and hands in one of them.

**What the packet teaches instead of practice.** The Compiler takes as stated: each signal's noise and delay, what a move changes in a healthy system and for how long, where harm begins and what it is worth, and that a fault began a few ticks ago.

**What does not take part, and why.**
- Learning from results, the sealed check of each prediction, the Cause finder and the slow loop: the plan is handed in before anything happens.
- Asking the LLM: the exam has asked already. Its reply is the second, unproven Answer and one candidate plan.
- The Grounder's safe push: it needs an answer from the real system. Roles are found once, from the history, and not again on imagined readings.
- "Has the system itself changed?" is asked of the history only. Imagined readings cannot show it.

**What BCSO does here.** `{"describe": true}` lists every link in use and each conclusion drawn from them. The Grounder reads how a role behaves under strain. The Compiler reads which equation ties a signal of that role to load, store and unmet need. The signal the packet calls key is taken to be the regulated quantity.

**What is written into the code as well as in BCSO.**
- The eight role ids and the relation ids that are looked up, and what each relation type says about its two ends.
- The shape over time of each of the six behaviours.
- When function and a regulated quantity both fall, function falls deeper. When effort and a regulated error both rise, effort stops first.
- Reserve is capacity minus demand, and capacity is the smaller of what the store supports and what can be delivered.
- How many signals of each role a brief usually shows.

**When links are missing or wrong.** They are used as they stand. No check asks whether the graph looks right, and there is no safe mode. A role with no conclusion is given to no signal. If no equation ties the key signal to unmet need, no forecast shows a repair doing any good, so the LLM's plan is kept, or nothing is done when there is none.

**Assumptions that nothing in the packet states.**
- Without practice, a store is taken to refill by itself once a fault is mended, and an untreated fault to run it empty in time. The first draft assumed neither. It foresaw far too little harm and too little recovery on our own artificial systems, and was changed there.
- A total loss lies as far past the limit as the limit's own size.
- A test that the LLM's plan, or a shared rare word, ties to a repair is right 8 times in 10.
- A move that wears off is never the repair.
- The LLM's plan is changed only for one that cuts the expected harm, not just the price, and by more than the Regulator's margin.

**Measured on our own artificial systems** (`practice/exam_systems.py`). Mean loss, lower is better. "Old" is the simplified stand-in this path replaced. Ranges are paired 95% bootstrap ranges.

| | 40 systems (90000-90039) | old | 20 systems (92000-92019) | old |
|---|---|---|---|---|
| nothing done | 1173 | 1173 | 887 | 887 |
| the reply as it stood | 792 | 792 | 445 | 445 |
| **EIC with the reply** | **471** | 542 | **231** | 229 |
| EIC without a reply | 725 | 810 | 561 | 403 |
| EIC, links scrambled | 761 | 660 | 445 | 231 |
| EIC, swapped in the same shape | 487 | 542 | 251 | 231 |
| EIC, relation types reworded | 449 | 542 | 322 | 231 |

- Against the reply: -321 [-778, -62], and -214 [-439, -47] on the 20.
- Against the old path: -71 [-571, 267], and +2 [-25, 25]. No gain is shown. One system (90029: 89 against 7868) carries the first figure. Without it the new path is worse, 481 against 354, and its median is worse too, 162 against 130.
- Against links in the same shape but swapped: -16 [-53, 7], and -20 [-69, 16]. Reworded: +22 [-35, 93], and -90 [-203, -1]. So these systems do not show that the true links beat such changes. Scrambled: -289 [-746, -14], and -214 [-439, -48].
- Plans changed by a control, of 40: scrambled 28, swapped 30, reworded 28 (old: 20, 1, 1). In 27, 26 and 23 the moves differ too. Of 20: 17 each.
- No refused and no forbidden move from EIC.
- Weakest where the reply is confidently wrong: 1105 against the old 465 on the 40. The Planner waits for evidence before a second repair; the old path usually queued one at once.
- The 40 systems had been seen when two late faults were corrected: the plan now goes on from where the LLM's plan ends, and the branch with most harm ahead is thought through first. The 20 were fresh.

**Limits.** `known_schedule` is free text and EIC does not read it. The latest 60 readings are used. A case whose ticks times moves pass 12,000 gets no plan of EIC's own: only the reply is weighed.
