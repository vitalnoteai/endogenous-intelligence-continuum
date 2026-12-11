# Blinded one-edge discovery on the Physenic v0.3 fixture

| Held-out endpoint | Native discovery | Exhaustive reference |
|---|---:|---:|
| Correct decisions, all 64 cases | 63 (98.4375%) | 64 (100%) |
| Correct hidden pair, 32 cases | 31 | 32 |
| Wrong pair promoted on hidden cases | 0 | 0 |
| Abstained on hidden cases | 1 | 0 |
| False promotions on 32 complete-graph controls | 0 | 0 |

The reference gained one correct decision, or 1.5625 percentage points. The descriptive 95% paired seed-cluster bootstrap interval was 0 to 4.6875 percentage points. At seed 883043 both methods selected the same candidate, verification → action delivery at strength 0.6. Native discovery withheld promotion. The reference's relative reduction in total squared residual was 0.566682, above its frozen threshold. This isolates the observed disagreement to the promotion decision. [All decisions and scoring labels](results.json)

Across the 64 held-out cases, native discovery made 3,328 forward-predictor calls. The reference made 1,499,904 calls, or 450.69 times as many. Its 16 calibration cases required another 374,976 calls. Two independent process runs produced byte-identical calibration records and evaluation results. [Predictor counts](prediction_counts.json) · [Replay receipt](replay_receipt.json)

This Phase 1 comparison measures whether an estimator identifies an omitted directed edge or correctly abstains when the inferred graph is complete. Each trial uses 12 observations of the authenticated Physenic simulator. The reference enumerates all 244 eligible directed pairs among 17 nodes, with eight strengths per pair, using the released forward predictor. It minimizes squared error across every observed margin. Both estimators receive the same transcript and prior graph. Neither receives the seed, hidden label, physical graph or original discovery decision. [Frozen protocol](protocol.json)

The original fixture runs through its discovery call, where the runner snapshots observations and inferred edges. The fixture then returns its label for scoring. The released incumbent operates on a copy containing the native discovery state and no physical graph. The independent search orders sources, targets and weights to resolve ties. It fits a single abstention threshold using only 16 calibration seeds with complete graphs. Their maximum relative residual reduction was 0.03955156046820361. The runner writes the calibration record before submitting any evaluation fixture for execution. [Calibration decisions](calibration.json)

The protocol was committed at `cf7b568e` before case generation. To reproduce, use Python 3.10 or later and an owner-supplied `Physenic_EIC_v0_3.zip` or its original manuscript envelope. From this directory, choose a new output directory and run

```sh
python -B runner.py /path/to/Physenic_EIC_v0_3.zip fresh --workers 5 --replay
```

The runner verifies the complete private ZIP digest and the five native files used. Each decision has a case identifier, transcript digest and prior-graph digest. The scoring records map case identifiers to seeds and ground truth. The bootstrap resamples whole seeds, retaining the hidden and complete-graph trials together. Parallel workers evaluate separate trials. This is a model-family identification comparison on synthetic observations. A successful identification supplies no evidence of an advantage on unseen engineering domains, elapsed time, peak capacity or cost.
