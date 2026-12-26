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

**How far it got.** With a stand-in for the language model its seven tests pass. They cover only the earlier case most like a new one. The part that tries and mends programs, and the mended crash, have no test yet. The patch breaks two older tests in `tests/test_eic_thinking.py`, and both have to be mended first: `Tools.test_no_rule_is_looked_for_where_eic_gets_it_right_anyway` every time, because EIC now asks the model for a program although its last answers were all right, and `Correction.test_the_charts_of_all_patients_are_laid_out_before_anybody_explains` in some runs. The rest of the test set was not run on it. With the real model only the older step that writes a rule was measured, on one kind of hard problem: 0 of 4 told problems and 0 of 8 new ones came out right, and a length limit of the builder's had cut the program off.

**What would prove it.** New problems of kinds that come back, once with every outcome told and once with none. [learning_trial](../learning_trial) has the test.

## encyclopedia_wait.patch

**What it does.** The online encyclopedia answers "too many requests" and names a time to wait. EIC then leaves it alone for ten minutes, and in practice never got a page: in 47 look-ups it was refused 21 times and did not ask 26 times. With the patch it waits as long as it is asked to, up to a minute for one look-up, and asks again.

**How far it got.** All 74 tests of `tests/test_eic_sources.py` pass with it. The rest of the test set was not run on it. Before it was written, a trial without the language model waited out every refusal without a limit: it brought pages in 10 of 11 look-ups, and in 3 the passage that the offline books do not hold. Three of the 11 waited longer than the minute the patch allows. The patch itself was not tried on the real encyclopedia, and whether answers get better was not measured.
