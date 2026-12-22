# Scoreboard

Tells us two things after every change to EIC: how far it is from the strongest published models, and what is still
missing before anyone could speak of superintelligence. It scores. It decides nothing, and EIC never sees it.

**It is not the Artificial Analysis Intelligence Index.** Only Artificial Analysis can give that score, and most of its test
is private. This one copies its shape, four equal parts, and fills them with tests the public can run (`tests.json`). By
weight those are 40% of theirs in full, and 55% with the public tenth of AA-Omniscience.

| Part | Stand-in | Left out because it is private |
| --- | --- | --- |
| Knowledge work, 25 | GDP.pdf 1.1 | AA-Briefcase, AutomationBench-AA |
| Coding, 25 | Terminal-Bench 4.1 | FrontierCode-AA |
| Science, 25 | Terminal-Bench-Science 0.1 | FrontierPhysics |
| General, 25 | AA-Omniscience public questions 15, HLE-Diamond 10 | the other 2,700 Omniscience questions |

With the published results for each test this gives Claude Opus 5.6 66.9 and GPT-6.3 Astra 65.0. The official index gives them
65 and 61. So the order is the same and the level close, for the two models checked. That is too few to call it calibrated.

## Rules

- A test EIC cannot sit counts as zero and is shown as "cannot sit yet". It is never left out of the sum.
- Silence earns nothing. Not making things up counts only once 1 question in 10 is answered right.
- EIC runs in a process of its own that is given no answers, starts new for every question, and keeps nothing.
- Each run belongs to one commit. A run with many crashes says nothing about ability and is marked.
- About half of each test is a reserve, chosen by a secret value. It is opened once, for a claim, and is then used up.
- Builders get totals. Which questions failed is not told to them, and these tests stay out of all training and practice.
- Asking the same questions many times wears them out. A rise on the panel is a sign of progress, not proof.

## The two bars (proposed, not in force until Cody approves them)

**Past the frontier**, all of:
1. EIC sits every test of the index.
2. On the unopened reserve its score is above the best published model's, by more than the 95% error of the two together.
3. In none of the four parts is it behind that model by more than the error.
4. Someone outside the project repeats it. For "ahead on the Artificial Analysis index", Artificial Analysis itself.

**Superintelligence**, bar one and all of:
1. It does better than the best human specialists, not the average person, in every ability on the board. This is the published
   "Level 5" of Google DeepMind's levels of AGI: outperforming 100% of humans, and general.
2. It solves at least five problems, in at least three unrelated fields, that expert teams had worked on without success,
   and outside experts confirm the answers.
3. It built the abilities for them itself, without an engineer's part in the answer.
4. All of it holds in a second run by an independent group.

No question set can show the second bar alone. Public tests stop at what people already know the answers to.

## The early signal

EIC does not read plain language well yet, so the index stays near zero for some time. Two things can show movement before
it does: how many of 150 plain questions EIC can read at all, and grid puzzles (ARC-AGI-1, its easier set included, and
ARC-AGI-2), which need no language. They are not part of the index. EIC gets each cell of a grid as numbers, through an
adapter in `sit.py` that the engineer wrote, and has one try where published models had two.

`abilities.json` holds results of other threads' sealed tests, entered by hand with their version.

## Run it

    python -m pytest -q
    python score.py <checkout with 09_EIC_Core> --data <folder> --sealed <folder>

Data: github.com/arcprize/ARC-AGI-2 (Apache-2.0), github.com/fchollet/ARC-AGI (Apache-2.0),
huggingface.co/datasets/ArtificialAnalysis/AA-Omniscience-Public-v1.1 (Apache-2.0).
