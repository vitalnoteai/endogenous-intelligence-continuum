# Written and not yet proven

Neither patch is part of EIC. Both apply to the code of `9f572b6`, from the top folder of the repository:

```bash
git apply 07_Workspace/handoff/unfinished/learning_step.patch
```

```bash
git apply 07_Workspace/handoff/unfinished/encyclopedia_wait.patch
```

## learning_step.patch

**What it does.** When a person says what the right answer was, EIC tries the programs it already has for that kind of request on everything it was told. The one that gets all of it right does the next request. If none does, it mends the best one, up to six tries. Beside that, it looks for the earlier case most like a new one, and uses what that case came to where such likeness has proved right before. It also mends a crash: today, telling EIC the outcome of an answer from a program it learned from examples ends in an error (`KeyError: 'cases'`).

**How far it got.** With a stand-in for the language model it works in its own tests. With the real model it was tried on one kind of hard problem: 0 of 4 told problems and 0 of 8 new ones came out right. In that try a length limit of the builder's cut the program off. The full test set was not run on it.

**What would prove it.** New problems of kinds that come back, once with every outcome told and once with none. `evaluation/ordinary.py course` and `learnt` do that for clinical calculations.

## encyclopedia_wait.patch

**What it does.** The online encyclopedia answers "too many requests" and names a time to wait. EIC then leaves it alone for ten minutes, and in practice never got a page: 0 of 54 look-ups. With the patch it waits as long as it is asked to, up to a minute for one look-up, and asks again.

**How far it got.** In a probe it brought pages in 10 of 11 look-ups, and in 3 of them the passage that the offline books do not hold. Whether answers get better was not measured. The full test set was not run on it.
