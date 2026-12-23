# Finding out whether EIC can learn what nobody taught it

This is the protocol for the held-out test. It was committed before any held-out kind of request was opened, and [assurance.py](assurance.py) checks that the questions, the pass marks and the choice of kinds are still the same as in that commit.

## What is being tested

[reasoning-gym](https://github.com/open-thought/reasoning-gym) makes puzzles of 105 kinds and scores the answers. It was written by other people, for other purposes. The [split](split.json) sorts the kinds by a hash of their names: 52 could be used while building and training, 53 could not. The rule leaves nothing to choose.

[evaluate.py](evaluate.py) never imports EIC. It talks to the server over HTTP, the way a person does through the page:

1. It asks one question of a kind EIC has never met.
2. When EIC asks to be shown something, it shows as many worked examples as EIC asked for, up to 24.
3. It waits until EIC answers, or takes the best guess when its patience runs out.
4. It asks 20 new questions of the same kind, with no further help.
5. If any were wrong, it asks 20 others and keeps the result to itself. Then it goes back to the first 20, says which were wrong and what was right, waits, and asks the 20 others again.

Three conditions run on the same questions with the same code and settings. They differ only in what EIC starts with.

| Condition | What EIC starts with |
| --- | --- |
| trained | What it learned on the 52 development kinds, as shipped in `bridge/eic/seed.json.gz` |
| blank | Nothing learned |
| misled | The trained judgement turned against itself: what experience favours is put last, and no earlier method is passed on |

## Seven questions and their pass marks

A kind of request is the unit of evidence, because twenty answers from one method are one finding. [analyse.py](analyse.py) works out every answer, and [its own tests](../tests/test_evaluation.py) check that it finds effects that are there and none that are not.

| Question | Pass mark |
| --- | --- |
| Does it learn kinds of request it was never prepared for, beyond copying the most similar example? | p < 0.01 across kinds (trained) |
| When it calls an answer tested, is the answer right? | At least 95% right, and the low end of the 95% interval at least 90% (trained) |
| Is it as often right as it says it is? | Average stated confidence within 5 points of the share right (trained) |
| Does what it learned on other kinds help with new ones? | More right than from a blank start, 95% interval above zero |
| Does it still find its way when its learned judgement points the wrong way? | At least two thirds as many kinds solved as from a blank start |
| After it is told which answers were wrong, does it do better on new requests of the same kind? | p < 0.05 across the kinds where it had made mistakes (trained) |
| Once it has a method, are later requests answered at once and without new teaching? | Median under 2 seconds (trained) |

A question that misses its mark is reported as missed. Nothing is run twice to get a better number, and nothing in EIC is changed because of what the held-out kinds show.

## What this can and cannot show

The puzzles have answers that can be checked, which real requests often do not. Many kinds are out of reach by design, for example those that need the vocabulary of English, or that accept any valid plan while the examples show only one. The person who wrote this runner also built EIC, and saw the names of the held-out kinds, though none of their questions. Operations were chosen for being elementary, never because of a name on that list. Nobody outside the project has assessed EIC yet.

## Running it

Tasks come from a separate environment, so that nothing EIC runs on can see them.

```bash
python -m venv /tmp/evaluation && /tmp/evaluation/bin/pip install reasoning-gym==0.1.25
```

```bash
/tmp/evaluation/bin/python evaluation/evaluate.py --split development --url http://127.0.0.1:8714 --out result.json
```

```bash
python evaluation/assurance.py
```

The last one runs every test that a requirement rests on, reads the held-out results and writes [ASSURANCE.md](ASSURANCE.md).
