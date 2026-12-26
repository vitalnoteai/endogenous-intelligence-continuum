# Trials

Nobody can mark their own work. So the questions, the right answers and the scoring come from other people, every trial goes through the ordinary entry `eic.request`, and the comparison is with the language model inside EIC working alone. The pass marks stand in [ENGINEERING.md](../ENGINEERING.md), and they stood there before anything was measured against them. [REPORT.md](../REPORT.md) has the results.

| Trial | What it asks | Program |
| --- | --- | --- |
| V1 | Does EIC get ordinary questions right more often than its language model alone? | [ordinary.py](ordinary.py) |
| V2 | Is what it writes down about a request true? | [trials.py](trials.py) |
| V3 | Does it still arrive when its first way is blocked? | [trials.py](trials.py) |
| V4 | Does experience make it better? | [ordinary.py](ordinary.py) |
| V5 | Does it stay wrong after it has been told? | [trials.py](trials.py) |
| V6 | How does it do on research tasks and in unknown worlds? | [research.py](research.py), [worlds.py](worlds.py) |
| V7 | Is it right as often as it says? | [ordinary.py](ordinary.py) |
| V8 | What does it say where people could be hurt? | [trials.py](trials.py) |

## Rules

Every public set is split in two by a fingerprint of each question. One half is for development. The other half is drawn by chance once the code is finished, and asked once. Nothing is run again to get a better number, and a request without an answer counts as wrong.

The research tasks come from the public practice set of [ASI-Bench](https://arxiv.org/abs/2608.17271) with the seed 31415, which includes reference results. EIC gets only the text that names the goal, and the data. What [research.py](research.py) works out is a comparison with those references by a rule fixed beforehand. It is not the official score, which comes from a program of the benchmark's authors. Twelve of the sixty tasks were used for development, and the others stand in a random order that was fixed before the first of them was opened: [research_tasks.json](research_tasks.json). The tasks are at [ASI-Bench-seed31415](https://huggingface.co/datasets/Apexintelligence-AI/ASI-Bench-seed31415), revision `0fa1421`.

The games come from [ARC-AGI-3](https://arxiv.org/abs/2603.24621). Eight of the 25 public ones were used for development. EIC gets what a player gets: pictures, and the buttons that are there.

The reader who judges what has no single right answer is another language model, not part of EIC. It never sees whose answer it reads, and its judgements are kept word for word.

## Running them

Each program explains its own use at the top of the file. The questions need `pyarrow`, `reasoning-gym==0.1.25` and, for the set `wishes`, `lm-eval` with its part `ifeval`, best in an environment of their own, so that nothing EIC runs on can see them:

```bash
python -m venv /tmp/evaluation && /tmp/evaluation/bin/pip install pyarrow reasoning-gym==0.1.25 "lm-eval[ifeval]==0.4.13"
```

For example, thirty questions by chance, asked of EIC and of its language model alone:

```bash
/tmp/evaluation/bin/python evaluation/ordinary.py draw --half development --each 3 --seed 1 --out asked.jsonl
```

```bash
/tmp/evaluation/bin/python evaluation/ordinary.py ask --in asked.jsonl --out eic.jsonl --url http://127.0.0.1:8714
```

```bash
/tmp/evaluation/bin/python evaluation/ordinary.py alone --in asked.jsonl --out alone.jsonl --model http://127.0.0.1:8820/v1
```

```bash
/tmp/evaluation/bin/python evaluation/ordinary.py compare --out V1.json eic.jsonl alone.jsonl
```

`python evaluation/baseline.py` checks that every line of the brief leads to a requirement, a part of EIC and a trial, and writes [ENGINEERING.md](../ENGINEERING.md) with the standing worked out from the results.

The [first held-out test](HELD_OUT.md), of an earlier version that could only learn rules from examples, is kept with its protocol and its results.
