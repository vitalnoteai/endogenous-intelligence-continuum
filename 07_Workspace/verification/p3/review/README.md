# Independent P3 scoring kit

The reviewer used a separate working directory. No custodian or candidate implementation was needed to develop the grader. The [registration](P3_REGISTRATION.md) defines the complete decision rule and input contract.

Run from this directory with Python 3.11 or later. The scorer uses the standard library and the frozen independent P1 service equations included here. Neither scoring nor testing executes the candidate.

```sh
python -I -B test_p3.py
python -I -B p3_grade.py tasks.json decisions.json --out report.json
```

The first command checks native service costs, information flow, tie handling, malformed traces, a zero-gain first observation, a strict adaptive advantage and a false-win control. It also compares the exact adaptive program with a separate recursive enumeration over 12 synthetic examples.

The second command accepts the registered JSON files, including gzip-compressed JSON. An invalid study raises a diagnostic with a nonzero exit code. A valid study that misses any criterion produces a HOLD report and exits nonzero. A complete PASS exits zero. Input and grader digests are recorded in the report.

Each group's `loss` and `regret` contain twelve-world sums. `difference` gives control loss minus submitted loss. Positive values favor the submitted decisions. Exact nonintegral values use rational strings. Service summaries show means across 32 groups and separate per-world expected regret. The comparison with a uniformly random triple averages all 56 possibilities.

The admissibility check can reject decision histories that require unseen information. A transcript alone cannot verify what the process read. No performance claim outside the supplied worlds, plans, sensors, resource limit and zero-price observation model follows from these calculations.
