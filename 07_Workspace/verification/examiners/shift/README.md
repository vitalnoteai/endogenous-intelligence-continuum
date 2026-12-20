# Adapting to changing conditions

This is a synthetic black-box test prepared by a separate AI examiner in a shared workspace. It does not establish external validation or effectiveness in deployment. The private cases, scoring script and generator were committed by SHA-256 before the development baselines were measured. The seeds are included for reproduction after the exam. Treat all examples as public once released.

## Result

The frozen candidate passed all seven registered checks in one batch of 800 held-out cases. It scored 93.00% against 51.375% for frozen EIC. There were 352 gains and 19 losses against EIC, with a one-sided exact paired p-value of 7.43 × 10⁻⁸¹. Every output was valid. The candidate trailed matched voting by four cases on the stable control, a deficit of 2.5 percentage points within the registered four-point allowance. All four changing families improved by more than ten points over their strongest references.

| Family | Cases | Pooled | Matched | Last | Frozen EIC | Candidate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| depot | 160 | 64 | 159 | 64 | 124 | 155 |
| kiln | 160 | 84 | 101 | 86 | 88 | 136 |
| lift | 160 | 68 | 83 | 64 | 72 | 155 |
| loom | 160 | 67 | 58 | 53 | 65 | 142 |
| roster | 160 | 83 | 7 | 80 | 62 | 156 |
| Total correct | 800 | 366 | 408 | 347 | 411 | 744 |

## Reproduce the result

From the directory containing this file, run the following with CPython 3.14.3, the version used in the study.

```sh
python -I -B verify.py
```

This checks file digests, rebuilds both splits in temporary storage, checks the original case digests, recomputes the three simple predictions and scores all recorded predictions against the regenerated targets. The script checks the result even if the candidate failed the exam. Successful verification means the evidence is consistent. It says nothing about whether the candidate passed.

To reproduce predictions from source, activate the repository's Python environment and run the following from the same directory.

```sh
python -I -B verify.py --replay
```

The replay needs Git and both commits in local history. When running outside the repository, append `--repo` with the path to its root. The verifier extracts the bridge package from each local commit and the frozen EIC language model from the baseline into temporary storage. It leaves the checkout untouched and contacts no service. The candidate runs in a separate interpreter, receiving only case inputs on standard input. This separation is procedural. It does not provide an operating system sandbox.

The exact revisions and file hashes are in `record.json`. The original generator and scorer are reproduced byte for byte. To inspect reconstructed cases, run `python -I -B make_cases.py development private` in a disposable copy of the bundle. The two resulting data files contain the labels and must stay out of inference inputs.

## Study design

Each split draws a separate pseudorandom stream for every example, with separate root seeds, distinct lineage parameters and shuffled order. There are 120 development examples and 160 private examples in each of five equally weighted families. Every query asks for one observed symbol at an upcoming setting. The history consists of 24 to 96 triples giving a symbol, setting and size. The size is a nuisance variable. Symbols are relabeled independently across cases. History includes observation noise. Targets are the noiseless outcomes.

| Family | Task |
| --- | --- |
| depot | Stable routing amid recording errors, used as a control |
| kiln | A moving inspection threshold |
| lift | A movement signal relative to the preceding stop |
| loom | A recurring pattern with noisy observations |
| roster | A change in staff assignments with more history from the prior schedule |

The references are the most frequent symbol overall, the most frequent symbol at the query setting, the most recent symbol and the frozen EIC output. Both votes break ties by recency. With no exact setting match, the matched vote uses the pooled vote.

## Registered pass conditions

All checks must pass. The overall accuracy equals the unweighted mean of the five family accuracies because family sizes are equal.

- Every prediction must be a symbol in that case's history.
- Overall accuracy must reach 74% and beat the best fixed reference overall by at least 7 percentage points.
- Each family must be at most 4 points below its best reference. Accuracy on the stable control must reach 90%.
- At least two of the four changing families must beat their best reference by 10 or more points.
- For paired improvements versus frozen EIC, the exact one-sided McNemar p-value must be at most 0.01.

The strongest reference can differ across families. The paired test compares against frozen EIC only. It describes these synthetic distributions and the prespecified direction of improvement.
