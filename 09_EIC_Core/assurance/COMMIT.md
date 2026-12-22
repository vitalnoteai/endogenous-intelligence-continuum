# Committing before anything can be tried: result of the one sealed run

Declared in `practice/COMMIT_DECLARED.md`; run once on aa1d064 by the thread that wrote the 60 cases. I repeated it afterwards and got the identical file. Cases, labels and output
are in `/mnt/project-files/bcso-cards/commit-run/` (cases.json f30f5884, labels.json d9c139b4). The set is used up.

Share of the 48 cases with something left out in which the committed course held:

| Arm | No question | 1 | 2 | 3 | Mean of 1 to 3 | Controls as good |
| --- | --- | --- | --- | --- | --- | --- |
| absent (no BCSO) | 0.479 | 0.525 | 0.629 | 0.788 | 0.647 | |
| 1. part by part, EIC's own matches | 0.479 | 0.513 | 0.771 | 0.783 | 0.689 (dealt 0.645) | 19 in 100 |
| 2. how common each sort is | 0.375 | 0.717 | 0.771 | 0.850 | 0.779 (reordered 0.605) | 0.8 in 100 |
| part by part, classes named by the author | | | | | 0.683 (dealt 0.614) | 19 in 100 |
| what is so | | | | | 1.000 | |

In the 12 cases with nothing left out the course held in every arm.

**By the declared rule** comparison 1 is not shown and comparison 2 is. What comparison 2 does not show:

- It rests on the mix of cases. Without the "needs first" cases, or without the "fades" cases, 18 in 100 reorderings do as well. Without "runs out" 6 in 100 do, and it is below absent.
- Its gain over absent is 0.13, and resampling the cases gives -0.03 to 0.29. With no question it is worse than absent. "Takes several" falls from 0.900 to 0.033.
- The five sorts, and which statements count for which, are mine. Leaving out any single statement type afterwards gave 0.71 to 0.79, so no one of them carries it alone.

So the order runs out, needs first, fades, comes late, takes several suited these cases. It is not shown that the mechanisms in the records helped, and it stays off.

**Why part by part gave little** (traced afterwards). A choice changed in 28 of 48 cases, 18 for the better and 10 for the worse. In most of them EIC gave "none of these" 0.54 and its likeliest class 0.001 to 0.02, so the cards moved the
odds of what was really left out by 1 to 14 percent. That only settles which of two equal questions comes first. EIC matches by what a part does to others and ignores its name, and systems this small show too little of that. The right classes do not
settle it either: with them "runs out" rose from 0.39 to 0.83, and "needs first" fell from 0.47 to 0.23.

**What does not depend on BCSO:** the step itself. By asking up to three questions it chose, EIC went from 0.479 to 0.788. Questions picked at random gave
0.537, 0.605 and 0.691 against 0.525, 0.629 and 0.788 (40 orders each, worked out after the run, so not declared): choosing shows only at the third question.
The forms of what can be left out are the engineer's and the author of the cases was given the same five, so an omission of another form was not tested.

The author is the same model family as the engineer, and had read `evaluator/commit.py` and parts of `doubts.py` before closing the cases.
