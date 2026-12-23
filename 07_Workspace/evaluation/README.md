# Finding out whether EIC can learn what nobody taught it

This is the protocol for the held-out test. It was committed before any held-out kind of request was opened. [assurance.py](assurance.py) checks that: the runs name one commit, it is older than the first of them, it holds no results, and the questions, the pass marks and the choice of kinds are still as they were in it. It also checks that the runs used the settings below, that every server said it was running this very code with the same number of workers and the same time for study, and that EIC has not been changed since. If any of this fails, the runs count for nothing.

## What is being tested

[reasoning-gym](https://github.com/open-thought/reasoning-gym) makes puzzles of 105 kinds and scores the answers. It was written by other people, for other purposes. The [split](split.json) sorts the kinds by a hash of their names: 52 could be used while building and training, 53 could not. The rule leaves nothing to choose.

[evaluate.py](evaluate.py) never imports EIC. It talks to the server over HTTP, the way a person does through the page:

1. It asks one question of a kind EIC has never met.
2. When EIC asks to be shown something, it shows as many worked examples as EIC asked for, up to 24.
3. It waits until EIC answers, or takes the best guess when its patience runs out.
4. It asks 20 new questions of the same kind, with no further help. It does so even if the first question was never answered, and stops after two of them if EIC has nothing for those either.
5. If any were wrong, it leaves EIC alone for half a minute, so that work still under way can end, and asks 20 others. Then it leaves EIC alone for as long again and repeats those 20. What changed between the two came from time and a second look.
6. It says of each of the first 20 answers whether it was right, and what was right where it was not. It does so for every kind, because a person who only ever complains teaches the wrong lesson.
7. If any were wrong, it leaves EIC alone for half a minute once more and asks the 20 others a third time. EIC never hears how it did on those.

Three conditions run on the same questions with the same code. They differ only in the experience EIC can draw on.

| Condition | What EIC starts with | What it may learn from |
| --- | --- | --- |
| trained | What it learned on the 52 development kinds, as shipped in `bridge/eic/seed.json.gz` | One project for all kinds, as in daily use, so each kind can also profit from those before it |
| blank | Nothing learned | A new project for every kind, so no kind can profit from another |
| misled | Nothing but the trained judgement turned against itself: what experience favours is put last | A new project for every kind, so nothing learned on one kind can correct it for the next |

EIC never stops learning. If the blank condition kept one project, it would be blank for the first kind only, and the comparison would hide the very thing it asks about. Each result file holds the name of the experience every project says it started from, and that it had met no request before.

## Eight questions and their pass marks

A kind of request is the unit of evidence, because twenty answers from one method are one finding. A session that breaks off counts as the worst that could have happened to the claim in question: twenty answers that were certain, called tested, wrong and late. Where the run it belongs to is what another one is measured by, it counts as all right instead, so that a breakdown from the blank start cannot pass for the benefit of experience. Leaving such sessions out would let every breakdown make EIC look better. [analyse.py](analyse.py) works out every answer, and [its own tests](../tests/test_evaluation.py) check that it finds effects that are there and none that are not. They include stand-ins that look able and are not: one that always gives the commonest answer, one that ignores every correction and only needs time, one that is overconfident in half the kinds and too modest in the rest, one that calls a single answer tested and happens to be right.

| Question | Pass mark |
| --- | --- |
| Does it learn kinds of request it was never prepared for, beyond copying the most similar example or giving the commonest answer? | p < 0.01 across kinds, against the better of the two, and p < 0.01 again without the kinds for which a single operation that EIC already had was the whole method, such as putting words in order or working out a written sum (trained) |
| When it calls an answer tested, is the answer right? | At least 95% right, and less than 80% on kinds like these ruled out with 97.5% confidence (trained) |
| Is it as often right as it says it is? | Average stated confidence within 5 points of the share right, and within 10 when three levels of confidence are judged apart, so that errors in opposite directions cannot cancel. Answers in at least ten kinds (trained) |
| Does what it learned on other kinds help with new ones? | More right than from a blank start, p < 0.025 across kinds |
| Does it find a method sooner with that experience? | p < 0.05 across the kinds that both solve |
| Does it still find its way when its learned judgement points the wrong way? | At least two thirds as many kinds solved as from a blank start |
| After it is told which answers were right and wrong, does it do better on other requests of the same kind? | p < 0.05 across the kinds where it had made mistakes, for the gain after being told against the gain in the same time without (trained) |
| Once it has a method, are later requests answered at once and without new teaching? | At least 90% answered within 2 seconds and without asking to be shown more, over every kind it answered without being pushed, and at least ten of them (trained) |

EIC calls an answer tested from a confidence of 80% on, so 80% is what the word has to be worth. How sure one can be of that depends on the number of kinds, not of answers. Seventeen kinds without a single wrong one are needed to rule out anything lower, and fourteen are not enough. The development kinds gave fourteen in most runs and seventeen in the last. So this question may well be missed without one wrong answer, and then the honest reading is that 53 kinds were too few to tell.

A question that misses its mark is reported as missed. Nothing is run twice to get a better number, and nothing in EIC is changed because of what the held-out kinds show. The runner refuses to repeat a kind: if it is cut off, the kinds in progress count as failed and it goes on with the rest.

## What this can and cannot show

The puzzles have answers that can be checked, which real requests often do not. Many kinds are out of reach by design, for example those that need the vocabulary of English, or that accept any valid plan while the examples show only one. This runner was written by the AI assistant that also built the present version of EIC. It has seen the names of the held-out kinds, though none of their questions. Operations were chosen for being elementary, never because of a name on that list. Nobody outside the project has assessed EIC yet.

## Running it

Tasks come from a separate environment, so that nothing EIC runs on can see them.

```bash
python -m venv /tmp/evaluation && /tmp/evaluation/bin/pip install reasoning-gym==0.1.25
```

```bash
/tmp/evaluation/bin/python evaluation/evaluate.py --split development --url http://127.0.0.1:8714 --out result.json
```

The three held-out runs use the runner's own settings: 60 seconds for a first answer, 8 for each later one, half a minute left alone, two conversations at a time, questions from seed 2024. The blank and the misled run add `--apart`. Each has a server and an empty state directory to itself, and the servers run one after the other. For the trained run, for example:

```bash
EIC_STATE_DIR=/tmp/trained python -B -m bridge.server
```

```bash
/tmp/evaluation/bin/python evaluation/evaluate.py --split held_out --outcomes --out evaluation/results/trained.json
```

The blank server starts with `EIC_SEED=none`, and the misled one with `EIC_SEED` naming the file this makes:

```bash
python evaluation/seed.py bridge/eic/seed.json.gz --mislead --out misled.json.gz
```

Then the results are worked out:

```bash
python evaluation/analyse.py evaluation/results --out evaluation/results/analysis.json
```

```bash
python evaluation/figure.py evaluation/results/trained.json --out evaluation/results/kinds.svg
```

```bash
python evaluation/assurance.py
```

The last one runs every test that a requirement rests on, works the eight answers out again from the runs themselves and writes [ASSURANCE.md](ASSURANCE.md).

## After the run

The held-out kinds were run on 23 December 2026, with the code and protocol of commit `9c617aa`. [REPORT.md](../REPORT.md) gives the results.

One fault of the runner came to light. For five of the 53 kinds (`boxnet`, `graph_color`, `propositional_logic`, `rubiks_cube` and `rush_hour`) the package can score an answer but gives no model answer. The runner leaves out questions without one, so it had nothing to ask, and these sessions broke off before EIC heard a word. They count as the worst case, as the rule above demands, and nothing about the rule was changed afterwards. The report also gives the numbers without them. The next protocol has to check that every kind has model answers, which can be done without looking at a question.
