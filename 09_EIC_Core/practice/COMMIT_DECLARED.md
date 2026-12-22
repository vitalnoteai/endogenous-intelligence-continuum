# Does BCSO help EIC where it has to commit before it can observe?

Written before any case from outside existed. Follows pages 5 and 35 of *EIC-Architecture*. Nothing below or in the code named here changes after the cases are closed.

**The step.** EIC gets a described system, what is needed, and the moment it is needed. The description may have left one thing out. EIC may ask up to three
questions, which are answered truthfully, and then hands in one course. Nothing can be tried and nothing taken back. `eic/foundation/doubts.py` follows every possible omission,
asks the question worth most, and commits. `evaluator/commit.py`, which shares no code with it, answers and judges.

**The arms** differ only in how likely each possibility is taken to be at first. Systems, courses, number of questions, answers and computing are the same.

| Arm | What it is told |
| --- | --- |
| absent | every possibility of every part equally likely |
| intact | what the records state about the classes EIC itself matched to each part, weighed by the odds of the match |
| dealt | the same, after the cards of all classes were dealt out again among classes of the same kind, 200 times |

**Measure.** The share of cases in which the committed course holds, averaged over one, two and three questions, on the cases with something left out. Questions worth the same are put in 5
random orders, the same for every arm.

**Two main comparisons.** Each counts as shown only if fewer than 2.5 in 100 of its controls do as well as the intact arm, and the intact arm is also above the absent one. Otherwise a
benefit is not shown.

1. *Part by part.* Intact against dealt, with EIC's own matches; nobody's labels are used. How common a sort is among all records is taken out, so only what is stated about these classes counts.
2. *How common each sort is.* No class is matched at all. EIC takes each sort to be as likely as the share of all 880 records that state it. The control gives the same five shares to the sorts in each
   of the other 119 orders. This was added after the trial below had shown it to do well, and before any case from outside existed.

**Also reported, deciding nothing:** the same with the classes the author named; the most any facts could give
("what is so"); each number of questions alone; and the 12 cases with nothing left out, where a course that held must not be lost.

**Known beforehand.** Tried on 13 cases of my own (`practice/commit_own.py`), averaged over one to three questions: absent 0.44, intact 0.50, dealt 0.48 (0.44 of deals as good),
perfect facts 1.00. So there is room, and I expect too little from EIC's own matches to show with 48 cases.
How common each sort is gave 0.83. That is no evidence: "runs out" is the commonest sort in the records, partly because I listed the most statements for it, and it is also what I left out in 5 of my 12 cases. The weight of a statement (4) and the chance that nothing is left out (0.2) were set once and not fitted.

**The run** happens once, by the author of the cases, on the commit that is sent. The cases may be read by others only after that.
